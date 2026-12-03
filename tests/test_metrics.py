import numpy as np
import pytest

from near_gaze import gaze
from near_gaze.metrics import offsets, summarize, yaw_pitch_deg

# Subject a has errors 1..5 and subject b has 10, 20, 30, interleaved so that row order cannot matter.
ERRORS = np.array([10.0, 1, 2, 20, 3, 4, 30, 5])
SUBJECTS = np.array(["b", "a", "a", "b", "a", "a", "b", "a"])
# A subset that keeps a's frames with errors 2 and 4 and drops subject b.
SUBSET = np.array([False, False, True, False, False, True, False, False])


def test_frame_percentiles_pool_all_frames():
    # Sorted: 1 2 3 4 5 10 20 30. Linear interpolation at position q/100 * 7.
    m = summarize(ERRORS, SUBJECTS, {"all": np.ones(8, bool)})["all"]
    assert m["frames"] == 8
    assert m["subjects"] == 2
    assert m["frame_mean"] == pytest.approx(75 / 8)
    assert m["frame_p50"] == pytest.approx(4.5)  # position 3.5, between 4 and 5
    assert m["frame_p75"] == pytest.approx(12.5)  # position 5.25, between 10 and 20
    assert m["frame_p95"] == pytest.approx(26.5)  # position 6.65, between 20 and 30


def test_eu_takes_each_subjects_percentile_then_the_percentile_across_subjects():
    # Per subject: a has p50 3, p75 4, p90 4.6. b has p50 20, p75 25, p90 28.
    m = summarize(ERRORS, SUBJECTS, {"all": np.ones(8, bool)})["all"]
    assert m["E50U50"] == pytest.approx(11.5)  # midway between 3 and 20
    assert m["E75U75"] == pytest.approx(19.75)  # 4 + 0.75 * (25 - 4)
    assert m["E90U90"] == pytest.approx(25.66)  # 4.6 + 0.9 * (28 - 4.6)
    assert m["subject_medians"] == {"a": pytest.approx(3.0), "b": pytest.approx(20.0)}
    assert m["subject_median_min"] == pytest.approx(3.0)
    assert m["subject_median_max"] == pytest.approx(20.0)


def test_each_mask_gets_its_own_summary():
    out = summarize(ERRORS, SUBJECTS, {"all": np.ones(8, bool), "static": SUBSET})
    assert out["all"]["frames"] == 8
    static = out["static"]
    assert static["frames"] == 2
    assert static["subjects"] == 1
    assert static["subject_medians"] == {"a": pytest.approx(3.0)}
    assert static["frame_p95"] == pytest.approx(3.9)  # 2 + 0.95 * 2
    assert static["E75U75"] == pytest.approx(3.5)  # one subject: its own p75, 2 + 0.75 * 2


def _vectors(yaw_pitch_deg):
    yaw, pitch = np.radians(np.asarray(yaw_pitch_deg, float)).T
    return gaze.from_yaw_pitch(yaw, pitch)


def test_offsets_split_the_residual_into_global_subject_and_scatter_terms():
    # Subject a: residual yaw 3 +-1, pitch 0. Subject b: residual (-3, 4) on both frames. Labels sit at pitch 0.
    label = [(-10, 0), (0, 0), (10, 0), (20, 0), (0, 0), (5, 0)]
    pred = [(-6, 0), (2, 0), (14, 0), (22, 0), (-3, 4), (2, 4)]
    subjects = np.array(["a", "a", "a", "a", "b", "b"])
    with np.errstate(invalid="ignore"):  # no pitch variation, so the pitch correlation is undefined
        stats, corrected = offsets(_vectors(pred), _vectors(label), subjects)
    # Global offset: yaw (4 + 2 + 4 + 2 - 3 - 3) / 6 = 1, pitch 8 / 6.
    assert stats["global_deg"] == pytest.approx([1.0, 4 / 3])
    assert stats["subject_deg"] == {"a": pytest.approx([3.0, 0.0]), "b": pytest.approx([-3.0, 4.0])}
    assert stats["rms_global_deg"] == pytest.approx(5 / 3)  # sqrt(1 + 16/9)
    # a deviates (2, -4/3) on 4 frames and b (-4, 8/3) on 2: (4 * 52/9 + 2 * 208/9) / 6 = 104/9.
    assert stats["rms_subject_deg"] == pytest.approx(np.sqrt(104) / 3)
    assert stats["rms_scatter_deg"] == pytest.approx(np.sqrt(4 / 6))
    # The three terms square-sum to the mean squared residual, (16 + 4 + 16 + 4 + 25 + 25) / 6 = 15.
    assert sum(stats[f"rms_{k}_deg"] ** 2 for k in ("global", "subject", "scatter")) == pytest.approx(15)
    assert stats["rms_linear_deg"] ** 2 + stats["rms_left_deg"] ** 2 == pytest.approx(4 / 6)
    np.testing.assert_allclose(yaw_pitch_deg(corrected["minus_global"]), np.array(pred) - [1, 4 / 3], atol=1e-6)
    # Without its own offset, a frame of a is off by 1 degree of yaw at pitch 0, and b is exact.
    err = gaze.angular_error_deg(corrected["minus_subject"], _vectors(label))
    np.testing.assert_allclose(err, [1, 1, 1, 1, 0, 0], atol=1e-6)


def test_offsets_find_the_shared_map_that_turns_and_scales_yaw_and_pitch():
    # Within each subject, pred yaw = 0.5 yaw + 0.2 pitch and pred pitch = -0.1 yaw + pitch. Subject b also
    # sits 10 degrees of yaw away, which the per-subject offset absorbs.
    label = [(-20, -10), (-10, 0), (0, 10), (10, 20), (20, 5), (0, 15), (10, -5), (20, 0)]
    pred = [(0.5 * y + 0.2 * p + 10 * (i >= 5), -0.1 * y + p) for i, (y, p) in enumerate(label)]
    subjects = np.array(["a"] * 5 + ["b"] * 3)
    stats, corrected = offsets(_vectors(pred), _vectors(label), subjects)
    np.testing.assert_allclose(stats["map"], [[0.5, 0.2], [-0.1, 1.0]], atol=1e-9)
    assert stats["rms_left_deg"] == pytest.approx(0, abs=1e-9)
    assert stats["rms_linear_deg"] == pytest.approx(stats["rms_scatter_deg"])
    np.testing.assert_allclose(gaze.angular_error_deg(corrected["minus_linear"], _vectors(label)), 0, atol=1e-6)


def test_offsets_show_a_flipped_yaw_sign_as_a_negative_correlation():
    label = _vectors([(-20, -10), (-5, 5), (10, 0), (25, 15)])
    stats, _ = offsets(gaze.mirror(label), label, np.array(["a"] * 4))
    assert stats["r"] == pytest.approx([-1.0, 1.0])
    np.testing.assert_allclose(stats["map"], [[-1.0, 0.0], [0.0, 1.0]], atol=1e-9)
