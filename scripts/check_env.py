"""Fail fast if this machine can't run the research.md experiments.

Run: uv run python scripts/check_env.py
"""

import shutil
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parent.parent
# research.md §7: a single dataset over 100GB needs sign-off, so anything under that must fit without asking.
MIN_FREE_GB = 100


def check_gpu() -> list[str]:
    if not torch.cuda.is_available():
        return ["CUDA not available to torch"]
    major, minor = torch.cuda.get_device_capability()
    arch = f"sm_{major}{minor}"
    props = torch.cuda.get_device_properties(0)
    print(f"gpu      {props.name}  {props.total_memory / 2**30:.1f} GiB  {arch}")
    print(f"torch    {torch.__version__}  cuda {torch.version.cuda}  archs {torch.cuda.get_arch_list()}")
    if arch not in torch.cuda.get_arch_list():
        return [f"torch build has no {arch} kernels"]
    return []


def check_train_step() -> list[str]:
    model = torch.nn.Sequential(
        torch.nn.Conv2d(1, 32, 3, stride=2),
        torch.nn.ReLU(),
        torch.nn.AdaptiveAvgPool2d(1),
        torch.nn.Flatten(),
        torch.nn.Linear(32, 2),
    ).cuda()
    opt = torch.optim.AdamW(model.parameters())
    x = torch.randn(64, 1, 240, 320, device="cuda")
    torch.cuda.reset_peak_memory_stats()
    start = time.perf_counter()
    with torch.autocast("cuda", dtype=torch.bfloat16):
        loss = model(x).float().pow(2).mean()
    loss.backward()
    opt.step()
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start
    peak = torch.cuda.max_memory_allocated() / 2**20
    print(f"step     bf16 conv+linear fwd/bwd  loss {loss.item():.4f}  {elapsed * 1e3:.0f} ms  peak {peak:.0f} MiB")
    return [] if torch.isfinite(loss).item() else ["train step produced a non-finite loss"]


def check_disk() -> list[str]:
    errors = []
    for name in ("data", "runs"):
        target = (ROOT / name).resolve()
        free = shutil.disk_usage(target).free / 2**30
        print(f"disk     {name} -> {target}  {free:.0f} GiB free")
        if free < MIN_FREE_GB:
            errors.append(f"{name} has {free:.0f} GiB free, under {MIN_FREE_GB}")
    return errors


def main() -> int:
    errors = check_gpu()
    if not errors:
        errors += check_train_step()
    errors += check_disk()
    for e in errors:
        print(f"FAIL     {e}")
    print("OK" if not errors else f"{len(errors)} check(s) failed")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
