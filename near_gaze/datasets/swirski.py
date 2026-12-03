"""Renders of the Swirski eyemodel (Swirski and Dodgson, ETRA 2014) through a camera matched to the VRGaze left eye.

The renderer is https://github.com/LeszekSwirski/eyemodel: MIT code and a CC0 head. scripts/setup_render.sh installs
it and Blender under /data/near-gaze/tools/. Three steps, each safe to rerun:

    uv run --no-sync python -m near_gaze.datasets.swirski plan --config configs/swirski_vrgaze.toml --out data/swirski/pilot
    uv run --no-sync python -m near_gaze.datasets.swirski render --src data/swirski/pilot --jobs 1
    uv run --no-sync python -m near_gaze.datasets.swirski prepare --src data/swirski/pilot --out data/cache/swirski/pilot

`plan` draws every frame's scene from the config and writes plan.json. `render` runs scripts/render_swirski.py in
Blender with auto-execution off, in `--jobs` processes of about 1.8 GB of GPU memory each, and resumes a stopped
job. `prepare` draws each frame's camera look from the config's [look] ranges and writes the cache, so a change to
[look] needs no new render.

The renderer's frame is millimetres with the eye centre at the origin, +X the subject's left, +Y back, +Z up. The
head frame of near_gaze.gaze is (X, Z, -Y). Every frame shows the subject's left eye.

The label is the visual axis. The rendered eye points its optical axis at the target. A real eye fixates with its
visual axis, which sits a few degrees nasal and up from the optical axis (angle kappa), and VRGaze labels are
fixation targets. So the label is the optical axis turned by the config's population kappa in the eye's own frame.
"""

import argparse
import json
import os
import subprocess
import time
import tomllib
from pathlib import Path

import numpy as np
from PIL import Image

from near_gaze import gaze
from near_gaze.cache import CacheMeta, CacheWriter

ROOT = Path(__file__).resolve().parents[2]
TOOLS = Path(os.environ.get("NEAR_GAZE_STORE", "/data/near-gaze")) / "tools"
BLENDER = TOOLS / "blender" / "blender"
SCENE = TOOLS / "eyemodel" / "eyemodel" / "Swirski-EyeModel.blend"
SIZE = 200  # the eye image size of near_gaze/datasets/vrgaze.py, so that one model reads both caches
SOURCE = "https://github.com/LeszekSwirski/eyemodel at 68d91114e92f70098680e3bb7b1882ad2aa69167, Blender 4.5.17 LTS"


def head_from_renderer(v):
    """Renderer (X left, Y back, Z up) to head frame (x left, y up, z forward). Arrays [..., 3]."""
    v = np.asarray(v, np.float64)
    return np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)


def renderer_from_head(v):
    v = np.asarray(v, np.float64)
    return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)


def eye_rotation(optical):
    """The rotations [..., 3, 3] that turn the eye's rest direction (0, 0, 1) to the optical axis, with no torsion
    about the head's vertical: a turn about y by the yaw, then about the turned x axis by the pitch. This is how
    the renderer aims the eye (a look-at with +Z up)."""
    yaw, pitch = gaze.to_yaw_pitch(np.asarray(optical, np.float64))
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
    zero, one = np.zeros_like(yaw), np.ones_like(yaw)
    def matrix(rows):
        return np.stack([np.stack(row, -1) for row in rows], -2)

    turn_y = matrix([(cy, zero, sy), (zero, one, zero), (-sy, zero, cy)])
    turn_x = matrix([(one, zero, zero), (zero, cp, sp), (zero, -sp, cp)])
    return turn_y @ turn_x


def visual_axis(optical, kappa_deg):
    """The left eye's visual axis for an optical axis, both head-frame unit vectors [..., 3].

    kappa_deg = (nasal, up): where the visual axis sits from the optical axis in the eye's own frame. The nasal side
    of a left eye is the subject's right, -x.
    """
    nasal, up = np.radians(kappa_deg)
    rest = gaze.from_yaw_pitch(np.float64(-nasal), np.float64(up))
    return eye_rotation(optical) @ rest


CORNEA_CENTRE = np.array([0.0, -5.58, 0.0])  # renderer frame, eye at rest: the eyemodel's cornea sphere


def _lights(config, scale, offset):
    """The LED ring, each LED pushed out along its line from the resting cornea centre. A glint depends on the
    direction from the cornea to its LED, so the push keeps the glints in place and moves the LEDs out of the
    head mesh, which the fitted ring cuts into."""
    leds = config["leds"]
    lights = []
    for azimuth in np.radians(leds["azimuth_deg"]):
        at = np.array(leds["centre"]) + leds["radius"] * np.array([np.cos(azimuth), 0.0, np.sin(azimuth)])
        at = CORNEA_CENTRE + leds["push"] * (at - CORNEA_CENTRE)
        lights.append(
            {
                "location": (at + offset).tolist(),
                "target": (np.array(leds["target"]) + offset).tolist(),
                "size": leds["size"],
                "strength": leds["strength"] * scale,
                "view_angle": leds["view_angle"],
            }
        )
    return lights


def plan(config_path: Path, out: Path, seed: int = 0) -> None:
    """Draw every frame's scene from the config and write out/plan.json.

    A config that changes only [look] rewrites the plan and keeps the renders, since prepare applies the look.
    A config that changes the scene is refused once renders exist.
    """
    config = tomllib.loads(Path(config_path).read_text())
    cam, vary = config["camera"], config["vary"]
    rng = np.random.default_rng(seed)
    n, k = vary["frames"], vary["subjects"]
    nasal, up = vary["kappa_deg"]
    half = vary["gaze_deg"]
    # Uniform optical-axis yaw and pitch, shifted by kappa so that the labels cover [-half, half] in both.
    optical = gaze.from_yaw_pitch(
        np.radians(rng.uniform(-half, half, n) + nasal), np.radians(rng.uniform(-half, half, n) - up)
    )
    label = visual_axis(optical, vary["kappa_deg"])
    # The headset sits a few millimetres differently on each frame: the camera and the LEDs move together.
    shift = rng.normal(0.0, vary["shift_sd_mm"], (n, 3))
    frames = []
    for i in range(n):
        offset = shift[i]
        frames.append(
            {
                "name": f"{i:06d}",
                "subject": i % k,
                "eye_target": (renderer_from_head(optical[i]) * 1000.0).tolist(),
                "closedness": float(rng.uniform(*vary["closedness"])),
                "pupil_radius": float(rng.uniform(*vary["pupil_radius_mm"])),
                "iris": str(rng.choice(vary["irises"])),
                "camera_position": (np.array(cam["position"]) + offset).tolist(),
                "camera_target": (np.array(cam["target"]) + offset).tolist(),
                "camera_up": cam["up"],
                "focal_px": cam["focal_px"],
                "lights": _lights(config, float(np.exp(rng.uniform(*np.log(vary["led_strength_scale"])))), offset),
                "seed": int(rng.integers(2**31 - 1)),
                "optical_axis": optical[i].tolist(),
                "label": label[i].tolist(),
            }
        )
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    text = json.dumps({"config": config, "image_size": cam["image_size"], "samples": cam["samples"], "frames": frames})
    if (out / "plan.json").is_file():
        old, new = json.loads((out / "plan.json").read_text()), json.loads(text)
        if old == new:
            print(f"{out / 'plan.json'} is up to date")
            return
        same_scene = all(old.get(k) == new[k] for k in ("image_size", "samples", "frames"))
        if not same_scene and (out / "frames").is_dir() and any((out / "frames").iterdir()):
            raise SystemExit(f"{out} holds renders of another scene. Move them away or pick another --out.")
    (out / "plan.json.tmp").write_text(text)
    (out / "plan.json.tmp").rename(out / "plan.json")
    print(f"wrote {n} frames to {out / 'plan.json'}")


def plan_for_labels(config: dict, labels) -> dict:
    """A plan that renders the nominal scene (no shift, open lids, mid pupil, base lighting) at given labels [N, 3].

    For looking at renders next to real frames. The optical axis is the label turned back by kappa.
    """
    nasal, up = config["vary"]["kappa_deg"]
    yaw, pitch = gaze.to_yaw_pitch(np.asarray(labels, np.float64))
    optical = gaze.from_yaw_pitch(yaw + np.radians(nasal), pitch - np.radians(up))
    cam = config["camera"]
    frames = [
        {
            "name": f"{i:06d}", "subject": 0, "eye_target": (renderer_from_head(o) * 1000.0).tolist(),
            "closedness": 0.0, "pupil_radius": 1.5, "iris": "dark", "camera_position": cam["position"],
            "camera_target": cam["target"], "camera_up": cam["up"], "focal_px": cam["focal_px"],
            "lights": _lights(config, 1.0, np.zeros(3)), "seed": i,
            "optical_axis": o.tolist(), "label": visual_axis(o, config["vary"]["kappa_deg"]).tolist(),
        }
        for i, o in enumerate(optical)
    ]
    return {"config": config, "image_size": cam["image_size"], "samples": cam["samples"], "frames": frames}


def render(src: Path, jobs: int) -> None:
    """Render every frame of src/plan.json that has no result yet, in `jobs` Blender processes on the GPU."""
    src = Path(src).resolve()
    script = ROOT / "scripts" / "render_swirski.py"

    def start(k):
        log = open(src / f"render_{k}.log", "a")
        cmd = [str(BLENDER), "-b", "--disable-autoexec", str(SCENE), "--python-exit-code", "1", "--python", str(script),
               "--", "--plan", str(src / "plan.json"), "--out", str(src / "frames"), "--part", f"{k}/{jobs}"]
        return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)

    # Other jobs share the GPU, so a part can run out of memory. It restarts after a pause and resumes where it stopped.
    procs, tries, failed = {k: start(k) for k in range(jobs)}, dict.fromkeys(range(jobs), 1), []
    while procs:
        time.sleep(5)
        for k, p in list(procs.items()):
            if p.poll() is None:
                continue
            del procs[k]
            if p.returncode == 0:
                continue
            if tries[k] == 10:
                failed.append(k)
                continue
            time.sleep(30)
            procs[k], tries[k] = start(k), tries[k] + 1
    if failed:
        raise SystemExit(f"render parts {failed} failed 10 times; see {src}/render_<part>.log")


def _blur(x: np.ndarray, sigma: float) -> np.ndarray:
    """Separable Gaussian blur of a 2-D float image, edges replicated."""
    if sigma < 0.05:
        return x
    r = int(np.ceil(3 * sigma))
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * sigma**2))
    k /= k.sum()
    for axis in (0, 1):
        padded = np.pad(x, [(r, r) if a == axis else (0, 0) for a in (0, 1)], mode="edge")
        n = x.shape[axis]
        x = sum(w * padded.take(np.arange(i, i + n), axis=axis) for i, w in enumerate(k))
    return x


def camera_look(render16: np.ndarray, look: dict, rng: np.random.Generator) -> np.ndarray:
    """A rendered 16-bit grey image as a SIZE x SIZE uint8 camera frame, with look parameters drawn from the
    config's [look] ranges: a radial falloff, an exposure, gamma, blur, and noise.

    The falloff darkens the image away from a centre near the middle, as the short reach of the headset LEDs
    and the lens darken the VRGaze corners. The exposure scales the image so that its median grey level lands on
    a drawn target, as an auto-exposed camera does, and clips the skin to white as the LEDs do at close range.
    The image is reduced to SIZE by a box filter, as the VRGaze cache halves its 400 px frames.
    """
    h, w = render16.shape
    centre = np.array([h, w]) * (0.5 + rng.uniform(-1, 1, 2) * look["falloff_centre"])
    rows, cols = np.meshgrid(np.arange(h) - centre[0], np.arange(w) - centre[1], indexing="ij")
    r = np.hypot(rows, cols) / (0.5 * np.hypot(h, w))
    falloff = np.clip(1 - rng.uniform(*look["falloff"]) * r ** rng.uniform(*look["falloff_power"]), 0, 1)
    gamma = np.exp(rng.uniform(*np.log(look["gamma"])))
    x = render16.astype(np.float32) / 65535.0 * falloff
    target = rng.uniform(*look["median"]) / 255.0
    x = np.clip(x * target ** (1 / gamma) / max(float(np.median(x)), 1e-6), 0, 1) ** gamma
    x = _blur(x, rng.uniform(*look["blur_px"]))
    x = x.reshape(SIZE, h // SIZE, SIZE, w // SIZE).mean((1, 3))
    x = x + rng.normal(0.0, rng.uniform(*look["noise"]), x.shape)
    return np.clip(np.rint(x * 255), 0, 255).astype(np.uint8)


def check_label(frame: dict, record: dict, tol_deg: float = 0.01) -> None:
    """Blender's posed eye bone must point along the plan's optical axis, read through head_from_renderer."""
    bone = head_from_renderer(record["bone_direction"])
    miss = float(gaze.angular_error_deg(bone, np.asarray(frame["optical_axis"])))
    if miss > tol_deg:
        raise ValueError(f"frame {frame['name']}: the rendered eye points {miss:.3f} deg away from its optical axis")


def prepare(src: Path, out: Path, first: int | None = None, label_scale: tuple[float, float] = (1.0, 1.0)) -> None:
    """Write every rendered frame of src, or of its first `first` planned frames, as a cache. Rebuilds the cache.

    label_scale multiplies the label's yaw and pitch: a diagnostic for a rendered eye whose pupil moves more per
    degree than the target device's eyes do per labeled degree.
    """
    src = Path(src)
    p = json.loads((src / "plan.json").read_text())
    frames = [f for f in p["frames"][:first] if (src / "frames" / f"{f['name']}.json").is_file()]
    if not frames:
        raise SystemExit(f"no rendered frames under {src / 'frames'}")
    k = p["config"]["vary"]["subjects"]
    names = tuple(f"render{s:02d}" for s in range(k))
    meta = CacheMeta(
        dataset="swirski/" + Path(out).name,
        label_kind="rendered",
        height=SIZE,
        width=SIZE,
        mirrored=(False,),
        subjects=names,
        sessions=names,
        test_subjects=(),
        source=SOURCE,
        notes=(
            "Code MIT, head CC0. One synthetic head, left eye, camera matched to the VRGaze left-eye camera "
            "(reports/phase2/matched-render-pilot.md). Subject = a fixed share of the frames (frame index modulo "
            f"{k}); every frame draws its own headset shift, pupil, lid, iris, and lighting. Label: visual axis, "
            f"the optical axis turned by kappa {p['config']['vary']['kappa_deg']} deg (nasal, up). "
            "extra_optical_axis holds the optical axis."
            + (f" Label yaw and pitch scaled by {list(label_scale)}." if tuple(label_scale) != (1.0, 1.0) else "")
        ),
    )
    writer = CacheWriter(out, meta, len(frames))
    for i, frame in enumerate(frames):
        record = json.loads((src / "frames" / f"{frame['name']}.json").read_text())
        check_label(frame, record)
        with Image.open(src / "frames" / f"{frame['name']}.png", formats=["PNG"]) as im:
            pixels = np.asarray(im)
        writer.images[i, 0] = camera_look(pixels, p["config"]["look"], np.random.default_rng(frame["seed"]))
    yaw, pitch = gaze.to_yaw_pitch(np.array([f["label"] for f in frames]))
    writer.finish(
        gaze=gaze.from_yaw_pitch(yaw * label_scale[0], pitch * label_scale[1]),
        subject=[f["subject"] for f in frames],
        session=[f["subject"] for f in frames],
        frame=[int(f["name"]) for f in frames],
        extras={"optical_axis": np.array([f["optical_axis"] for f in frames])},
    )
    print(f"wrote {len(frames)} of {len(p['frames'])} planned frames to {out}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m near_gaze.datasets.swirski")
    commands = parser.add_subparsers(dest="command", required=True)
    c = commands.add_parser("plan", help="draw every frame's scene from a config")
    c.add_argument("--config", type=Path, required=True)
    c.add_argument("--out", type=Path, required=True)
    c.add_argument("--seed", type=int, default=0)
    c = commands.add_parser("render", help="render the frames of a plan in Blender")
    c.add_argument("--src", type=Path, required=True)
    c.add_argument("--jobs", type=int, default=1)
    c = commands.add_parser("prepare", help="write the rendered frames as a cache")
    c.add_argument("--src", type=Path, required=True)
    c.add_argument("--out", type=Path, required=True)
    c.add_argument("--first", type=int, help="only the first N planned frames, for a smaller set")
    c.add_argument("--label-scale", type=lambda v: tuple(map(float, v.split(","))), default=(1.0, 1.0),
                   help="yaw,pitch factors on the label, a diagnostic")
    args = parser.parse_args()
    if args.command == "plan":
        plan(args.config, args.out, args.seed)
    elif args.command == "render":
        render(args.src, args.jobs)
    else:
        prepare(args.src, args.out, args.first, args.label_scale)


if __name__ == "__main__":
    main()
