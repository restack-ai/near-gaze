"""Phase 5 device transfer: a gaze model made on one device, applied to a device with another camera setup.

The source device is Project Aria Gen 1 (Nymeria: 240x320 per eye, labels from a Meta model) and the target is
VRGaze (200x200, an off-axis camera below each eye, labels from on-screen targets). Every image enters the model
in one common square frame, `frame` pixels a side. A device whose config table sets `view = true` passes
through the named view: an optional left-right flip, a scale, then a centred crop or zero pad to the frame.
A flip also flips each slot's `mirrored` flag, so the label meets the prediction in the head frame as before.

    uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_source.toml --seed 0
    uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_finetune.toml --seed 0 --n 5
    uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_pilot.toml --seed 0 --view f0833
    uv run --no-sync python -m near_gaze.transfer score runs/transfer_source/seed0 --item target:test
    uv run --no-sync python -m near_gaze.transfer table runs/transfer_source runs/transfer_adabn --item target:test
    uv run --no-sync python -m near_gaze.transfer curve runs/transfer_finetune runs/transfer_scratch --figure x.png

Config key `method`:
    source     supervised on the source labels; keeps the check with the lowest source validation median
    target     supervised on the target labels of `--n` training subjects, from `init` or from scratch; keeps the
               last step, so no subject outside the N picks the model
    none       `init` as it is
    adabn      `init` with its batch-norm statistics recomputed on unlabeled target images
    selftrain  `init` trained on source labels and unlabeled target images, with pseudo-labels from an EMA teacher
               and the annealed weight of near_gaze/teacher.py, then adabn. The teacher is kept.

`none`, `adabn`, and `selftrain` read no target label and no target mask before scoring.

Writes runs/<name>/[<view>/][n<N>/]seed<k>/ with config.toml, args.json, log.jsonl, model.pt, metrics.json, and
for each `score` item <device>_<side>.json and pred_<device>_<side>.npy (per-eye predictions of the rows of the
device's first eval mask). The run is built in seed<k>.tmp/ and renamed into place at the end.
"""

import argparse
import copy
import json
import math
import shutil
import time
import tomllib
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFont
from torch import nn
from torch.utils.data import DataLoader

from near_gaze import gaze, metrics
from near_gaze.cache import Cache, open_cache
from near_gaze.evaluate import _cell, autocast
from near_gaze.model import GazeNet, combine, parameter_count
from near_gaze.splits import ALL, Split, mask, select_rows, split_subjects
from near_gaze.teacher import EMA_MOMENTUM, WEAK, _batches, _breakdown, _schedule, _Steps, strong_augment
from near_gaze.train import AUGMENTATION, augment

CAL_FRAMES, CAL_DRAWS = 9, 20  # the 9-frame calibration of reports/phase3/teacher-adaptation.md
CAL_KINDS = ("none", "offset", "affine")
SUMMARY_KEYS = ("frame_p50", "frame_p75", "frame_p95", "E50U50", "E75U75", "E90U90")
LOG_ROWS = 8192  # validation rows a `target` run logs at each check. It keeps its last step whatever they say.
DIAG_ROWS = 2048  # unlabeled target rows of the label-free diagnostics
ADABN_PAIRS = 32768
EVAL_BATCH = 256
LABEL_FREE = ("none", "adabn", "selftrain")


def to_frame(x: torch.Tensor, mirrored: tuple[bool, ...], view: dict | None, frame: int):
    """x: float [B, eyes, H, W]. Returns the images in the common frame [B, eyes, frame, frame] and the slot flags.

    view: {"flip": bool, "scale": float}, or None for a device already in the frame.
    """
    if view is None:
        if x.shape[-2:] != (frame, frame):
            raise ValueError(f"images of {tuple(x.shape[-2:])} need a view to enter the {frame}x{frame} frame")
        return x, mirrored
    b, eyes, h, w = x.shape
    x = x.reshape(b * eyes, 1, h, w)
    if view["flip"]:
        x = x.flip(-1)
        mirrored = tuple(not m for m in mirrored)
    size = (round(h * view["scale"]), round(w * view["scale"]))
    if size != (h, w):
        x = F.interpolate(x, size=size, mode="bilinear", antialias=True, align_corners=False)
    dh, dw = frame - size[0], frame - size[1]
    x = F.pad(x, (dw // 2, dw - dw // 2, dh // 2, dh - dh // 2))  # negative padding crops
    return x.reshape(b, eyes, frame, frame), mirrored


@dataclass(frozen=True)
class Device:
    cache: Cache
    spec: dict  # the config table: cache, view, train_mask, eval_masks, val_subjects, split_seed, test_subjects
    view: dict | None
    frame: int

    def to_frame(self, images: torch.Tensor):
        """uint8 images [B, eyes, H, W] on the compute device -> (float images in the frame, slot flags)."""
        return to_frame(images.float() / 255, self.cache.meta.mirrored, self.view, self.frame)

    def split(self, n: int | None = None, seed: int = 0) -> Split:
        """The cache's own test subjects, or, when it names none, a draw of `test_subjects` seeded by split_seed.
        `val_subjects` validate. n keeps that many training subjects, nested across n for one seed."""
        meta, spec = self.cache.meta, self.spec
        test = None
        if not meta.test_subjects:
            rng = np.random.default_rng(spec["split_seed"])
            test = sorted(rng.choice(sorted(meta.subjects), spec["test_subjects"], replace=False).tolist())
        return split_subjects(meta, spec["val_subjects"], spec["split_seed"], test, n, seed)


def devices(config: dict) -> dict[str, Device]:
    view = config["views"][config["view"]] if "view" in config else None
    out = {}
    for name in ("source", "target"):
        if name in config:
            spec = config[name]
            out[name] = Device(open_cache(spec["cache"]), spec, view if spec.get("view") else None, config["frame"])
    return out


def _loader(sources, workers: int, device: torch.device):
    """Yields the items of teacher._Steps on the device: per source, its images, and its labels when labeled."""
    loader = DataLoader(_Steps(sources), batch_size=None, num_workers=workers, pin_memory=device.type == "cuda")
    for items in loader:
        yield [t.to(device, non_blocking=True) for t in items]


@torch.no_grad()
def predict(model: GazeNet, dev: Device, rows: np.ndarray, workers: int, device) -> np.ndarray:
    """Per-eye head-frame predictions [N, eyes, 3] as float64. Reads images only."""
    was_training = model.training
    model.eval()
    batches = [rows[i : i + EVAL_BATCH] for i in range(0, len(rows), EVAL_BATCH)]
    out = []
    for (images,) in _loader([(dev.cache, batches, False)], workers, device):
        x, m = dev.to_frame(images)
        with autocast(device):
            out.append(model(x, m).double().cpu())
    model.train(was_training)
    return torch.cat(out).numpy() if out else np.zeros((0, dev.cache.meta.eyes, 3))


def _binocular(per_eye: np.ndarray) -> np.ndarray:
    return combine(torch.from_numpy(per_eye)).numpy()


def _median_error(model, dev: Device, rows: np.ndarray, workers: int, device) -> float:
    pred = _binocular(predict(model, dev, rows, workers, device))
    return float(np.median(gaze.angular_error_deg(pred, dev.cache.gaze[rows].astype(np.float64))))


def _diagnostics(model, dev: Device, rows: np.ndarray, workers: int, device) -> dict:
    """Label-free: the mean and within-subject SD of predicted yaw and pitch, and the median angle between the eyes."""
    per_eye = predict(model, dev, rows, workers, device)
    yp = metrics.yaw_pitch_deg(_binocular(per_eye))
    _, k = np.unique(dev.cache.subject[rows], return_inverse=True)
    centred = yp - np.stack([yp[k == j].mean(0) for j in range(k.max() + 1)])[k]
    out = {"yaw_mean": float(yp[:, 0].mean()), "pitch_mean": float(yp[:, 1].mean())}
    out |= {"yaw_sd": float(centred[:, 0].std()), "pitch_sd": float(centred[:, 1].std())}
    if per_eye.shape[1] == 2:
        out["eye_angle_p50"] = float(np.median(gaze.angular_error_deg(per_eye[:, 0], per_eye[:, 1])))
    return out


@torch.no_grad()
def adapt_bn(model: GazeNet, dev: Device, rows: np.ndarray, pairs: int, batch: int, rng, workers: int, device) -> None:
    """AdaBN: every batch-norm layer's running mean and variance become the average over `pairs` unlabeled pairs."""
    norms = [m for m in model.modules() if isinstance(m, nn.BatchNorm2d)]
    for m in norms:
        m.reset_running_stats()
        m.momentum = None  # a cumulative average over the batches
    model.train()
    for (images,) in _loader([(dev.cache, _batches(rows, batch, max(1, pairs // batch), rng), False)], workers, device):
        x, m = dev.to_frame(images)
        with autocast(device):
            model(x, m)
    for m in norms:
        m.momentum = 0.1


class _Log:
    """Accumulates the loss terms, writes one line per check, and holds the best model when keep = 'best'."""

    def __init__(self, file, model, config: dict, steps: int, pairs_per_step: int, device, validate, keep: str):
        self.file, self.model, self.steps, self.pairs, self.device = file, model, steps, pairs_per_step, device
        self.every = config["eval_every"]
        self.validate, self.keep = validate, keep
        self.sums, self.n, self.wait, self.t = {}, 0, 0.0, time.perf_counter()
        self.train_s = 0.0
        self.best = {"val_p50": math.inf, "step": None}
        self.best_state = None

    def step(self, step: int, terms: dict, lr: float, wait: float) -> None:
        for k, v in terms.items():
            self.sums[k] = self.sums.get(k, 0.0) + v.detach()
        self.n += 1
        self.wait += wait
        if (step + 1) % self.every and step + 1 != self.steps:
            return
        if self.device.type == "cuda":
            torch.cuda.synchronize(self.device)
        dt = time.perf_counter() - self.t
        self.train_s += dt
        record = {"step": step + 1, "lr": lr} | {k: float(v) / self.n for k, v in self.sums.items()}
        record |= {"pairs_per_s": self.n * self.pairs / dt, "data_wait": self.wait / dt}
        t = time.perf_counter()
        record |= self.validate()
        record["val_s"] = time.perf_counter() - t
        if self.keep == "best" and record["val_p50"] < self.best["val_p50"]:
            self.best = {"val_p50": record["val_p50"], "step": step + 1}
            self.best_state = copy.deepcopy(self.model.state_dict())
        if self.device.type == "cuda":
            record["peak_vram_gib"] = torch.cuda.max_memory_allocated(self.device) / 2**30
        self.file.write(json.dumps(record) + "\n")
        self.file.flush()
        print(json.dumps(record), flush=True)
        self.sums, self.n, self.wait = {}, 0, 0.0
        self.t = time.perf_counter()


def _optimizer(model, config: dict, steps: int):
    opt = torch.optim.AdamW(model.parameters(), lr=config["lr"], weight_decay=config["weight_decay"])
    return opt, torch.optim.lr_scheduler.OneCycleLR(opt, config["lr"], total_steps=steps, pct_start=0.1)


def _supervised(model, dev: Device, rows: np.ndarray, config: dict, rng, device, log: _Log) -> None:
    steps, bs = config["steps"], config["batch_size"]
    aug = AUGMENTATION[config.get("augment", "weak")]
    opt, schedule = _optimizer(model, config, steps)
    model.train()
    waited = time.perf_counter()
    for step, (images, labels) in enumerate(_loader([(dev.cache, _batches(rows, bs, steps, rng), True)], config["workers"], device)):
        wait = time.perf_counter() - waited
        x, m = dev.to_frame(images)
        if aug:
            x = augment(x, **aug)
        with autocast(device):
            per_eye = model(x, m)
        loss = (per_eye - labels[:, None]).abs().sum(-1).mean()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        schedule.step()
        log.step(step, {"loss": loss}, schedule.get_last_lr()[0], wait)
        waited = time.perf_counter()


def _selftrain(model, teacher, src: Device, src_rows, tgt: Device, tgt_rows, config: dict, rng, device, log: _Log) -> None:
    """Half of each batch is labeled source pairs, half unlabeled target pairs. The loss moves from the source
    labels to the teacher's pseudo-labels on a cosine, as near_gaze.teacher does. The teacher stays in train
    mode, so its batch norm reads each target batch's own statistics."""
    steps, half = config["steps"], config["batch_size"] // 2
    opt, schedule = _optimizer(model, config, steps)
    sources = [(src.cache, _batches(src_rows, half, steps, rng), True), (tgt.cache, _batches(tgt_rows, half, steps, rng), False)]
    model.train()
    teacher.train()
    waited = time.perf_counter()
    for step, (xs, ys, xt) in enumerate(_loader(sources, config["workers"], device)):
        wait = time.perf_counter() - waited
        weight = _schedule(step, steps, 1.0, 0.0)
        xs, ms = src.to_frame(xs)
        xt, mt = tgt.to_frame(xt)
        with torch.no_grad(), autocast(device):
            pseudo = combine(teacher(augment(xt, **WEAK), mt))[:, None]
        with autocast(device):
            ps = model(strong_augment(xs), ms)
            pt = model(strong_augment(xt), mt)
        sup = (ps - ys[:, None]).abs().sum(-1).mean()
        pl = (pt - pseudo).abs().sum(-1).mean()
        loss = weight * sup + (1 - weight) * pl
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        schedule.step()
        if (step + 1) % config["ema_every"] == 0:
            momentum = _schedule(step, steps, *EMA_MOMENTUM)
            with torch.no_grad():
                for t, s in zip(teacher.parameters(), model.parameters()):
                    t.lerp_(s, 1 - momentum)
        log.step(step, {"sup": sup, "pseudo": pl, "weight": torch.tensor(weight)}, schedule.get_last_lr()[0], wait)
        waited = time.perf_counter()


def run_dir(runs_dir: Path, name: str, seed: int, n: int | None, view: str | None) -> Path:
    out = Path(runs_dir) / name
    if view:
        out = out / view
    if n is not None:
        out = out / f"n{n:02d}"
    return out / f"seed{seed}"


def train(config_path: Path, seed: int, n: int | None = None, view: str | None = None, runs_dir: Path = Path("runs")) -> Path:
    config = tomllib.loads(Path(config_path).read_text())
    if view:
        config["view"] = view
    out = run_dir(runs_dir, config["name"], seed, n, view)
    if (out / "metrics.json").is_file():
        print(f"{out} is finished, skipping")
        return out
    tmp = out.with_name(out.name + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    shutil.copyfile(config_path, tmp / "config.toml")
    (tmp / "args.json").write_text(json.dumps({"seed": seed, "n": n, "view": view}))

    start = time.perf_counter()
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    device = torch.device(config["device"])
    if device.type == "cuda":
        torch.backends.cudnn.benchmark = True
        torch.cuda.reset_peak_memory_stats(device)
    devs = devices(config)
    method, workers = config["method"], config["workers"]
    model = GazeNet().to(device, memory_format=torch.channels_last)
    init = config["init"].format(seed=seed, view=config.get("view")) if "init" in config else None
    if init:
        model.load_state_dict(torch.load(init, map_location=device, weights_only=True)["model"])
    facts = {"rows": {}}
    reported = model
    with open(tmp / "log.jsonl", "w") as file:
        if method in ("source", "target"):
            dev = devs[method]
            split = dev.split(n, seed)
            rows = select_rows(dev.cache, split.train, dev.spec["train_mask"])
            val_rows = select_rows(dev.cache, split.val, dev.spec["train_mask"])
            keep = "best" if method == "source" else "last"
            if keep == "last" and len(val_rows) > LOG_ROWS:
                val_rows = np.sort(np.random.default_rng(dev.spec["split_seed"]).choice(val_rows, LOG_ROWS, replace=False))
            log = _Log(file, model, config, config["steps"], config["batch_size"], device,
                       lambda: {"val_p50": _median_error(model, dev, val_rows, workers, device)}, keep)
            _supervised(model, dev, rows, config, rng, device, log)
            if keep == "best":
                model.load_state_dict(log.best_state)
            facts |= {"best": log.best, "train_s": log.train_s, "split": asdict(split)}
            facts["rows"] |= {"train": len(rows), "val_logged": len(val_rows)}
        elif method in LABEL_FREE:
            tgt = devs["target"]
            split = tgt.split(None, seed)
            unlabeled = select_rows(tgt.cache, split.train, ALL)  # no mask: every target mask comes from the labels
            diag_rows = np.sort(np.random.default_rng(tgt.spec["split_seed"]).choice(unlabeled, min(DIAG_ROWS, len(unlabeled)), replace=False))
            facts["diag_before"] = _diagnostics(model, tgt, diag_rows, workers, device)
            facts["rows"]["target_unlabeled"] = len(unlabeled)
            if method == "selftrain":
                src = devs["source"]
                src_rows = select_rows(src.cache, src.split(None, seed).train, src.spec["train_mask"])
                teacher = copy.deepcopy(model).requires_grad_(False)
                log = _Log(file, teacher, config, config["steps"], config["batch_size"], device,
                           lambda: _diagnostics(teacher, tgt, diag_rows, workers, device), "last")
                _selftrain(model, teacher, src, src_rows, tgt, unlabeled, config, rng, device, log)
                reported = teacher
                facts |= {"train_s": log.train_s}
                facts["rows"]["source_train"] = len(src_rows)
            if method in ("adabn", "selftrain"):
                adapt_bn(reported, tgt, unlabeled, config.get("adabn_pairs", ADABN_PAIRS), config["batch_size"], rng, workers, device)
            facts["diag_after"] = _diagnostics(reported, tgt, diag_rows, workers, device)
            file.write(json.dumps({"diag_before": facts["diag_before"], "diag_after": facts["diag_after"]}) + "\n")
        else:
            raise ValueError(f"unknown method {method!r}")
    torch.save({"model": reported.state_dict()}, tmp / "model.pt")
    wall = time.perf_counter() - start
    result = {
        "name": config["name"], "method": method, "seed": seed, "n": n, "view": config.get("view"),
        "view_spec": config["views"][config["view"]] if "view" in config else None, "init": init,
        "params": parameter_count(reported), "steps": config.get("steps", 0), "batch_size": config.get("batch_size"),
        "lr": config.get("lr"),
        "peak_vram_bytes": torch.cuda.max_memory_allocated(device) if device.type == "cuda" else None,
        "wall_clock_s": wall, **facts,
    }
    (tmp / "metrics.json").write_text(json.dumps(result, indent=1))
    for item in config.get("score", []):
        score(tmp, item)
    result["wall_clock_with_scoring_s"] = time.perf_counter() - start
    (tmp / "metrics.json").write_text(json.dumps(result, indent=1))
    shutil.rmtree(out, ignore_errors=True)
    tmp.rename(out)
    return out


def _vectors(yaw_pitch_deg: np.ndarray) -> np.ndarray:
    yaw, pitch = np.radians(yaw_pitch_deg).T
    return gaze.from_yaw_pitch(yaw, pitch)


def calibrate(pred: np.ndarray, label: np.ndarray, subjects: np.ndarray, k: int = CAL_FRAMES, draws: int = CAL_DRAWS) -> dict:
    """Per-subject calibration on k labeled frames, scored on the subject's other frames, as Phase 3 defined it.

    pred, label: unit vectors [N, 3]. subjects: [N]. In each draw, k frames of each subject are picked at random.
    `offset` adds their mean yaw/pitch residual, `affine` maps predicted yaw and pitch to the labels by least
    squares on them (6 numbers per subject), and `none` scores the same frames uncorrected. Each statistic is
    the mean over the draws.
    """
    p, y = metrics.yaw_pitch_deg(pred), metrics.yaw_pitch_deg(label)
    stats = {kind: [] for kind in CAL_KINDS}
    for draw in range(draws):
        rng = np.random.default_rng(draw)
        fixed = {kind: p.copy() for kind in CAL_KINDS}
        scored = np.ones(len(p), bool)
        for s in np.unique(subjects):
            idx = np.flatnonzero(subjects == s)
            cal = rng.choice(idx, k, replace=False)
            scored[cal] = False
            fixed["offset"][idx] = p[idx] + (y[cal] - p[cal]).mean(0)
            coef = np.linalg.lstsq(np.c_[p[cal], np.ones(k)], y[cal], rcond=None)[0]
            fixed["affine"][idx] = np.c_[p[idx], np.ones(len(idx))] @ coef
        for kind in CAL_KINDS:
            err = gaze.angular_error_deg(_vectors(fixed[kind][scored]), label[scored])
            stats[kind].append(metrics.summary(err, subjects[scored]))
    return {kind: {m: float(np.mean([s[m] for s in v])) for m in SUMMARY_KEYS} for kind, v in stats.items()}


def score(run_dir: Path, item: str) -> dict:
    """Scores a run's model on one side of one device, `item` = '<source|target>:<val|test>'. Writes
    pred_<device>_<side>.npy and <device>_<side>.json."""
    run_dir = Path(run_dir)
    which, side = item.split(":")
    config = tomllib.loads((run_dir / "config.toml").read_text())
    args = json.loads((run_dir / "args.json").read_text())
    if args["view"]:
        config["view"] = args["view"]
    dev = devices(config)[which]
    device = torch.device(config["device"])
    model = GazeNet().to(device, memory_format=torch.channels_last)
    model.load_state_dict(torch.load(run_dir / "model.pt", map_location=device, weights_only=True)["model"])
    rows = select_rows(dev.cache, getattr(dev.split(), side), dev.spec["eval_masks"][0])
    per_eye = predict(model, dev, rows, config["workers"], device)
    np.save(run_dir / f"pred_{which}_{side}.npy", per_eye.astype(np.float32))
    labels = dev.cache.gaze[rows].astype(np.float64)
    names = np.asarray(dev.cache.meta.subjects)[dev.cache.subject[rows]]
    keep = {m: mask(dev.cache, m)[rows] for m in dev.spec["eval_masks"]}
    result = {
        "dataset": dev.cache.meta.dataset, "label_kind": dev.cache.meta.label_kind, "side": side,
        "subjects": sorted(set(names.tolist())),
        "masks": _breakdown(per_eye, labels, names, keep),
        "calibrated": calibrate(_binocular(per_eye), labels, names),
    }
    (run_dir / f"{which}_{side}.json").write_text(json.dumps(result, indent=1))
    return result


COLUMNS = {
    "frame p50": lambda r, m: r["masks"][m]["both eyes"]["raw"]["frame_p50"],
    "frame p75": lambda r, m: r["masks"][m]["both eyes"]["raw"]["frame_p75"],
    "frame p95": lambda r, m: r["masks"][m]["both eyes"]["raw"]["frame_p95"],
    "E50U50": lambda r, m: r["masks"][m]["both eyes"]["raw"]["E50U50"],
    "E75U75": lambda r, m: r["masks"][m]["both eyes"]["raw"]["E75U75"],
    "E90U90": lambda r, m: r["masks"][m]["both eyes"]["raw"]["E90U90"],
    "9-frame affine p50": lambda r, m: r["calibrated"]["affine"]["frame_p50"],
    "yaw gain": lambda r, m: r["masks"][m]["both eyes"]["offsets"]["map"][0][0],
    "pitch gain": lambda r, m: r["masks"][m]["both eyes"]["offsets"]["map"][1][1],
    "r yaw": lambda r, m: r["masks"][m]["both eyes"]["offsets"]["r"][0],
    "r pitch": lambda r, m: r["masks"][m]["both eyes"]["offsets"]["r"][1],
    "offset yaw": lambda r, m: r["masks"][m]["both eyes"]["offsets"]["global_deg"][0],
    "offset pitch": lambda r, m: r["masks"][m]["both eyes"]["offsets"]["global_deg"][1],
}


def _scored(experiment_dir: Path, item: str) -> list[tuple[dict, dict]]:
    """(metrics.json, <item>.json) of every finished seed directly under the directory."""
    name = item.replace(":", "_") + ".json"
    seeds = sorted(p.parent for p in Path(experiment_dir).glob(f"seed*/{name}") if (p.parent / "metrics.json").is_file())
    return [(json.loads((s / "metrics.json").read_text()), json.loads((s / name).read_text())) for s in seeds]


def table(experiment_dirs: list[Path], item: str, mask_name: str | None = None) -> str:
    """Markdown: the score columns as mean ± sample SD over finished seeds, then the run facts."""
    lines = ["| experiment | seeds | " + " | ".join(COLUMNS) + " |", "| --- | --- |" + " ---: |" * len(COLUMNS)]
    facts = ["| experiment | method | steps | pairs per step | peak VRAM GiB | wall clock min | train pairs/s |",
             "| --- | --- |" + " ---: |" * 5]
    for d in map(Path, experiment_dirs):
        runs = _scored(d, item)
        if not runs:
            continue
        m = mask_name or next(iter(runs[0][1]["masks"]))
        seeds = ", ".join(str(r["seed"]) for r, _ in runs)
        lines.append(f"| {d.name} | {seeds} | " + " | ".join(_cell([f(s, m) for _, s in runs]) for f in COLUMNS.values()) + " |")
        r = runs[0][0]
        vram = _cell([x["peak_vram_bytes"] / 2**30 for x, _ in runs]) if r["peak_vram_bytes"] else ""
        speed = [x["steps"] * x["batch_size"] / x["train_s"] for x, _ in runs if x.get("train_s")]
        facts.append(f"| {d.name} | {r['method']} | {r['steps']} | {r['batch_size'] or ''} | {vram} | "
                     f"{_cell([x['wall_clock_s'] / 60 for x, _ in runs])} | {_cell(speed) if speed else ''} |")
    return "\n".join(lines + [""] + facts)


def _fmt(values) -> str:
    v = np.asarray(values, float)
    return f"{v.mean():.2f}" if len(v) == 1 else f"{v.mean():.2f} ± {v.std(ddof=1):.2f}"


def curve_points(experiment_dir: Path, item: str, mask_name: str, key: str = "frame_p50") -> dict[int, dict[int, float]]:
    """{N: {seed: error}} from runs/<name>/n<N>/seed<k>."""
    out = {}
    for n_dir in sorted(Path(experiment_dir).glob("n[0-9]*")):
        runs = _scored(n_dir, item)
        if runs:
            out[int(n_dir.name[1:])] = {r["seed"]: s["masks"][mask_name]["both eyes"]["raw"][key] for r, s in runs}
    return out


def stops_helping(finetuned: dict[int, dict[int, float]], scratch: dict[int, dict[int, float]]):
    """The source helps at N when the fine-tuned error is below the scratch error on every seed that both have,
    each seed with the same draw of subjects. Returns ({N: helps}, N*): N* is the smallest N from which on the
    source helps at no N of the grid, or None when it still helps at the largest N."""
    helps = {}
    for n in sorted(set(finetuned) & set(scratch)):
        seeds = set(finetuned[n]) & set(scratch[n])
        helps[n] = bool(seeds) and all(finetuned[n][s] < scratch[n][s] for s in seeds)
    n_star = None
    for n in sorted(helps, reverse=True):
        if helps[n]:
            break
        n_star = n
    return helps, n_star


def curve(finetuned_dir: Path, scratch_dir: Path, item: str, mask_name: str, figure: Path | None = None,
          references: dict[str, float] | None = None) -> str:
    ft, sc = curve_points(finetuned_dir, item, mask_name), curve_points(scratch_dir, item, mask_name)
    helps, n_star = stops_helping(ft, sc)
    lines = [f"Frame p50 (°) on `{mask_name}`, {item}. Mean ± sample SD over seeds; each seed draws the same nested "
             "subjects for both columns.", "",
             f"| N | {Path(finetuned_dir).name} | {Path(scratch_dir).name} | scratch minus fine-tuned, paired | "
             "fine-tuned lower on every seed |", "| ---: | ---: | ---: | ---: | --- |"]
    for n in sorted(set(ft) | set(sc)):
        seeds = sorted(set(ft.get(n, {})) & set(sc.get(n, {})))
        gap = _fmt([sc[n][s] - ft[n][s] for s in seeds]) if seeds else ""
        cells = [_fmt(list(d[n].values())) if n in d else "" for d in (ft, sc)]
        lines.append(f"| {n} | {cells[0]} | {cells[1]} | {gap} | {'yes' if helps.get(n) else 'no'} |")
    lines += ["", f"N* (the source helps at no N from here on): {n_star if n_star is not None else 'none on this grid'}"]
    if figure:
        series = {Path(finetuned_dir).name: ft, Path(scratch_dir).name: sc}
        plot(series, references or {}, Path(figure), f"frame p50 (deg), {item}, {mask_name}")
    return "\n".join(lines)


COLORS = [(31, 119, 180), (214, 39, 40), (44, 160, 44), (148, 103, 189), (127, 127, 127), (255, 127, 14)]


def plot(series: dict[str, dict[int, dict[int, float]]], references: dict[str, float], path: Path, ylabel: str) -> None:
    """A PNG of error against N on a log axis: each series as mean ± SD over seeds, each reference as a dashed line."""
    width, height, left, right, top, bottom = 960, 560, 70, 300, 24, 56
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=15)
    ns = sorted({n for s in series.values() for n in s})
    values = [v for s in series.values() for per in s.values() for v in per.values()] + list(references.values())
    ymax = max(values) * 1.08
    lo, hi = math.log(ns[0]) - 0.15, math.log(ns[-1]) + 0.15

    def X(n):
        return left + (math.log(n) - lo) / (hi - lo) * (width - left - right)

    def Y(v):
        return height - bottom - v / ymax * (height - top - bottom)

    d.line([(left, top), (left, height - bottom), (width - right, height - bottom)], fill="black", width=1)
    step = next(s for s in (0.5, 1, 2, 5, 10, 20) if ymax / s <= 10)
    for k in range(int(ymax / step) + 1):
        y = Y(k * step)
        d.line([(left - 4, y), (width - right, y)], fill=(225, 225, 225))
        d.text((left - 8, y), f"{k * step:g}", fill="black", font=font, anchor="rm")
    for n in ns:
        d.line([(X(n), height - bottom), (X(n), height - bottom + 4)], fill="black")
        d.text((X(n), height - bottom + 8), str(n), fill="black", font=font, anchor="mt")
    d.text(((left + width - right) / 2, height - 18), "labeled target subjects N (log scale)", fill="black", font=font, anchor="mm")
    d.text((8, top - 8), ylabel, fill="black", font=font)
    legend_y = top + 10
    for i, (name, points) in enumerate(series.items()):
        color = COLORS[i % len(COLORS)]
        xy = []
        for n in sorted(points):
            v = np.array(list(points[n].values()))
            m, sd = v.mean(), (v.std(ddof=1) if len(v) > 1 else 0.0)
            x = X(n) + (i - (len(series) - 1) / 2) * 5
            d.line([(x, Y(m - sd)), (x, Y(m + sd))], fill=color, width=2)
            d.line([(x - 4, Y(m - sd)), (x + 4, Y(m - sd))], fill=color, width=2)
            d.line([(x - 4, Y(m + sd)), (x + 4, Y(m + sd))], fill=color, width=2)
            xy.append((x, Y(m)))
        d.line(xy, fill=color, width=3)
        for x, y in xy:
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=color)
        d.line([(width - right + 16, legend_y), (width - right + 46, legend_y)], fill=color, width=3)
        d.text((width - right + 54, legend_y), name, fill="black", font=font, anchor="lm")
        legend_y += 26
    for j, (name, v) in enumerate(references.items()):
        color = COLORS[(len(series) + j) % len(COLORS)]
        y = Y(v)
        for x in range(left, width - right, 14):
            d.line([(x, y), (min(x + 7, width - right), y)], fill=color, width=2)
        d.line([(width - right + 16, legend_y), (width - right + 23, legend_y)], fill=color, width=2)
        d.line([(width - right + 30, legend_y), (width - right + 37, legend_y)], fill=color, width=2)
        d.text((width - right + 54, legend_y), f"{name} ({v:.2f})", fill="black", font=font, anchor="lm")
        legend_y += 26
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=True)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("train")
    t.add_argument("--config", type=Path, required=True)
    t.add_argument("--seed", type=int, required=True)
    t.add_argument("--n", type=int, help="labeled training subjects of the trained device")
    t.add_argument("--view", help="a view of the config's [views] table, instead of its `view`")
    s = sub.add_parser("score")
    s.add_argument("run_dirs", type=Path, nargs="+")
    s.add_argument("--item", required=True, help="source:val, source:test, target:val, or target:test")
    tb = sub.add_parser("table")
    tb.add_argument("experiment_dirs", type=Path, nargs="+")
    tb.add_argument("--item", required=True)
    tb.add_argument("--mask")
    c = sub.add_parser("curve")
    c.add_argument("finetuned_dir", type=Path)
    c.add_argument("scratch_dir", type=Path)
    c.add_argument("--item", default="target:test")
    c.add_argument("--mask", default="label_ok")
    c.add_argument("--figure", type=Path)
    c.add_argument("--reference", action="append", default=[], help="name=value, a dashed line on the figure")
    args = parser.parse_args()
    if args.command == "train":
        train(args.config, args.seed, args.n, args.view)
    elif args.command == "score":
        for d in args.run_dirs:
            score(d, args.item)
            print(f"scored {d} on {args.item}", flush=True)
    elif args.command == "table":
        print(table(args.experiment_dirs, args.item, args.mask))
    else:
        refs = {k: float(v) for k, v in (r.rsplit("=", 1) for r in args.reference)}
        print(curve(args.finetuned_dir, args.scratch_dir, args.item, args.mask, args.figure, refs))


if __name__ == "__main__":
    main()
