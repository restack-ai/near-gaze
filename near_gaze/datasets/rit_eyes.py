"""RIT-Eyes pre-rendered sets (Nair et al., ACM SAP 2020, https://arxiv.org/abs/2006.03642). No license: research use only.

Each set is one zip of 13 to 33 GB on a slow university server. `fetch` downloads the first frames of every head
with range requests, and `prepare` turns whatever has been fetched into a cache:

    uv run --no-sync python -m near_gaze.datasets.rit_eyes fetch --set s-general --per-head 2000 --dst data/rit-eyes
    uv run --no-sync python -m near_gaze.datasets.rit_eyes prepare --src data/rit-eyes --out data/cache/rit-eyes/s-general

The last folder of --out names the set. Every frame shows the subject's left eye from a camera that the renderer
moves from frame to frame. The label is the eye's rotation in the head, so it does not depend on the camera.
"""

import argparse
import pickle
from pathlib import Path

import numpy as np
from numpy._core.multiarray import _reconstruct
from PIL import Image

from near_gaze import gaze, remote_zip
from near_gaze.cache import CacheMeta, CacheWriter

URL = "https://cs.rit.edu/~cgaplab/RIT-Eyes/official_release/{}.zip"
SETS = ("s-general", "s-natural", "s-nvgaze", "s-openeds")
HEADS = tuple(str(h) for h in range(1, 25))
PASS = 250  # frames per head per fetch pass, so that a stopped fetch leaves every head with about as many frames
SIZE = 200  # the eye image size of near_gaze/datasets/vrgaze.py, so that one model reads both caches

# The pickles reconstruct NumPy arrays and nothing else.
_PICKLE_GLOBALS = {
    ("numpy.core.multiarray", "_reconstruct"): _reconstruct,
    ("numpy", "ndarray"): np.ndarray,
    ("numpy", "dtype"): np.dtype,
}


class _ArrayUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        try:
            return _PICKLE_GLOBALS[(module, name)]
        except KeyError:
            raise pickle.UnpicklingError(f"global {module}.{name} is not allowed") from None


def read_metadata(path: Path) -> dict[str, np.ndarray]:
    """One head's metadata pickle as float64 arrays with one row per frame, read without running code from the file.

    Frame i is synthetic/{i:04d}.tif. The keys used here: gaze_angle_az and gaze_angle_el (degrees), glasses (0 or 1),
    and camera_3d_center (scene units, eye centre at the origin, -y in front of the face, +z up).
    """
    with open(path, "rb") as f:
        raw = _ArrayUnpickler(f).load()
    if not isinstance(raw, dict) or not all(isinstance(v, list) for v in raw.values()):
        raise ValueError(f"{path}: expected a dict of per-frame lists")
    return {key: np.asarray(rows, dtype=np.float64) for key, rows in raw.items()}


def gaze_from_angles(az_deg, el_deg):
    """The RIT-Eyes eye rotation as a head-frame unit vector (near_gaze.gaze).

    +az turns the eye toward the subject's left and +el turns it up, so they are the head-frame yaw and pitch.
    The renderer's own help text says +el is down. The rendered images say up: see tests/test_rit_eyes.py.
    """
    return gaze.from_yaw_pitch(np.radians(az_deg), np.radians(el_deg))


def fetch(set_name: str, per_head: int, dst: Path) -> None:
    """Download each head's metadata and its first per_head frames into dst/<set>/."""
    url = URL.format(set_name)
    members = remote_zip.list_members(url)
    pickles = [m for name, m in members.items() if name.endswith(".p")]
    for start in range(0, per_head, PASS):
        frames = range(start, min(start + PASS, per_head))
        chosen = [members[f"{set_name}/{h}/synthetic/{f:04d}.tif"] for h in HEADS for f in frames]
        remote_zip.fetch(url, pickles + chosen, dst)


def load_image(path: Path) -> np.ndarray:
    """A 640x480 render as a SIZE x SIZE grey image: the central 480x480 square, area-resampled."""
    with Image.open(path, formats=["TIFF"]) as im:
        if im.size != (640, 480):
            raise ValueError(f"{path}: expected 640x480, got {im.size}")
        return np.asarray(im.convert("L").crop((80, 0, 560, 480)).resize((SIZE, SIZE), Image.Resampling.BOX))


def prepare(src: Path, out: Path) -> None:
    """Write every fetched frame of the set named by out's last folder. Rebuilds the cache on every run."""
    set_name = out.name
    root = Path(src) / set_name
    rows = []  # (head index, frame, metadata of that head)
    for index, head in enumerate(HEADS):
        frames = sorted(int(p.stem) for p in (root / head / "synthetic").glob("*.tif"))
        if frames:
            pickles = list((root / head).glob("*.p"))
            if len(pickles) != 1:
                raise SystemExit(f"{root / head}: expected one metadata pickle, found {len(pickles)}; rerun fetch")
            metadata = read_metadata(pickles[0])
            rows += [(index, f, metadata) for f in frames]
    if not rows:
        raise SystemExit(f"no fetched frames under {root}")

    meta = CacheMeta(
        dataset=f"rit-eyes/{set_name}",
        label_kind="rendered",
        height=SIZE,
        width=SIZE,
        mirrored=(False,),
        subjects=HEADS,
        sessions=HEADS,
        test_subjects=(),
        source=f"{URL.format(set_name)}, the only release (zips dated 2021-01 and 2021-02)",
        notes=(
            "No license: research use only. Subject = synthetic head 1-24, one session per head. "
            f"Left eye, centre 480x480 of the 640x480 render, box-resampled to {SIZE}x{SIZE}. "
            "mask_glasses: eyeglasses rendered. mask_camera_below: the camera centre is below the eye centre."
        ),
    )
    writer = CacheWriter(out, meta, len(rows))
    for i, (index, f, _) in enumerate(rows):
        writer.images[i, 0] = load_image(root / HEADS[index] / "synthetic" / f"{f:04d}.tif")

    def column(key):
        return np.array([m[key][f] for _, f, m in rows])

    writer.finish(
        gaze_from_angles(column("gaze_angle_az"), column("gaze_angle_el")),
        subject=[index for index, _, _ in rows],
        session=[index for index, _, _ in rows],
        frame=[f for _, f, _ in rows],
        masks={"glasses": column("glasses") == 1, "camera_below": column("camera_3d_center")[:, 2] < 0},
    )
    print(f"wrote {len(rows)} frames from {len({r[0] for r in rows})} heads to {out}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m near_gaze.datasets.rit_eyes")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("fetch", help="download metadata and the first frames of every head")
    p.add_argument("--set", dest="set_name", choices=SETS, default="s-general")
    p.add_argument("--per-head", type=int, required=True)
    p.add_argument("--dst", type=Path, default=Path("data/rit-eyes"))
    p = commands.add_parser("prepare", help="write the fetched frames of one set as a cache")
    p.add_argument("--src", type=Path, default=Path("data/rit-eyes"))
    p.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "fetch":
        fetch(args.set_name, args.per_head, args.dst)
    else:
        prepare(args.src, args.out)


if __name__ == "__main__":
    main()
