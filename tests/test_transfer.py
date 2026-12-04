import json
from types import SimpleNamespace

import numpy as np
import pytest
import torch

from near_gaze import gaze
from near_gaze.cache import CacheMeta, CacheWriter
from near_gaze.transfer import Device, calibrate, curve, stops_helping, to_frame, train

torch.set_num_threads(4)

FRAME = 24
MAX_ANGLE = np.deg2rad(25)
TIMING = {"pairs_per_s", "data_wait", "val_s", "peak_vram_gib"}

CONFIG = """
name = "{name}"
method = "{method}"
frame = 24
view = "right"
{init}
steps = {steps}
batch_size = 16
lr = 1e-3
weight_decay = 0.05
augment = "none"
eval_every = {every}
ema_every = 1
adabn_pairs = 32
workers = 0
device = "cpu"
score = {score}

[views]
right = {{ flip = true, scale = 0.8 }}
unflipped = {{ flip = false, scale = 0.8 }}
unscaled = {{ flip = true, scale = 1.0 }}

[source]
cache = "{source}"
view = true
train_mask = "all"
eval_masks = ["all"]
val_subjects = 2
test_subjects = 2
split_seed = 0

[target]
cache = "{target}"
view = false
train_mask = "label_ok"
eval_masks = ["label_ok", "static&label_ok"]
val_subjects = 2
split_seed = 0
"""


def render(own_yaw, pitch, side, h, w, px, rng):
    """A bright blob on a dark eye image. Its row moves up with pitch. It widens as the eye turns toward the
    camera's side (side = +1 for a camera on the +yaw side of the eye), as a pupil seen off-axis rounds out
    when it faces the camera. px scales every length. The blob is centred and mirror-symmetric, so only the
    camera side tells the two yaw signs apart."""
    cy, cx = (h - 1) / 2, (w - 1) / 2
    row = cy - 18 * px * pitch
    sx, sy = 3 * px * np.exp(0.6 * side * own_yaw / MAX_ANGLE), 3 * px
    yy, xx = np.mgrid[:h, :w]
    blob = np.exp(-((xx - cx) ** 2 / (2 * sx**2) + (yy - row) ** 2 / (2 * sy**2)))
    return np.clip(30 + 190 * blob + rng.normal(0, 4, (h, w)), 0, 255).astype(np.uint8)


def write_device(path, subjects, test, side, h, w, px, relabel=False, per_subject=60, dataset="toy"):
    """A binocular cache. Slot 1 holds the right eye mirrored, so it shows the eye with its own yaw negated.
    relabel=True keeps every image and changes every label and mask, as a second annotation would."""
    rng = np.random.default_rng(0)
    n = per_subject * len(subjects)
    meta = CacheMeta(
        dataset=dataset, label_kind="target", height=h, width=w, mirrored=(False, True), subjects=subjects,
        sessions=subjects, test_subjects=test, source="tests/test_transfer.py",
    )
    writer = CacheWriter(path, meta, n)
    angles = rng.uniform(-MAX_ANGLE, MAX_ANGLE, (n, 2))
    for i, (yaw, pitch) in enumerate(angles):
        writer.images[i, 0] = render(yaw, pitch, side, h, w, px, rng)
        writer.images[i, 1] = render(-yaw, pitch, side, h, w, px, rng)
    labels = gaze.from_yaw_pitch(angles[:, 0], angles[:, 1])
    ok, static = np.arange(n) % 5 != 0, np.arange(n) % 2 == 0
    if relabel:
        labels, ok, static = gaze.mirror(rng.permutation(labels)), np.arange(n) % 5 != 1, ~static
    subject = np.repeat(np.arange(len(subjects)), per_subject)
    writer.finish(labels, subject=subject, session=subject, frame=np.arange(n), masks={"label_ok": ok, "static": static})


@pytest.fixture(scope="module")
def toy(tmp_path_factory):
    """Source: 30x40 images at 1.25 times the target's pixel scale, its camera on the -yaw side of each eye.
    Target: 24x24 images, its camera on the +yaw side. The view `right` flips and scales the source by 0.8."""
    root = tmp_path_factory.mktemp("transfer")
    source = tuple(f"s{i}" for i in range(10))
    target = tuple(f"t{i}" for i in range(8)) + ("u0", "u1")
    write_device(root / "source", source, (), -1, 30, 40, 1.25)
    write_device(root / "target", target, ("u0", "u1"), +1, FRAME, FRAME, 1.0)
    write_device(root / "relabeled", target, ("u0", "u1"), +1, FRAME, FRAME, 1.0, relabel=True)
    return root


def run(root, method, target="target", steps=4, every=2, init="", score='["target:val"]', n=None, view=None):
    name = f"{method}_{target}"
    config = root / f"{name}.toml"
    config.write_text(CONFIG.format(
        name=name, method=method, init=init, steps=steps, every=every, score=score,
        source=root / "source", target=root / target,
    ))
    return train(config, seed=0, n=n, view=view, runs_dir=root / "runs")


def p50(run_dir, item="target_test", mask="label_ok"):
    return json.loads((run_dir / f"{item}.json").read_text())["masks"][mask]["both eyes"]["raw"]["frame_p50"]


def test_a_view_flips_scales_and_centres_the_image_into_the_frame():
    x = torch.rand(2, 2, 24, 32)
    out, flags = to_frame(x, (False, True), {"flip": False, "scale": 1.0}, 20)
    torch.testing.assert_close(out, x[..., 2:22, 6:26])
    assert flags == (False, True)
    out, flags = to_frame(x, (False, True), {"flip": True, "scale": 1.0}, 20)
    torch.testing.assert_close(out, x.flip(-1)[..., 2:22, 6:26])
    assert flags == (True, False)
    out, _ = to_frame(torch.ones(1, 2, 24, 32), (False, True), {"flip": False, "scale": 0.625}, 20)
    assert out.shape == (1, 2, 20, 20)
    torch.testing.assert_close(out[..., 2:17, :], torch.ones(1, 2, 15, 20))
    assert out[..., :2, :].abs().max() == 0 and out[..., 17:, :].abs().max() == 0
    with pytest.raises(ValueError):
        to_frame(x, (False, True), None, 20)


def test_draws_of_labeled_subjects_are_nested_per_seed_and_never_touch_validation_or_test():
    target = CacheMeta("t", "target", 8, 8, (False, True), tuple(f"t{i:02d}" for i in range(30)),
                       tuple(f"t{i:02d}" for i in range(30)), ("t00", "t01", "t02"), "test")
    source = CacheMeta("s", "model", 8, 8, (False, True), tuple(f"s{i:02d}" for i in range(20)),
                       tuple(f"s{i:02d}" for i in range(20)), (), "test")
    spec = {"val_subjects": 4, "split_seed": 0, "test_subjects": 3}
    for meta in (target, source):
        dev = Device(SimpleNamespace(meta=meta), spec, None, 8)
        full = dev.split()
        assert len(full.test) == 3 and len(full.val) == 4
        draws = {}
        for seed in (0, 1):
            previous = set()
            for n in (1, 2, 5, 11, len(full.train)):
                split = dev.split(n, seed)
                assert (split.val, split.test) == (full.val, full.test)
                assert len(split.train) == n and previous <= set(split.train) <= set(full.train)
                previous = set(split.train)
            draws[seed] = dev.split(5, seed).train
        assert draws[0] != draws[1]
    assert Device(SimpleNamespace(meta=target), spec, None, 8).split().test == ("t00", "t01", "t02")


def test_calibration_removes_a_per_subject_affine_map_and_an_offset_but_an_offset_leaves_a_scale_error():
    rng = np.random.default_rng(0)
    subjects = np.repeat(["a", "b"], 40)
    yp = rng.uniform(-20, 20, (80, 2))
    label = gaze.from_yaw_pitch(*np.radians(yp).T)

    def vectors(v):
        return gaze.from_yaw_pitch(*np.radians(v).T)

    shift = np.where(subjects[:, None] == "a", [3.0, -5.0], [-2.0, 4.0])
    affine = yp @ np.array([[0.5, -0.2], [0.1, 0.8]]) + shift
    for pred, fixed_by in ((yp + shift, ("offset", "affine")), (affine, ("affine",))):
        result = calibrate(vectors(pred), label, subjects)
        for kind in fixed_by:
            assert result[kind]["frame_p95"] < 1e-6
        assert result["none"]["frame_p50"] > 1
    assert calibrate(vectors(affine), label, subjects)["offset"]["frame_p50"] > 1


def test_the_source_stops_helping_from_the_first_n_where_it_never_again_wins_on_every_seed():
    ft = {1: {0: 5.0, 1: 6.0, 2: 5.5}, 2: {0: 4.0, 1: 4.1, 2: 4.3}, 5: {0: 3.0, 1: 3.2, 2: 3.1}, 11: {0: 3.0, 1: 2.9, 2: 3.0}}
    sc = {1: {0: 9.0, 1: 8.0, 2: 7.5}, 2: {0: 4.5, 1: 4.0, 2: 4.6}, 5: {0: 3.1, 1: 3.3, 2: 3.2}, 11: {0: 2.9, 1: 3.0, 2: 2.9}}
    helps, n_star = stops_helping(ft, sc)
    assert helps == {1: True, 2: False, 5: True, 11: False}
    assert n_star == 11
    sc[11] = {0: 3.5, 1: 3.5, 2: 3.5}
    assert stops_helping(ft, sc)[1] is None
    ft[5] = {0: 3.5, 1: 3.5, 2: 3.5}
    sc[11] = {0: 2.0, 1: 2.0, 2: 2.0}
    assert stops_helping(ft, sc)[1] == 2


def test_the_curve_prints_a_row_per_n_and_writes_a_small_figure(tmp_path):
    for name, offset in (("finetune", 0.0), ("scratch", 1.0)):
        for n in (1, 5):
            for seed in (0, 1, 2):
                d = tmp_path / name / f"n{n:02d}" / f"seed{seed}"
                d.mkdir(parents=True)
                (d / "metrics.json").write_text(json.dumps({"seed": seed}))
                raw = {"frame_p50": 10 / n + offset + 0.1 * seed}
                (d / "target_test.json").write_text(json.dumps({"masks": {"label_ok": {"both eyes": {"raw": raw}}}}))
    figure = tmp_path / "curve.png"
    text = curve(tmp_path / "finetune", tmp_path / "scratch", "target:test", "label_ok", figure, {"baseline": 2.84})
    assert "| 1 | 10.10 ± 0.10 | 11.10 ± 0.10 | 1.00 ± 0.00 | yes |" in text
    assert "| 5 | 2.10 ± 0.10 | 3.10 ± 0.10 | 1.00 ± 0.00 | yes |" in text
    assert "none on this grid" in text
    assert 0 < figure.stat().st_size < 300_000


@pytest.mark.parametrize("method", ["none", "adabn", "selftrain", "target"])
def test_target_labels_reach_only_the_labeled_condition(toy, method):
    """Two target caches with the same images and different labels and masks. A label-free condition must save
    the same weights and log the same lines on both. Their validation scores differ, so the labels were read
    when scoring and not before."""
    source = run(toy, "source", steps=4, every=2)
    init = f'init = "{source}/model.pt"'
    n = 2 if method == "target" else None
    runs = [run(toy, method, target, init=init, n=n) for target in ("target", "relabeled")]
    weights = [torch.load(r / "model.pt", weights_only=True)["model"] for r in runs]
    same = all(torch.equal(weights[0][k], weights[1][k]) for k in weights[0])
    logs = [[{k: v for k, v in json.loads(line).items() if k not in TIMING} for line in (r / "log.jsonl").read_text().splitlines()] for r in runs]
    assert p50(runs[0], "target_val") != p50(runs[1], "target_val")
    if method == "target":
        assert not same
    else:
        assert same and logs[0] == logs[1]
        if method != "none":
            assert not all(torch.equal(weights[0][k], torch.load(source / "model.pt", weights_only=True)["model"][k]) for k in weights[0])


def test_only_the_view_that_matches_the_camera_side_and_the_pixel_scale_transfers(toy):
    """The source camera sits on the other side of the eye and sees it 1.25 times larger. Trained through the
    view that flips and scales by 0.8, the source model reads the target's gaze. Without the flip it reads yaw
    reversed. Without the scale it reads the pupil's travel 1.25 times too long, so pitch comes out 0.8 times
    too small: about 0.2 x 12.5° = 2.5° at the median |pitch| of 12.5°."""
    errors = {}
    for view in ("right", "unflipped", "unscaled"):
        out = run(toy, "source", steps=240, every=60, score='["source:test", "target:test"]', view=view)
        errors[view] = p50(out)
        assert p50(out, "source_test", "all") < 6
    assert errors["right"] < 2
    assert errors["unflipped"] > 15
    assert errors["unscaled"] > max(2.0, 2 * errors["right"])
