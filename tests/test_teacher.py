import json

import numpy as np
import pytest
import torch

from near_gaze import gaze
from near_gaze.cache import CacheMeta, CacheWriter
from near_gaze.teacher import TeacherNet, ridge, train

torch.set_num_threads(4)

SIZE = 28
TINY = {"depth": 1, "embed_dim": 24, "num_heads": 2}
REAL_SUBJECTS = ("t0", "t1", "t2", "t3", "t4", "law", "canary")
RENDER_GROUPS = ("r0", "r1", "r2", "r3")
TIMING = {"images_per_s", "data_wait", "peak_vram_gib"}

CONFIG = """
name = "toy_{method}{tag}"
method = "{method}"
{extra}
backbone = "vit_small_patch14_dinov2"
pretrained = false
img_size = {size}
backbone_args = {{ depth = 1, embed_dim = 24, num_heads = 2 }}
synthetic = ["{synthetic}"]
synthetic_holdout = [1]
real = "{real}"
val_subjects = 1
split_seed = 0
train_mask = "label_ok"
eval_masks = ["label_ok", "static&label_ok"]
steps = 4
batch = 8
accumulate = 2
real_batch = 4
lr = 1e-3
head_lr = 1e-2
weight_decay = 0.05
ema_every = 1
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
        subjects=subjects, sessions=subjects, test_subjects=test, source="tests/test_teacher.py",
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
    root = tmp_path_factory.mktemp("teacher")
    write_cache(root / "synthetic", RENDER_GROUPS, eyes=1)
    write_cache(root / "real", REAL_SUBJECTS, eyes=2, test=("law", "canary"))
    write_cache(root / "relabeled", REAL_SUBJECTS, eyes=2, test=("law", "canary"), relabel=True)
    return root


def run(root, method, real, extra=""):
    tag = f"_{extra.split()[0]}" if extra else ""
    config = root / f"{method}{tag}_{real}.toml"
    config.write_text(
        CONFIG.format(method=method, tag=tag, extra=extra, size=SIZE, synthetic=root / "synthetic", real=root / real)
    )
    return train(config, seed=0, runs_dir=root / f"runs_{real}")


@pytest.mark.parametrize(
    "method, extra",
    [("probe", ""), ("synft", ""), ("distill", ""), ("distill", 'pseudo = "per_eye"'), ("supervised", "")],
)
def test_real_labels_reach_only_the_supervised_model(toy, method, extra):
    """Two real caches with the same images and different labels and masks. A label-free method must train
    the same weights and log the same steps on both. The validation scores differ, so the labels were read
    when scoring and not before."""
    runs = [run(toy, method, real, extra) for real in ("real", "relabeled")]
    weights = [torch.load(r / "model.pt", weights_only=True) for r in runs]
    same = weights[0].keys() == weights[1].keys() and all(
        torch.equal(weights[0][k][name], weights[1][k][name]) for k in weights[0] for name in weights[0][k]
    )
    logs = [[{k: v for k, v in json.loads(line).items() if k not in TIMING} for line in (r / "log.jsonl").read_text().splitlines()] for r in runs]
    scores = [json.loads((r / "val.json").read_text())["label_ok"]["both eyes"]["raw"]["frame_p50"] for r in runs]
    assert scores[0] != scores[1]
    if method == "supervised":
        assert not same
    else:
        assert same
        assert logs[0] == logs[1]


def test_a_mirrored_slot_reads_as_the_mirror_of_the_same_image_in_an_unmirrored_slot():
    torch.manual_seed(0)
    model = TeacherNet("vit_small_patch14_dinov2", SIZE, False, False, **TINY).eval()
    images = torch.rand(3, 1, SIZE, SIZE)
    with torch.no_grad():
        single = model(images, (False,))
        pair = model(torch.cat([images, images], 1), (False, True))
    assert pair.shape == (3, 2, 3)
    torch.testing.assert_close(pair.norm(dim=-1), torch.ones(3, 2))
    torch.testing.assert_close(pair[:, 0], single[:, 0])
    torch.testing.assert_close(pair[:, 1], gaze.mirror(single[:, 0]))


def test_ridge_recovers_a_linear_map_and_a_huge_penalty_leaves_the_mean():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(200, 5))
    w_true, b_true = rng.normal(size=(5, 3)), np.array([0.5, -1.0, 2.0])
    y = x @ w_true + b_true
    (w0, b0), (w1, b1) = ridge(x, y, [1e-9, 1e12])
    np.testing.assert_allclose(w0, w_true, atol=1e-6)
    np.testing.assert_allclose(b0, b_true, atol=1e-6)
    assert np.abs(w1).max() < 1e-6
    np.testing.assert_allclose(b1, y.mean(0), atol=1e-6)
