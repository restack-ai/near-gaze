Read /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/worker.md before anything else.

Goal: the near-gaze project tests how far a near-eye gaze model can go with public data and one 16 GB GPU. Every model trained on its renders moves its output over about 0.4 of the real yaw range, whatever the renderer, the number of heads, or the number of frames. This slice tests one cause that all of those renders share: the geometry of the rendered eye. You own it.

Work in `/cache/Workspace/ziwon/near-gaze`. Read `reports/shared-rules.md` first and follow it. Then read `reports/phase2/mpfb-heads.md` in full, and the camera fit and the label-scaled run in `reports/phase2/matched-render-pilot.md`.

The premise to test. `reports/phase2/mpfb-heads.md` measured that a rendered pupil travels 2.17 px per degree of yaw at 400 px, and a real VRGaze pupil 1.57 px. The coordinator divided each by the iris diameter from the same report's limbus radii: about 0.024 iris diameters per degree in the MPFB renders and 0.016 in real frames. That ratio does not depend on the camera. A rotation centre about 10 mm behind the pupil and an iris about 11.7 mm wide give 0.015. So the real eyes look anatomical and the rendered eyes do not. This is an inference from another worker's numbers, and the two anatomy constants are from memory. Treat it as a hypothesis, not a fact.

Your slice is `eye-geometry`. You may edit only these files:
- `scripts/render_mpfb.py`, `near_gaze/datasets/mpfb.py`, and `tests/test_mpfb.py`. Runs on disk and in the reports depend on the existing configs, so every existing config must still give the same render plan. Put new behaviour behind new config keys whose defaults keep the old behaviour, and show that with a test.
- new config files under `configs/` that start with `mpfb_geo_`
- `reports/phase2/eye-geometry.md`, and figures under `reports/phase2/` of at most 300 KB each

What to do:
1. Before any render, measure the premise. Read the eye geometry out of both Blender scenes, the pilot's Swirski eye and the MPFB eye: the distance from the eye's rotation centre to the pupil centre, the iris diameter, the eyeball radius, all in mm, and the camera's magnification at the eye in px per mm. Measure the pupil travel per degree over the iris diameter in the pilot renders, the MPFB renders, and real VRGaze frames of training subjects. Fetch a source for the anatomy of a real eye and quote it. Do not rely on memory or on the numbers above.
2. State what you find. If the rendered eyes are anatomical and the premise is false, stop there, say what else could explain the factor of 1.4 to 1.7, and report.
3. If the premise holds, correct the MPFB eye so that its geometry matches the anatomy, and refit whatever the old geometry had forced, such as the eye scale or the camera distance. Fit against anatomy and against image measures that need no gaze label, such as the limbus size. A gaze label of a training subject may serve only as a check after the fit, as in the pilot, and the report must flag each such use.
4. Render the 16-head, 1,000-frame set again with the corrected eye (`configs/mpfb_heads20_frames1000.toml` is the uncorrected one). Train the same recipe with 3 seeds and score the 6 validation subjects. Compare with the uncorrected set: 13.53 ± 0.15° frame p50, yaw gain 0.37, pitch gain 0.17, correlations 0.85 and 0.67. Report the same breakdown.
5. Write before the training runs what you expect and what result would count as "the eye geometry was a cause".

Do not score the 7 test subjects, and do not rerun the Phase 3 teacher conditions.

Keep the whole slice under about 2 GPU hours.

Done when: `reports/phase2/eye-geometry.md` exists in the format of `reports/shared-rules.md`, and `uv run --no-sync pytest -q tests/test_mpfb.py` exits 0. A non-zero exit of that command means the task is not done.
