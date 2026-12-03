"""VRGaze (Shapira et al., CVPR 2026, arXiv 2603.07832) to a near_gaze cache.

The Hugging Face release gazeshift/VRGaze has one tarball per subject, train/idNNN.tar.gz or val/idNNN.tar.gz.
Each holds idNNN/<session>/<take>/<ms>_L.jpg and <ms>_R_flipped.jpg, 400x400 IR frames at 30 fps, with the right eye
already mirrored. metadata_{train,val}.csv give one target label per left/right pair.

    uv run --no-sync python -m near_gaze.datasets.vrgaze prepare --src data/vrgaze --out data/cache/vrgaze/r200s2
"""

import argparse
import csv
import io
import multiprocessing
import re
import tarfile
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from near_gaze import gaze
from near_gaze.cache import CacheMeta, CacheWriter, open_cache

# 400 / 2, so libjpeg decodes straight to this size in the DCT domain.
SIZE = 200
# reports/phase1/vrgaze.md: the eye reaches a new target 10 to 20 frames after the label moves.
SETTLE_FRAMES = 20
MOVE_DEG = 1.0
PAIR = re.compile(r"(id\d{3})/(\d+)/(\d+)/(\d+)_L\.jpg")


def to_canonical(yaw_deg, pitch_deg):
    """VRGaze yaw is positive toward the subject's right and pitch is positive up. The head frame has +x on the left."""
    return gaze.from_yaw_pitch(-np.radians(yaw_deg), np.radians(pitch_deg))


def label_ok(yaw_pitch_deg: np.ndarray) -> np.ndarray:
    """One session's [n, 2] labels in frame order to a bool [n]: can the eye be expected on the target?

    A frame is ok once SETTLE_FRAMES frames have passed since the session start and since the label last moved
    more than MOVE_DEG in one frame. Slow pursuit below MOVE_DEG per frame does not reset the count.
    """
    moved = np.r_[True, np.linalg.norm(np.diff(yaw_pitch_deg, axis=0), axis=1) > MOVE_DEG]
    frame = np.arange(len(moved))
    last_move = np.maximum.accumulate(np.where(moved, frame, 0))
    return frame - last_move >= SETTLE_FRAMES


@dataclass(frozen=True)
class Index:
    """Every left/right pair in metadata_{train,val}.csv, sorted by subject, session, and time."""

    subjects: tuple[str, ...]
    sessions: tuple[str, ...]  # 'idNNN/<session>/<take>'
    test_subjects: tuple[str, ...]  # the subjects of metadata_val.csv
    subject: np.ndarray  # int32 [N]
    session: np.ndarray  # int32 [N]
    frame: np.ndarray  # int64 [N] position in the 30 fps session
    stamp: np.ndarray  # int64 [N] the millisecond number in the file name
    yaw_pitch: np.ndarray  # float64 [N, 2] degrees as released
    static: np.ndarray  # bool [N]
    label_ok: np.ndarray  # bool [N]

    def stem(self, i: int) -> str:
        return f"{self.sessions[self.session[i]]}/{self.stamp[i]}"


def _rows(path: Path):
    with open(path, newline="") as f:
        yield from csv.DictReader(f)


def _session_key(name: str):
    subject, session, take = name.split("/")
    return subject, int(session), int(take)


def read_static(src: Path) -> set[str]:
    """The _L paths of the fixation subset. A path listed twice with different labels is left out."""
    labels: dict[str, set] = {}
    for split in ("train", "val"):
        for row in _rows(src / f"metadata_{split}_static_points.csv"):
            # The release spells every right-eye path here as _R_fliped.jpg.
            right = row["image_r"].replace("_R_fliped.jpg", "_R_flipped.jpg")
            if right != row["image_l"].removesuffix("_L.jpg") + "_R_flipped.jpg":
                raise ValueError(f"static row pairs two different frames: {row}")
            labels.setdefault(row["image_l"], set()).add((row["gaze_yaw_degrees"], row["gaze_pitch_degrees"]))
    return {k for k, v in labels.items() if len(v) == 1}


def read_index(src: Path, subjects: list[str] | None = None) -> Index:
    sessions: dict[str, list] = {}
    split_of: dict[str, str] = {}
    for split in ("train", "val"):
        for row in _rows(src / f"metadata_{split}.csv"):
            m = PAIR.fullmatch(row["image_l"])
            if m is None or row["image_r"] != row["image_l"].removesuffix("_L.jpg") + "_R_flipped.jpg":
                raise ValueError(f"unexpected pair in metadata_{split}.csv: {row}")
            if split_of.setdefault(m[1], split) != split:
                raise ValueError(f"{m[1]} is in both metadata_train.csv and metadata_val.csv")
            name = f"{m[1]}/{m[2]}/{m[3]}"
            sessions.setdefault(name, []).append((int(m[4]), float(row["gaze_yaw_degrees"]), float(row["gaze_pitch_degrees"])))
    if subjects is not None:
        unknown = set(subjects) - set(split_of)
        if unknown:
            raise ValueError(f"not in the metadata: {sorted(unknown)}")
        sessions = {k: v for k, v in sessions.items() if k[:5] in subjects}
    static = read_static(src)

    names = sorted(sessions, key=_session_key)
    all_subjects = sorted({n[:5] for n in names})
    sid = {s: i for i, s in enumerate(all_subjects)}
    cols = {k: [] for k in ("subject", "session", "frame", "stamp", "yaw_pitch", "static", "label_ok")}
    for k, name in enumerate(names):
        pairs = sorted(sessions[name])
        stamps = np.array([p[0] for p in pairs], np.int64)
        if len(np.unique(stamps)) != len(stamps):
            raise ValueError(f"{name} lists a frame twice")
        yp = np.array([p[1:] for p in pairs], np.float64)
        cols["subject"].append(np.full(len(pairs), sid[name[:5]], np.int32))
        cols["session"].append(np.full(len(pairs), k, np.int32))
        cols["frame"].append(np.arange(len(pairs), dtype=np.int64))
        cols["stamp"].append(stamps)
        cols["yaw_pitch"].append(yp)
        cols["static"].append(np.array([f"{name}/{t}_L.jpg" in static for t in stamps]))
        cols["label_ok"].append(label_ok(yp))
    return Index(
        subjects=tuple(all_subjects),
        sessions=tuple(names),
        test_subjects=tuple(s for s in all_subjects if split_of[s] == "val"),
        **{k: np.concatenate(v) for k, v in cols.items()},
    )


def _revision(src: Path) -> str:
    # The Hugging Face client records the commit it downloaded from as the first line of this file.
    meta = src / ".cache/huggingface/download/metadata_train.csv.metadata"
    return meta.read_text().split()[0] if meta.is_file() else "unknown"


def _fill(task):
    """Decode one subject's selected frames into the cache's image memmap. Runs in a worker process."""
    tar_path, images_path, wanted, listed = task
    images = np.load(images_path, mmap_mode="r+")
    start = time.perf_counter()
    done, members, unlisted = set(), 0, 0
    with tarfile.open(tar_path, mode="r|gz") as tf:
        for member in tf:
            if not member.isfile():
                continue
            members += 1
            unlisted += member.name not in listed
            slot = wanted.get(member.name)
            if slot is None:
                continue
            im = Image.open(io.BytesIO(tf.extractfile(member).read()))
            im.draft("L", (SIZE, SIZE))
            images[slot] = np.asarray(im.convert("L"))
            done.add(member.name)
    images.flush()
    missing = sorted(set(wanted) - done)
    return Path(tar_path).name, len(done), missing[:5], len(missing), members, unlisted, time.perf_counter() - start


def build_meta(src: Path, index: Index, stride: int) -> CacheMeta:
    return CacheMeta(
        dataset="vrgaze",
        label_kind="target",
        height=SIZE,
        width=SIZE,
        mirrored=(False, True),
        subjects=index.subjects,
        sessions=index.sessions,
        test_subjects=index.test_subjects,
        source=f"https://huggingface.co/datasets/gazeshift/VRGaze revision {_revision(src)}",
        notes=(
            f"Frames with frame % {stride} == 0 from each 30 fps session, plus every static frame. "
            f"{SIZE}x{SIZE} by libjpeg 1/2 DCT scaling. "
            "Labels converted by near_gaze.datasets.vrgaze.to_canonical (VRGaze yaw+ is the subject's right, pitch+ is up). "
            f"label_ok: at least {SETTLE_FRAMES} frames since the session start and since the label last moved more than "
            f"{MOVE_DEG} deg in one frame. static: rows of metadata_*_static_points.csv, labels taken from metadata_*.csv. "
            "VRGaze has no license: research evaluation only, do not redistribute."
        ),
    )


def prepare(src: Path, out: Path, stride: int = 2, workers: int = 8, subjects: list[str] | None = None) -> None:
    src, out = Path(src), Path(out)
    index = read_index(src, subjects)
    rows = np.flatnonzero((index.frame % stride == 0) | index.static)
    meta = build_meta(src, index, stride)
    if CacheWriter.exists(out):
        old = open_cache(out)
        if old.meta != meta or len(old) != len(rows):
            raise SystemExit(f"{out} holds a different cache. Pick another --out or delete it.")
        print(f"{out} is already complete with {len(old)} pairs")
        return
    tars = {s: src / ("val" if s in index.test_subjects else "train") / f"{s}.tar.gz" for s in index.subjects}
    absent = [str(p) for p in tars.values() if not p.is_file()]
    if absent:
        raise SystemExit(f"missing tarballs: {absent}")

    writer = CacheWriter(out, meta, len(rows))
    tasks = []
    for s, name in enumerate(index.subjects):
        listed = set()
        for i in np.flatnonzero(index.subject == s):
            stem = index.stem(i)
            listed.update((stem + "_L.jpg", stem + "_R_flipped.jpg"))
        wanted = {}
        for j in np.flatnonzero(index.subject[rows] == s):
            stem = index.stem(rows[j])
            wanted[stem + "_L.jpg"] = (int(j), 0)
            wanted[stem + "_R_flipped.jpg"] = (int(j), 1)
        tasks.append((str(tars[name]), str(writer.images.filename), wanted, listed))
    tasks.sort(key=lambda t: -Path(t[0]).stat().st_size)

    start = time.perf_counter()
    totals = {"images": 0, "members": 0, "unlisted": 0}
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        for name, done, missing, n_missing, members, unlisted, seconds in pool.imap_unordered(_fill, tasks):
            if n_missing:
                raise SystemExit(f"{name}: {n_missing} selected images are not in the tarball, for example {missing}")
            totals["images"] += done
            totals["members"] += members
            totals["unlisted"] += unlisted
            print(f"{name}: {done} images in {seconds:.1f} s; tarball has {members} files, {unlisted} not in the metadata", flush=True)
    seconds = time.perf_counter() - start
    yp = index.yaw_pitch[rows]
    writer.finish(
        gaze=to_canonical(yp[:, 0], yp[:, 1]),
        subject=index.subject[rows],
        session=index.session[rows],
        frame=index.frame[rows],
        masks={"static": index.static[rows], "label_ok": index.label_ok[rows]},
    )
    print(f"decoded {totals['images']} images in {seconds:.0f} s ({totals['images'] / seconds:.0f} images/s) with {workers} workers")
    print(f"tarballs hold {totals['members']} files, {totals['unlisted']} of them not in the metadata")
    check(out)


def check(path: Path) -> None:
    """Fail if a session spans two subjects or a test subject has rows outside the test side. Print the split sizes."""
    cache = open_cache(path)
    meta = cache.meta
    pairs = np.unique(np.stack([cache.session, cache.subject], 1), axis=0)
    if len(pairs) != len(np.unique(cache.session)):
        raise SystemExit("a session holds rows of more than one subject")
    for session, subject in pairs:
        if not meta.sessions[session].startswith(meta.subjects[subject] + "/"):
            raise SystemExit(f"session {meta.sessions[session]} is filed under {meta.subjects[subject]}")
    test = np.isin(cache.subject, [meta.subjects.index(s) for s in meta.test_subjects])
    train_subjects = {meta.subjects[i] for i in np.unique(cache.subject[~test])}
    if train_subjects & set(meta.test_subjects):
        raise SystemExit("a test subject has rows on the train side")
    for side, m in (("train", ~test), ("test", test)):
        n_sub = len(np.unique(cache.subject[m]))
        print(
            f"{side}: {m.sum()} pairs, {n_sub} subjects, {len(np.unique(cache.session[m]))} sessions, "
            f"static {cache.masks['static'][m].sum()}, label_ok {cache.masks['label_ok'][m].sum()}"
        )
    print(f"test subjects: {', '.join(meta.test_subjects)}")


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(prog="python -m near_gaze.datasets.vrgaze")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="decode the release into a cache")
    p.add_argument("--src", type=Path, required=True, help="the downloaded gazeshift/VRGaze folder")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--stride", type=int, default=2, help="keep every Nth frame of each session, plus every static frame")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--subjects", type=lambda s: s.split(","), help="comma-separated subset, for trial runs")
    args = parser.parse_args(argv)
    prepare(args.src, args.out, args.stride, args.workers, args.subjects)


if __name__ == "__main__":
    main()
