Read /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/worker.md before anything else.

Goal: the near-gaze project tests how far a near-eye gaze model can go with public data and one 16 GB GPU. Phases 2 and 3 both found the same bottleneck: the only clean renderer has one head, and a model trained on its renders moves its output over less than half of the real gaze range. An asset survey found one source of many heads with no license limit, MPFB2 with CC0 assets. This slice tests whether renders of many MPFB2 heads remove the bottleneck. You own it.

Work in `/cache/Workspace/ziwon/near-gaze`. Read `reports/shared-rules.md` first and follow it. Then read `reports/phase2/matched-render-pilot.md`, the MakeHuman / MPFB2 sections and the shortlists of `reports/phase2/head-models.md` and `reports/phase2/eye-assets.md`, and `reports/phase2/head-count.md`.

Your slice is `mpfb-heads`. You may edit only these files:
- `near_gaze/datasets/mpfb.py`
- `scripts/setup_mpfb.sh` and `scripts/render_mpfb.py`
- `tests/test_mpfb.py`
- config files under `configs/` that start with `mpfb_`
- `reports/phase2/mpfb-heads.md`, and figures under `reports/phase2/` of at most 300 KB each

Tools and downloads go under `/data/near-gaze/tools/`, renders under `data/mpfb/`, and caches under `data/cache/mpfb/`. Blender 4.5.17 is at `/data/near-gaze/tools/blender`.

Rules for the assets:
- Use only assets whose own license line says CC0. Record the URL, the SHA-256, and the license line of every file you download. Verify a download against a published checksum when one exists.
- Create no account and accept no terms. If an asset you want needs either, name it in your report and go on without it.

What to do:
1. Install MPFB2 into that Blender and generate heads from a script, with a seed per head.
2. Render one eye through the VRGaze camera that the pilot fitted, with the pilot's lights and exposure. The cameras are infrared: choose a conversion from the visible-light textures and state it. Check every frame's gaze label against the posed eye in Blender, as `near_gaze/datasets/swirski.py` does.
3. First gate, about 4 heads and 200 frames: a sheet that puts renders next to real VRGaze frames, and the label check. State before you render what makes you go on or stop.
4. Then at least 16 heads and 4,000 frames in all, the pilot's frame count. `reports/phase2/head-count.md` shows that the gain from more heads flattens near 10.
5. Train the pilot's model and schedule (`configs/swirski_pilot.toml`) on the new renders, 3 seeds, and score the 6 validation subjects. Compare with the pilot: 13.89 ± 0.25° frame p50, with an output that follows 0.36 of true yaw and 0.23 of true pitch. Report the same breakdown.
6. If the budget allows, add a point with the same heads and more frames, to separate the number of heads from the number of frames.

Do not score the 7 test subjects, and do not rerun the Phase 3 teacher conditions. The coordinator decides that from your result.

Keep the renders under about 4 GPU hours and the training under about 2.

Done when: `reports/phase2/mpfb-heads.md` exists in the format of `reports/shared-rules.md`, and `uv run --no-sync pytest -q tests/test_mpfb.py` exits 0. A non-zero exit of that command means the task is not done.
