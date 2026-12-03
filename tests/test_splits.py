import numpy as np
import pytest

from near_gaze.cache import CacheMeta, CacheWriter, open_cache
from near_gaze.splits import eval_subjects, sample_rows, select_rows, split_subjects

SUBJECTS = tuple(f"s{i}" for i in range(12))
TEST = ("s3", "s7")


@pytest.fixture
def cache(tmp_path):
    # Two sessions per subject, five rows per session. Rows whose index ends in 0 or 5 have a bad label.
    # Even rows are static.
    sessions = tuple(f"{s}/{k}" for s in SUBJECTS for k in range(2))
    meta = CacheMeta(
        dataset="toy", label_kind="target", height=2, width=2, mirrored=(False,),
        subjects=SUBJECTS, sessions=sessions, test_subjects=TEST, source="test",
    )
    session = np.repeat(np.arange(len(sessions)), 5)
    n = len(session)
    writer = CacheWriter(tmp_path / "toy", meta, n)
    writer.finish(
        gaze=np.tile([0.0, 0.0, 1.0], (n, 1)),
        subject=session // 2,
        session=session,
        frame=np.tile(np.arange(5), len(sessions)),
        masks={"label_ok": np.arange(n) % 5 != 0, "static": np.arange(n) % 2 == 0},
    )
    return open_cache(tmp_path / "toy")


def test_sides_cover_every_subject_once_and_test_is_the_official_set(cache):
    split = split_subjects(cache.meta, n_val=3, seed=0)
    assert split.test == TEST
    assert len(split.val) == 3
    sides = [set(split.train), set(split.val), set(split.test)]
    assert sum(len(s) for s in sides) == len(SUBJECTS)
    assert set().union(*sides) == set(SUBJECTS)


def test_validation_draw_depends_only_on_the_seed(cache):
    assert split_subjects(cache.meta, 3, seed=0) == split_subjects(cache.meta, 3, seed=0)
    assert split_subjects(cache.meta, 3, seed=0).val != split_subjects(cache.meta, 3, seed=1).val


def test_rows_of_different_sides_share_no_subject_and_no_session(cache):
    split = split_subjects(cache.meta, n_val=3, seed=0)
    rows = [select_rows(cache, side, "all") for side in (split.train, split.val, split.test)]
    assert sum(len(r) for r in rows) == len(cache)
    for i in range(3):
        for j in range(i + 1, 3):
            assert not set(cache.subject[rows[i]]) & set(cache.subject[rows[j]])
            assert not set(cache.session[rows[i]]) & set(cache.session[rows[j]])
    test_names = {cache.meta.subjects[k] for k in cache.subject[rows[2]]}
    assert test_names == set(TEST)


def test_a_mask_drops_its_rows(cache):
    assert select_rows(cache, ("s0",), "label_ok").tolist() == [1, 2, 3, 4, 6, 7, 8, 9]
    assert select_rows(cache, ("s0",), "all").tolist() == list(range(10))


def test_masks_joined_by_ampersand_intersect(cache):
    assert select_rows(cache, ("s0",), "static&label_ok").tolist() == [2, 4, 6, 8]


def test_validation_must_leave_training_subjects():
    meta = CacheMeta(
        dataset="toy", label_kind="target", height=2, width=2, mirrored=(False,),
        subjects=("a", "b", "c"), sessions=("a/1",), test_subjects=("c",), source="test",
    )
    with pytest.raises(ValueError):
        split_subjects(meta, n_val=2, seed=0)
    with pytest.raises(ValueError):
        split_subjects(meta, n_val=-1, seed=0)


def test_zero_validation_subjects_leave_no_validation_side(cache):
    split = split_subjects(cache.meta, n_val=0, seed=0)
    assert split.val == ()
    assert set(split.train) == set(SUBJECTS) - set(TEST)


def test_named_test_subjects_never_train_and_never_validate(cache):
    named = ["s0", "s5"]
    for seed in range(5):
        split = split_subjects(cache.meta, n_val=3, seed=seed, test=named)
        assert split.test == ("s0", "s5")
        assert not set(named) & (set(split.train) | set(split.val))
        assert set(split.train) | set(split.val) == set(SUBJECTS) - {"s0", "s5"} - set(TEST)
    with pytest.raises(ValueError):
        split_subjects(cache.meta, n_val=3, seed=0, test=["s0", "s3"])  # s3 is an official test subject


def test_train_draws_of_one_seed_are_nested_and_seeds_draw_differently(cache):
    pool = set(split_subjects(cache.meta, n_val=2, seed=0).train)  # 8 subjects
    draws = {
        seed: [set(split_subjects(cache.meta, 2, 0, n_train=n, train_seed=seed).train) for n in (1, 2, 5, 8)]
        for seed in range(4)
    }
    for sets in draws.values():
        assert [len(s) for s in sets] == [1, 2, 5, 8]
        assert sets[0] <= sets[1] <= sets[2] <= sets[3] == pool
    assert len({frozenset(sets[0]) for sets in draws.values()}) > 1
    assert split_subjects(cache.meta, 2, 0, n_train=5, train_seed=1).val == split_subjects(cache.meta, 2, 0).val
    for n in (0, 9):
        with pytest.raises(ValueError):
            split_subjects(cache.meta, 2, 0, n_train=n)


def test_sampled_rows_keep_the_same_number_of_rows_of_each_subject(cache):
    rows = select_rows(cache, ("s0", "s1", "s2"), "label_ok")  # 8 rows each
    for seed in (0, 1):
        kept = sample_rows(cache, rows, 3, seed)
        assert set(kept) <= set(rows)
        assert np.bincount(cache.subject[kept], minlength=len(SUBJECTS)).tolist() == [3, 3, 3] + [0] * 9
        assert kept.tolist() == sorted(kept.tolist())
    assert sample_rows(cache, rows, 3, 0).tolist() != sample_rows(cache, rows, 3, 1).tolist()
    with pytest.raises(ValueError):
        sample_rows(cache, rows, 9, 0)


def test_a_bang_keeps_the_rows_that_a_mask_drops(cache):
    assert select_rows(cache, ("s0",), "!static").tolist() == [1, 3, 5, 7, 9]
    assert select_rows(cache, ("s0",), "label_ok&!static").tolist() == [1, 3, 7, 9]


def test_reports_go_to_the_test_subjects_unless_a_diagnostic_names_others(cache):
    assert eval_subjects(cache.meta) == TEST
    assert eval_subjects(cache.meta, ["s1", "s0"]) == ("s1", "s0")
    with pytest.raises(ValueError):
        eval_subjects(cache.meta, ["s1", "s3"])  # s3 is a test subject
    with pytest.raises(ValueError):
        eval_subjects(cache.meta, ["nobody"])
    no_test = CacheMeta(
        dataset="toy", label_kind="rendered", height=2, width=2, mirrored=(False,),
        subjects=("a", "b"), sessions=("a", "b"), test_subjects=(), source="test",
    )
    with pytest.raises(ValueError):
        eval_subjects(no_test)
