"""Train on a cache, keep the best epoch on the validation subjects, and test it.

    uv run --no-sync python -m near_gaze.train --config configs/vrgaze_supervised.toml --seed 0

The test side is the training cache's official test subjects unless the config names an `eval_cache`, a
cache that training never reads, or `eval_subjects`, other subjects. Named subjects of the training cache
never train and never validate.

Optional keys for runs that vary the training data: `train_subjects` keeps that many training subjects,
drawn with the run seed. `frames_per_subject` keeps that many rows of each, drawn with the run seed.
`epoch_rows` sets the images per epoch, so that every such run takes the same number of steps.
`keep = "last"` keeps the last epoch instead of the best one by validation, and `val_subjects = 0` then
leaves no validation side.

Writes runs/<name>/seed<k>/ with config.toml, log.jsonl, best.pt, and metrics.json. The run is built in
seed<k>.tmp/ and renamed into place at the end, so a finished run is skipped and a crashed run starts over.
"""

import argparse
import json
import math
import shutil
import time
import tomllib
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from near_gaze.cache import open_cache
from near_gaze.evaluate import autocast, errors, eval_side, evaluate, read
from near_gaze.model import GazeNet, parameter_count
from near_gaze.splits import ALL, sample_rows, select_rows, split_subjects


# Config key `augment`. "weak" is DistillGaze's weak pipeline (arXiv 2604.02509, section 4.2), gamma jitter
# and random scaling, and the default. "strong" adds what renders lack against camera images: a shifted
# eye, blur, and sensor noise.
AUGMENTATION = {
    "none": None,
    "weak": {"gamma": (0.7, 1.4), "scale": (0.9, 1.1)},
    "strong": {"gamma": (0.5, 2.0), "scale": (0.8, 1.25), "shift": 0.1, "blur": 1.5, "noise": 0.05},
}


def augment(x, gamma=(0.7, 1.4), scale=(0.9, 1.1), shift=0.0, blur=0.0, noise=0.0) -> torch.Tensor:
    """x: float [B, eyes, H, W] in [0, 1]. Each eye image draws its own value of every parameter.

    gamma: log-uniform range. scale: zoom range. shift: largest move as a fraction of the image side.
    blur: largest Gaussian sigma in pixels. noise: largest Gaussian noise sigma on the [0, 1] scale.
    """
    b, eyes, h, w = x.shape
    x = x.reshape(b * eyes, 1, h, w)
    n, device = len(x), x.device
    g = torch.empty(n, 1, 1, 1, device=device).uniform_(math.log(gamma[0]), math.log(gamma[1])).exp()
    zoom = 1 / torch.empty(n, device=device).uniform_(*scale)
    theta = torch.zeros(n, 2, 3, device=device)
    theta[:, 0, 0] = theta[:, 1, 1] = zoom
    if shift:
        theta[:, :, 2] = torch.empty(n, 2, device=device).uniform_(-2 * shift, 2 * shift)
    grid = F.affine_grid(theta, list(x.shape), align_corners=False)
    x = F.grid_sample(x**g, grid, padding_mode="border", align_corners=False)
    if blur:
        sigma = torch.empty(n, 1, device=device).uniform_(1e-3, blur)
        k = torch.exp(-torch.arange(-4, 5, device=device) ** 2 / (2 * sigma**2))
        k = k / k.sum(1, keepdim=True)
        x = F.pad(x.reshape(1, n, h, w), (4, 4, 4, 4), mode="replicate")
        x = F.conv2d(F.conv2d(x, k[:, None, None, :], groups=n), k[:, None, :, None], groups=n).reshape(n, 1, h, w)
    if noise:
        x = x + torch.randn_like(x) * torch.empty(n, 1, 1, 1, device=device).uniform_(0, noise)
    return x.reshape(b, eyes, h, w)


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
    if device.type == "cuda":
        torch.backends.cudnn.benchmark = True
        torch.cuda.reset_peak_memory_stats(device)
    cache = open_cache(config["cache"])
    # Subjects of the training cache that the run reports on never train and never validate.
    held_out = None if "eval_cache" in config else config.get("eval_subjects")
    split = split_subjects(
        cache.meta, config["val_subjects"], config["split_seed"], held_out, config.get("train_subjects"), seed
    )
    keep = config.get("keep", "best")
    if keep not in ("best", "last") or (keep == "best" and not split.val):
        raise ValueError(f"keep must be 'last', or 'best' with validation subjects, got {keep!r}")
    train_rows = select_rows(cache, split.train, config["train_mask"])
    if "frames_per_subject" in config:
        train_rows = sample_rows(cache, train_rows, config["frames_per_subject"], seed)
    val_rows = select_rows(cache, split.val, config["train_mask"])
    aug = AUGMENTATION[config.get("augment", "weak")]
    bs, epochs, workers = config["batch_size"], config["epochs"], config["workers"]
    epoch_rows = config.get("epoch_rows", len(train_rows))
    steps = epoch_rows // bs

    model = GazeNet().to(device, memory_format=torch.channels_last)
    opt = torch.optim.AdamW(model.parameters(), lr=config["lr"], weight_decay=config["weight_decay"])
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, config["lr"], total_steps=epochs * steps, pct_start=0.1)
    best = {"val_p50": math.inf}
    with open(tmp / "log.jsonl", "w") as log:
        for epoch in range(epochs):
            model.train()
            perm = np.concatenate([rng.permutation(train_rows) for _ in range(-(-epoch_rows // len(train_rows)))])
            batches = [np.sort(perm[i * bs : (i + 1) * bs]) for i in range(steps)]
            loss_sum = torch.zeros((), device=device)
            t0 = waited = time.perf_counter()
            wait = 0.0
            for images, labels in read(cache, batches, workers, device):
                wait += time.perf_counter() - waited
                x = images.float() / 255
                if aug:
                    x = augment(x, **aug)
                with autocast(device):
                    per_eye = model(x, cache.meta.mirrored)
                loss = (per_eye - labels[:, None]).abs().sum(-1).mean()
                opt.zero_grad(set_to_none=True)
                loss.backward()
                opt.step()
                schedule.step()
                loss_sum += loss.detach()
                waited = time.perf_counter()
            train_loss = loss_sum.item() / steps
            train_s = time.perf_counter() - t0
            val_p50 = float(np.median(errors(model, cache, val_rows, bs, workers, device))) if split.val else None
            record = {
                "epoch": epoch,
                "train_loss": train_loss,
                "val_p50": val_p50,
                "train_s": train_s,
                "val_s": time.perf_counter() - t0 - train_s,
                "pairs_per_s": steps * bs / train_s,
                "data_wait": wait / train_s,
            }
            log.write(json.dumps(record) + "\n")
            log.flush()
            print(json.dumps(record), flush=True)
            if (keep == "last" and epoch == epochs - 1) or (keep == "best" and val_p50 < best["val_p50"]):
                best = {"epoch": epoch, "val_p50": val_p50}
                torch.save({"model": model.state_dict(), **best}, tmp / "best.pt")

    model.load_state_dict(torch.load(tmp / "best.pt", map_location=device, weights_only=True)["model"])
    # The eval cache opens only now, so none of its labels can reach the optimizer or the epoch choice.
    eval_cache, test_subjects = eval_side(config)
    split = replace(split, test=test_subjects)
    test_rows = select_rows(eval_cache, test_subjects, ALL)
    test = evaluate(model, eval_cache, test_rows, config["eval_masks"], bs, workers, device)
    result = {
        "name": config["name"],
        "seed": seed,
        "cache": str(config["cache"]),
        "dataset": cache.meta.dataset,
        "label_kind": cache.meta.label_kind,
        "params": parameter_count(model),
        "peak_vram_bytes": torch.cuda.max_memory_allocated(device) if device.type == "cuda" else None,
        "wall_clock_s": time.perf_counter() - start,
        "best_epoch": best["epoch"],
        "best_val_p50": best["val_p50"],
        "split": asdict(split),
        "rows": {"train": len(train_rows), "val": len(val_rows), "test": len(test_rows)},
        "test": test,
    }
    if "eval_cache" in config:
        result["eval_dataset"] = eval_cache.meta.dataset
    (tmp / "metrics.json").write_text(json.dumps(result, indent=1))
    shutil.rmtree(out, ignore_errors=True)
    tmp.rename(out)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()
    train(args.config, args.seed)


if __name__ == "__main__":
    main()
