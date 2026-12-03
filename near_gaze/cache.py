"""The on-disk format that every dataset adapter writes and every trainer reads.

A cache is a directory of fixed-shape arrays with one row per sample, plus meta.json:

    images.npy    uint8   [N, eyes, H, W]  grayscale. A binocular pair has eyes=2, a single eye has eyes=1.
    gaze.npy      float32 [N, 3]           the sample's label as a unit vector (see near_gaze.gaze).
    subject.npy   int32   [N]              index into meta.subjects.
    session.npy   int32   [N]              index into meta.sessions.
    frame.npy     int64   [N]              order of the sample inside its session.
    mask_<name>.npy bool  [N]              optional named subsets, such as mask_static.npy.
    extra_<name>.npy float32 [N, ...]      optional named per-sample values, such as a second label.

Split by subject. Samples of one subject, and so of one session, must stay on one side of any split.
"""

import json
import shutil
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

LABEL_KINDS = ("target", "model", "rendered")


@dataclass(frozen=True)
class CacheMeta:
    dataset: str
    label_kind: str  # one of LABEL_KINDS: where the gaze labels come from
    height: int
    width: int
    # One entry per eye slot. True when the stored image is a left-right mirror of the real eye.
    # A per-eye prediction for a mirrored slot must pass through gaze.mirror before it is compared with the label.
    mirrored: tuple[bool, ...]
    subjects: tuple[str, ...]
    sessions: tuple[str, ...]
    test_subjects: tuple[str, ...]  # the dataset's own held-out subjects. Empty when it defines none.
    source: str  # where the data came from, with the revision
    notes: str = ""

    def __post_init__(self):
        if self.label_kind not in LABEL_KINDS:
            raise ValueError(f"label_kind must be one of {LABEL_KINDS}, got {self.label_kind!r}")
        if not set(self.test_subjects) <= set(self.subjects):
            raise ValueError("test_subjects must be a subset of subjects")

    @property
    def eyes(self) -> int:
        return len(self.mirrored)


@dataclass(frozen=True)
class Cache:
    meta: CacheMeta
    images: np.ndarray  # read-only memory map
    gaze: np.ndarray
    subject: np.ndarray
    session: np.ndarray
    frame: np.ndarray
    masks: dict[str, np.ndarray]
    extras: dict[str, np.ndarray] = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.gaze)


class CacheWriter:
    """Writes a cache into `<path>.tmp` and renames it into place in finish().

    A crashed run leaves only the .tmp directory. The next run deletes it and starts over.
    Call exists() first to skip work that is already done.
    """

    def __init__(self, path: Path, meta: CacheMeta, n: int):
        self.path = Path(path)
        self.meta = meta
        self.n = n
        self._tmp = self.path.with_name(self.path.name + ".tmp")
        shutil.rmtree(self._tmp, ignore_errors=True)
        self._tmp.mkdir(parents=True)
        self.images = np.lib.format.open_memmap(
            self._tmp / "images.npy", mode="w+", dtype=np.uint8, shape=(n, meta.eyes, meta.height, meta.width)
        )

    @staticmethod
    def exists(path: Path) -> bool:
        return (Path(path) / "meta.json").is_file()

    def finish(
        self,
        gaze,
        subject,
        session,
        frame,
        masks: dict[str, np.ndarray] | None = None,
        extras: dict[str, np.ndarray] | None = None,
    ) -> None:
        columns = {
            "gaze": np.asarray(gaze, np.float32),
            "subject": np.asarray(subject, np.int32),
            "session": np.asarray(session, np.int32),
            "frame": np.asarray(frame, np.int64),
        }
        for name, mask in (masks or {}).items():
            columns[f"mask_{name}"] = np.asarray(mask, bool)
        for name, values in (extras or {}).items():
            columns[f"extra_{name}"] = np.asarray(values, np.float32)
        if columns["gaze"].shape != (self.n, 3):
            raise ValueError(f"gaze must have shape ({self.n}, 3), got {columns['gaze'].shape}")
        for name, column in columns.items():
            if len(column) != self.n:
                raise ValueError(f"{name} has {len(column)} rows, expected {self.n}")
            np.save(self._tmp / f"{name}.npy", column)
        self.images.flush()
        del self.images
        (self._tmp / "meta.json").write_text(json.dumps(asdict(self.meta), indent=1))
        shutil.rmtree(self.path, ignore_errors=True)
        self._tmp.rename(self.path)


def open_cache(path: Path) -> Cache:
    path = Path(path)
    raw = json.loads((path / "meta.json").read_text())
    meta = CacheMeta(**{k: tuple(v) if isinstance(v, list) else v for k, v in raw.items()})
    masks = {p.stem.removeprefix("mask_"): np.load(p) for p in sorted(path.glob("mask_*.npy"))}
    extras = {p.stem.removeprefix("extra_"): np.load(p) for p in sorted(path.glob("extra_*.npy"))}
    return Cache(
        meta=meta,
        images=np.load(path / "images.npy", mmap_mode="r"),
        gaze=np.load(path / "gaze.npy"),
        subject=np.load(path / "subject.npy"),
        session=np.load(path / "session.npy"),
        frame=np.load(path / "frame.npy"),
        masks=masks,
        extras=extras,
    )
