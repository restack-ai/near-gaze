import json

import numpy as np
import pytest
import torch

from near_gaze import gaze
from near_gaze.cache import CacheMeta, CacheWriter
from near_gaze.evaluate import breakdown, breakdown_run, evaluate_run, summary
from near_gaze.train import augment, train

SIZE = 32
MAX_ANGLE = np.deg2rad(25)
PIXELS_PER_RADIAN = 24.0
TRAIN_SIDE = ("t0", "t1", "t2", "t3", "t4")  # one of these is drawn for validation
LAW, CANARY = "law", "canary"
ALL_SUBJECTS = (*TRAIN_SIDE, LAW, CANARY)

# Other workers share the CPU. With all 24 threads a toy step took 10 s instead of 0.3 s.
torch.set_num_threads(4)


def render(yaw, pitch, rng, invert=False):
    """An unmirrored eye image: a bright pupil blob that moves right with yaw and up with pitch."""
    c = (SIZE - 1) / 2
    col = c + PIXELS_PER_RADIAN * yaw
    row = c - PIXELS_PER_RADIAN * pitch
    yy, xx = np.mgrid[:SIZE, :SIZE]
    img = 30 + 190 * np.exp(-((xx - col) ** 2 + (yy - row) ** 2) / (2 * 2.5**2)) + rng.normal(0, 4, (SIZE, SIZE))
    img = np.clip(img, 0, 255)
    return (255 - img if invert else img).astype(np.uint8)


def write_toy(
    path, mirrored=(False, True), leak=False, per_subject=240, subjects=ALL_SUBJECTS, flip_labels=False,
    test_subjects=(LAW, CANARY),
):
    """Slot 0 is the left eye. Slot 1, when there is one, is the right eye, stored left-right mirrored.

    The canary is a held-out subject with inverted contrast whose labels have the opposite yaw sign.
    A model that never trained on it cannot get its yaw right. With leak=True, the canary's rows are
    also written under a training subject's name, as a duplicated recording would be. flip_labels=True
    writes every label with the opposite yaw sign and leaves the images as they are. test_subjects=()
    writes a cache with no official test side, as RIT-Eyes has.
    """
    rng = np.random.default_rng(0)
    rows = [(s, s) for s in subjects] + ([(CANARY, TRAIN_SIDE[0])] if leak else [])
    n = per_subject * len(rows)
    meta = CacheMeta(
        dataset="toy", label_kind="rendered", height=SIZE, width=SIZE, mirrored=mirrored,
        subjects=subjects, sessions=subjects, test_subjects=tuple(s for s in test_subjects if s in subjects),
        source="tests/test_train.py",
    )
    writer = CacheWriter(path, meta, n)
    labels, subject = np.zeros((n, 3)), np.zeros(n, int)
    for k, (kind, name) in enumerate(rows):
        g = np.random.default_rng(ALL_SUBJECTS.index(kind)).uniform(-MAX_ANGLE, MAX_ANGLE, (per_subject, 2))
        for j, (yaw, pitch) in enumerate(g):
            i = k * per_subject + j
            invert = kind == CANARY
            writer.images[i, 0] = render(yaw, pitch, rng, invert)
            if len(mirrored) == 2:
                writer.images[i, 1] = render(yaw, pitch, rng, invert)[:, ::-1]
            label = gaze.from_yaw_pitch(np.array(yaw), np.array(pitch))
            labels[i] = gaze.mirror(label) if invert != flip_labels else label
            subject[i] = subjects.index(name)
    writer.finish(
        labels, subject=subject, session=subject, frame=np.arange(n),
        masks={"label_ok": np.ones(n, bool), "static": np.arange(n) % 4 == 0},
    )


EPOCHS = 6


def write_config(tmp_path, cache_path, extra=""):
    path = tmp_path / "toy.toml"
    path.write_text(
        f'name = "toy"\ncache = "{cache_path}"\ntrain_mask = "label_ok"\n'
        'eval_masks = ["all", "static"]\nval_subjects = 1\nsplit_seed = 0\n'
        f'epochs = {EPOCHS}\nbatch_size = 32\nlr = 3e-3\nweight_decay = 0.05\nworkers = 0\ndevice = "cpu"\n{extra}'
    )
    return path


def run_toy(tmp_path, **toy):
    cache_path = tmp_path / "cache"
    write_toy(cache_path, **toy)
    out = train(write_config(tmp_path, cache_path), seed=0, runs_dir=tmp_path / "runs")
    return out, json.loads((out / "metrics.json").read_text())


def medians(result):
    return result["test"]["all"]["subject_medians"]


# The claim the toy run must meet. Each sabotage below must break the half of it that it targets.
LAW_MAX, CANARY_MIN = 1.0, 5.0


@pytest.fixture(scope="module")
def toy_run(tmp_path_factory):
    return run_toy(tmp_path_factory.mktemp("toy"))


def test_held_out_error_is_near_zero_and_the_canary_was_never_trained_on(toy_run):
    _, result = toy_run
    assert set(result["split"]["test"]) == {LAW, CANARY}
    assert medians(result)[LAW] < LAW_MAX, medians(result)
    assert medians(result)[CANARY] > CANARY_MIN, medians(result)


def test_a_wrong_mirror_flag_breaks_the_held_out_error(tmp_path):
    _, result = run_toy(tmp_path, mirrored=(False, False))
    assert medians(result)[LAW] > LAW_MAX, medians(result)


def test_a_leaked_canary_is_learned(tmp_path):
    _, result = run_toy(tmp_path, leak=True)
    assert medians(result)[CANARY] < CANARY_MIN, medians(result)


def test_run_directory_holds_the_outputs_and_a_rerun_skips(toy_run):
    out, result = toy_run
    assert sorted(p.name for p in out.iterdir()) == ["best.pt", "config.toml", "log.jsonl", "metrics.json"]
    assert not out.with_name(out.name + ".tmp").exists()
    assert len((out / "log.jsonl").read_text().splitlines()) == EPOCHS
    assert result["seed"] == 0
    assert result["params"] > 11_000_000
    assert result["wall_clock_s"] > 0
    assert "peak_vram_bytes" in result
    before = (out / "metrics.json").stat().st_mtime_ns
    assert train(out / "config.toml", seed=0, runs_dir=out.parent.parent) == out
    assert (out / "metrics.json").stat().st_mtime_ns == before


def test_evaluating_the_saved_run_reproduces_its_test_metrics(toy_run):
    out, result = toy_run
    again = evaluate_run(out)
    for mask in ("all", "static"):
        assert again[mask]["frames"] == result["test"][mask]["frames"]
        assert again[mask]["E50U50"] == pytest.approx(result["test"][mask]["E50U50"], abs=1e-6)


def test_summary_reports_mean_and_sample_sd_over_seeds(toy_run, tmp_path):
    _, result = toy_run
    for seed, p50 in ((0, 1.0), (1, 3.0)):
        run = json.loads(json.dumps(result)) | {"seed": seed}
        run["test"]["all"]["frame_p50"] = p50
        (tmp_path / f"seed{seed}").mkdir()
        (tmp_path / f"seed{seed}" / "metrics.json").write_text(json.dumps(run))
    table = summary(tmp_path)
    assert "Seeds: 0, 1." in table
    row = next(line for line in table.splitlines() if line.startswith("| frame_p50 |"))
    assert row.split("|")[2].strip() == "2.00 ± 1.41"  # mean of 1 and 3, sd sqrt(2) with ddof=1


def run_synthetic_to_real(tmp_path, flip_eval_labels=False):
    """Trains on a single-eye cache of training subjects only, as on RIT-Eyes, and tests on both eyes of
    the held-out subjects of another cache, as on VRGaze."""
    write_toy(tmp_path / "train", mirrored=(False,), subjects=TRAIN_SIDE)
    write_toy(tmp_path / "eval", flip_labels=flip_eval_labels)
    config = write_config(tmp_path, tmp_path / "train", f'eval_cache = "{tmp_path / "eval"}"\n')
    out = train(config, seed=0, runs_dir=tmp_path / "runs")
    return out, json.loads((out / "metrics.json").read_text())


@pytest.fixture(scope="module")
def synthetic_run(tmp_path_factory):
    return run_synthetic_to_real(tmp_path_factory.mktemp("synthetic"))


def test_a_single_eye_model_from_one_cache_is_tested_on_both_eyes_of_another(synthetic_run):
    out, result = synthetic_run
    assert result["split"]["test"] == [LAW, CANARY]
    assert result["rows"]["test"] == 2 * 240
    assert result["eval_dataset"] == "toy"
    assert medians(result)[LAW] < LAW_MAX, medians(result)
    assert medians(result)[CANARY] > CANARY_MIN, medians(result)
    assert evaluate_run(out)["all"]["E50U50"] == pytest.approx(result["test"]["all"]["E50U50"], abs=1e-6)


def test_eval_labels_reach_neither_the_optimizer_nor_the_epoch_choice(synthetic_run, tmp_path):
    # Two runs that differ only in the eval cache's labels must train the same weights and keep the same epoch.
    out, result = synthetic_run
    flipped_out, flipped = run_synthetic_to_real(tmp_path, flip_eval_labels=True)
    fields = ("epoch", "train_loss", "val_p50")
    logs = [
        [{k: json.loads(line)[k] for k in fields} for line in (o / "log.jsonl").read_text().splitlines()]
        for o in (out, flipped_out)
    ]
    assert logs[0] == logs[1]
    assert flipped["best_epoch"] == result["best_epoch"]
    weights = [torch.load(o / "best.pt", weights_only=True)["model"] for o in (out, flipped_out)]
    for name, w in weights[0].items():
        assert torch.equal(w, weights[1][name]), name
    # The test side does read the eval labels: with yaw flipped, the subject that follows the rule is wrong.
    assert medians(flipped)[LAW] > CANARY_MIN, medians(flipped)


def test_a_diagnostic_reports_on_named_subjects_and_never_on_test_subjects(synthetic_run):
    out, _ = synthetic_run
    assert set(evaluate_run(out, subjects=["t0", "t1"])["all"]["subject_medians"]) == {"t0", "t1"}
    with pytest.raises(ValueError):
        evaluate_run(out, subjects=["t0", LAW])


def test_breakdown_reports_both_eyes_as_the_run_does_and_each_eye_apart(synthetic_run):
    out, result = synthetic_run
    views = breakdown_run(out)["masks"]["all"]
    assert list(views) == ["both eyes", "slot 0", "slot 1"]
    both = views["both eyes"]["raw"]
    assert both["frames"] == result["test"]["all"]["frames"]
    assert both["E50U50"] == pytest.approx(result["test"]["all"]["E50U50"], abs=1e-4)
    for view in views.values():
        assert view["minus_global"]["frames"] == view["minus_subject"]["frames"] == both["frames"]
    assert "| both eyes, subject offsets removed |" in breakdown(out.parent)


def test_a_run_holds_out_named_subjects_of_its_own_cache_and_can_keep_its_last_epoch(tmp_path):
    # As on RIT-Eyes, the cache has no official test side, so the config names the subjects to test on.
    # 48 rows of each of the 5 training subjects, repeated to 960 images per epoch.
    write_toy(tmp_path / "cache", test_subjects=())
    extra = f'eval_subjects = ["{LAW}", "{CANARY}"]\nkeep = "last"\nframes_per_subject = 48\nepoch_rows = 960\n'
    config = write_config(tmp_path, tmp_path / "cache", extra)
    config.write_text(config.read_text().replace("val_subjects = 1", "val_subjects = 0"))
    out = train(config, seed=0, runs_dir=tmp_path / "runs")
    result = json.loads((out / "metrics.json").read_text())
    assert result["split"] == {"train": list(TRAIN_SIDE), "val": [], "test": [LAW, CANARY]}
    assert result["rows"]["train"] == 5 * 48
    assert result["best_epoch"] == EPOCHS - 1
    log = [json.loads(line) for line in (out / "log.jsonl").read_text().splitlines()]
    assert [r["val_p50"] for r in log] == [None] * EPOCHS
    assert [round(r["pairs_per_s"] * r["train_s"]) for r in log] == [960] * EPOCHS
    assert medians(result)[LAW] < LAW_MAX, medians(result)
    assert medians(result)[CANARY] > CANARY_MIN, medians(result)


def test_keeping_the_best_epoch_needs_validation_subjects(tmp_path):
    write_toy(tmp_path / "cache", per_subject=8)
    config = write_config(tmp_path, tmp_path / "cache")
    config.write_text(config.read_text().replace("val_subjects = 1", "val_subjects = 0"))
    with pytest.raises(ValueError):
        train(config, seed=0, runs_dir=tmp_path / "runs")
    assert not (tmp_path / "runs" / "toy" / "seed0").exists()


def test_augment_with_identity_parameters_returns_the_input_and_blur_keeps_the_light():
    torch.manual_seed(0)
    x = torch.rand(2, 2, 16, 16)
    torch.testing.assert_close(augment(x, gamma=(1, 1), scale=(1, 1)), x)
    point = torch.zeros(1, 1, 16, 16)
    point[0, 0, 8, 8] = 1.0
    blurred = augment(point, gamma=(1, 1), scale=(1, 1), blur=1.5)
    assert blurred.sum().item() == pytest.approx(1.0, abs=1e-5)
    assert blurred[0, 0, 8, 8] < 1.0 and blurred[0, 0, 8, 9] > 0.0
