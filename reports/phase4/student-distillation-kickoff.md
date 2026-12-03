Read /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/worker.md before anything else.

Goal: the near-gaze project tests how far a near-eye gaze model can go with public data and one 16 GB GPU. Its recipe ends by distilling the adapted teacher into a model small enough for a device. Phase 4 answers whether a student of at most 1M parameters keeps the teacher's accuracy, and what such a student costs to run. You own it.

Work in `/cache/Workspace/ziwon/near-gaze`. Read `reports/shared-rules.md` first and follow it. Then read `research.md` sections 3.2, 3.4, 4 (Phase 4), 5, and 6, `reports/phase3/teacher-adaptation.md`, and the student part of the DistillGaze paper, saved as text at `reports/phase0/evidence/backbones/arxiv_2604.02509.txt`.

Your slice is `student-distillation`. You may edit only these files:
- `near_gaze/student.py`
- `tests/test_student.py`
- config files under `configs/` that start with `student_`
- `reports/phase4/student-distillation.md`

What exists:
- Teachers from Phase 3 under `runs/teacher_*/seed*/`, loaded by `near_gaze/teacher.py`. Two of them matter here. `teacher_s_supervised` is DINOv2 ViT-S fine-tuned on real VRGaze labels: 2.56 ± 0.12° frame p50 on the 7 test subjects. `teacher_b_distill_pilot` is DINOv2 ViT-B trained on synthetic labels plus unlabeled real images, condition (c): 14.07 ± 1.48° without calibration and 3.12 ± 0.44° after the 9-frame calibration.
- Real images: `data/cache/vrgaze/r200s2`. The supervised ResNet-18 baseline (11.2M parameters) scores 2.84 ± 0.13° on the test subjects.

What to measure:
1. A student of at most 1M parameters, with one backbone shared by both eyes. Choose the architecture and justify it with a short pilot on the validation subjects.
2. Distillation from the label-free teacher `teacher_b_distill_pilot` on unlabeled real images. This chain must stay free of real labels. Report the student against its teacher both without calibration and after the 9-frame calibration.
3. Distillation from the real-label teacher `teacher_s_supervised`. This chain uses real labels through its teacher, so mark it as a reference. It answers whether a 1M student can hold a good teacher's accuracy, apart from the weakness of the label-free teacher.
4. The same student trained on real labels with no teacher. Without it nobody can tell a limit of the student's size from a loss in distillation.
5. The head ablation of `research.md` section 3.4: direct regression against the combined loss with 3° bins.
6. For the final student: parameter count, FLOPs, and CPU inference time on one thread, with the input size and batch size stated.

`research.md` section 6 sets the success test: the student's median error stays within 15% of its teacher's on held-out subjects. Missing it is not a failure of your slice. Report why and what the bottleneck is.

You may cache teacher outputs under `runs/` once and train students from the cache. Keep the whole slice under about 8 GPU hours.

Done when: `reports/phase4/student-distillation.md` exists in the format of `reports/shared-rules.md`, and `uv run --no-sync pytest -q tests/test_student.py` exits 0. A non-zero exit of that command means the task is not done.
