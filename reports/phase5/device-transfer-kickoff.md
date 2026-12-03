Read /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/worker.md before anything else.

Goal: the near-gaze project tests how far a near-eye gaze model can go with public data and one 16 GB GPU. Its third question is how far a model trained on one device carries over to a device with a different camera setup, and how much data a new device needs. Phase 5 answers it with a curve of error against the amount of labeled data from the new device. You own it.

Work in `/cache/Workspace/ziwon/near-gaze`. Read `reports/shared-rules.md` first and follow it. Then read `research.md` sections 4 (Phase 5), 5, and 6, `reports/phase1/nymeria.md`, `reports/phase1/vrgaze.md`, and `reports/phase1/train-eval.md`.

Your slice is `device-transfer`. You may edit only these files:
- `near_gaze/transfer.py`
- `tests/test_transfer.py`
- config files under `configs/` that start with `transfer_`
- `reports/phase5/device-transfer.md`, and figures under `reports/phase5/` of at most 300 KB each

The two devices:
- Source: Project Aria Gen 1 glasses, `data/cache/nymeria/240x320s12`, 235,045 binocular pairs at 240x320 from 236 subjects. Its gaze labels are the output of a Meta model, not targets the subject looked at. The cache is CC BY-NC 4.0.
- Target: VRGaze, a VR headset with an off-axis camera below each eye, `data/cache/vrgaze/r200s2`, 200x200, with labels from on-screen targets. The supervised ResNet-18 baseline trained on its 55 training subjects scores 2.84 ± 0.13° frame p50 on its 7 test subjects.

`research.md` asks for a model made on Aria applied to a device with another camera setup. So Nymeria is the source and VRGaze is the target, and every error on the target is measured against target-based labels.

What to measure, all on the 7 VRGaze test subjects:
1. A source model trained on Nymeria, with a split by subject that you define. Report its error on held-out Nymeria subjects, and say that this error is against model-output labels.
2. No adaptation: the source model on VRGaze as it is.
3. Adaptation with unlabeled VRGaze images only. `near_gaze/teacher.py` holds a self-distillation method that you may import.
4. Fine-tuning with labels from N VRGaze training subjects, for N from 1 to 55 in about six steps, with nested draws of subjects per seed.
5. The same N subjects with no source model, trained from scratch. The gap between 4 and 5 is what the source device is worth.
6. The curve of error against N for 4 and 5, as a figure and a table. State at which N the source model stops helping.

Decide how to bring the two image sizes and the two camera views together, and justify the choice on the validation subjects. If the budget allows, add the reverse direction, VRGaze to Nymeria, and say that its error is against model-output labels.

Keep the whole slice under about 10 GPU hours.

Done when: `reports/phase5/device-transfer.md` exists in the format of `reports/shared-rules.md`, and `uv run --no-sync pytest -q tests/test_transfer.py` exits 0. A non-zero exit of that command means the task is not done.
