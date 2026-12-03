#!/usr/bin/env bash
# Safe to rerun. Keeps the venv, datasets, and run outputs on a large disk and links them into the repo.
set -euo pipefail
cd "$(dirname "$0")/.."

store="${NEAR_GAZE_STORE:-/data/near-gaze}"
mkdir -p "$store/data" "$store/runs"
[ -x "$store/venv/bin/python" ] || uv venv --python 3.11 "$store/venv"
ln -sfn "$store/venv" .venv
ln -sfn "$store/data" data
ln -sfn "$store/runs" runs

uv sync
uv run python scripts/check_env.py
