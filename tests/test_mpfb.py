import hashlib
import json
import re
import tomllib
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from near_gaze import gaze
from near_gaze.cache import open_cache
from near_gaze.datasets import mpfb, swirski

ROOT = Path(__file__).resolve().parents[1]

# Real rows: 12 frames of the gate render (data/mpfb/main, heads 0 to 3), rendered by scripts/render_mpfb.py in
# Blender 4.5.17 through each frame's own camera (the pilot's camera plus the frame's headset shift). Each row is the
# frame's optical axis in the head frame as the plan wrote it, the camera position and target (renderer frame, mm
# from the eye's rotation centre), the head's pupil depth from Blender's build record, then the centroid (u, v) in
# the 400 px render and the axis ratio of the dark pupil blob (data/_scratch/mpfb-heads/w2/gate_check.py).
UP, FOCAL_PX, SIZE = (-0.4415, -0.7709, 0.4591), 331.9, 400
ROWS = [
    ((0.20835, -0.24076, 0.94796), (15.96, -30.34, -15.34), (-0.04, -11.24, 1.35), 11.32, (185.0, 237.6), 0.901),
    ((-0.35439, 0.30569, 0.88372), (14.16, -34.77, -15.87), (-1.84, -15.67, 0.82), 11.32, (201.1, 209.5), 0.362),
    ((-0.06293, -0.34833, 0.93526), (15.52, -28.4, -17.1), (-0.48, -9.3, -0.41), 11.32, (164.6, 201.3), 0.799),
    ((0.43892, 0.02767, 0.8981), (12.91, -34.05, -15.44), (-3.09, -14.95, 1.25), 11.45, (265.5, 287.1), 0.752),
    ((-0.25891, -0.36573, 0.89398), (15.07, -26.67, -13.8), (-0.93, -7.57, 2.89), 11.45, (108.4, 196.1), 0.615),
    ((0.27323, -0.08834, 0.95788), (13.43, -37.19, -16.12), (-2.57, -18.09, 0.57), 11.45, (233.5, 291.9), 0.853),
    ((-0.30085, -0.11786, 0.94636), (12.52, -29.73, -18.13), (-3.48, -10.63, -1.44), 11.79, (196.1, 185.5), 0.586),
    ((0.41981, 0.11491, 0.90031), (13.21, -33.47, -13.68), (-2.79, -14.37, 3.01), 11.79, (257.3, 282.9), 0.674),
    ((0.17177, -0.42768, 0.88746), (17.43, -30.32, -15.02), (1.43, -11.22, 1.67), 11.79, (143.6, 246.7), 0.921),
    ((0.4219, 0.30839, 0.85258), (15.91, -28.62, -15.04), (-0.09, -9.52, 1.65), 11.96, (258.8, 203.5), 0.161),
    ((-0.17048, 0.07528, 0.98248), (17.71, -30.97, -11.97), (1.71, -11.87, 4.72), 11.96, (137.6, 190.4), 0.524),
    ((0.02676, -0.18004, 0.9833), (13.5, -27.31, -13.46), (-2.5, -8.21, 3.23), 11.96, (172.8, 205.3), 0.773),
]
VALIDATION = ["id003", "id022", "id025", "id037", "id202", "id214"]
TEST = ["id006", "id012", "id018", "id103", "id225", "id226", "id229"]


def project(point_mm, position, target):
    """Pinhole projection of a renderer-frame point, in pixels of the 400 px render."""
    position, target, up = np.array(position), np.array(target), np.array(UP)
    forward = (target - position) / np.linalg.norm(target - position)
    right = np.cross(forward, up)
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    q = np.asarray(point_mm) - position
    return np.array([SIZE / 2 + FOCAL_PX * q @ right / (q @ forward), SIZE / 2 - FOCAL_PX * q @ up / (q @ forward)])


def pupil_miss_px(flip=(1, 1, 1)):
    misses = []
    for optical, position, target, depth, centroid, _ in ROWS:
        pupil = depth * swirski.renderer_from_head(np.array(optical) * flip)
        misses.append(np.linalg.norm(project(pupil, position, target) - centroid))
    return float(np.median(misses))


def test_label_lands_on_the_rendered_pupil():
    # The gate rule: within 15 px at 400 px (corneal refraction moves the seen pupil), and a sign flip misses by
    # at least 2.5 times as much.
    assert pupil_miss_px() < 15
    assert pupil_miss_px(flip=(-1, 1, 1)) > max(30, 2.5 * pupil_miss_px())
    assert pupil_miss_px(flip=(1, -1, 1)) > max(30, 2.5 * pupil_miss_px())


def test_the_pupil_looks_roundest_when_the_label_points_at_the_camera():
    angle, ratio = [], []
    for optical, position, _, _, _, r in ROWS:
        camera = swirski.head_from_renderer(np.array(position))
        angle.append(np.degrees(np.arccos(np.dot(optical, camera / np.linalg.norm(camera)))))
        ratio.append(r)
    assert np.corrcoef(angle, ratio)[0, 1] < -0.7


VARY = {"lid_follow_upper": [1.15, 1.0], "lid_follow_lower": [0.2, 0.4], "lid_jitter_deg": 0.0, "squint_share": 0.0,
        "squint_deg": 12.0, "lid_upper_max_deg": 30.0}


def test_the_upper_lid_follows_the_pitch_and_the_lower_lid_a_share_of_it():
    head = {"lid_upper_deg": 4.0, "lid_lower_deg": -2.0}
    rng = np.random.default_rng(0)
    assert mpfb.lid_angles(10.0, head, VARY, rng) == pytest.approx({"upper": 15.5, "lower": 0.0})
    assert mpfb.lid_angles(-20.0, head, VARY, rng) == pytest.approx({"upper": -16.0, "lower": -10.0})
    # Past the cap the upper lid stops opening.
    assert mpfb.lid_angles(27.0, head, VARY, rng)["upper"] == pytest.approx(30.0)
    # A squint only lowers the upper lid.
    squint = dict(VARY, squint_share=1.0)
    lids = mpfb.lid_angles(0.0, head, squint, np.random.default_rng(1))
    assert -8.0 <= lids["upper"] < 4.0 and lids["lower"] == pytest.approx(-2.0)


def config_with(tmp_path, count, frames):
    text = (ROOT / "configs" / "mpfb_vrgaze.toml").read_text()
    text = re.sub(r"(?m)^count = \d+$", f"count = {count}", text)
    text = re.sub(r"(?m)^frames_per_head = \d+.*$", f"frames_per_head = {frames}", text)
    path = tmp_path / f"c{count}_{frames}.toml"
    path.write_text(text)
    return path


def test_a_head_and_its_first_frames_do_not_depend_on_how_many_the_plan_holds(tmp_path):
    mpfb.plan(config_with(tmp_path, 3, 4), tmp_path / "small")
    mpfb.plan(config_with(tmp_path, 5, 6), tmp_path / "large")
    small, large = (json.loads((tmp_path / d / "plan.json").read_text()) for d in ("small", "large"))
    assert large["heads"][:3] == small["heads"]
    first = [f for f in large["frames"] if f["head"] < 3 and f["index"] < 4]
    assert first == small["frames"]


def test_every_label_is_the_visual_axis_of_its_optical_axis_and_the_scene_is_the_pilots(tmp_path):
    path = config_with(tmp_path, 2, 50)
    mpfb.plan(path, tmp_path / "p")
    p = json.loads((tmp_path / "p" / "plan.json").read_text())
    optical = np.array([f["optical_axis"] for f in p["frames"]])
    label = np.array([f["label"] for f in p["frames"]])
    np.testing.assert_allclose(label, swirski.visual_axis(optical, p["config"]["vary"]["kappa_deg"]), atol=1e-9)
    # Labels cover yaw and pitch in [-27, 27] degrees (within the kappa turn), as the pilot's did.
    yaw, pitch = np.degrees(gaze.to_yaw_pitch(label))
    assert np.abs(yaw).max() < 27.5 and np.abs(pitch).max() < 27.5
    # The eye in Blender points along the optical axis: the plan hands the renderer the same direction.
    np.testing.assert_allclose(swirski.head_from_renderer([f["eye_direction"] for f in p["frames"]]), optical, atol=1e-12)
    pilot = tomllib.loads((ROOT / "configs" / "swirski_vrgaze.toml").read_text())
    for name in ("mpfb_vrgaze.toml", "mpfb_vrgaze_heads80.toml", "mpfb_vrgaze_look.toml", "mpfb_vrgaze_lids.toml",
                 "mpfb_geo_vrgaze.toml"):
        config = tomllib.loads((ROOT / "configs" / name).read_text())
        assert config["camera"] == pilot["camera"] and config["leds"] == pilot["leds"]
        # Only the look-matched point departs from the pilot's look, and only in its gamma.
        assert {k for k in pilot["look"] if config["look"][k] != pilot["look"][k]} == ({"gamma"} if "look" in name else set())


# SHA-256 of plan.json for each render config that has renders on disk, as the code before the eye-geometry slice wrote
# it (equal to data/mpfb/<set>/plan.json, checked 2026-12-03). Runs and reports depend on these plans.
EXISTING_PLANS = {
    "mpfb_vrgaze.toml": "12dda579cdb76626e1c7c19f5a167479b4b4cfd5d8d9bb1cc0b2c6e31b7f6187",
    "mpfb_vrgaze_heads80.toml": "dc498c67ef52afcf42126c4eaca53c47f19a852a15b4cbde6bec6d6705d8df7d",
    "mpfb_vrgaze_look.toml": "4fe69bb9a41132a08bf6c4c652d97a0803655e2b69b0d1465c496da47bce8fa9",
    "mpfb_vrgaze_lids.toml": "a1f4cdb2a6a31a0b35e6624aa157e2a1c01f5789e5b63f60e8feca68847e0f64",
}


@pytest.mark.parametrize("name", sorted(EXISTING_PLANS))
def test_every_existing_render_config_still_gives_the_same_plan(tmp_path, name):
    mpfb.plan(ROOT / "configs" / name, tmp_path)
    assert hashlib.sha256((tmp_path / "plan.json").read_bytes()).hexdigest() == EXISTING_PLANS[name]


def test_the_anatomical_eye_changes_only_the_eye(tmp_path):
    # The corrected config draws the same heads and frames as the uncorrected one: only the iris width per head and
    # the eye's offset and lid pivot per frame are new.
    old, new = tmp_path / "old.toml", tmp_path / "new.toml"
    for path, name in ((old, "mpfb_vrgaze.toml"), (new, "mpfb_geo_vrgaze.toml")):
        text = (ROOT / "configs" / name).read_text()
        text = re.sub(r"(?m)^frames_per_head = \d+.*$", "frames_per_head = 30", text)
        path.write_text(text)
    mpfb.plan(old, tmp_path / "old")
    mpfb.plan(new, tmp_path / "new")
    a, b = (json.loads((tmp_path / d / "plan.json").read_text()) for d in ("old", "new"))
    assert [{k: v for k, v in h.items() if k != "iris_diameter_mm"} for h in b["heads"]] == a["heads"]
    assert [{k: v for k, v in f.items() if k not in ("eye_offset_mm", "lid_pivot_mm")} for f in b["frames"]] == a["frames"]
    assert all(10.2 <= h["iris_diameter_mm"] <= 12.1 for h in b["heads"])
    assert all(f["lid_pivot_mm"] == pytest.approx([0.0, -2.8, 0.0]) for f in b["frames"])
    assert "iris_diameter_mm" not in a["heads"][0] and "eye_offset_mm" not in a["frames"][0]


def posed(point_head, optical, vertical_centre):
    """Where a point of the resting eye (head frame, mm from the rotation centre) goes: turned as the renderer turns
    the eye, then moved by the plan's offset."""
    return swirski.eye_rotation(optical) @ point_head + mpfb.eye_offset(optical, vertical_centre)


@pytest.mark.parametrize("deg", [-20.0, -5.0, 10.0, 25.0])
def test_the_pupil_turns_about_the_horizontal_centre_for_yaw_and_a_forward_centre_for_pitch(deg):
    # Ohlendorf et al. 2022: the vertical centre of rotation sits 2.8 mm in front of the horizontal one. A pupil 11.7
    # mm in front of the horizontal centre then swings through 11.7 mm for yaw and 8.9 mm for pitch.
    pupil, t = np.array([0.0, 0.0, 11.7]), np.radians(deg)
    for yaw, pitch, radius in ((t, 0.0, 11.7), (0.0, t, 8.9)):
        moved = posed(pupil, gaze.from_yaw_pitch(np.float64(yaw), np.float64(pitch)), 2.8)
        chord = 2 * radius * np.sin(abs(t) / 2)
        assert np.linalg.norm(moved - pupil) == pytest.approx(chord, rel=1e-9)
    # The eye still points along the optical axis, and with no vertical centre nothing moves.
    optical = gaze.from_yaw_pitch(np.float64(t), np.float64(-t / 2))
    np.testing.assert_allclose(posed(pupil, optical, 2.8) - posed(np.zeros(3), optical, 2.8), 11.7 * optical, atol=1e-12)
    np.testing.assert_allclose(mpfb.eye_offset(optical, 0.0), 0.0, atol=1e-15)


def write_render(src, bad=None):
    """A render folder as scripts/render_mpfb.py leaves it: plan.json, and a 16-bit PNG and a JSON per frame, for two
    heads (3 and 7) of two frames each."""
    optical = gaze.from_yaw_pitch(np.radians([0.0, 10.0, -20.0, 5.0]), np.radians([0.0, 5.0, -10.0, 15.0]))
    frames = []
    (src / "frames").mkdir(parents=True)
    for i, (head, index) in enumerate([(3, 0), (3, 1), (7, 0), (7, 1)]):
        name = f"h{head:02d}_{index:04d}"
        frames.append({"name": name, "head": head, "index": index, "seed": i, "optical_axis": optical[i].tolist(),
                       "label": swirski.visual_axis(optical[i], (5.0, 1.5)).tolist()})
        Image.fromarray(np.full((400, 400), 1000 * (i + 1), np.uint16)).save(src / "frames" / f"{name}.png")
        eye = swirski.renderer_from_head(optical[i] if i != bad else optical[(i + 1) % 4])
        (src / "frames" / f"{name}.json").write_text(json.dumps({"eye_direction": eye.tolist()}))
    look = {"falloff_centre": 0.0, "falloff": [0.0, 0.0], "falloff_power": [2.0, 2.0], "median": [128.0, 128.0],
            "gamma": [1.0, 1.0], "blur_px": [0.0, 0.0], "noise": [0.0, 0.0]}
    config = {"vary": {"kappa_deg": [5.0, 1.5]}, "look": look}
    (src / "plan.json").write_text(json.dumps({"config": config, "frames": frames}))
    return frames


def test_prepare_writes_one_subject_per_head_with_visual_axis_labels(tmp_path):
    frames = write_render(tmp_path / "set")
    mpfb.prepare(tmp_path / "set", tmp_path / "cache")
    cache = open_cache(tmp_path / "cache")
    assert cache.meta.label_kind == "rendered" and cache.meta.mirrored == (False,) and cache.meta.test_subjects == ()
    assert cache.meta.subjects == ("head03", "head07")
    assert cache.images.shape == (4, 1, 200, 200)
    assert list(cache.subject) == [0, 0, 1, 1]
    np.testing.assert_allclose(cache.gaze, [f["label"] for f in frames], atol=1e-6)
    np.testing.assert_allclose(cache.extras["optical_axis"], [f["optical_axis"] for f in frames], atol=1e-6)
    assert [int(np.median(cache.images[i])) for i in range(4)] == [128] * 4
    # --per-head and --heads select frames by their place in each head's plan.
    mpfb.prepare(tmp_path / "set", tmp_path / "first", per_head=1, heads=[7])
    first = open_cache(tmp_path / "first")
    assert first.meta.subjects == ("head07",) and len(first.gaze) == 1


def test_prepare_refuses_a_frame_whose_eye_points_elsewhere(tmp_path):
    write_render(tmp_path / "set", bad=2)
    with pytest.raises(ValueError, match="frame h07_0000"):
        mpfb.prepare(tmp_path / "set", tmp_path / "cache")
    assert not (tmp_path / "cache").exists()


@pytest.mark.parametrize(
    "name",
    ["mpfb_heads20.toml", "mpfb_heads20_frames1000.toml", "mpfb_heads80.toml", "mpfb_heads20_look.toml",
     "mpfb_heads20_lids.toml", "mpfb_geo_heads20_frames1000.toml"],
)
def test_training_configs_read_no_real_label_before_the_test_and_score_only_validation_subjects(name):
    config = tomllib.loads((ROOT / "configs" / name).read_text())
    # Training and the epoch choice read only the render cache; VRGaze is the eval cache, which train.py opens
    # after the epoch is chosen (tests/test_train.py checks that order).
    assert config["cache"].startswith("data/cache/mpfb/") and "vrgaze" not in config["cache"]
    assert config["eval_cache"] == "data/cache/vrgaze/r200s2"
    assert config["val_subjects"] > 0 and config.get("keep", "best") == "best"
    assert "train_subjects" not in config and "frames_per_subject" not in config
    assert sorted(config["eval_subjects"]) == VALIDATION and not set(config["eval_subjects"]) & set(TEST)


# The appearance-gap slice (reports/followup/appearance-gap.md): each render config is configs/mpfb_vrgaze.toml with
# one look factor changed through existing keys, and each training config is the reference recipe on its cache.
APPEARANCE = {
    "mpfb_app_blur_vrgaze.toml": {("look", "blur_px")},
    "mpfb_app_noise_vrgaze.toml": {("look", "noise")},
    "mpfb_app_iris_vrgaze.toml": {("heads", "iris_albedo"), ("heads", "sclera_albedo")},
    "mpfb_app_glints_vrgaze.toml": {("leds", "size"), ("camera", "samples")},
}


def changed_keys(name):
    base = tomllib.loads((ROOT / "configs" / "mpfb_vrgaze.toml").read_text())
    config = tomllib.loads((ROOT / "configs" / name).read_text())
    assert config.keys() == base.keys() and all(config[s].keys() == base[s].keys() for s in base)
    return {(s, k) for s in base for k in base[s] if config[s][k] != base[s][k]}


def test_every_appearance_config_is_declared():
    assert {p.name for p in (ROOT / "configs").glob("mpfb_app_*_vrgaze.toml")} == set(APPEARANCE)


@pytest.mark.parametrize("name", sorted(APPEARANCE))
def test_an_appearance_factor_changes_only_its_own_keys_and_draws_the_same_heads_and_frames(tmp_path, name):
    assert changed_keys(name) == APPEARANCE[name]
    plans = []
    for config in ("mpfb_vrgaze.toml", name):
        text = re.sub(r"(?m)^frames_per_head = \d+.*$", "frames_per_head = 20", (ROOT / "configs" / config).read_text())
        (tmp_path / config).write_text(text)
        mpfb.plan(tmp_path / config, tmp_path / config[:-5])
        plans.append(json.loads((tmp_path / config[:-5] / "plan.json").read_text()))
    old, new = plans
    albedo = {k for s, k in APPEARANCE[name] if s == "heads"}
    assert [{k: v for k, v in h.items() if k not in albedo} for h in new["heads"]] == \
        [{k: v for k, v in h.items() if k not in albedo} for h in old["heads"]]
    led_size = ("leds", "size") in APPEARANCE[name]
    strip = lambda f: {k: v for k, v in f.items() if k != "lights"} | {"lights": [  # noqa: E731
        {k: v for k, v in light.items() if not (led_size and k == "size")} for light in f["lights"]]}
    assert [strip(f) for f in new["frames"]] == [strip(f) for f in old["frames"]]


@pytest.mark.parametrize("name", sorted(p.name for p in (ROOT / "configs").glob("mpfb_app_*_heads20_frames1000.toml")))
def test_an_appearance_training_config_is_the_reference_recipe_on_its_own_cache(name):
    test_training_configs_read_no_real_label_before_the_test_and_score_only_validation_subjects(name)
    reference = tomllib.loads((ROOT / "configs" / "mpfb_heads20_frames1000.toml").read_text())
    config = tomllib.loads((ROOT / "configs" / name).read_text())
    factor = name.removeprefix("mpfb_app_").removesuffix("_heads20_frames1000.toml")
    assert config["name"] == name[:-5] and config["cache"] == f"data/cache/mpfb/app_{factor}_h20f1000"
    assert {k: v for k, v in config.items() if k not in ("name", "cache")} == \
        {k: v for k, v in reference.items() if k not in ("name", "cache")}
