"""Phase 3 teacher adaptation: a DINOv2 ViT adapted to near-eye gaze with synthetic labels and, in `distill`,
unlabeled real images (DistillGaze, arXiv 2604.02509, section 3.2).

    uv run --no-sync python -m near_gaze.teacher train --config configs/teacher_s_synft_pilot.toml --seed 0
    uv run --no-sync python -m near_gaze.teacher score runs/teacher_s_synft_pilot/seed0 runs/teacher_s_synft_pilot/seed1 --side test
    uv run --no-sync python -m near_gaze.teacher table runs/teacher_s_probe_pilot runs/teacher_s_synft_pilot --side val

Config key `method`:
    probe       the frozen backbone and a ridge regression on synthetic labels (condition a)
    synft       the whole network fine-tuned on synthetic labels (condition b)
    distill     synthetic labels, plus self-distillation and pseudo-labels on unlabeled real images (condition c)
    supervised  the whole network fine-tuned on real labels of the training subjects (the reference)

`distill` takes the teacher's binocular prediction, the normalized mean of its two eyes, as each eye's pseudo-label.
With `pseudo = "per_eye"` each eye takes the teacher's prediction for that eye, as the paper's per-eye head does.

Every method trains a fixed number of steps and keeps the last one, so no real label picks a model. Only
`supervised` reads a real label, or a mask derived from one, before scoring. `train` ends by scoring the
validation subjects. `score --side test` is a separate command.

Writes runs/<name>/seed<k>/ with config.toml, log.jsonl, model.pt, metrics.json, pred_val.npy, and val.json,
built in seed<k>.tmp/ and renamed into place at the end.
"""

import argparse
import copy
import json
import math
import os
import shutil
import subprocess
import time
import tomllib
from pathlib import Path

import numpy as np
import timm
import torch
import torch.nn.functional as F
from torch import nn
from torch.utils.data import DataLoader, Dataset

from near_gaze import gaze, metrics
from near_gaze.cache import Cache, open_cache
from near_gaze.evaluate import _cell, autocast, predict
from near_gaze.model import combine
from near_gaze.splits import ALL, mask, select_rows, split_subjects
from near_gaze.train import AUGMENTATION, augment

WEAK = AUGMENTATION["weak"]
STRONG_P = 0.3  # DistillGaze applies each camera and illumination augmentation with probability 0.3
PROJECTOR_WIDTH, PROJECTION_DIM = 2048, 256  # the paper gives three linear layers with GELU, not their widths
EMA_MOMENTUM = (0.95, 0.99)
DIAG_PAIRS = 512
EVAL_PAIRS = 128
EVAL_ROWS = "label_ok"  # every eval mask is a subset of it


class TeacherNet(nn.Module):
    """A timm ViT shared by every eye slot, with a per-eye gaze head and, for `distill`, a projector.

    Called like GazeNet: images [B, eyes, H, W] in [0, 1] give unit gaze vectors [B, eyes, 3] in the head
    frame, a mirrored slot mapped back through gaze.mirror.
    """

    def __init__(self, backbone: str, img_size: int, pretrained: bool, projector: bool, **backbone_args):
        super().__init__()
        self.img_size = img_size
        self.backbone = timm.create_model(
            backbone, pretrained=pretrained, num_classes=0, img_size=img_size, in_chans=1, **backbone_args
        )
        width = 2 * self.backbone.embed_dim
        self.head = nn.Linear(width, 3)
        self.projector = None
        if projector:
            w = PROJECTOR_WIDTH
            self.projector = nn.Sequential(
                nn.Linear(width, w), nn.GELU(), nn.Linear(w, w), nn.GELU(), nn.Linear(w, PROJECTION_DIM)
            )

    def features(self, images: torch.Tensor) -> torch.Tensor:
        """[B, eyes, H, W] -> [B * eyes, 2 * embed_dim]: the class token and the mean patch token."""
        b, eyes, h, w = images.shape
        x = images.reshape(b * eyes, 1, h, w)
        x = (x - x.mean((2, 3), keepdim=True)) / (x.std((2, 3), keepdim=True) + 1e-3)
        if (h, w) != (self.img_size, self.img_size):
            x = F.interpolate(x, size=self.img_size, mode="bilinear", align_corners=False)
        tokens = self.backbone.forward_features(x)
        return torch.cat([tokens[:, 0], tokens[:, self.backbone.num_prefix_tokens :].mean(1)], -1)

    def gaze(self, features: torch.Tensor, mirrored: tuple[bool, ...]) -> torch.Tensor:
        v = F.normalize(self.head(features).float().reshape(-1, len(mirrored), 3), dim=-1)
        flip = torch.tensor(mirrored, device=v.device)[:, None]
        return torch.where(flip, gaze.mirror(v), v)

    def forward(self, images: torch.Tensor, mirrored: tuple[bool, ...]) -> torch.Tensor:
        return self.gaze(self.features(images), mirrored)


def build(config: dict, pretrained: bool | None = None) -> TeacherNet:
    if pretrained is None:
        pretrained = config.get("pretrained", True)
    return TeacherNet(
        config["backbone"], config["img_size"], pretrained, config["method"] == "distill", **config.get("backbone_args", {})
    )


def inference_params(model: TeacherNet) -> int:
    return sum(p.numel() for n, p in model.named_parameters() if not n.startswith("projector."))


def strong_augment(x: torch.Tensor) -> torch.Tensor:
    """DistillGaze's strong pipeline as far as this repo has it: the weak pipeline, then blur, a shadow ramp,
    coarse dropout, and sensor noise, each with probability 0.3 per eye image. x: [B, eyes, H, W] in [0, 1].

    Brightness and contrast are left out because the model standardizes each image. Motion blur, compression
    artifacts, and glint inpainting are left out.
    """
    x = augment(x, **WEAK)
    b, eyes, h, w = x.shape
    n, dev = b * eyes, x.device
    x = x.reshape(n, 1, h, w)

    def chosen():
        return torch.rand(n, 1, 1, 1, device=dev) < STRONG_P

    x = torch.where(chosen(), augment(x, gamma=(1, 1), scale=(1, 1), blur=1.5), x)
    yy, xx = torch.meshgrid(torch.linspace(0, 1, h, device=dev), torch.linspace(0, 1, w, device=dev), indexing="ij")
    angle = torch.rand(n, 1, 1, 1, device=dev) * 2 * math.pi
    ramp = ((xx - 0.5) * angle.cos() + (yy - 0.5) * angle.sin()) / math.sqrt(2) + 0.5
    shade = 1 - torch.empty(n, 1, 1, 1, device=dev).uniform_(0.3, 0.7) * ramp
    x = torch.where(chosen(), x * shade, x)
    side = torch.empty(n, 2, 1, 1, device=dev).uniform_(0.1, 0.3)
    corner = torch.rand(n, 2, 1, 1, device=dev) * (1 - side)
    box = (xx >= corner[:, :1]) & (xx < corner[:, :1] + side[:, :1]) & (yy >= corner[:, 1:]) & (yy < corner[:, 1:] + side[:, 1:])
    x = torch.where(chosen() & box, x.mean((2, 3), keepdim=True), x)
    noise = torch.randn_like(x) * torch.empty(n, 1, 1, 1, device=dev).uniform_(0, 0.05)
    x = torch.where(chosen(), x + noise, x)
    return x.clamp(0, 1).reshape(b, eyes, h, w)


class _Steps(Dataset):
    """Item i: for each source (cache, batches, labeled), the images of its i-th batch of rows, and the labels
    when the source is labeled. An unlabeled source never reads its cache's labels."""

    def __init__(self, sources: list[tuple[Cache, list[np.ndarray], bool]]):
        self.sources = sources

    def __len__(self):
        return len(self.sources[0][1])

    def __getitem__(self, i):
        out = []
        for cache, batches, labeled in self.sources:
            out.append(torch.from_numpy(cache.images[batches[i]]))
            if labeled:
                out.append(torch.from_numpy(cache.gaze[batches[i]]))
        return out


def _batches(rows: np.ndarray, size: int, steps: int, rng: np.random.Generator) -> list[np.ndarray]:
    """`steps` arrays of `size` sorted rows, cut from consecutive permutations of `rows`."""
    perm = np.concatenate([rng.permutation(rows) for _ in range(-(-steps * size // len(rows)))])
    return [np.sort(perm[i * size : (i + 1) * size]) for i in range(steps)]


@torch.no_grad()
def _per_eye(model: TeacherNet, cache: Cache, rows: np.ndarray, device) -> torch.Tensor:
    """Per-eye predictions [N, eyes, 3]. Reads images only."""
    out = []
    for i in range(0, len(rows), EVAL_PAIRS):
        x = torch.from_numpy(cache.images[rows[i : i + EVAL_PAIRS]]).to(device).float() / 255
        with autocast(device):
            out.append(model(x, cache.meta.mirrored).cpu())
    return torch.cat(out).double()


def _diagnostics(model, real: Cache, real_rows: np.ndarray, synthetic, device) -> dict:
    """Label-free checks: the within-subject spread of the predictions on unlabeled real pairs, the median
    angle between the two eyes' predictions, and the median error on held-out renders."""
    was_training = model.training
    model.eval()
    per_eye = _per_eye(model, real, real_rows, device).numpy()
    yp = metrics.yaw_pitch_deg(combine(torch.from_numpy(per_eye)).numpy())
    subject = real.subject[real_rows]
    centred = yp - np.stack([yp[subject == s].mean(0) for s in subject])
    out = {
        "real_yaw_sd": float(centred[:, 0].std()),
        "real_pitch_sd": float(centred[:, 1].std()),
        "real_eye_angle_p50": float(np.median(gaze.angular_error_deg(per_eye[:, 0], per_eye[:, 1]))),
    }
    for cache, _, held in synthetic:
        pred = _per_eye(model, cache, held, device)[:, 0].numpy()
        out[f"render_p50 {cache.meta.dataset}"] = float(np.median(gaze.angular_error_deg(pred, cache.gaze[held])))
    model.train(was_training)
    return out


def ridge(x: np.ndarray, y: np.ndarray, alphas) -> list[tuple[np.ndarray, np.ndarray]]:
    """Ridge regressions of y [N, k] on x [N, d] with an unpenalized intercept: one (W [d, k], b [k]) per alpha."""
    xm, ym = x.mean(0), y.mean(0)
    xc = x - xm
    e, v = np.linalg.eigh(xc.T @ xc)
    proj = v.T @ (xc.T @ (y - ym))
    out = []
    for a in alphas:
        w = v @ (proj / (e + a)[:, None])
        out.append((w, ym - xm @ w))
    return out


@torch.no_grad()
def _fit_probe(model: TeacherNet, synthetic, device) -> dict:
    """Sets the head to a ridge regression of the synthetic labels on the frozen features. Picks the ridge
    strength by the median error on the held-out renders."""

    def features(cache, rows):
        out = []
        for i in range(0, len(rows), EVAL_PAIRS):
            with autocast(device):
                out.append(model.features(torch.from_numpy(cache.images[rows[i : i + EVAL_PAIRS]]).to(device).float() / 255).float().cpu())
        return torch.cat(out).double().numpy()

    model.eval()
    x = np.concatenate([features(c, rows) for c, rows, _ in synthetic])
    y = np.concatenate([c.gaze[rows] for c, rows, _ in synthetic]).astype(np.float64)
    xh = np.concatenate([features(c, held) for c, _, held in synthetic])
    yh = np.concatenate([c.gaze[held] for c, _, held in synthetic]).astype(np.float64)
    mu, sd = x.mean(0), x.std(0) + 1e-6
    alphas = len(x) * 10.0 ** np.arange(-6, 2)
    fits = ridge((x - mu) / sd, y, alphas)
    held_p50 = [float(np.median(gaze.angular_error_deg((xh - mu) / sd @ w + b, yh))) for w, b in fits]
    k = int(np.argmin(held_p50))
    w, b = fits[k]
    model.head.weight.copy_(torch.from_numpy((w / sd[:, None]).T))
    model.head.bias.copy_(torch.from_numpy(b - (mu / sd) @ w))
    return {"alpha_over_n": float(alphas[k] / len(x)), "held_p50_by_alpha": dict(zip(map(str, alphas / len(x)), held_p50))}


def _gpu_state(device: torch.device) -> dict:
    """GPU memory in use, and the compute processes other than this one."""
    if device.type != "cuda":
        return {}
    try:
        used = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used,utilization.gpu", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10,
        ).stdout.split(",")
        pids = subprocess.run(
            ["nvidia-smi", "--query-compute-apps=pid", "--format=csv,noheader"], capture_output=True, text=True, timeout=10
        ).stdout.split()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return {}
    others = []
    for pid in pids:
        try:
            cmd = Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode().strip()
        except OSError:
            cmd = "?"
        if int(pid) != os.getpid() and "mps-server" not in cmd:
            others.append(f"{pid} {cmd[-100:]}")
    return {"gpu_used_mib": int(used[0]), "gpu_util": int(used[1]), "others": others}


def _schedule(step: int, steps: int, start: float, end: float) -> float:
    """Cosine from start at step 0 to end at the last step."""
    return end + (start - end) * 0.5 * (1 + math.cos(math.pi * step / max(steps - 1, 1)))


def _fit(model, teacher, config, real, split, synthetic, rng, device, log, diag) -> dict:
    """The gradient methods. Returns the training facts."""
    method, steps, batch, acc = config["method"], config["steps"], config["batch"], config["accumulate"]
    if method == "supervised":
        sources = [(real, _batches(select_rows(real, split.train, config["train_mask"]), batch // 2, steps, rng), True)]
        labeled_mirrored = real.meta.mirrored
    else:
        sources = [(c, _batches(rows, batch // len(synthetic), steps, rng), True) for c, rows, _ in synthetic]
        labeled_mirrored = synthetic[0][0].meta.mirrored
    if method == "distill":
        # No mask: every cache mask other than `all` is derived from the labels.
        sources.append((real, _batches(select_rows(real, split.train, ALL), config["real_batch"], steps, rng), False))
    n_labeled = len(sources) - (method == "distill")

    backbone = list(model.backbone.parameters())
    rest = [p for n, p in model.named_parameters() if not n.startswith("backbone.")]
    opt = torch.optim.AdamW(
        [{"params": backbone, "lr": config["lr"]}, {"params": rest, "lr": config["head_lr"]}],
        weight_decay=config["weight_decay"],
    )
    warmup = max(1, steps // 10)
    schedule = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: (s + 1) / warmup if s < warmup else _schedule(s - warmup, steps - warmup, 1.0, 0.01)
    )
    loader = DataLoader(_Steps(sources), batch_size=None, num_workers=config["workers"], pin_memory=device.type == "cuda")
    model.train()
    sums = {}
    images_per_step = batch + (2 * config["real_batch"] if method == "distill" else 0)
    t0 = waited = last = time.perf_counter()
    wait = train_s = 0.0
    for step, items in enumerate(loader):
        wait += time.perf_counter() - waited
        items = [t.to(device, non_blocking=True) for t in items]
        x_lab = torch.cat(items[0 : 2 * n_labeled : 2])
        y_lab = torch.cat(items[1 : 2 * n_labeled : 2])
        x_unl = items[-1] if method == "distill" else None
        weight = _schedule(step, steps, 1.0, 0.0)  # lambda_SynSup, annealed from synthetic labels to self-distillation
        for k in range(acc):
            xl = x_lab.chunk(acc)[k].float() / 255
            with autocast(device):
                f_lab = model.features(strong_augment(xl))
                sup = (model.gaze(f_lab, labeled_mirrored) - y_lab.chunk(acc)[k][:, None]).abs().sum(-1).mean()
            terms = {"sup": sup}
            if method == "distill":
                xu = x_unl.chunk(acc)[k].float() / 255
                with torch.no_grad(), autocast(device):
                    t_lab = teacher.features(augment(xl, **WEAK))
                    t_unl = teacher.features(augment(xu, **WEAK))
                    target = teacher.projector(torch.cat([t_lab, t_unl])).float()
                    pseudo = teacher.gaze(t_unl, real.meta.mirrored)
                    if config.get("pseudo", "binocular") == "binocular":
                        pseudo = combine(pseudo)[:, None]
                with autocast(device):
                    f_unl = model.features(strong_augment(xu))
                    z = model.projector(torch.cat([f_lab, f_unl])).float()
                    terms["pseudo"] = (model.gaze(f_unl, real.meta.mirrored) - pseudo).abs().sum(-1).mean()
                terms["sd"] = F.mse_loss(z, target)
                terms["z_sd"] = z.detach().std(0).mean()
                loss = weight * sup + (1 - weight) * (terms["sd"] + terms["pseudo"])
            else:
                loss = sup
            (loss / acc).backward()
            for name, value in terms.items():
                sums[name] = sums.get(name, 0.0) + value.detach() / acc
        opt.step()
        schedule.step()
        opt.zero_grad(set_to_none=True)
        if method == "distill" and (step + 1) % config["ema_every"] == 0:
            momentum = _schedule(step, steps, *EMA_MOMENTUM)
            with torch.no_grad():
                for t, s in zip(teacher.parameters(), model.parameters()):
                    t.lerp_(s, 1 - momentum)
        if (step + 1) % config["log_every"] == 0 or step + 1 == steps:
            if device.type == "cuda":
                torch.cuda.synchronize(device)
            now = time.perf_counter()
            n = config["log_every"] if (step + 1) % config["log_every"] == 0 else (step + 1) % config["log_every"]
            train_s += now - last
            record = {"step": step + 1, "lr": schedule.get_last_lr()[0]}
            if method == "distill":
                record["synsup_weight"] = weight
            record |= {k: float(v) / n for k, v in sums.items()}
            record |= {"images_per_s": n * images_per_step / (now - last), "data_wait": wait / (now - last)}
            record["peak_vram_gib"] = torch.cuda.max_memory_allocated(device) / 2**30 if device.type == "cuda" else None
            record["diag"] = diag(model)
            if teacher is not None:
                record["diag_teacher"] = diag(teacher)
            record |= _gpu_state(device)
            log.write(json.dumps(record) + "\n")
            log.flush()
            print(json.dumps(record), flush=True)
            sums, wait = {}, 0.0
            last = waited = time.perf_counter()
        else:
            waited = time.perf_counter()
    return {"train_s": train_s, "student_images_per_s": steps * images_per_step / train_s, "loop_s": time.perf_counter() - t0}


def _synthetic(config: dict) -> list[tuple[Cache, np.ndarray, np.ndarray]]:
    """(cache, training rows, held-out rows) per synthetic cache. Held-out render groups only report."""
    out = []
    for path, holdout in zip(config.get("synthetic", []), config.get("synthetic_holdout", []), strict=True):
        cache = open_cache(path)
        if cache.meta.mirrored != (False,):
            raise ValueError(f"{path}: synthetic caches must hold one unmirrored eye")
        split = split_subjects(cache.meta, holdout, config["split_seed"])
        out.append((cache, select_rows(cache, split.train, ALL), select_rows(cache, split.val, ALL)))
    return out


def train(config_path: Path, seed: int, runs_dir: Path = Path("runs")) -> Path:
    config = tomllib.loads(Path(config_path).read_text())
    out = Path(runs_dir) / config["name"] / f"seed{seed}"
    if (out / "metrics.json").is_file():
        print(f"{out} is finished, skipping")
        return out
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
        torch.cuda.reset_peak_memory_stats(device)
    method = config["method"]
    real = open_cache(config["real"])
    split = split_subjects(real.meta, config["val_subjects"], config["split_seed"])
    synthetic = _synthetic(config)
    real_rows = select_rows(real, split.train, ALL)
    diag_rows = np.sort(np.random.default_rng(config["split_seed"]).choice(real_rows, min(DIAG_PAIRS, len(real_rows)), replace=False))

    def diag(m):
        return _diagnostics(m, real, diag_rows, synthetic, device)

    model = build(config).to(device)
    teacher = copy.deepcopy(model).requires_grad_(False) if method == "distill" else None
    with open(tmp / "log.jsonl", "w") as log:
        if method == "probe":
            facts = _fit_probe(model, synthetic, device)
            record = {"step": 0, **facts, "diag": diag(model), **_gpu_state(device)}
            log.write(json.dumps(record) + "\n")
            print(json.dumps(record), flush=True)
            facts = {"train_s": time.perf_counter() - start}
        else:
            facts = _fit(model, teacher, config, real, split, synthetic, rng, device, log, diag)
    reported = teacher if method == "distill" else model
    torch.save({"model": reported.state_dict(), **({"student": model.state_dict()} if teacher else {})}, tmp / "model.pt")
    result = {
        "name": config["name"],
        "seed": seed,
        "method": method,
        "backbone": config["backbone"],
        "img_size": config["img_size"],
        "params": inference_params(model),
        "steps": config.get("steps", 0),
        "batch": config.get("batch"),
        "accumulate": config.get("accumulate"),
        "real_batch": config.get("real_batch") if method == "distill" else None,
        "peak_vram_bytes": torch.cuda.max_memory_allocated(device) if device.type == "cuda" else None,
        "wall_clock_s": time.perf_counter() - start,
        **facts,
        "gpu_start": gpu_start,
        "gpu_end": _gpu_state(device),
    }
    (tmp / "metrics.json").write_text(json.dumps(result, indent=1))
    score(tmp, "val")
    if method == "distill":
        score(tmp, "val", "student")
    shutil.rmtree(out, ignore_errors=True)
    tmp.rename(out)
    return out


def _breakdown(per_eye: np.ndarray, labels: np.ndarray, subjects: np.ndarray, masks: dict[str, np.ndarray]) -> dict:
    """evaluate.breakdown_run for a model that is not a GazeNet: per mask and view, the error summaries of the
    raw prediction and of the three corrections of metrics.offsets, and the offset statistics."""
    views = {"both eyes": combine(torch.from_numpy(per_eye)).numpy()}
    views |= {f"slot {i}": per_eye[:, i] for i in range(per_eye.shape[1])}
    out = {}
    for name, keep in masks.items():
        y, s = labels[keep], subjects[keep]
        out[name] = {}
        for view, pred in views.items():
            stats, corrected = metrics.offsets(pred[keep], y, s)
            fixed = {"raw": pred[keep]} | corrected
            out[name][view] = {k: metrics.summary(gaze.angular_error_deg(p, y), s) for k, p in fixed.items()}
            out[name][view]["offsets"] = stats
    return out


def score(run_dir: Path, side: str, which: str = "model") -> dict:
    """Scores the run's model on the validation or the test subjects of the real cache. Writes
    pred_<side>.npy (per-eye predictions of the label_ok rows) and <side>.json, suffixed _student for the
    distill student."""
    run_dir = Path(run_dir)
    config = tomllib.loads((run_dir / "config.toml").read_text())
    device = torch.device(config["device"])
    real = open_cache(config["real"])
    split = split_subjects(real.meta, config["val_subjects"], config["split_seed"])
    rows = select_rows(real, {"val": split.val, "test": split.test}[side], EVAL_ROWS)
    model = build(config, pretrained=False).to(device)
    model.load_state_dict(torch.load(run_dir / "model.pt", map_location=device, weights_only=True)[which])
    per_eye, labels = predict(model, real, rows, EVAL_PAIRS, config["workers"], device)
    suffix = "" if which == "model" else f"_{which}"
    np.save(run_dir / f"pred_{side}{suffix}.npy", per_eye.astype(np.float32))
    subjects = np.asarray(real.meta.subjects)[real.subject[rows]]
    result = _breakdown(per_eye, labels, subjects, {m: mask(real, m)[rows] for m in config["eval_masks"]})
    (run_dir / f"{side}{suffix}.json").write_text(json.dumps(result, indent=1))
    return result


COLUMNS = {
    "frame p50": lambda v: v["both eyes"]["raw"]["frame_p50"],
    "frame p95": lambda v: v["both eyes"]["raw"]["frame_p95"],
    "E50U50": lambda v: v["both eyes"]["raw"]["E50U50"],
    "E90U90": lambda v: v["both eyes"]["raw"]["E90U90"],
    "p50, subject offsets removed": lambda v: v["both eyes"]["minus_subject"]["frame_p50"],
    "p50, map and offsets removed": lambda v: v["both eyes"]["minus_linear"]["frame_p50"],
    "yaw gain": lambda v: v["both eyes"]["offsets"]["map"][0][0],
    "pitch gain": lambda v: v["both eyes"]["offsets"]["map"][1][1],
    "r yaw": lambda v: v["both eyes"]["offsets"]["r"][0],
    "r pitch": lambda v: v["both eyes"]["offsets"]["r"][1],
    "offset yaw": lambda v: v["both eyes"]["offsets"]["global_deg"][0],
    "offset pitch": lambda v: v["both eyes"]["offsets"]["global_deg"][1],
    "left eye p50": lambda v: v["slot 0"]["raw"]["frame_p50"],
    "right eye p50": lambda v: v["slot 1"]["raw"]["frame_p50"],
}


def table(experiment_dirs: list[Path], side: str, mask_name: str = "label_ok", which: str = "model") -> str:
    """Markdown: the score columns, mean ± sample SD over finished seeds, then the run facts."""
    suffix = "" if which == "model" else f"_{which}"
    lines = ["| experiment | seeds | " + " | ".join(COLUMNS) + " |", "| --- | --- |" + " ---: |" * len(COLUMNS)]
    facts = ["| experiment | method | steps | images per step (accumulation) | peak VRAM GiB | wall clock min"
             " | student images/s | other GPU jobs seen |", "| --- | --- |" + " ---: |" * 5 + " --- |"]
    for d in map(Path, experiment_dirs):
        seeds = sorted(p.parent for p in d.glob(f"seed*/{side}{suffix}.json") if (p.parent / "metrics.json").is_file())
        if not seeds:
            continue
        scores = [json.loads((s / f"{side}{suffix}.json").read_text())[mask_name] for s in seeds]
        names = ", ".join(s.name.removeprefix("seed") for s in seeds)
        lines.append(f"| {d.name} | {names} | " + " | ".join(_cell([f(v) for v in scores]) for f in COLUMNS.values()) + " |")
        runs = [json.loads((s / "metrics.json").read_text()) for s in seeds]
        logs = [[json.loads(x) for x in (s / "log.jsonl").read_text().splitlines()] for s in seeds]
        others = sorted({o.split(" ", 1)[1][-60:] for log in logs for r in log for o in r.get("others", [])})
        r = runs[0]
        per_step = (r["batch"] or 0) + 2 * (r["real_batch"] or 0)
        vram = _cell([x["peak_vram_bytes"] / 2**30 for x in runs]) if r["peak_vram_bytes"] else ""
        facts.append(
            f"| {d.name} | {r['method']} | {r['steps']} | {per_step} ({r['accumulate']}) | {vram} | "
            f"{_cell([x['wall_clock_s'] / 60 for x in runs])} | "
            f"{_cell([x.get('student_images_per_s', 0) for x in runs])} | {'; '.join(others) or 'none'} |"
        )
    return "\n".join(lines + [""] + facts)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("train")
    t.add_argument("--config", type=Path, required=True)
    t.add_argument("--seed", type=int, required=True)
    s = sub.add_parser("score")
    s.add_argument("run_dirs", type=Path, nargs="+")
    s.add_argument("--side", choices=("val", "test"), required=True)
    s.add_argument("--which", choices=("model", "student"), default="model")
    tb = sub.add_parser("table")
    tb.add_argument("experiment_dirs", type=Path, nargs="+")
    tb.add_argument("--side", choices=("val", "test"), required=True)
    tb.add_argument("--mask", default="label_ok")
    tb.add_argument("--which", choices=("model", "student"), default="model")
    args = parser.parse_args()
    if args.command == "train":
        train(args.config, args.seed)
    elif args.command == "score":
        for d in args.run_dirs:
            score(d, args.side, args.which)
            print(f"scored {d} on {args.side}", flush=True)
    else:
        print(table(args.experiment_dirs, args.side, args.mask, args.which))


if __name__ == "__main__":
    main()
