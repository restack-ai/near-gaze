"""Subject splits and row selection. A subject, and so each of its sessions, sits on exactly one side."""

from dataclasses import dataclass

import numpy as np

from near_gaze.cache import Cache, CacheMeta

ALL = "all"


@dataclass(frozen=True)
class Split:
    train: tuple[str, ...]
    val: tuple[str, ...]
    test: tuple[str, ...]


def split_subjects(
    meta: CacheMeta,
    n_val: int,
    seed: int,
    test: list[str] | None = None,
    n_train: int | None = None,
    train_seed: int = 0,
) -> Split:
    """Test is the named non-test subjects, else the dataset's own held-out set. A seeded draw of n_val other
    subjects validates, and the rest train. The dataset's held-out set never trains. n_val = 0 leaves no
    validation side.

    n_train keeps that many of the training subjects: the first n_train of a shuffle seeded by train_seed,
    so the draws of one train_seed are nested.
    """
    test = tuple(meta.test_subjects) if test is None else eval_subjects(meta, test)
    rest = [s for s in meta.subjects if s not in test and s not in meta.test_subjects]
    if not 0 <= n_val < len(rest):
        raise ValueError(f"n_val must be between 0 and {len(rest) - 1}, got {n_val}")
    picked = set(np.random.default_rng(seed).choice(rest, n_val, replace=False).tolist())
    train = [s for s in rest if s not in picked]
    if n_train is not None:
        if not 0 < n_train <= len(train):
            raise ValueError(f"n_train must be between 1 and {len(train)}, got {n_train}")
        drawn = set(np.random.default_rng(train_seed).permutation(train)[:n_train].tolist())
        train = [s for s in train if s in drawn]
    return Split(train=tuple(train), val=tuple(s for s in rest if s in picked), test=test)


def eval_subjects(meta: CacheMeta, subjects: list[str] | None = None) -> tuple[str, ...]:
    """The subjects a run reports on: the cache's official test subjects, or a named list.

    A named list may not hold a test subject, so a diagnostic can never read the test side.
    """
    if subjects is None:
        if not meta.test_subjects:
            raise ValueError(f"{meta.dataset} has no test subjects. Set eval_cache or eval_subjects.")
        return tuple(meta.test_subjects)
    if bad := (set(subjects) & set(meta.test_subjects)) | (set(subjects) - set(meta.subjects)):
        raise ValueError(f"eval_subjects must be non-test subjects of {meta.dataset}, got {sorted(bad)}")
    return tuple(subjects)


def mask(cache: Cache, name: str) -> np.ndarray:
    """A cache mask, or the intersection of several joined by '&', such as 'static&label_ok'. 'all' keeps every row.

    A '!' before a mask name keeps the rows that the mask drops, such as '!glasses'.
    """
    out = np.ones(len(cache), bool)
    for part in name.split("&"):
        if part.startswith("!"):
            out &= ~cache.masks[part[1:]]
        elif part != ALL:
            out &= cache.masks[part]
    return out


def select_rows(cache: Cache, subjects: tuple[str, ...], mask_name: str) -> np.ndarray:
    """Sorted row indices of the given subjects that the named mask keeps."""
    ids = [cache.meta.subjects.index(s) for s in subjects]
    return np.flatnonzero(np.isin(cache.subject, ids) & mask(cache, mask_name))


def sample_rows(cache: Cache, rows: np.ndarray, per_subject: int, seed: int) -> np.ndarray:
    """Sorted rows: a seeded draw of per_subject of the given rows from each subject that has any."""
    rng = np.random.default_rng(seed)
    subject = cache.subject[rows]
    return np.sort(np.concatenate([rng.choice(rows[subject == s], per_subject, replace=False) for s in np.unique(subject)]))
