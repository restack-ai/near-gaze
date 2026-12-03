import numpy as np
import pytest

from near_gaze.cache import CacheMeta, CacheWriter, open_cache


def make_meta(**overrides) -> CacheMeta:
    fields = dict(
        dataset="toy",
        label_kind="target",
        height=4,
        width=6,
        mirrored=(False, True),
        subjects=("a", "b"),
        sessions=("a/1", "b/1"),
        test_subjects=("b",),
        source="test",
    )
    return CacheMeta(**(fields | overrides))


def write_toy(path, n=5):
    meta = make_meta()
    writer = CacheWriter(path, meta, n)
    writer.images[:] = np.arange(n * 2 * 4 * 6, dtype=np.uint8).reshape(n, 2, 4, 6)
    gaze = np.tile(np.array([0.0, 0.0, 1.0], np.float32), (n, 1))
    writer.finish(
        gaze,
        subject=[0, 0, 1, 1, 1],
        session=[0, 0, 1, 1, 1],
        frame=[0, 1, 0, 1, 2],
        masks={"static": [True, False, True, False, False]},
        extras={"depth_m": [0.5, 1.0, 1.5, 2.0, 2.5]},
    )
    return meta


def test_round_trip(tmp_path):
    path = tmp_path / "toy"
    assert not CacheWriter.exists(path)
    meta = write_toy(path)
    assert CacheWriter.exists(path)

    cache = open_cache(path)
    assert cache.meta == meta
    assert len(cache) == 5
    assert cache.images.shape == (5, 2, 4, 6)
    assert cache.images[3, 1, 2, 5] == (3 * 48 + 24 + 2 * 6 + 5) % 256
    assert cache.subject.tolist() == [0, 0, 1, 1, 1]
    assert cache.frame.tolist() == [0, 1, 0, 1, 2]
    assert cache.masks["static"].tolist() == [True, False, True, False, False]
    assert cache.extras["depth_m"].tolist() == [0.5, 1.0, 1.5, 2.0, 2.5]


def test_unfinished_write_leaves_no_cache(tmp_path):
    path = tmp_path / "toy"
    CacheWriter(path, make_meta(), 3)
    assert not CacheWriter.exists(path)
    write_toy(path)
    assert len(open_cache(path)) == 5


def test_finish_rejects_wrong_row_count(tmp_path):
    writer = CacheWriter(tmp_path / "toy", make_meta(), 3)
    gaze = np.zeros((3, 3), np.float32)
    with pytest.raises(ValueError):
        writer.finish(gaze, subject=[0, 0], session=[0, 0, 0], frame=[0, 1, 2])


def test_meta_rejects_unknown_label_kind_and_test_subject():
    with pytest.raises(ValueError):
        make_meta(label_kind="guess")
    with pytest.raises(ValueError):
        make_meta(test_subjects=("z",))


def test_finish_rejects_extra_with_wrong_row_count(tmp_path):
    writer = CacheWriter(tmp_path / "toy", make_meta(), 3)
    gaze = np.zeros((3, 3), np.float32)
    with pytest.raises(ValueError):
        writer.finish(gaze, subject=[0, 0, 0], session=[0, 0, 0], frame=[0, 1, 2], extras={"depth_m": [1.0]})
