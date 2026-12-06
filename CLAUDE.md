# near-gaze

`research.md` is the task brief. Read it before any work. Section 7 lists the cases where you stop and ask. `report.md` holds the results so far. Its section "결정 기록" lists what the operator decided after Phase 0, and those decisions override `research.md` where the two differ.

## Commands

- `scripts/setup.sh` creates the storage links, installs the environment, and runs the environment check. You can rerun it safely.
- `uv run python scripts/check_env.py` checks the GPU kernels, one bf16 train step, and free disk space. It exits 1 on failure.
- `scripts/download_data.sh vrgaze` downloads a dataset that needs no terms step. You can rerun it safely.
- `uv run --no-sync pytest -q` runs the tests.
- `scripts/gpu.sh <command>` runs one GPU job at a time. Put it in front of every command that uses the GPU.
- `python3 scripts/make_readme_figures.py` redraws the README figures under `assets/readme/`. It stops if a number it draws is no longer in `report.md`.

## Code layout

- `near_gaze/gaze.py` defines the one gaze convention. `near_gaze/cache.py` defines the on-disk sample format. Every dataset adapter, model, and metric goes through these two files.
- `near_gaze/datasets/` holds one adapter per dataset. Each adapter converts raw data into a cache under `data/cache/`.
- `reports/phase<N>/` holds the worker briefs and the per-slice reports for each phase.
- `README.md` and `docs/` present the results by experiment and by topic. Their numbers are copied from `report.md` and `reports/`. Change the source first, then the copy.

## Disk layout

The repo sits on `/cache`, which has under 3 GiB free. Large files go to `/data/near-gaze/` through three gitignored symlinks that `scripts/setup.sh` creates:

- `.venv` points to `/data/near-gaze/venv`.
- `data` points to `/data/near-gaze/data`. Put every dataset download here.
- `runs` points to `/data/near-gaze/runs`. Put checkpoints, logs, and feature caches here.

Write nothing large to any other path in the repo. The shell also sets `UV_CACHE_DIR=/data/uv-cache` and `HF_HOME=/data/LLM/models/hugging-face`.

## GPU

The machine has one NVIDIA RTX 5080 with 16 GiB and compute capability `sm_120`. `pyproject.toml` pins `torch` and `torchvision` to the PyTorch `cu130` index. That build ships `sm_120` kernels, and `scripts/check_env.py` fails if a later build drops them.
