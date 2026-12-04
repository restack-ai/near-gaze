"""Phase 4 student distillation: a CNN of at most 1M parameters, shared by both eyes, trained on the cached
outputs of a Phase 3 teacher or on real labels (DistillGaze, arXiv 2604.02509, section 3.3).

    uv run --no-sync python -m near_gaze.student cache-teacher runs/teacher_b_distill_pilot --seeds 0 1 2
    uv run --no-sync python -m near_gaze.student train --config configs/student_b_distill.toml --seed 0
    uv run --no-sync python -m near_gaze.student score runs/student_b_distill/seed0 --side test
    uv run --no-sync python -m near_gaze.student table runs/teacher_b_distill_pilot runs/student_b_distill --side test
    uv run --no-sync python -m near_gaze.student compare runs/teacher_b_distill_pilot runs/student_b_distill --side test
    uv run --no-sync python -m near_gaze.student cost --config configs/student_b_distill.toml

`cache-teacher` runs each seed of a teacher once over every pair of the teacher's real cache and writes, per
row, the teacher's per-eye prediction and per-eye features to runs/student_targets/<teacher>/seed<k>/. It
reads images only.

Config key `targets`:
    teacher   each eye learns the teacher's prediction for that eye, on every frame of the training subjects.
              Student seed k reads the targets of teacher seed k. `feature_weight` > 0 adds a regression of
              the teacher's standardized per-eye features through a projector that only training uses.
    labels    each eye learns the pair's real label, on the `train_mask` frames of the training subjects.

`label_free = true` refuses `targets = "labels"` and a teacher whose method reads real labels.

Config key `head`:
    direct    a unit 3-vector per eye and L1 on unit vectors, as near_gaze.model.GazeNet
    bins      yaw and pitch per eye in 3-degree bins over [-42, 42] degrees: cross-entropy on the target's bin
              plus L1 in degrees on the expected angle (research.md section 3.4)

Every run trains a fixed number of steps and keeps the last one, so no real label picks a model. `train` ends
by scoring the validation subjects. `score --side test` is a separate command.

Writes runs/<name>/seed<k>/ with config.toml, log.jsonl, model.pt, metrics.json, pred_val.npy, and val.json,
built in seed<k>.tmp/ and renamed into place at the end. pred_<side>.npy holds the per-eye predictions of the
side's label_ok rows, in the format of near_gaze.teacher, so `table` and `compare` read teachers and students
alike.
"""

import argparse
import json
import math
import shutil
import time
import tomllib
from pathlib import Path

import numpy as np
import timm
import torch
import torch.nn.functional as F
from timm.models.resnet import BasicBlock, ResNet
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torch.utils.flop_counter import FlopCounterMode

from near_gaze import gaze, metrics
from near_gaze.cache import Cache, open_cache
from near_gaze.evaluate import _cell, autocast
from near_gaze.model import combine
from near_gaze.splits import ALL, mask, select_rows, split_subjects
from near_gaze.teacher import _batches, _breakdown, _gpu_state, _per_eye
from near_gaze.teacher import build as build_teacher
from near_gaze.teacher import inference_params
from near_gaze.train import AUGMENTATION, augment

MAX_PARAMS = 1_000_000
BIN_DEG, BIN_RANGE = 3.0, 42.0  # 28 bins, as L2CS-Net on MPIIGaze; VRGaze labels stay within 24.8 degrees
BINS = int(2 * BIN_RANGE / BIN_DEG)
PROJECTOR_WIDTH = 512
LABELED_METHODS = ("supervised",)  # near_gaze.teacher methods that read real labels
FEATURE_STAT_ROWS = 16384
DIAG_PAIRS = 512
CACHE_PAIRS = 128
K_CALIBRATION, CALIBRATION_DRAWS = 9, 20  # as reports/phase3/teacher-adaptation.md defines the 9-frame calibration
SUCCESS_RATIO = 1.15  # research.md section 6: the student's median error within 15% of its teacher's


def backbone(arch: str) -> nn.Module:
    """A one-channel backbone that ends in a pooled feature vector."""
    if arch == "resnet18_quarter":
        return ResNet(BasicBlock, [2, 2, 2, 2], num_classes=0, in_chans=1, channels=(16, 32, 64, 128), stem_width=16)
    return timm.create_model(arch, pretrained=False, num_classes=0, in_chans=1)


class StudentNet(nn.Module):
    """One backbone shared by every eye slot and a per-eye head. Called like GazeNet: images [B, eyes, H, W] in
    [0, 1] give unit gaze vectors [B, eyes, 3] in the head frame, a mirrored slot mapped back through gaze.mirror."""

    def __init__(self, arch: str, head: str, img_size: int, feature_dim: int = 0):
        super().__init__()
        if head not in ("direct", "bins"):
            raise ValueError(f"head must be 'direct' or 'bins', got {head!r}")
        self.head_kind, self.img_size = head, img_size
        self.backbone = backbone(arch)
        with torch.no_grad():
            width = self.backbone.eval()(torch.zeros(2, 1, 64, 64)).shape[-1]
        self.backbone.train()
        self.head = nn.Linear(width, 3 if head == "direct" else 2 * BINS)
        # Start straight ahead: uniform bins have an expected angle of 0. A direct head that starts pointing
        # backward sits on the plateau of L1 between unit vectors near 2, and MnasNet-small trained 4,000 steps
        # there without leaving it.
        nn.init.zeros_(self.head.weight)
        nn.init.zeros_(self.head.bias)
        if head == "direct":
            with torch.no_grad():
                self.head.bias[2] = 1.0
        self.register_buffer("centers", -BIN_RANGE + BIN_DEG * (torch.arange(BINS) + 0.5), persistent=False)
        self.projector = None
        if feature_dim:
            self.projector = nn.Sequential(nn.Linear(width, PROJECTOR_WIDTH), nn.GELU(), nn.Linear(PROJECTOR_WIDTH, feature_dim))

    def features(self, images: torch.Tensor) -> torch.Tensor:
        """[B, eyes, H, W] -> [B * eyes, width]. Each image is standardized, as GazeNet does."""
        b, eyes, h, w = images.shape
        x = images.reshape(b * eyes, 1, h, w)
        if (h, w) != (self.img_size, self.img_size):
            x = F.interpolate(x, size=self.img_size, mode="area")
        x = (x - x.mean((2, 3), keepdim=True)) / (x.std((2, 3), keepdim=True) + 1e-3)
        return self.backbone(x.contiguous(memory_format=torch.channels_last))

    def _angles(self, raw: torch.Tensor, eyes: int) -> torch.Tensor:
        """The bins head's expected yaw and pitch in degrees, in each slot's own image frame: [B, eyes, 2]."""
        logits = raw.float().reshape(-1, eyes, 2, BINS)
        return (logits.softmax(-1) * self.centers).sum(-1)

    def gaze(self, raw: torch.Tensor, mirrored: tuple[bool, ...]) -> torch.Tensor:
        eyes = len(mirrored)
        if self.head_kind == "direct":
            v = F.normalize(raw.float().reshape(-1, eyes, 3), dim=-1)
        else:
            a = torch.deg2rad(self._angles(raw, eyes))
            v = gaze.from_yaw_pitch(a[..., 0], a[..., 1])
        flip = torch.tensor(mirrored, device=v.device)[:, None]
        return torch.where(flip, gaze.mirror(v), v)

    def forward(self, images: torch.Tensor, mirrored: tuple[bool, ...]) -> torch.Tensor:
        return self.gaze(self.head(self.features(images)), mirrored)

    def loss(self, raw: torch.Tensor, target: torch.Tensor, mirrored: tuple[bool, ...]) -> torch.Tensor:
        """raw: head output [B * eyes, k]. target: unit vectors [B, eyes, 3] in the head frame."""
        if self.head_kind == "direct":
            return (self.gaze(raw, mirrored) - target).abs().sum(-1).mean()
        eyes = len(mirrored)
        flip = torch.tensor(mirrored, device=target.device)[:, None]
        own = torch.where(flip, gaze.mirror(target), target)
        angles = torch.rad2deg(torch.stack(gaze.to_yaw_pitch(own.float()), -1))
        bins = ((angles + BIN_RANGE) / BIN_DEG).floor().long().clamp(0, BINS - 1)
        ce = F.cross_entropy(raw.float().reshape(-1, BINS), bins.reshape(-1))
        return ce + (self._angles(raw, eyes) - angles).abs().mean()


def build(config: dict, feature_dim: int = 0) -> StudentNet:
    return StudentNet(config["arch"], config["head"], config["img_size"], feature_dim)


def student_params(model: StudentNet) -> int:
    """Parameters at inference: the projector only trains."""
    return sum(p.numel() for n, p in model.named_parameters() if not n.startswith("projector."))


# ---------------------------------------------------------------- the teacher's outputs, cached once


def targets_dir(teacher_dir: Path, seed: int, runs_dir: Path) -> Path:
    return Path(runs_dir) / "student_targets" / Path(teacher_dir).name / f"seed{seed}"


class _Rows(Dataset):
    def __init__(self, cache: Cache, batches: list[np.ndarray]):
        self.cache, self.batches = cache, batches

    def __len__(self):
        return len(self.batches)

    def __getitem__(self, i):
        return torch.from_numpy(self.cache.images[self.batches[i]])


@torch.no_grad()
def cache_teacher(teacher_dir: Path, seed: int, runs_dir: Path = Path("runs"), workers: int = 4) -> Path:
    """Writes pred.npy float32 [N, eyes, 3] and feat.npy float16 [N, eyes, D], one row per row of the teacher's
    real cache, and info.json. Reads the cache's images and nothing else."""
    run = Path(teacher_dir) / f"seed{seed}"
    out = targets_dir(teacher_dir, seed, runs_dir)
    if (out / "info.json").is_file():
        print(f"{out} is finished, skipping")
        return out
    tmp = out.with_name(out.name + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    config = tomllib.loads((run / "config.toml").read_text())
    device = torch.device(config["device"])
    real = open_cache(config["real"])
    model = build_teacher(config, pretrained=False).to(device).eval()
    model.load_state_dict(torch.load(run / "model.pt", map_location=device, weights_only=True)["model"])
    n, eyes = len(real.images), real.meta.eyes
    width = 2 * model.backbone.embed_dim
    pred = np.lib.format.open_memmap(tmp / "pred.npy", mode="w+", dtype=np.float32, shape=(n, eyes, 3))
    feat = np.lib.format.open_memmap(tmp / "feat.npy", mode="w+", dtype=np.float16, shape=(n, eyes, width))
    batches = [np.arange(i, min(i + CACHE_PAIRS, n)) for i in range(0, n, CACHE_PAIRS)]
    loader = DataLoader(_Rows(real, batches), batch_size=None, num_workers=workers, pin_memory=device.type == "cuda")
    start = time.perf_counter()
    for rows, images in zip(batches, loader):
        with autocast(device):
            f = model.features(images.to(device, non_blocking=True).float() / 255)
            p = model.gaze(f, real.meta.mirrored)
        pred[rows] = p.float().cpu().numpy()
        feat[rows] = f.float().reshape(len(rows), eyes, width).cpu().numpy()
    pred.flush()
    feat.flush()
    del pred, feat
    info = {
        "teacher": str(run),
        "method": config["method"],
        "real": config["real"],
        "rows": n,
        "feature_dim": width,
        "wall_clock_s": time.perf_counter() - start,
        "peak_vram_bytes": torch.cuda.max_memory_allocated(device) if device.type == "cuda" else None,
    }
    (tmp / "info.json").write_text(json.dumps(info, indent=1))
    shutil.rmtree(out, ignore_errors=True)
    tmp.rename(out)
    return out


def _teacher_method(config: dict, seed: int) -> str:
    return tomllib.loads((Path(config["teacher"]) / f"seed{seed}" / "config.toml").read_text())["method"]


# ---------------------------------------------------------------- training


class _Steps(Dataset):
    """Item i: the images of the i-th batch of rows, then each target array at those rows."""

    def __init__(self, cache: Cache, batches: list[np.ndarray], targets: list[np.ndarray]):
        self.cache, self.batches, self.targets = cache, batches, targets

    def __len__(self):
        return len(self.batches)

    def __getitem__(self, i):
        rows = self.batches[i]
        return [torch.from_numpy(self.cache.images[rows])] + [torch.from_numpy(np.asarray(t[rows])) for t in self.targets]


def _agreement(per_eye: np.ndarray, teacher_per_eye: np.ndarray) -> dict:
    """The angle between the student's and the teacher's sample predictions, in degrees."""
    a = gaze.angular_error_deg(combine(torch.from_numpy(per_eye)).numpy(), combine(torch.from_numpy(teacher_per_eye)).numpy())
    return {"frames": len(a), "p50": float(np.median(a)), "p95": float(np.percentile(a, 95)), "mean": float(a.mean())}


def train(config_path: Path, seed: int, runs_dir: Path = Path("runs")) -> Path:
    config = tomllib.loads(Path(config_path).read_text())
    out = Path(runs_dir) / config["name"] / f"seed{seed}"
    if (out / "metrics.json").is_file():
        print(f"{out} is finished, skipping")
        return out
    from_teacher = config["targets"] == "teacher"
    if config.get("label_free"):
        if not from_teacher:
            raise ValueError("label_free = true needs targets = 'teacher'")
        if _teacher_method(config, seed) in LABELED_METHODS:
            raise ValueError(f"label_free = true, but the teacher {config['teacher']} read real labels")
    tmp = out.with_name(out.name + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    shutil.copyfile(config_path, tmp / "config.toml")

    start = time.perf_counter()
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    device = torch.device(config["device"])
    gpu_start = _gpu_state(device)
    if device.type == "cuda":
        torch.backends.cudnn.benchmark = True
        torch.cuda.reset_peak_memory_stats(device)
    real = open_cache(config["real"])
    split = split_subjects(real.meta, config["val_subjects"], config["split_seed"])
    weight = config.get("feature_weight", 0.0)
    val_rows = select_rows(real, split.val, ALL)
    diag_rows = np.sort(np.random.default_rng(config["split_seed"]).choice(val_rows, min(DIAG_PAIRS, len(val_rows)), replace=False))
    if from_teacher:
        tdir = targets_dir(config["teacher"], seed, runs_dir)
        info = json.loads((tdir / "info.json").read_text())
        if Path(info["real"]) != Path(config["real"]) or info["rows"] != len(real.images):
            raise ValueError(f"{tdir} holds targets for {info['real']}, not {config['real']}")
        pred = np.load(tdir / "pred.npy")
        targets = [pred]
        # No mask: every cache mask other than `all` is derived from the labels.
        rows = select_rows(real, split.train, ALL)
        if weight:
            feat = np.load(tdir / "feat.npy", mmap_mode="r")
            targets.append(feat)
            sample = np.sort(np.random.default_rng(seed).choice(rows, min(FEATURE_STAT_ROWS, len(rows)), replace=False))
            f = torch.from_numpy(np.asarray(feat[sample], np.float32)).reshape(-1, feat.shape[-1])
            mu, sd = f.mean(0).to(device), (f.std(0) + 1e-3).to(device)
    else:
        rows = select_rows(real, split.train, config["train_mask"])
        targets = [real.gaze]
    model = build(config, targets[1].shape[-1] if weight else 0).to(device, memory_format=torch.channels_last)
    params = student_params(model)
    if params > MAX_PARAMS:
        raise ValueError(f"{config['arch']} has {params:,} parameters at inference, over {MAX_PARAMS:,}")

    steps, batch = config["steps"], config["batch"]
    batches = _batches(rows, batch, steps, rng)
    opt = torch.optim.AdamW(model.parameters(), lr=config["lr"], weight_decay=config["weight_decay"])
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, config["lr"], total_steps=steps, pct_start=0.1)
    loader = DataLoader(_Steps(real, batches, targets), batch_size=None, num_workers=config["workers"], pin_memory=device.type == "cuda")
    aug = AUGMENTATION[config.get("augment", "weak")]
    mirrored = real.meta.mirrored
    sums, wait, train_s = {}, 0.0, 0.0
    log = open(tmp / "log.jsonl", "w")
    model.train()
    t0 = waited = last = time.perf_counter()
    for step, items in enumerate(loader):
        wait += time.perf_counter() - waited
        items = [t.to(device, non_blocking=True) for t in items]
        x = items[0].float() / 255
        if aug:
            x = augment(x, **aug)
        target = items[1].float()
        if target.dim() == 2:
            target = target[:, None].expand(-1, len(mirrored), -1)
        with autocast(device):
            f = model.features(x)
            raw = model.head(f)
            z = model.projector(f) if weight else None
        terms = {"gaze": model.loss(raw, target, mirrored)}
        loss = terms["gaze"]
        if weight:
            terms["feature"] = F.mse_loss(z.float(), (items[2].float().reshape(len(z), -1) - mu) / sd)
            loss = loss + weight * terms["feature"]
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        schedule.step()
        for k, v in terms.items():
            sums[k] = sums.get(k, 0.0) + v.detach()
        if (step + 1) % config["log_every"] == 0 or step + 1 == steps:
            if device.type == "cuda":
                torch.cuda.synchronize(device)
            now = time.perf_counter()
            n = (step + 1) % config["log_every"] or config["log_every"]
            train_s += now - last
            record = {"step": step + 1, "lr": schedule.get_last_lr()[0]}
            record |= {k: float(v) / n for k, v in sums.items()}
            record |= {"pairs_per_s": n * batch / (now - last), "data_wait": wait / (now - last)}
            record["peak_vram_gib"] = torch.cuda.max_memory_allocated(device) / 2**30 if device.type == "cuda" else None
            if from_teacher:
                model.eval()
                record["val_agreement_p50"] = _agreement(_per_eye(model, real, diag_rows, device).numpy(), pred[diag_rows])["p50"]
                model.train()
            record |= _gpu_state(device)
            log.write(json.dumps(record) + "\n")
            log.flush()
            print(json.dumps(record), flush=True)
            sums, wait = {}, 0.0
            last = waited = time.perf_counter()
        else:
            waited = time.perf_counter()
    log.close()
    torch.save({"model": model.state_dict()}, tmp / "model.pt")
    result = {
        "name": config["name"],
        "seed": seed,
        "targets": config["targets"],
        "teacher": config.get("teacher"),
        "label_free": bool(config.get("label_free")),
        "arch": config["arch"],
        "head": config["head"],
        "img_size": config["img_size"],
        "params": params,
        "steps": steps,
        "batch_pairs": batch,
        "accumulate": 1,
        "train_rows": len(rows),
        "peak_vram_bytes": torch.cuda.max_memory_allocated(device) if device.type == "cuda" else None,
        "train_s": train_s,
        "pairs_per_s": steps * batch / train_s,
        "wall_clock_s": time.perf_counter() - start,
        "gpu_start": gpu_start,
        "gpu_end": _gpu_state(device),
    }
    (tmp / "metrics.json").write_text(json.dumps(result, indent=1))
    score(tmp, "val", runs_dir)
    shutil.rmtree(out, ignore_errors=True)
    tmp.rename(out)
    return out


# ---------------------------------------------------------------- scoring


def _load(run_dir: Path, device) -> tuple[dict, StudentNet]:
    config = tomllib.loads((run_dir / "config.toml").read_text())
    model = build(config).to(device, memory_format=torch.channels_last)
    state = torch.load(run_dir / "model.pt", map_location=device, weights_only=True)["model"]
    model.load_state_dict({k: v for k, v in state.items() if not k.startswith("projector.")})
    return config, model.eval()


def score(run_dir: Path, side: str, runs_dir: Path = Path("runs")) -> dict:
    """Scores the student on the validation or test subjects. Writes pred_<side>.npy (per-eye predictions of
    the label_ok rows) and <side>.json: the breakdown of near_gaze.teacher per eval mask and, for a student of
    a teacher, its agreement with that teacher on every frame of the side and on the label_ok frames."""
    run_dir = Path(run_dir)
    seed = int(run_dir.name.removeprefix("seed").removesuffix(".tmp"))
    config = tomllib.loads((run_dir / "config.toml").read_text())
    device = torch.device(config["device"])
    _, model = _load(run_dir, device)
    real = open_cache(config["real"])
    split = split_subjects(real.meta, config["val_subjects"], config["split_seed"])
    rows = select_rows(real, {"val": split.val, "test": split.test}[side], ALL)
    per_eye = _per_eye(model, real, rows, device).numpy()
    keep = mask(real, "label_ok")[rows]
    np.save(run_dir / f"pred_{side}.npy", per_eye[keep].astype(np.float32))
    kept = rows[keep]
    subjects = np.asarray(real.meta.subjects)[real.subject[kept]]
    result = {"scores": _breakdown(per_eye[keep], real.gaze[kept].astype(np.float64), subjects, {m: mask(real, m)[kept] for m in config["eval_masks"]})}
    if config["targets"] == "teacher":
        t = np.load(targets_dir(config["teacher"], seed, runs_dir) / "pred.npy", mmap_mode="r")[rows].astype(np.float64)
        result["agreement"] = {"all": _agreement(per_eye, t), "label_ok": _agreement(per_eye[keep], t[keep])}
    (run_dir / f"{side}.json").write_text(json.dumps(result, indent=1))
    return result


def calibrate(per_eye: np.ndarray, labels: np.ndarray, subject: np.ndarray, k: int = K_CALIBRATION, draws: int = CALIBRATION_DRAWS) -> dict:
    """The 9-frame affine calibration of reports/phase3/teacher-adaptation.md. For each subject, k random frames
    fit a map from the predicted to the labeled yaw and pitch (6 numbers) and the subject's other frames score.
    Returns the mean over `draws` draws of the summary statistics. Reads labels of the scored subjects, so its
    numbers are a separate condition.

    per_eye [N, eyes, 3] and labels [N, 3] unit vectors; subject [N] subject ids.
    """
    pred = metrics.yaw_pitch_deg(combine(torch.from_numpy(per_eye)).numpy())
    label = metrics.yaw_pitch_deg(labels)
    names = np.asarray(subject)
    out = []
    for draw in range(draws):
        rng = np.random.default_rng(draw)
        fixed = pred.copy()
        scored = np.ones(len(pred), bool)
        for s in np.unique(subject):
            idx = np.flatnonzero(subject == s)
            cal = rng.choice(idx, k, replace=False)
            scored[cal] = False
            coef = np.linalg.lstsq(np.c_[pred[cal], np.ones(k)], label[cal], rcond=None)[0]
            fixed[idx] = np.c_[pred[idx], np.ones(len(idx))] @ coef
        yaw, pitch = np.radians(fixed[scored]).T
        err = gaze.angular_error_deg(gaze.from_yaw_pitch(yaw, pitch), labels[scored])
        out.append(metrics.summary(err, names[scored]))
    return {m: float(np.mean([s[m] for s in out])) for m in ("frame_p50", "frame_p95", "E50U50", "E90U90")}


def _side(run_dir: Path, side: str):
    """Per-eye predictions, labels, and subject ids of the side's label_ok rows, for a teacher or a student run."""
    config = tomllib.loads((run_dir / "config.toml").read_text())
    real = open_cache(config["real"])
    split = split_subjects(real.meta, config["val_subjects"], config["split_seed"])
    rows = select_rows(real, {"val": split.val, "test": split.test}[side], "label_ok")
    per_eye = np.load(run_dir / f"pred_{side}.npy").astype(np.float64)
    if len(per_eye) != len(rows):
        raise ValueError(f"{run_dir}/pred_{side}.npy has {len(per_eye)} rows, the side has {len(rows)}")
    return per_eye, real.gaze[rows].astype(np.float64), real.subject[rows], np.asarray(real.meta.subjects)[real.subject[rows]]


def seed_scores(run_dir: Path, side: str) -> dict:
    """Uncalibrated and calibrated statistics of one seed, from its saved predictions."""
    per_eye, labels, ids, names = _side(run_dir, side)
    both = combine(torch.from_numpy(per_eye)).numpy()
    raw = metrics.summary(gaze.angular_error_deg(both, labels), names)
    stats, _ = metrics.offsets(both, labels, names)
    out = {"raw": {k: raw[k] for k in ("frame_p50", "frame_p95", "E50U50", "E90U90")}, "affine": calibrate(per_eye, labels, ids)}
    out["yaw_gain"], out["pitch_gain"] = stats["map"][0][0], stats["map"][1][1]
    out["r_yaw"], out["r_pitch"] = stats["r"]
    scored = run_dir / f"{side}.json"
    if scored.is_file() and "agreement" in (s := json.loads(scored.read_text())):
        out["agreement_p50"] = s["agreement"]["all"]["p50"]
    return out


def _seeds(experiment_dir: Path, side: str) -> list[Path]:
    return sorted(p.parent for p in Path(experiment_dir).glob(f"seed*/pred_{side}.npy") if (p.parent / "metrics.json").is_file())


TABLE = {
    "frame p50": lambda s: s["raw"]["frame_p50"],
    "frame p95": lambda s: s["raw"]["frame_p95"],
    "E50U50": lambda s: s["raw"]["E50U50"],
    "affine p50": lambda s: s["affine"]["frame_p50"],
    "affine E50U50": lambda s: s["affine"]["E50U50"],
    "yaw gain": lambda s: s["yaw_gain"],
    "pitch gain": lambda s: s["pitch_gain"],
    "r pitch": lambda s: s["r_pitch"],
    "agreement p50": lambda s: s.get("agreement_p50", float("nan")),
}


def table(experiment_dirs: list[Path], side: str) -> str:
    """Markdown: label_ok, both eyes, mean ± sample SD over finished seeds. Affine columns are the 9-frame
    calibration, a separate condition. Agreement is the student's median angle to its teacher on every frame
    of the side. Then the run facts of the students."""
    lines = ["| experiment | seeds | " + " | ".join(TABLE) + " |", "| --- | --- |" + " ---: |" * len(TABLE)]
    facts = ["| experiment | params | steps | pairs per step | peak VRAM GiB | training min | pairs/s | data wait |",
             "| --- |" + " ---: |" * 7]
    for d in map(Path, experiment_dirs):
        seeds = _seeds(d, side)
        if not seeds:
            continue
        scores = [seed_scores(s, side) for s in seeds]
        cells = []
        for f in TABLE.values():
            v = [f(s) for s in scores]
            cells.append("" if np.isnan(v).any() else _cell(v))
        lines.append(f"| {d.name} | {', '.join(s.name.removeprefix('seed') for s in seeds)} | " + " | ".join(cells) + " |")
        runs = [json.loads((s / "metrics.json").read_text()) for s in seeds]
        if "batch_pairs" in runs[0]:
            logs = [[json.loads(x) for x in (s / "log.jsonl").read_text().splitlines()] for s in seeds]
            vram = _cell([r["peak_vram_bytes"] / 2**30 for r in runs]) if runs[0]["peak_vram_bytes"] else ""
            wait = _cell([np.mean([x["data_wait"] for x in log]) for log in logs])
            facts.append(f"| {d.name} | {runs[0]['params']:,} | {runs[0]['steps']} | {runs[0]['batch_pairs']} | {vram} | "
                         f"{_cell([r['train_s'] / 60 for r in runs])} | {_cell([r['pairs_per_s'] for r in runs])} | {wait} |")
    return "\n".join(lines + [""] + facts)


def compare(teacher_dir: Path, student_dir: Path, side: str) -> str:
    """The success test of research.md section 6, per seed: student seed k against teacher seed k, frame p50,
    uncalibrated and with the 9-frame affine calibration. Met when every seed's ratio is at most 1.15."""
    lines = [f"{Path(student_dir).name} against {Path(teacher_dir).name}, {side}, label_ok, both eyes, frame p50.", "",
             "| seed | teacher | student | ratio | teacher affine | student affine | ratio affine |", "| --- |" + " ---: |" * 6]
    ratios = {"raw": [], "affine": []}
    for s in _seeds(student_dir, side):
        t = Path(teacher_dir) / s.name
        if not (t / f"pred_{side}.npy").is_file():
            continue
        a, b = seed_scores(t, side), seed_scores(s, side)
        row = []
        for kind in ratios:
            ratio = b[kind]["frame_p50"] / a[kind]["frame_p50"]
            ratios[kind].append(ratio)
            row += [f"{a[kind]['frame_p50']:.2f}", f"{b[kind]['frame_p50']:.2f}", f"{ratio:.3f}"]
        lines.append(f"| {s.name.removeprefix('seed')} | " + " | ".join(row) + " |")
    for kind, r in ratios.items():
        if r:
            verdict = "met" if max(r) <= SUCCESS_RATIO else "not met"
            lines.append(f"\n{kind}: ratio {_cell(r)}, largest {max(r):.3f}. Success test (every seed at most {SUCCESS_RATIO}): {verdict}.")
    return "\n".join(lines)


# ---------------------------------------------------------------- cost on a device


@torch.no_grad()
def cost(model: nn.Module, height: int, width: int, eyes: int = 2, runs: int = 200, counted: nn.Module | None = None) -> dict:
    """Parameters, FLOPs, and CPU time on one thread for one binocular pair, batch 1, from the 200 x 200 cache
    image to the gaze vectors. FLOPs count a multiply-add as 2, as torch's FlopCounterMode does, on `counted`
    when given: the same network built so that the counter sees every operation."""
    threads = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        model = model.cpu().eval()
        x = torch.rand(1, eyes, height, width)
        mirrored = (False, True)[:eyes]
        with FlopCounterMode(display=False) as counter:
            (counted or model).cpu().eval()(x, mirrored)
        for _ in range(20):
            model(x, mirrored)
        times = []
        for _ in range(runs):
            t = time.perf_counter()
            model(x, mirrored)
            times.append(time.perf_counter() - t)
    finally:
        torch.set_num_threads(threads)
    params = student_params(model) if isinstance(model, StudentNet) else inference_params(model)
    return {
        "params": params,
        "input": f"1 pair x {eyes} eyes x {height} x {width} uint8 scaled to [0, 1]",
        "gflops_per_pair": counter.get_total_flops() / 1e9,
        "cpu_ms_p50": 1e3 * float(np.median(times)),
        "cpu_ms_p90": 1e3 * float(np.percentile(times, 90)),
        "runs": runs,
        "threads": 1,
        "load_average": Path("/proc/loadavg").read_text().split()[:3],
    }


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("cache-teacher")
    c.add_argument("teacher_dir", type=Path)
    c.add_argument("--seeds", type=int, nargs="+", required=True)
    t = sub.add_parser("train")
    t.add_argument("--config", type=Path, required=True)
    t.add_argument("--seed", type=int, required=True)
    s = sub.add_parser("score")
    s.add_argument("run_dirs", type=Path, nargs="+")
    s.add_argument("--side", choices=("val", "test"), required=True)
    tb = sub.add_parser("table")
    tb.add_argument("experiment_dirs", type=Path, nargs="+")
    tb.add_argument("--side", choices=("val", "test"), required=True)
    cp = sub.add_parser("compare")
    cp.add_argument("teacher_dir", type=Path)
    cp.add_argument("student_dirs", type=Path, nargs="+")
    cp.add_argument("--side", choices=("val", "test"), required=True)
    co = sub.add_parser("cost")
    co.add_argument("--config", type=Path, nargs="*", default=[])
    co.add_argument("--teacher", type=Path, nargs="*", default=[], help="a teacher run dir, for scale")
    args = parser.parse_args()
    if args.command == "cache-teacher":
        for seed in args.seeds:
            print(f"cached {cache_teacher(args.teacher_dir, seed)}", flush=True)
    elif args.command == "train":
        train(args.config, args.seed)
    elif args.command == "score":
        for d in args.run_dirs:
            score(d, args.side)
            print(f"scored {d} on {args.side}", flush=True)
    elif args.command == "table":
        print(table(args.experiment_dirs, args.side))
    elif args.command == "compare":
        print("\n\n".join(compare(args.teacher_dir, d, args.side) for d in args.student_dirs))
    else:
        for path in args.config:
            config = tomllib.loads(path.read_text())
            print(json.dumps({"config": str(path), **cost(build(config), 200, 200)}), flush=True)
        for run in args.teacher:
            config = tomllib.loads((run / "config.toml").read_text())
            model = build_teacher(config, pretrained=False)
            # FlopCounterMode does not see the fused attention kernel on the CPU, so count on explicit matmuls.
            timm.layers.set_fused_attn(False)
            counted = build_teacher(config, pretrained=False)
            timm.layers.set_fused_attn(True)
            print(json.dumps({"teacher": str(run), **cost(model, 200, 200, runs=5, counted=counted)}), flush=True)


if __name__ == "__main__":
    main()
