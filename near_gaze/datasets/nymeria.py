"""Nymeria (Ma et al., ECCV 2024, arXiv 2406.09905) to a near_gaze cache. CC BY-NC 4.0: non-commercial use only.

The operator's link file data/nymeria/Nymeria_download_urls.json maps each sequence to signed URLs. They expire, and
no log line, error message, or written file of this module contains one. Three steps, each safe to rerun:

    uv run --no-sync python -m near_gaze.datasets.nymeria plan
    uv run --no-sync python -m near_gaze.datasets.nymeria fetch
    /data/near-gaze/venv-aria/bin/python -m near_gaze.datasets.nymeria prepare --out data/cache/nymeria/240x320s12

plan reads every sequence's metadata and the central directory of its recording_head zip, then picks one sequence per
participant. fetch downloads only the eye-tracking VRS and the two gaze CSVs of the planned sequences. prepare needs
projectaria-tools to read the VRS.
"""

import argparse
import csv
import hashlib
import json
import multiprocessing
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import NamedTuple

import numpy as np

from near_gaze import gaze, remote_zip
from near_gaze.cache import CacheMeta, CacheWriter, open_cache

ROOT = Path("data/nymeria")
LINKS = "Nymeria_download_urls.json"
ET = "recording_head/data/et.vrs"
GENERAL = "recording_head/mps/eye_gaze/general_eye_gaze.csv"
PERSONALIZED = "recording_head/mps/eye_gaze/personalized_eye_gaze.csv"
# The operator's cap is 100 GB per dataset. 100 MB of the 95 GB is left for the link file, metadata, and plan files.
BUDGET = 95 * 10**9 - 10**8
HEIGHT, WIDTH = 240, 320  # one eye of the 640x240 camera-et frame
# One frame per 1.2 s of the 10 fps eye stream keeps the full-resolution cache of the plan at 33.9 GB, under 40 GB.
STRIDE = 12
LISTERS = 16


def _log(message: str) -> None:
    print(f"nymeria: {message}", file=sys.stderr, flush=True)


def _write_json(path: Path, value) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, indent=1, sort_keys=True))
    tmp.replace(path)


def _links(root: Path) -> dict[str, dict]:
    return json.loads((root / LINKS).read_text())["sequences"]


def _download(url: str, path: Path, sha1: str) -> None:
    """A small whole file, checked against the link file's SHA-1. Errors name no URL."""
    try:
        with urllib.request.urlopen(url, timeout=remote_zip.TIMEOUT) as resp:
            body = resp.read()
    except Exception as e:
        raise RuntimeError(f"{path.name}: {type(e).__name__} {getattr(e, 'code', '')}".rstrip()) from None
    if hashlib.sha1(body).hexdigest() != sha1:
        raise RuntimeError(f"{path.name}: SHA-1 does not match the link file")
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(body)
    tmp.replace(path)


def _parallel(fn, keys, workers: int) -> list[str]:
    """Run fn on every key, log each failure by key, return the failed keys."""
    failed = []
    with ThreadPoolExecutor(workers) as pool:
        for key, future in [(k, pool.submit(fn, k)) for k in keys]:
            try:
                future.result()
            except RuntimeError as e:
                _log(f"{key}: {e}")
                failed.append(key)
    return failed


def fetch_metadata(root: Path, links: dict[str, dict]) -> dict[str, dict]:
    """Every sequence's metadata.json, downloaded once into root/metadata/."""
    folder = root / "metadata"
    folder.mkdir(parents=True, exist_ok=True)

    def one(seq):
        link, path = links[seq]["metadata_json"], folder / f"{seq}.json"
        if not path.is_file() or hashlib.sha1(path.read_bytes()).hexdigest() != link["sha1sum"]:
            _download(link["download_url"], path, link["sha1sum"])

    if failed := _parallel(one, sorted(links), LISTERS):
        raise SystemExit(f"{len(failed)} metadata files failed; rerun to retry")
    return {seq: json.loads((folder / f"{seq}.json").read_text()) for seq in links}


def list_head_zips(root: Path, links: dict[str, dict]) -> dict[str, dict[str, list[int]]]:
    """Per sequence, every file in its recording_head zip as name -> [bytes over the network, bytes on disk].

    Kept in root/head_zips.json, so a rerun reads only the central directories it does not have yet.
    """
    path = root / "head_zips.json"
    listing = json.loads(path.read_text()) if path.is_file() else {}

    def one(seq):
        head = links[seq]["recording_head"]
        members = remote_zip.list_members(head["download_url"], head["file_size_bytes"])
        listing[seq] = {m.name: [m.end - m.offset, m.size] for m in members.values() if not m.name.endswith("/")}

    failed = _parallel(one, sorted(set(links) - set(listing)), LISTERS)
    _write_json(path, listing)
    if failed:
        raise SystemExit(f"{len(failed)} central directories failed; rerun to retry")
    return listing


@dataclass(frozen=True)
class Candidate:
    sequence: str
    participant: str
    personalized: bool  # the zip holds a personalized gaze file
    members: tuple[str, ...]  # what fetch downloads
    network_bytes: int
    disk_bytes: int
    duration_sec: float  # head recording length from the metadata

    @property
    def cost(self) -> int:
        return max(self.network_bytes, self.disk_bytes)


def candidate(seq: str, metadata: dict, files: dict[str, list[int]]) -> Candidate | None:
    """The sequence as a plan candidate, or None when it lacks eye images or the general gaze."""
    if ET not in files or GENERAL not in files:
        return None
    members = tuple(m for m in (ET, GENERAL, PERSONALIZED) if m in files)
    return Candidate(
        sequence=seq,
        participant=metadata["fake_name"],
        personalized=PERSONALIZED in files,
        members=members,
        network_bytes=sum(files[m][0] for m in members),
        disk_bytes=sum(files[m][1] for m in members),
        duration_sec=float(metadata["head_duration_sec"]),
    )


def _draw(sequence: str) -> str:
    return hashlib.sha1(sequence.encode()).hexdigest()


def choose(candidates: list[Candidate], budget: int) -> list[Candidate]:
    """One sequence per participant, for as many participants as fit in budget bytes.

    Each participant offers one sequence with a personalized gaze, or one of all their sequences when none has it.
    Among those, the offer is the one whose name has the lowest SHA-1: a fixed pseudo-random draw that ignores length,
    file size, and activity. If the offers exceed the budget, participants are taken cheapest first, which keeps the
    most of them.
    """
    offer: dict[str, Candidate] = {}
    for c in sorted(candidates, key=lambda c: (not c.personalized, _draw(c.sequence))):
        offer.setdefault(c.participant, c)
    chosen, total = [], 0
    for c in sorted(offer.values(), key=lambda c: (c.cost, c.participant)):
        if total + c.cost > budget:
            break
        chosen.append(c)
        total += c.cost
    return sorted(chosen, key=lambda c: c.sequence)


def plan(root: Path) -> None:
    links = _links(root)
    metadata = fetch_metadata(root, links)
    listing = list_head_zips(root, links)
    for seq in sorted(links):
        claims, has = bool(metadata[seq]["head_personalized_gaze"]), PERSONALIZED in listing[seq]
        if claims != has:
            _log(f"{seq}: metadata says head_personalized_gaze={claims}, the zip {'has' if has else 'lacks'} the file")
    candidates = [c for seq in sorted(links) if (c := candidate(seq, metadata[seq], listing[seq]))]
    chosen = choose(candidates, BUDGET)
    _write_json(root / "plan.json", {"budget_bytes": BUDGET, "sequences": [asdict(c) for c in chosen]})

    participants = {c.participant for c in candidates}
    print(f"{len(links)} sequences, {len(candidates)} with eye images and general gaze, {len(participants)} participants")
    print(
        f"planned {len(chosen)} participants, {sum(c.personalized for c in chosen)} with personalized gaze: "
        f"{sum(c.network_bytes for c in chosen) / 1e9:.2f} GB over the network, "
        f"{sum(c.disk_bytes for c in chosen) / 1e9:.2f} GB on disk, {sum(c.duration_sec for c in chosen) / 3600:.1f} h"
    )


def _planned(root: Path, participants: list[str] | None) -> list[dict]:
    entries = json.loads((root / "plan.json").read_text())["sequences"]
    if participants is None:
        return entries
    unknown = set(participants) - {e["participant"] for e in entries}
    if unknown:
        raise SystemExit(f"not in the plan: {sorted(unknown)}")
    return [e for e in entries if e["participant"] in participants]


def _fetched(root: Path, entry: dict) -> bool:
    folder = root / "sequences" / entry["sequence"]
    return all((folder / m).is_file() for m in entry["members"]) and sum(
        (folder / m).stat().st_size for m in entry["members"]
    ) == entry["disk_bytes"]


def fetch(root: Path, participants: list[str] | None, jobs: int) -> None:
    """Download the planned members of each sequence into root/sequences/<sequence>/, jobs sequences at a time.

    remote_zip checks every member's CRC-32 against the central directory and resumes a member that stopped partway.
    """
    entries = _planned(root, participants)
    todo = {e["sequence"]: e for e in entries if not _fetched(root, e)}
    total = sum(e["network_bytes"] for e in todo.values())
    _log(f"{len(entries) - len(todo)} of {len(entries)} sequences already fetched; {total / 1e9:.2f} GB to go")
    links, start, done = _links(root), time.monotonic(), []

    def one(seq):
        entry = todo[seq]
        head = links[seq]["recording_head"]
        members = remote_zip.list_members(head["download_url"], head["file_size_bytes"])
        wanted = [members[m] for m in entry["members"]]
        if sum(m.size for m in wanted) != entry["disk_bytes"]:
            raise RuntimeError("the zip no longer matches plan.json; rerun plan")
        remote_zip.fetch(head["download_url"], wanted, root / "sequences" / seq)
        done.append(entry["network_bytes"])
        seconds = time.monotonic() - start
        _log(f"{seq} done, {len(done)} of {len(todo)}; {sum(done) / 1e9:.2f} GB in {seconds:.0f} s, {sum(done) / seconds / 1e6:.1f} MB/s")

    if failed := _parallel(one, sorted(todo), jobs):
        raise SystemExit(f"{len(failed)} sequences failed; rerun to resume")


def to_canonical(left_yaw, right_yaw, pitch):
    """MPS vergence columns (radians, CPF) to the combined gaze as a head-frame unit vector.

    projectaria_tools combines the two eye rays at their crossing point (EyeGazeReader.h). The eyes sit at +-x on the
    x axis, so the crossing point's x/z is the mean of the two eyes' tan(yaw), and y/z is tan(pitch).
    """
    return gaze.from_tangents((np.tan(left_yaw) + np.tan(right_yaw)) / 2, np.tan(pitch))


def read_gaze(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """tracking_timestamp_us int64 [n] and the combined gaze float64 [n, 3], NaN on rows that MPS left empty.

    MPS has written two layouts. Files from before March 2024 hold one combined yaw. Later files hold one yaw per eye.
    """
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    def column(name: str) -> np.ndarray:
        return np.array([float(r[name] or "nan") for r in rows])

    t_us = np.array([int(r["tracking_timestamp_us"]) for r in rows], np.int64)
    if len(np.unique(t_us)) != len(t_us):
        raise ValueError(f"{path}: a timestamp appears twice")
    pitch = column("pitch_rads_cpf")
    if "yaw_rads_cpf" in reader.fieldnames:
        return t_us, gaze.from_tangents(np.tan(column("yaw_rads_cpf")), np.tan(pitch))
    return t_us, to_canonical(column("left_yaw_rads_cpf"), column("right_yaw_rads_cpf"), pitch)


def frame_us(capture_ns: np.ndarray) -> np.ndarray:
    """An eye frame's time as MPS writes it: the capture time truncated, not rounded, to whole microseconds."""
    return capture_ns // 1000


def _at(t_frames: np.ndarray, t_us: np.ndarray, vectors: np.ndarray) -> np.ndarray:
    """The vector of the row whose time equals each frame's time, NaN where no row has that time."""
    order = np.argsort(t_us)
    row = order[np.searchsorted(t_us, t_frames, sorter=order).clip(0, len(t_us) - 1)]
    return np.where((t_us[row] == t_frames)[:, None], vectors[row], np.nan)


def select(t_frames: np.ndarray, general, personalized, stride: int):
    """Which eye frames of one sequence become samples, and their labels.

    t_frames: int64 [n] frame times in stream order, from frame_us. general and personalized: read_gaze output, and
    personalized is None when the sequence has no such file. A frame is kept when its stream index is a multiple of
    stride and the general gaze has a value at its exact time.
    Returns frames int64 [k] (stream indices), label [k, 3], general [k, 3], and personalized bool [k], which is
    True where the label is the personalized gaze.
    """
    g = _at(t_frames, *general)
    frames = np.flatnonzero((np.arange(len(t_frames)) % stride == 0) & np.isfinite(g).all(1))
    g = g[frames]
    p = _at(t_frames[frames], *personalized) if personalized else np.full_like(g, np.nan)
    has = np.isfinite(p).all(1)
    return frames, np.where(has[:, None], p, g), g, has


def split_eyes(frame: np.ndarray) -> np.ndarray:
    """A 240x640 camera-et frame to [2, 240, 320]: the left eye as is, the right eye mirrored to look like a left eye.

    Columns 0-319 show the wearer's left eye (reports/phase1/aria-sample.md, section 2).
    """
    if frame.shape != (HEIGHT, 2 * WIDTH):
        raise ValueError(f"expected a {HEIGHT}x{2 * WIDTH} frame, got {frame.shape}")
    return np.stack([frame[:, :WIDTH], frame[:, WIDTH:][:, ::-1]])


def _open_et(folder: Path):
    from projectaria_tools.core import data_provider

    provider = data_provider.create_vrs_data_provider(str(folder / ET))
    return provider, provider.get_stream_id_from_label("camera-et")


class Indexed(NamedTuple):
    frames: np.ndarray
    label: np.ndarray
    general: np.ndarray
    personalized: np.ndarray
    t_frames: np.ndarray  # every eye frame of the sequence, not only the kept ones
    unmatched: int  # eye frames with no general gaze row at their time


def _index(folder: Path, stride: int) -> Indexed:
    """select() for one fetched sequence. Runs in a worker process."""
    from projectaria_tools.core.sensor_data import TimeDomain

    provider, stream = _open_et(folder)
    t_frames = frame_us(np.array(provider.get_timestamps_ns(stream, TimeDomain.DEVICE_TIME), np.int64))
    general = read_gaze(folder / GENERAL)
    personalized = read_gaze(folder / PERSONALIZED) if (folder / PERSONALIZED).is_file() else None
    unmatched = int((~np.isin(t_frames, general[0])).sum())
    return Indexed(*select(t_frames, general, personalized, stride), t_frames, unmatched)


def _fill(task):
    """Decode one sequence's chosen frames into rows first.. of the image memmap. Runs in a worker process."""
    folder, images_path, frames, t_frames, first = task
    start = time.perf_counter()
    images = np.load(images_path, mmap_mode="r+")
    provider, stream = _open_et(folder)
    for k, (i, t) in enumerate(zip(frames.tolist(), t_frames.tolist())):
        image, record = provider.get_image_data_by_index(stream, i)
        if frame_us(record.capture_timestamp_ns) != t:
            raise RuntimeError(f"{folder.name}: frame {i} is not the frame that was indexed")
        images[first + k] = split_eyes(image.to_numpy_array())
    images.flush()
    return folder.name, len(frames), time.perf_counter() - start


def build_meta(entries: list[dict], stride: int) -> CacheMeta:
    return CacheMeta(
        dataset="nymeria",
        label_kind="model",
        height=HEIGHT,
        width=WIDTH,
        mirrored=(False, True),
        subjects=tuple(sorted({e["participant"] for e in entries})),
        sessions=tuple(sorted(e["sequence"] for e in entries)),
        test_subjects=(),
        source="Nymeria v0.0 recording_head, https://www.projectaria.com/datasets/nymeria/ , sequences of data/nymeria/plan.json",
        notes=(
            "CC BY-NC 4.0: non-commercial use only. Subject = participant pseudonym, session = sequence, one per participant. "
            f"Every camera-et frame with frame % {stride} == 0 that has a general gaze row with the same microsecond. "
            "Slot 0 is columns 0-319 (left eye), slot 1 is columns 320-639 (right eye) mirrored, both at full resolution. "
            "gaze: MPS personalized gaze where its row has a value, else MPS general gaze; both are model output. "
            "mask_personalized: the label is the personalized gaze. extra_general: the general gaze of every sample. "
            "Labels are the combined gaze of near_gaze.datasets.nymeria.to_canonical. Nymeria defines no held-out subjects."
        ),
    )


def prepare(root: Path, out: Path, stride: int, participants: list[str] | None, workers: int) -> None:
    entries = sorted(_planned(root, participants), key=lambda e: e["sequence"])
    missing = [e["sequence"] for e in entries if not _fetched(root, e)]
    if missing:
        raise SystemExit(f"{len(missing)} planned sequences are not fetched, for example {missing[:3]}; run fetch")
    meta = build_meta(entries, stride)
    folders = [root / "sequences" / s for s in meta.sessions]
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        index = pool.starmap(_index, [(f, stride) for f in folders])
        counts = [len(x.frames) for x in index]
        if CacheWriter.exists(out):
            old = open_cache(out)
            if old.meta != meta or len(old) != sum(counts):
                raise SystemExit(f"{out} holds a different cache. Pick another --out or delete it.")
            print(f"{out} is already complete with {len(old)} pairs")
            return
        writer = CacheWriter(out, meta, sum(counts))
        firsts = np.cumsum([0] + counts)
        tasks = [(f, writer.images.filename, x.frames, x.t_frames[x.frames], s) for f, x, s in zip(folders, index, firsts)]
        start = time.perf_counter()
        for name, count, seconds in pool.imap_unordered(_fill, tasks):
            print(f"{name}: {count} frames in {seconds:.1f} s", flush=True)
        seconds = time.perf_counter() - start

    def column(name):
        return np.concatenate([getattr(x, name) for x in index])

    writer.finish(
        gaze=column("label"),
        subject=np.repeat([meta.subjects.index(e["participant"]) for e in entries], counts),
        session=np.repeat(np.arange(len(entries)), counts),
        frame=column("frames"),
        masks={"personalized": column("personalized")},
        extras={"general": column("general")},
    )
    print(
        f"wrote {sum(counts)} pairs from {len(entries)} sequences to {out} in {seconds:.0f} s with {workers} workers; "
        f"{column('personalized').sum()} personalized labels; {sum(len(x.t_frames) for x in index)} eye frames in all, "
        f"{sum(x.unmatched for x in index)} without a general gaze row"
    )


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(prog="python -m near_gaze.datasets.nymeria")
    parser.add_argument("--root", type=Path, default=ROOT, help="holds the link file; downloads go here")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("plan", help="read metadata and central directories, pick one sequence per participant")
    p = commands.add_parser("fetch", help="download the eye VRS and gaze CSVs of the planned sequences")
    p.add_argument("--participants", type=lambda s: s.split(","), help="comma-separated subset of the plan")
    p.add_argument("--jobs", type=int, default=8, help="sequences downloaded at once")
    p = commands.add_parser("prepare", help="write the fetched sequences as a cache; needs projectaria-tools")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--stride", type=int, default=STRIDE, help="keep eye frames whose stream index is a multiple of this")
    p.add_argument("--participants", type=lambda s: s.split(","), help="comma-separated subset of the plan, for trial runs")
    p.add_argument("--workers", type=int, default=8)
    args = parser.parse_args(argv)
    if args.command == "plan":
        plan(args.root)
    elif args.command == "fetch":
        fetch(args.root, args.participants, args.jobs)
    else:
        prepare(args.root, args.out, args.stride, args.participants, args.workers)


if __name__ == "__main__":
    main()
