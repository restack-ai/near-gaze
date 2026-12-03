import json

import numpy as np
import pytest
from PIL import Image

from near_gaze import gaze
from near_gaze.cache import open_cache
from near_gaze.datasets import swirski

# Real rows: 10 frames rendered by scripts/render_swirski.py in Blender 4.5.17 through the camera below, with
# open lids and a 1.5 mm pupil. Each row is the frame's optical axis in the head frame, as the plan wrote it,
# then the centroid (u, v) in the 400 px render and the axis ratio of the dark pupil blob that does not touch
# the image border (data/_scratch/matched-render-pilot/scripts/measure_pupils.py).
CAMERA = {"position": [14.62, -30.68, -13.88], "target": [-1.38, -11.58, 2.81], "up": [-0.4415, -0.7709, 0.4591]}
FOCAL_PX, SIZE = 331.9, 400
PUPIL_DEPTH_MM = 12.0  # the eyemodel's pupil sits 12 mm in front of the eye centre
ROWS = [
    ((-0.29097, -0.04570, 0.95564), (154.8, 203.7), 0.452),
    ((-0.06969, 0.13897, 0.98784), (194.3, 202.6), 0.591),
    ((0.08713, -0.02618, 0.99585), (194.5, 224.0), 0.779),
    ((0.24311, 0.16109, 0.95653), (231.9, 225.3), 0.708),
    ((0.43553, -0.02618, 0.89979), (235.2, 262.7), 0.838),
    ((-0.14665, -0.26291, 0.95361), (145.0, 228.7), 0.744),
    ((0.08062, -0.37992, 0.92150), (154.3, 261.0), 0.866),
    ((0.33077, -0.28740, 0.89888), (193.3, 277.6), 0.953),
    ((0.10775, 0.33099, 0.93746), (233.2, 206.3), 0.757),
    ((0.41112, 0.33099, 0.84937), (265.4, 236.6), 0.445),
]


def project(point_mm):
    """Pinhole projection of a renderer-frame point through CAMERA, in pixels of the 400 px render."""
    position, target, up = (np.array(CAMERA[k]) for k in ("position", "target", "up"))
    forward = (target - position) / np.linalg.norm(target - position)
    right = np.cross(forward, up)
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    q = point_mm - position
    return np.array([SIZE / 2 + FOCAL_PX * q @ right / (q @ forward), SIZE / 2 - FOCAL_PX * q @ up / (q @ forward)])


def pupil_miss_px(flip=(1, 1, 1)):
    misses = []
    for optical, centroid, _ in ROWS:
        pupil = PUPIL_DEPTH_MM * swirski.renderer_from_head(np.array(optical) * flip)
        misses.append(np.linalg.norm(project(pupil) - centroid))
    return np.median(misses)


def test_label_lands_on_the_rendered_pupil():
    assert pupil_miss_px() < 6
    # A flipped yaw or pitch misses by far more, so the check above pins both signs.
    assert pupil_miss_px(flip=(-1, 1, 1)) > 30
    assert pupil_miss_px(flip=(1, -1, 1)) > 30


def test_the_pupil_looks_roundest_when_the_label_points_at_the_camera():
    camera = swirski.head_from_renderer(np.array(CAMERA["position"]))
    camera /= np.linalg.norm(camera)
    angle = [np.degrees(np.arccos(np.dot(optical, camera))) for optical, _, _ in ROWS]
    ratio = [r for _, _, r in ROWS]
    assert np.argmax(ratio) == np.argmin(angle)
    assert np.corrcoef(angle, ratio)[0, 1] < -0.7


def test_renderer_axes_map_to_the_head_frame():
    # The eyemodel documents +X as the subject's left, +Y as back, and +Z as up.
    forward, left, up = swirski.head_from_renderer(np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]]))
    np.testing.assert_allclose([forward, left, up], np.eye(3)[[2, 0, 1]], atol=1e-12)
    v = gaze.from_yaw_pitch(np.radians([10.0, -20.0]), np.radians([5.0, 15.0]))
    np.testing.assert_allclose(swirski.head_from_renderer(swirski.renderer_from_head(v)), v, atol=1e-12)


def test_the_visual_axis_sits_nasal_and_up_by_kappa():
    kappa = (5.0, 1.5)
    yaw, pitch = gaze.to_yaw_pitch(swirski.visual_axis(np.array([0.0, 0.0, 1.0]), kappa))
    # The nasal side of a left eye is the subject's right, which is negative yaw.
    np.testing.assert_allclose(np.degrees([yaw, pitch]), [-5.0, 1.5], atol=1e-9)
    optical = gaze.from_yaw_pitch(np.radians([-25.0, 0.0, 20.0]), np.radians([20.0, -25.0, 10.0]))
    rest = gaze.angular_error_deg(swirski.visual_axis(np.array([0.0, 0.0, 1.0]), kappa), np.array([0.0, 0.0, 1.0]))
    np.testing.assert_allclose(gaze.angular_error_deg(swirski.visual_axis(optical, kappa), optical), rest, atol=1e-9)


def write_render(src, n=3, bad=None):
    """A render folder as scripts/render_swirski.py leaves it: plan.json, and a 16-bit PNG and a JSON per frame."""
    optical = gaze.from_yaw_pitch(np.radians([0.0, 10.0, -20.0][:n]), np.radians([0.0, 5.0, -10.0][:n]))
    frames = []
    for i in range(n):
        frames.append(
            {
                "name": f"{i:06d}", "subject": i % 2, "seed": i, "optical_axis": optical[i].tolist(),
                "label": swirski.visual_axis(optical[i], (5.0, 1.5)).tolist(),
            }
        )
        pixels = np.full((SIZE, SIZE), 1000 * (i + 1), np.uint16)
        (src / "frames").mkdir(parents=True, exist_ok=True)
        Image.fromarray(pixels).save(src / "frames" / f"{i:06d}.png")
        bone = swirski.renderer_from_head(optical[i] if i != bad else optical[(i + 1) % n])
        (src / "frames" / f"{i:06d}.json").write_text(json.dumps({"bone_direction": bone.tolist()}))
    look = {"falloff_centre": 0.0, "falloff": [0.0, 0.0], "falloff_power": [2.0, 2.0], "median": [128.0, 128.0],
            "gamma": [1.0, 1.0], "blur_px": [0.0, 0.0], "noise": [0.0, 0.0]}
    config = {"vary": {"subjects": 2, "kappa_deg": [5.0, 1.5]}, "look": look}
    (src / "plan.json").write_text(json.dumps({"config": config, "frames": frames}))
    return frames


def test_prepare_writes_one_left_eye_slot_with_visual_axis_labels(tmp_path):
    frames = write_render(tmp_path / "set")
    swirski.prepare(tmp_path / "set", tmp_path / "cache")
    cache = open_cache(tmp_path / "cache")
    assert cache.meta.label_kind == "rendered" and cache.meta.mirrored == (False,)
    assert cache.images.shape == (3, 1, 200, 200)
    np.testing.assert_allclose(cache.gaze, [f["label"] for f in frames], atol=1e-6)
    np.testing.assert_allclose(cache.extras["optical_axis"], [f["optical_axis"] for f in frames], atol=1e-6)
    assert list(cache.subject) == [0, 1, 0]
    # The exposure puts every frame's median grey level on the drawn target, here 128 for flat renders of any level.
    assert [int(np.median(cache.images[i])) for i in range(3)] == [128, 128, 128]


def test_prepare_refuses_a_frame_whose_eye_points_elsewhere(tmp_path):
    write_render(tmp_path / "set", bad=1)
    with pytest.raises(ValueError, match="frame 000001"):
        swirski.prepare(tmp_path / "set", tmp_path / "cache")
    assert not (tmp_path / "cache").exists()
