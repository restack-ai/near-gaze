#!/usr/bin/env bash
# Runs one command while holding the project's GPU lock, so that one job uses the GPU at a time.
# Usage: scripts/gpu.sh uv run --no-sync python -m near_gaze.train --config configs/x.toml --seed 0
set -euo pipefail
exec flock /data/near-gaze/runs/.gpu.lock "$@"
