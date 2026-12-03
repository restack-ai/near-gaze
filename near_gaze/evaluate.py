"""Evaluate a saved run on a cache, and summarize the seeds of an experiment.

    uv run --no-sync python -m near_gaze.evaluate run runs/vrgaze_supervised/seed0
    uv run --no-sync python -m near_gaze.evaluate run runs/vrgaze_supervised/seed0 --cache data/other/cache
    uv run --no-sync python -m near_gaze.evaluate summary runs/vrgaze_supervised
    uv run --no-sync python -m near_gaze.evaluate breakdown runs/riteyes_synthetic

`run` prints the test metrics of the run's eval cache as JSON. `summary` prints a Markdown table of the
mean and standard deviation over every finished seed. `breakdown` evaluates every finished seed again and
prints per-eye and binocular errors, and the errors after removing a global or per-subject offset.
`run` and `breakdown` report on the official test subjects unless the config or `--subjects` names others.
"""

import argparse
import json
import tomllib
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import DataLoader, Dataset

from near_gaze import gaze, metrics
from near_gaze.cache import Cache, open_cache
from near_gaze.model import GazeNet, combine
from near_gaze.splits import ALL, eval_subjects, mask, select_rows


class _Batches(Dataset):
    def __init__(self, cache: Cache, batches: list[np.ndarray]):
        self.cache, self.batches = cache, batches

    def __len__(self):
        return len(self.batches)

    def __getitem__(self, i):
        rows = self.batches[i]
        return torch.from_numpy(self.cache.images[rows]), torch.from_numpy(self.cache.gaze[rows])


def read(cache: Cache, batches: list[np.ndarray], workers: int, device: torch.device):
    """Yields (images uint8 [B, eyes, H, W], gaze [B, 3]) on the device, one pair per array of sorted row indices."""
    loader = DataLoader(
        _Batches(cache, batches), batch_size=None, num_workers=workers, pin_memory=device.type == "cuda"
    )
    for images, labels in loader:
        yield images.to(device, non_blocking=True), labels.to(device, non_blocking=True)


def autocast(device: torch.device):
    return torch.autocast(device.type, dtype=torch.bfloat16, enabled=device.type == "cuda")


def _predictions(model: GazeNet, cache: Cache, rows: np.ndarray, batch_size: int, workers: int, device):
    """Yields (per-eye predictions [B, eyes, 3], labels [B, 3]) on the device. Call it under torch.no_grad."""
    model.eval()
    batches = [rows[i : i + batch_size] for i in range(0, len(rows), batch_size)]
    for images, labels in read(cache, batches, workers, device):
        with autocast(device):
            per_eye = model(images.float() / 255, cache.meta.mirrored)
        yield per_eye, labels


@torch.no_grad()
def errors(model: GazeNet, cache: Cache, rows: np.ndarray, batch_size: int, workers: int, device) -> np.ndarray:
    """Angular error in degrees of the sample prediction for each row."""
    out = []
    for per_eye, labels in _predictions(model, cache, rows, batch_size, workers, device):
        out.append(gaze.angular_error_deg(combine(per_eye).double(), labels.double()).cpu())
    return torch.cat(out).numpy()


@torch.no_grad()
def predict(model: GazeNet, cache: Cache, rows: np.ndarray, batch_size: int, workers: int, device):
    """Per-eye predictions [N, eyes, 3] and labels [N, 3] as float64 arrays."""
    pairs = list(_predictions(model, cache, rows, batch_size, workers, device))
    return tuple(torch.cat([p[i] for p in pairs]).double().cpu().numpy() for i in (0, 1))


def evaluate(model, cache: Cache, rows: np.ndarray, mask_names: list[str], batch_size, workers, device) -> dict:
    err = errors(model, cache, rows, batch_size, workers, device)
    subjects = np.asarray(cache.meta.subjects)[cache.subject[rows]]
    return metrics.summarize(err, subjects, {name: mask(cache, name)[rows] for name in mask_names})


def eval_side(config: dict, cache_path: Path | None = None, subjects: list[str] | None = None):
    """The cache a run reports on and the subjects it reports on.

    The cache is `eval_cache` when the config names one, else the training cache. The subjects are
    `eval_subjects` when named, else that cache's official test subjects. Arguments override both.
    """
    cache = open_cache(cache_path or config.get("eval_cache", config["cache"]))
    return cache, eval_subjects(cache.meta, subjects or config.get("eval_subjects"))


def _open_run(run_dir: Path, cache_path: Path | None, subjects: list[str] | None):
    """The run's config, its best model, the cache it reports on, the rows it reports on, and the device."""
    config = tomllib.loads((run_dir / "config.toml").read_text())
    cache, names = eval_side(config, cache_path, subjects)
    device = torch.device(config["device"])
    model = GazeNet().to(device, memory_format=torch.channels_last)
    model.load_state_dict(torch.load(run_dir / "best.pt", map_location=device, weights_only=True)["model"])
    return config, model, cache, select_rows(cache, names, ALL), device


def evaluate_run(run_dir: Path, cache_path: Path | None = None, subjects: list[str] | None = None) -> dict:
    config, model, cache, rows, device = _open_run(run_dir, cache_path, subjects)
    return evaluate(model, cache, rows, config["eval_masks"], config["batch_size"], config["workers"], device)


def breakdown_run(run_dir: Path, cache_path: Path | None = None, subjects: list[str] | None = None) -> dict:
    """For each eval mask and each view (both eyes, then each eye slot): the error summary, the summaries
    of the three corrections of metrics.offsets, and the offset statistics.

    Each correction is fitted on the frames it is scored on, so its rows are diagnostics, not results.
    """
    config, model, cache, rows, device = _open_run(run_dir, cache_path, subjects)
    per_eye, labels = predict(model, cache, rows, config["batch_size"], config["workers"], device)
    views = {"both eyes": combine(torch.from_numpy(per_eye)).numpy()}
    views |= {f"slot {i}": per_eye[:, i] for i in range(per_eye.shape[1])}
    subject = np.asarray(cache.meta.subjects)[cache.subject[rows]]
    out = {}
    for name in config["eval_masks"]:
        keep = mask(cache, name)[rows]
        y, s = labels[keep], subject[keep]
        out[name] = {}
        for view, pred in views.items():
            stats, corrected = metrics.offsets(pred[keep], y, s)
            fixed = {"raw": pred[keep]} | corrected
            out[name][view] = {k: metrics.summary(gaze.angular_error_deg(p, y), s) for k, p in fixed.items()}
            out[name][view]["offsets"] = stats
    return {"dataset": cache.meta.dataset, "subjects": sorted(set(subject)), "masks": out}


def _cell(values) -> str:
    v = np.asarray(values, float)
    if np.all(v == v[0]) and v[0].is_integer():
        return f"{int(v[0])}"
    return f"{v.mean():.2f}" if len(v) == 1 else f"{v.mean():.2f} ± {v.std(ddof=1):.2f}"


def summary(experiment_dir: Path) -> str:
    runs = [json.loads(p.read_text()) for p in sorted(Path(experiment_dir).glob("seed*/metrics.json"))]
    if not runs:
        raise FileNotFoundError(f"no finished seed under {experiment_dir}")
    masks = list(runs[0]["test"])
    keys = [k for k in runs[0]["test"][masks[0]] if k != "subject_medians"]
    seeds = ", ".join(str(r["seed"]) for r in runs)
    tested = f", tested on {runs[0]['eval_dataset']}" if "eval_dataset" in runs[0] else ""
    lines = [
        f"{runs[0]['name']} on {runs[0]['dataset']}{tested}. Seeds: {seeds}. Errors in degrees,"
        " mean ± sample standard deviation over seeds.",
        "",
        "| metric | " + " | ".join(masks) + " |",
        "| --- |" + " ---: |" * len(masks),
    ]
    lines += [f"| {k} | " + " | ".join(_cell([r["test"][m][k] for r in runs]) for m in masks) + " |" for k in keys]
    subjects = sorted({s for r in runs for m in masks for s in r["test"][m]["subject_medians"]})
    lines += ["", "Per-subject median error:", "", "| subject | " + " | ".join(masks) + " |"]
    lines += ["| --- |" + " ---: |" * len(masks)]
    for s in subjects:
        cells = []
        for m in masks:
            values = [r["test"][m]["subject_medians"][s] for r in runs if s in r["test"][m]["subject_medians"]]
            cells.append(_cell(values) if values else "")
        lines.append(f"| {s} | " + " | ".join(cells) + " |")
    lines += ["", "| run | value |", "| --- | ---: |"]
    lines.append(f"| parameters | {runs[0]['params']:,} |")
    if runs[0]["peak_vram_bytes"] is not None:
        lines.append(f"| peak VRAM (GiB) | {_cell([r['peak_vram_bytes'] / 2**30 for r in runs])} |")
    lines.append(f"| wall clock (h) | {_cell([r['wall_clock_s'] / 3600 for r in runs])} |")
    lines.append(f"| best epoch | {_cell([r['best_epoch'] for r in runs])} |")
    return "\n".join(lines)


CORRECTIONS = {
    "raw": "",
    "minus_global": ", global offset removed",
    "minus_subject": ", subject offsets removed",
    "minus_linear": ", shared map and subject offsets removed",
}
BREAKDOWN_KEYS = ("frame_p50", "frame_p95", "E50U50", "E75U75", "E90U90")


def breakdown(experiment_dir: Path, cache_path: Path | None = None, subjects: list[str] | None = None) -> str:
    """breakdown_run for every finished seed as Markdown, mean ± sample standard deviation over seeds."""
    run_dirs = sorted(p.parent for p in Path(experiment_dir).glob("seed*/metrics.json"))
    if not run_dirs:
        raise FileNotFoundError(f"no finished seed under {experiment_dir}")
    runs = [breakdown_run(d, cache_path, subjects) for d in run_dirs]
    lines = [
        f"{Path(experiment_dir).name} on {runs[0]['dataset']}, subjects {', '.join(runs[0]['subjects'])}."
        f" Seeds: {', '.join(d.name.removeprefix('seed') for d in run_dirs)}. Degrees, mean ± sample SD over seeds."
        " Slot 1 of a mirrored pair is mapped back to its own eye. Rows with a correction are diagnostics:"
        " each correction is fitted on the frames it is scored on."
    ]
    for name, views in runs[0]["masks"].items():
        lines += ["", f"### {name}", "", "| view | frames | " + " | ".join(BREAKDOWN_KEYS) + " |"]
        lines += ["| --- |" + " ---: |" * (len(BREAKDOWN_KEYS) + 1)]
        for view in views:
            for kind, suffix in CORRECTIONS.items():
                cells = [_cell([r["masks"][name][view][kind][k] for r in runs]) for k in ("frames", *BREAKDOWN_KEYS)]
                lines.append(f"| {view}{suffix} | " + " | ".join(cells) + " |")
        offsets = {view: [r["masks"][name][view]["offsets"] for r in runs] for view in views}
        lines += ["", "| view | offset yaw | offset pitch | RMS global | RMS subject | RMS scatter | RMS linear"
                  " | RMS left |", "| --- |" + " ---: |" * 7]
        for view, o in offsets.items():
            cells = [_cell([x["global_deg"][i] for x in o]) for i in (0, 1)]
            cells += [_cell([x[f"rms_{k}_deg"] for x in o]) for k in ("global", "subject", "scatter", "linear", "left")]
            lines.append(f"| {view} | " + " | ".join(cells) + " |")
        lines += ["", "| view | yaw from yaw | yaw from pitch | pitch from yaw | pitch from pitch | r yaw | r pitch |"]
        lines += ["| --- |" + " ---: |" * 6]
        for view, o in offsets.items():
            cells = [_cell([x["map"][i][j] for x in o]) for i in (0, 1) for j in (0, 1)]
            cells += [_cell([x["r"][i] for x in o]) for i in (0, 1)]
            lines.append(f"| {view} | " + " | ".join(cells) + " |")
        lines += ["", "| subject | " + " | ".join(f"{v} median | {v} offset yaw, pitch" for v in views) + " |"]
        lines += ["| --- |" + " ---: | ---: |" * len(views)]
        for s in runs[0]["masks"][name][next(iter(views))]["raw"]["subject_medians"]:
            cells = []
            for view in views:
                cells.append(_cell([r["masks"][name][view]["raw"]["subject_medians"][s] for r in runs]))
                offset = [x["subject_deg"][s] for x in offsets[view]]
                cells.append(f"{_cell([o[0] for o in offset])}, {_cell([o[1] for o in offset])}")
            lines.append(f"| {s} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("run_dir", type=Path)
    sub.add_parser("summary").add_argument("experiment_dir", type=Path)
    split = sub.add_parser("breakdown")
    split.add_argument("experiment_dir", type=Path)
    for p in (run, split):
        p.add_argument("--cache", type=Path, help="evaluate on this cache instead of the run's eval cache")
        p.add_argument("--subjects", type=lambda s: s.split(","), help="comma-separated non-test subjects")
    args = parser.parse_args()
    if args.command == "run":
        print(json.dumps(evaluate_run(args.run_dir, args.cache, args.subjects), indent=1))
    elif args.command == "summary":
        print(summary(args.experiment_dir))
    else:
        print(breakdown(args.experiment_dir, args.cache, args.subjects))


if __name__ == "__main__":
    main()
