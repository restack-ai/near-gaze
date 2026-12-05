Read /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/worker.md before anything else.

Goal: the near-gaze project tested how far a near-eye gaze model can go with public data and one 16 GB GPU. Its diagnoses all lean on one measure, the gain: how far a model's output moves per labeled degree on VRGaze. Two results suggest that a labeled VRGaze degree may be larger than a degree of eye rotation. If so, the gain of even a perfect model is below 1, and the project has been reading its own results against the wrong mark. This slice finds out whether that is true and by how much. You own it.

Work in `/cache/Workspace/ziwon/near-gaze`. Read `reports/shared-rules.md` first and follow it. Then read `reports/phase2/eye-geometry.md`, `reports/phase5/device-transfer.md`, `reports/phase1/vrgaze.md`, `reports/phase1/nymeria.md`, and `reports/phase0/vrgaze.md`.

The two results. (1) `reports/phase2/eye-geometry.md` measured that real VRGaze pupils move 0.74 to 0.85 as far per labeled degree as an anatomical eye's. (2) `reports/phase5/device-transfer.md` measured that a model trained on Nymeria follows 0.58 of the labeled yaw and 0.44 of the labeled pitch on VRGaze. Neither proves a label-scale difference. A gap between the two devices' images could also lower a gain. This is the coordinator's hypothesis, and the coordinator's last one was mostly wrong. Test it, do not assume it.

You may write only `reports/followup/label-scale.md` and figures under `reports/followup/` of at most 300 KB each. Put scripts and intermediate files under `data/_scratch/label-scale/`. Edit no code in the repo. You should need no GPU. If you do, use `scripts/gpu.sh` and stay under half a GPU hour.

What to do:
1. Write first what each outcome would mean. For example: if only the labels differ in scale, the gain of a Nymeria model on VRGaze times the gain of a VRGaze model on Nymeria should be near 1. If the images differ, both gains fall below 1.
2. Measure both gains from the predictions that Phase 5 saved (`runs/transfer_source`, `runs/transfer_reverse_none`, and the other `runs/transfer_*` folders), per axis and per seed. Use the validation-side predictions where a folder has them.
3. Find out how VRGaze turns a target on the display into a gaze angle. Read the paper, the dataset card, and the GazeShift code, and quote what you find. Look for the unit, the field of view, the reference point (the eye or the headset centre), and whether the value is an angle or a tangent. Check the adapter `near_gaze/datasets/vrgaze.py` against it.
4. Measure eye rotation on real frames without using a label, for example from how the limbus ellipse flattens as the eye turns away from the camera. `data/_scratch/eye-geometry/` holds a limbus measure you can reuse. Compare that rotation with the labels, on VRGaze training subjects and on Nymeria training participants, so that the report can say which dataset departs from anatomy.
5. State the verdict: whether VRGaze labels and eye rotation differ in scale, by what factor on each axis, and with what uncertainty. If they do, show from saved predictions only what the gains of the main models become when read against rotation instead of labels: the Phase 2 pilot, the MPFB sets, the Phase 3 teachers, and the Nymeria model. That table is a diagnostic. It changes no reported error.

Read labels of training and validation subjects only. Do not score or read the 7 test subjects.

Done when: `reports/followup/label-scale.md` exists in the format of `reports/shared-rules.md`. Your final message is short: `PASS`, `ISSUES`, or `BLOCKED`, the report path, and at most ten lines on what the coordinator must know.
