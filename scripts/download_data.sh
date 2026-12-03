#!/usr/bin/env bash
# Download the datasets that report.md marks as obtainable with no terms step. Safe to rerun: both tools resume.
# Usage: scripts/download_data.sh vrgaze | rit-eyes
set -euo pipefail
cd "$(dirname "$0")/.."

case "${1:-}" in
vrgaze)
	# 83.15 GB. Public and ungated, so send no token.
	env -u HF_TOKEN -u HUGGING_FACE_HUB_TOKEN HF_HUB_DISABLE_IMPLICIT_TOKEN=1 \
		uv run --no-sync hf download gazeshift/VRGaze --repo-type dataset --local-dir data/vrgaze
	;;
rit-eyes)
	# The host is too slow for the 77.6 GB of zips, so read every head's metadata and renders of S-General
	# with range requests: 13.2 GB over the network, 49.5 GB of TIFFs on disk. A stopped run leaves every
	# head with about the same number of frames, and a rerun fetches only what is missing.
	uv run --no-sync python -m near_gaze.datasets.rit_eyes fetch --set s-general --per-head 2000 --dst data/rit-eyes
	;;
nymeria)
	# CC BY-NC 4.0, accepted by the operator on 2026-12-02. Reads the operator's link file at
	# data/nymeria/Nymeria_download_urls.json, whose signed URLs expire on 2026-12-16. One sequence for each of the
	# 236 participants, and only et.vrs and the two gaze CSVs of it: 53.0 GB over the network, 55.9 GB on disk.
	uv run --no-sync python -m near_gaze.datasets.nymeria plan
	uv run --no-sync python -m near_gaze.datasets.nymeria fetch
	;;
*)
	echo "usage: $0 vrgaze | rit-eyes" >&2
	exit 2
	;;
esac
