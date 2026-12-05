Read /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/worker.md before anything else.

Goal: the near-gaze project tested how far a near-eye gaze model can go with public data and one 16 GB GPU. Every model trained on its renders moves its output over 0.35 to 0.42 of the real yaw range. The camera fit, the number of heads, the number of frames, the lids, the brightness, and the eye geometry were each changed, and the gain did not move. What is left is how the renders look next to real images. This slice finds which difference in look compresses the output, or shows that none of the plain ones does. You own it.

Work in `/cache/Workspace/ziwon/near-gaze`. Read `reports/shared-rules.md` first and follow it. Then read `docs/topics/synthetic-real-gap.md`, `reports/phase2/mpfb-heads.md`, `reports/phase2/eye-geometry.md`, and the look section of `reports/phase2/matched-render-pilot.md`. Open `docs/images/mpfb-heads-gate.jpg` and `docs/images/eye-geometry-limbus.jpg` and look at them: real frames show a ring of 8 to 10 glints and low contrast between iris and sclera, and the renders show no ring and strong contrast.

Your slice is `appearance-gap`. You may edit only these files:
- `scripts/render_mpfb.py`, `near_gaze/datasets/mpfb.py`, and `tests/test_mpfb.py`. Every existing config must still give the same render plan and the same cache. Put new behaviour behind new config keys whose defaults keep the old behaviour, and keep the test that shows it passing.
- new config files under `configs/` that start with `mpfb_app_`
- `reports/followup/appearance-gap.md`, and figures under `reports/followup/` of at most 300 KB each

What to do:
1. Start with a diagnostic that trains nothing. Apply the supervised VRGaze baseline (`runs/vrgaze_supervised`, 3 seeds) to the render caches: the pilot, the MPFB 16-head 1,000-frame set, and the anatomical-eye set. Report its gain, correlation, and offset on each axis against the render labels. Write before you run it what each outcome would mean.
2. Measure how the renders differ from real frames of training subjects, with image statistics that need no gaze label: the glints, the contrast between iris and sclera and between lashes and skin, sharpness, noise, vignetting, how much of the frame the eye fills, and the pupil size. Rank the differences by size.
3. Test at most four factors, one at a time, largest first. For each, change the render or the image, build the 16-head 1,000-frame set again, train the same recipe as `configs/mpfb_heads20_frames1000.toml` with 3 seeds, and score the 6 validation subjects. Compare with that set: 13.53 ± 0.15° frame p50, yaw gain 0.37, pitch gain 0.17, correlations 0.85 and 0.67. Report the same breakdown.
4. Write before each factor's training what you expect and what result counts as "this factor is a cause". Write before the first factor what would make you stop early.
5. If more than one factor helps, run them together once.

Report every gain as measured. Another worker is checking whether VRGaze labels overstate eye rotation, which would cap the gain of a perfect model near 0.74 to 0.85. Mention that cap where it matters, and do not rescale anything by it.

Do not score the 7 test subjects, and do not rerun the Phase 3 teacher or the Phase 4 student. The coordinator decides that from your result.

Keep the whole slice under about 5 GPU hours.

Done when: `reports/followup/appearance-gap.md` exists in the format of `reports/shared-rules.md`, and `uv run --no-sync pytest -q tests/test_mpfb.py` exits 0. A non-zero exit of that command means the task is not done.
