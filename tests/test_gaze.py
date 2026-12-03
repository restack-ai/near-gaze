import numpy as np
import pytest
import torch

from near_gaze import gaze

DEG = np.pi / 180


def test_axes_follow_the_head_frame():
    forward = gaze.from_yaw_pitch(np.array(0.0), np.array(0.0))
    left = gaze.from_yaw_pitch(np.array(90 * DEG), np.array(0.0))
    up = gaze.from_yaw_pitch(np.array(0.0), np.array(90 * DEG))
    np.testing.assert_allclose(forward, [0, 0, 1], atol=1e-12)
    np.testing.assert_allclose(left, [1, 0, 0], atol=1e-12)
    np.testing.assert_allclose(up, [0, 1, 0], atol=1e-12)


def test_yaw_pitch_round_trip():
    yaw = np.array([-0.5, 0.0, 0.3, 0.6])
    pitch = np.array([0.4, -0.2, 0.0, 0.1])
    back_yaw, back_pitch = gaze.to_yaw_pitch(3.0 * gaze.from_yaw_pitch(yaw, pitch))
    np.testing.assert_allclose(back_yaw, yaw, atol=1e-12)
    np.testing.assert_allclose(back_pitch, pitch, atol=1e-12)


def test_tangents_match_the_aria_definition():
    v = gaze.from_tangents(np.array(1.0), np.array(0.0))
    np.testing.assert_allclose(v, [np.sqrt(0.5), 0, np.sqrt(0.5)], atol=1e-12)
    assert gaze.angular_error_deg(v, np.array([0.0, 0.0, 1.0])) == pytest.approx(45.0)


def test_angular_error_known_angles():
    forward = np.array([0.0, 0.0, 1.0])
    assert gaze.angular_error_deg(forward, np.array([1.0, 0.0, 0.0])) == pytest.approx(90.0)
    assert gaze.angular_error_deg(forward, np.array([0.0, 0.0, -2.0])) == pytest.approx(180.0)
    assert gaze.angular_error_deg(forward, 5.0 * forward) == 0.0


def test_angular_error_keeps_small_angles():
    tiny = 1e-5 * DEG
    a = gaze.from_yaw_pitch(np.array(0.2), np.array(0.1))
    b = gaze.from_yaw_pitch(np.array(0.2), np.array(0.1 + tiny))
    assert gaze.angular_error_deg(a, b) == pytest.approx(1e-5, rel=1e-6)


def test_mirror_flips_yaw_only():
    v = gaze.from_yaw_pitch(np.array(0.3), np.array(-0.2))
    yaw, pitch = gaze.to_yaw_pitch(gaze.mirror(v))
    assert yaw == pytest.approx(-0.3)
    assert pitch == pytest.approx(-0.2)


def test_torch_matches_numpy():
    yaw = np.array([-0.4, 0.1, 0.7])
    pitch = np.array([0.2, -0.3, 0.05])
    a_np = gaze.from_yaw_pitch(yaw, pitch)
    a_t = gaze.from_yaw_pitch(torch.from_numpy(yaw), torch.from_numpy(pitch))
    assert isinstance(a_t, torch.Tensor)
    np.testing.assert_allclose(a_t.numpy(), a_np, atol=1e-12)
    b_np = gaze.mirror(gaze.from_tangents(yaw, pitch))
    err_t = gaze.angular_error_deg(a_t, torch.from_numpy(b_np))
    np.testing.assert_allclose(err_t.numpy(), gaze.angular_error_deg(a_np, b_np), atol=1e-9)
