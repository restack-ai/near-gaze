import json
import tomllib
from pathlib import Path

import numpy as np
import pytest
import torch

from near_gaze import gaze
from near_gaze.cache import CacheMeta, CacheWriter
from near_gaze.student import BIN_DEG, BIN_RANGE, BINS, MAX_PARAMS, StudentNet, build, cache_teacher, calibrate, student_params, train
from near_gaze.teacher import train as train_teacher

torch.set_num_threads(4)

SIZE = 28
REAL_SUBJECTS = ("t0", "t1", "t2", "t3", "t4", "law", "canary")
RENDER_GROUPS = ("r0", "r1", "r2", "r3")
TIMING = {"pairs_per_s", "data_wait", "peak_vram_gib"}

TEACHER = """
name = "toy_teacher"
method = "{method}"
backbone = "vit_small_patch14_dinov2"
pretrained = false
img_size = {size}
backbone_args = {{ depth = 1, embed_dim = 24, num_heads = 2 }}
synthetic = ["{root}/synthetic"]
synthetic_holdout = [1]
real = "{real}"
val_subjects = 1
split_seed = 0
train_mask = "label_ok"
eval_masks = ["label_ok", "static&label_ok"]
steps = 3
batch = 8
accumulate = 1
real_batch = 4
lr = 1e-3
head_lr = 1e-2
weight_decay = 0.05
ema_every = 1
log_every = 2
workers = 0
device = "cpu"
"""

STUDENT = """
name = "toy_student_{tag}"
arch = "resnet18_quarter"
head = "{head}"
img_size = 32
real = "{real}"
val_subjects = 1
split_seed = 0
train_mask = "label_ok"
eval_masks = ["label_ok", "static&label_ok"]
{extra}
steps = 4
batch = 8
lr = 1e-3
weight_decay = 0.05
log_every = 2
workers = 0
device = "cpu"
"""


def render(yaw, pitch, rng):
    """An unmirrored eye image: a bright pupil blob that moves right with yaw and up with pitch."""
    c = (SIZE - 1) / 2
    yy, xx = np.mgrid[:SIZE, :SIZE]
    blob = np.exp(-((xx - c - 20 * yaw) ** 2 + (yy - c + 20 * pitch) ** 2) / (2 * 2.5**2))
    return np.clip(30 + 190 * blob + rng.normal(0, 4, (SIZE, SIZE)), 0, 255).astype(np.uint8)


def write_cache(path, subjects, eyes, test=(), relabel=False, per_subject=24):
    """Slot 1, when there is one, holds the right eye mirrored. relabel=True keeps every image and changes
    every label and every mask, as a second annotation of the same recordings would."""
    rng = np.random.default_rng(0)
    n = per_subject * len(subjects)
    meta = CacheMeta(
        dataset="toy", label_kind="target", height=SIZE, width=SIZE, mirrored=(False, True)[:eyes],
        subjects=subjects, sessions=subjects, test_subjects=test, source="tests/test_student.py",
    )
    writer = CacheWriter(path, meta, n)
    angles = rng.uniform(-np.deg2rad(25), np.deg2rad(25), (n, 2))
    for i, (yaw, pitch) in enumerate(angles):
        writer.images[i, 0] = render(yaw, pitch, rng)
        if eyes == 2:
            writer.images[i, 1] = render(yaw, pitch, rng)[:, ::-1]
    labels = gaze.from_yaw_pitch(angles[:, 0], angles[:, 1])
    ok, static = np.arange(n) % 3 != 0, np.arange(n) % 2 == 0
    if relabel:
        labels, ok, static = gaze.mirror(rng.permutation(labels)), np.arange(n) % 3 != 1, ~static
    subject = np.repeat(np.arange(len(subjects)), per_subject)
    writer.finish(labels, subject=subject, session=subject, frame=np.arange(n), masks={"label_ok": ok, "static": static})


@pytest.fixture(scope="module")
def toy(tmp_path_factory):
    """Per real cache: a toy label-free teacher trained on its frames, and that teacher's cached outputs."""
    root = tmp_path_factory.mktemp("student")
    write_cache(root / "synthetic", RENDER_GROUPS, eyes=1)
    write_cache(root / "real", REAL_SUBJECTS, eyes=2, test=("law", "canary"))
    write_cache(root / "relabeled", REAL_SUBJECTS, eyes=2, test=("law", "canary"), relabel=True)
    for real in ("real", "relabeled"):
        runs = root / f"runs_{real}"
        config = root / f"teacher_{real}.toml"
        config.write_text(TEACHER.format(method="distill", size=SIZE, root=root, real=root / real))
        cache_teacher(train_teacher(config, seed=0, runs_dir=runs).parent, 0, runs, workers=0)
    return root


def student(root, real, tag, head="direct", extra=""):
    config = root / f"student_{tag}_{real}.toml"
    config.write_text(STUDENT.format(tag=tag, head=head, real=root / real, extra=extra))
    return train(config, seed=0, runs_dir=root / f"runs_{real}")


def teacher_extra(root, real, weight=0.0):
    return f'targets = "teacher"\nteacher = "{root / f"runs_{real}" / "toy_teacher"}"\nlabel_free = true\nfeature_weight = {weight}'


def logs(run):
    return [{k: v for k, v in json.loads(line).items() if k not in TIMING} for line in (run / "log.jsonl").read_text().splitlines()]


def weights(run):
    return torch.load(run / "model.pt", weights_only=True)["model"]


def val_p50(run):
    return json.loads((run / "val.json").read_text())["scores"]["label_ok"]["both eyes"]["raw"]["frame_p50"]


@pytest.mark.parametrize("head, weight", [("direct", 0.0), ("bins", 0.0), ("direct", 0.5)])
def test_the_label_free_chain_trains_the_same_student_whatever_the_real_labels(toy, head, weight):
    """Two real caches hold the same images with different labels and masks. A label-free teacher trains on
    each, its outputs are cached, and a student trains on them. The students must match in every weight and
    every logged step. Their validation scores differ, so scoring reads the labels and training does not."""
    tag = f"teacher_{head}_{weight}"
    runs = [student(toy, real, tag, head, teacher_extra(toy, real, weight)) for real in ("real", "relabeled")]
    a, b = map(weights, runs)
    assert a.keys() == b.keys()
    assert all(torch.equal(a[k], b[k]) for k in a)
    assert logs(runs[0]) == logs(runs[1])
    assert val_p50(runs[0]) != val_p50(runs[1])


def test_a_student_of_real_labels_sees_the_labels(toy):
    runs = [student(toy, real, "labels", extra='targets = "labels"') for real in ("real", "relabeled")]
    a, b = map(weights, runs)
    assert not all(torch.equal(a[k], b[k]) for k in a)


def test_label_free_refuses_real_labels_and_a_teacher_that_read_them(toy, tmp_path):
    with pytest.raises(ValueError):
        student(toy, "real", "refused_labels", extra='targets = "labels"\nlabel_free = true')
    supervised = tmp_path / "supervised_teacher"
    (supervised / "seed0").mkdir(parents=True)
    (supervised / "seed0" / "config.toml").write_text('method = "supervised"\n')
    with pytest.raises(ValueError):
        student(toy, "real", "refused_teacher", extra=f'targets = "teacher"\nteacher = "{supervised}"\nlabel_free = true')


def test_cached_teacher_outputs_sit_on_the_rows_they_came_from(toy):
    """The teacher's own validation predictions, written by near_gaze.teacher, equal the cached outputs at the
    validation label_ok rows of the cache."""
    from near_gaze.cache import open_cache
    from near_gaze.splits import select_rows, split_subjects

    run = toy / "runs_real" / "toy_teacher" / "seed0"
    real = open_cache(toy / "real")
    rows = select_rows(real, split_subjects(real.meta, 1, 0).val, "label_ok")
    cached = np.load(toy / "runs_real" / "student_targets" / "toy_teacher" / "seed0" / "pred.npy")
    np.testing.assert_allclose(cached[rows], np.load(run / "pred_val.npy"), atol=1e-5)
    assert len(cached) == len(real.images)


@pytest.mark.parametrize("head", ["direct", "bins"])
def test_a_mirrored_slot_reads_as_the_mirror_of_the_same_image_in_an_unmirrored_slot(head):
    torch.manual_seed(0)
    model = StudentNet("resnet18_quarter", head, 32).eval()
    images = torch.rand(3, 1, 32, 32)
    with torch.no_grad():
        single = model(images, (False,))
        pair = model(torch.cat([images, images], 1), (False, True))
    assert pair.shape == (3, 2, 3)
    torch.testing.assert_close(pair.norm(dim=-1), torch.ones(3, 2))
    torch.testing.assert_close(pair[:, 0], single[:, 0])
    torch.testing.assert_close(pair[:, 1], gaze.mirror(single[:, 0]), atol=1e-5, rtol=1e-5)


@pytest.mark.parametrize("arch", ["resnet18_quarter", "mnasnet_small"])
@pytest.mark.parametrize("head", ["direct", "bins"])
def test_an_untrained_student_looks_straight_ahead_whatever_the_image(arch, head):
    """Every gaze label in the head frame points forward. A head that starts pointing backward can stall on the
    L1 plateau near 2, so the untrained student must start at +z."""
    torch.manual_seed(0)
    model = StudentNet(arch, head, 64).train()
    with torch.no_grad():
        out = model(torch.rand(4, 2, 64, 64), (False, True))
    torch.testing.assert_close(out, torch.tensor([0.0, 0.0, 1.0]).expand(4, 2, 3), atol=1e-4, rtol=0)


def test_the_bins_head_reads_3_degree_bins_and_its_loss_vanishes_on_its_own_answer():
    assert (BINS, BIN_DEG, BIN_RANGE) == (28, 3.0, 42.0)
    model = StudentNet("resnet18_quarter", "bins", 32)
    yaw_bin, pitch_bin = 15, 13  # centres +4.5 and -1.5 degrees
    raw = torch.full((2, 2 * BINS), -60.0)
    raw[:, yaw_bin] = raw[:, BINS + pitch_bin] = 60.0
    out = model.gaze(raw, (False, True))
    expected = gaze.from_yaw_pitch(torch.tensor(np.deg2rad(4.5)), torch.tensor(np.deg2rad(-1.5))).float()
    torch.testing.assert_close(out[0, 0], expected, atol=1e-5, rtol=0)
    torch.testing.assert_close(out[0, 1], gaze.mirror(expected), atol=1e-5, rtol=0)
    assert model.loss(raw, out.detach(), (False, True)) < 1e-3
    away = gaze.from_yaw_pitch(torch.tensor(np.deg2rad(20.0)), torch.tensor(0.0)).float().expand(1, 2, 3)
    assert model.loss(raw, away, (False, True)) > 1.0


def test_nine_frames_per_subject_undo_any_affine_distortion_of_yaw_and_pitch():
    rng = np.random.default_rng(0)
    n, subjects = 600, np.repeat(np.arange(3), 200)
    true = rng.uniform(-20, 20, (n, 2))
    pred = np.empty_like(true)
    for s in range(3):
        a, b = rng.uniform(0.3, 1.2, (2, 2)), rng.uniform(-8, 8, 2)
        pred[subjects == s] = true[subjects == s] @ a.T + b
    vec = lambda yp: gaze.from_yaw_pitch(*np.radians(yp).T)  # noqa: E731
    per_eye = np.stack([vec(pred), vec(pred)], 1)
    raw = np.median(gaze.angular_error_deg(vec(pred), vec(true)))
    fixed = calibrate(per_eye, vec(true), subjects, draws=3)
    assert raw > 2.0
    assert fixed["frame_p50"] < 1e-3


def test_every_student_config_has_at_most_1m_parameters_at_inference():
    configs = sorted(Path(__file__).parents[1].glob("configs/student_*.toml"))
    assert configs
    for path in configs:
        config = tomllib.loads(path.read_text())
        assert student_params(build(config, feature_dim=768)) <= MAX_PARAMS, path.name
