"""Renders of many MPFB 2 heads (MakeHuman, CC0 assets) through the camera matched to the VRGaze left eye.

The pilot (near_gaze/datasets/swirski.py) rendered one head. This module renders as many as the config asks, each
from MPFB's own randomizer with its own seed, through the same camera, LED ring, and camera look. scripts/setup_mpfb.sh
installs MPFB 2.0.18 into the project's Blender. Three steps, each safe to rerun:

    uv run --no-sync python -m near_gaze.datasets.mpfb plan --config configs/mpfb_vrgaze.toml --out data/mpfb/main
    uv run --no-sync python -m near_gaze.datasets.mpfb render --src data/mpfb/main --per-head 200
    uv run --no-sync python -m near_gaze.datasets.mpfb prepare --src data/mpfb/main --out data/cache/mpfb/main --per-head 200

`plan` draws the heads and every head's frames. A head's frames are drawn from its own generator, so the first N
frames of a head do not depend on how many the plan holds. `render` runs scripts/render_mpfb.py in Blender, one
process per head, for the first `--per-head` frames of each head. `prepare` checks every frame's label against the
posed eye in Blender, applies the camera look of [look], and writes a cache with one subject per head.

The renderer frame and the label follow the pilot: millimetres from the left eye's rotation centre, +X the subject's
left, +Y back, +Z up, and the label is the visual axis, the optical axis turned by a population kappa.

Two optional config keys make the eye anatomical (reports/phase2/eye-geometry.md). Without them a plan is the one
earlier code wrote, byte for byte. `[vary] vertical_centre_mm` turns the eye up and down about a centre that far in
front of the one it turns left and right about, as real eyes do: each frame then carries the eye's offset and the
lids' pivot. `[heads] iris_diameter_mm` draws each head's iris width, and the renderer scales the eye region to it
in place of `eye_scale`.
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
from near_gaze.datasets.swirski import SIZE, _lights, camera_look, head_from_renderer, renderer_from_head, visual_axis

ROOT = Path(__file__).resolve().parents[2]
TOOLS = Path(os.environ.get("NEAR_GAZE_STORE", "/data/near-gaze")) / "tools"
BLENDER = TOOLS / "blender" / "blender"
USER_RESOURCES = TOOLS / "mpfb" / "blender-user"
SOURCE = "MPFB 2.0.18 (GPL-3.0 code) with the CC0 MakeHuman system assets, Blender 4.5.17 LTS"


def plan(config_path: Path, out: Path, seed: int = 0) -> None:
    """Draw the heads and every head's frames, and write out/plan.json.

    A config that changes only [look] rewrites the plan and keeps the renders. A config that changes the scene is
    refused once renders exist.
    """
    config = tomllib.loads(Path(config_path).read_text())
    cam, vary, heads_cfg = config["camera"], config["vary"], config["heads"]
    rng = np.random.default_rng(seed)
    heads = []
    for h in range(heads_cfg["count"]):
        heads.append(
            {
                "index": h,
                "seed": int(rng.integers(2**31 - 1)),
                "eye_scale": float(rng.uniform(*heads_cfg["eye_scale"])),
                "eye_details": heads_cfg["eye_details"],
                "skin_albedo": float(rng.uniform(*heads_cfg["skin_albedo"])),
                "sclera_albedo": float(rng.uniform(*heads_cfg["sclera_albedo"])),
                "iris_albedo": float(rng.uniform(*heads_cfg["iris_albedo"])),
                "lid_upper_deg": float(rng.uniform(*heads_cfg["lid_upper_deg"])),
                "lid_lower_deg": float(rng.uniform(*heads_cfg["lid_lower_deg"])),
                "lash_length": float(rng.uniform(*heads_cfg["lash_length"])),
            }
        )
        if "iris_diameter_mm" in heads_cfg:
            # Its own generator, so the draws above, and every frame, stay those of the same config without the key.
            heads[-1]["iris_diameter_mm"] = float(np.random.default_rng([seed, h, 1]).uniform(*heads_cfg["iris_diameter_mm"]))
    vertical_centre = vary.get("vertical_centre_mm")
    nasal, up = vary["kappa_deg"]
    half = vary["gaze_deg"]
    frames = []
    for head in heads:
        r = np.random.default_rng([seed, head["index"]])
        for j in range(heads_cfg["frames_per_head"]):
            yaw, pitch = r.uniform(-half, half) + nasal, r.uniform(-half, half) - up
            optical = gaze.from_yaw_pitch(np.radians(yaw), np.radians(pitch))
            shift = r.normal(0.0, vary["shift_sd_mm"])
            lids = lid_angles(pitch, head, vary, r)
            frames.append(
                {
                    "name": f"h{head['index']:02d}_{j:04d}",
                    "head": head["index"],
                    "index": j,
                    "eye_direction": renderer_from_head(optical).tolist(),
                    "lids": lids,
                    "pupil_radius": float(r.uniform(*vary["pupil_radius_mm"])),
                    "camera_position": (np.array(cam["position"]) + shift).tolist(),
                    "camera_target": (np.array(cam["target"]) + shift).tolist(),
                    "camera_up": cam["up"],
                    "focal_px": cam["focal_px"],
                    "lights": _lights(config, float(np.exp(r.uniform(*np.log(vary["led_strength_scale"])))), shift),
                    "seed": int(r.integers(2**31 - 1)),
                    "optical_axis": optical.tolist(),
                    "label": visual_axis(optical, vary["kappa_deg"]).tolist(),
                }
            )
            if vertical_centre:
                frames[-1]["eye_offset_mm"] = renderer_from_head(eye_offset(optical, vertical_centre)).tolist()
                frames[-1]["lid_pivot_mm"] = renderer_from_head(np.array([0.0, 0.0, vertical_centre])).tolist()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    text = json.dumps({"config": config, "image_size": cam["image_size"], "samples": cam["samples"], "heads": heads,
                       "frames": frames})
    if (out / "plan.json").is_file():
        old, new = json.loads((out / "plan.json").read_text()), json.loads(text)
        if old == new:
            print(f"{out / 'plan.json'} is up to date")
            return
        same_scene = all(old.get(k) == new[k] for k in ("image_size", "samples", "heads", "frames"))
        if not same_scene and (out / "frames").is_dir() and any((out / "frames").iterdir()):
            raise SystemExit(f"{out} holds renders of another scene. Move them away or pick another --out.")
    (out / "plan.json.tmp").write_text(text)
    (out / "plan.json.tmp").rename(out / "plan.json")
    print(f"wrote {len(heads)} heads and {len(frames)} frames to {out / 'plan.json'}")


def eye_offset(optical, vertical_centre_mm: float) -> np.ndarray:
    """Head-frame shift [3] (mm) of an eye that turns up and down about a centre `vertical_centre_mm` in front of the
    centre it turns left and right about, from the eye turned about that one centre by the same optical axis.

    The renderer turns the eye by a yaw about the head's vertical, then a pitch about the turned left axis. Turning
    the pitch about the forward centre c instead adds R_yaw (I - R_pitch) c to every point of the eye. So a point
    d in front of the first centre swings through radius d for yaw and d - vertical_centre_mm for pitch."""
    yaw, pitch = gaze.to_yaw_pitch(np.asarray(optical, np.float64))
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
    turn_yaw = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]])
    turn_pitch = np.array([[1.0, 0.0, 0.0], [0.0, cp, sp], [0.0, -sp, cp]])
    return turn_yaw @ (np.eye(3) - turn_pitch) @ np.array([0.0, 0.0, vertical_centre_mm])


def lid_angles(pitch: float, head: dict, vary: dict, r: np.random.Generator) -> dict:
    """The frame's lid turns in degrees, positive up, from the optical axis's pitch in degrees: each lid turns by its
    share of the pitch (one share for gaze up, one for gaze down) from the head's own opening, plus a jitter. A share
    of the frames lowers the upper lid further, as a squint does. The upper lid opens no further than
    lid_upper_max_deg: past it MPFB's lid flattens into a visor."""
    side = 0 if pitch > 0 else 1
    upper = vary["lid_follow_upper"][side] * pitch + head["lid_upper_deg"] + r.normal(0.0, vary["lid_jitter_deg"])
    if r.uniform() < vary["squint_share"]:
        upper -= r.uniform(0.0, vary["squint_deg"])
    upper = min(upper, vary["lid_upper_max_deg"])
    lower = vary["lid_follow_lower"][side] * pitch + head["lid_lower_deg"] + r.normal(0.0, vary["lid_jitter_deg"])
    return {"upper": float(upper), "lower": float(lower)}


def _selected(p: dict, per_head: int | None, heads: list[int] | None) -> list[dict]:
    return [f for f in p["frames"]
            if (heads is None or f["head"] in heads) and (per_head is None or f["index"] < per_head)]


def render(src: Path, per_head: int | None, jobs: int = 1, heads: list[int] | None = None) -> None:
    """Render the first `per_head` frames of each head that has no result yet, one Blender process per head."""
    src = Path(src).resolve()
    p = json.loads((src / "plan.json").read_text())
    frames = src / "frames"
    todo = sorted({f["head"] for f in _selected(p, per_head, heads) if not (frames / f"{f['name']}.json").is_file()})
    env = dict(os.environ, BLENDER_USER_RESOURCES=str(USER_RESOURCES))

    def start(h):
        log = open(src / f"render_h{h:02d}.log", "a")
        cmd = [str(BLENDER), "-b", "--disable-autoexec", "--python-exit-code", "1", "--python",
               str(ROOT / "scripts" / "render_mpfb.py"), "--", "--plan", str(src / "plan.json"), "--out", str(frames),
               "--head", str(h)] + ([] if per_head is None else ["--limit", str(per_head)])
        return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env)

    # A head that fails (for example out of GPU memory next to another job) restarts after a pause and resumes.
    running, tries, failed = {}, {}, []
    while todo or running:
        while todo and len(running) < jobs:
            h = todo.pop(0)
            running[h], tries[h] = start(h), tries.get(h, 0) + 1
        time.sleep(2)
        for h, proc in list(running.items()):
            if proc.poll() is None:
                continue
            del running[h]
            if proc.returncode != 0:
                if tries[h] < 5:
                    time.sleep(10)
                    todo.append(h)
                else:
                    failed.append(h)
    if failed:
        raise SystemExit(f"heads {failed} failed 5 times; see {src}/render_h<head>.log")


def check_label(frame: dict, record: dict, tol_deg: float = 0.01) -> None:
    """Blender's posed eye must point along the plan's optical axis, read through head_from_renderer."""
    posed = head_from_renderer(record["eye_direction"])
    miss = float(gaze.angular_error_deg(posed, np.asarray(frame["optical_axis"])))
    if miss > tol_deg:
        raise ValueError(f"frame {frame['name']}: the rendered eye points {miss:.3f} deg away from its optical axis")


def prepare(src: Path, out: Path, per_head: int | None = None, heads: list[int] | None = None) -> None:
    """Write the first `per_head` frames of each selected head as a cache, one subject per head. Every selected frame
    must be rendered. Rebuilds the cache."""
    src = Path(src)
    p = json.loads((src / "plan.json").read_text())
    frames = _selected(p, per_head, heads)
    missing = [f["name"] for f in frames if not (src / "frames" / f"{f['name']}.json").is_file()]
    if missing:
        raise SystemExit(f"{len(missing)} selected frames are not rendered, for example {missing[0]}")
    kept = sorted({f["head"] for f in frames})
    names = tuple(f"head{h:02d}" for h in kept)
    meta = CacheMeta(
        dataset="mpfb/" + Path(out).name,
        label_kind="rendered",
        height=SIZE,
        width=SIZE,
        mirrored=(False,),
        subjects=names,
        sessions=names,
        test_subjects=(),
        source=SOURCE,
        notes=(
            f"CC0 assets, GPL code not in the output. {len(kept)} synthetic heads, left eye, camera matched to the "
            "VRGaze left-eye camera (reports/phase2/matched-render-pilot.md, reports/phase2/mpfb-heads.md). Subject = "
            "head. Label: visual axis, the optical axis turned by kappa "
            f"{p['config']['vary']['kappa_deg']} deg (nasal, up). extra_optical_axis holds the optical axis."
        ),
    )
    writer = CacheWriter(out, meta, len(frames))
    for i, frame in enumerate(frames):
        record = json.loads((src / "frames" / f"{frame['name']}.json").read_text())
        check_label(frame, record)
        with Image.open(src / "frames" / f"{frame['name']}.png", formats=["PNG"]) as im:
            pixels = np.asarray(im)
        writer.images[i, 0] = camera_look(pixels, p["config"]["look"], np.random.default_rng(frame["seed"]))
    writer.finish(
        gaze=np.array([f["label"] for f in frames]),
        subject=[kept.index(f["head"]) for f in frames],
        session=[kept.index(f["head"]) for f in frames],
        frame=[f["index"] for f in frames],
        extras={"optical_axis": np.array([f["optical_axis"] for f in frames])},
    )
    print(f"wrote {len(frames)} frames of {len(kept)} heads to {out}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m near_gaze.datasets.mpfb")
    commands = parser.add_subparsers(dest="command", required=True)
    c = commands.add_parser("plan", help="draw the heads and their frames from a config")
    c.add_argument("--config", type=Path, required=True)
    c.add_argument("--out", type=Path, required=True)
    c.add_argument("--seed", type=int, default=0)
    heads = lambda v: [int(h) for h in v.split(",")]  # noqa: E731
    for name, text in (("render", "render the frames of a plan in Blender"), ("prepare", "write the frames as a cache")):
        c = commands.add_parser(name, help=text)
        c.add_argument("--src", type=Path, required=True)
        c.add_argument("--per-head", type=int, help="only each head's first N planned frames")
        c.add_argument("--heads", type=heads, help="only these heads, for example 0,1,2,3")
        if name == "render":
            c.add_argument("--jobs", type=int, default=1, help="Blender processes at once")
        else:
            c.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "plan":
        plan(args.config, args.out, args.seed)
    elif args.command == "render":
        render(args.src, args.per_head, args.jobs, args.heads)
    else:
        prepare(args.src, args.out, args.per_head, args.heads)


if __name__ == "__main__":
    main()
