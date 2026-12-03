Read /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/worker.md before anything else.

The poteto-mode skill is at /home/aaron/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/poteto-mode/SKILL.md.

Goal: the near-gaze project tests how far a near-eye gaze model can go with public data and one 16 GB GPU. Its recipe, from the DistillGaze paper, adapts a pretrained vision backbone with labels from synthetic images only, plus real images without their labels. Phase 3 is the centre of that recipe: the teacher adaptation. You own it. The project question it answers is whether the recipe works on one 16 GB GPU with the synthetic data that the public can get, and what error it reaches.

Work in `/cache/Workspace/ziwon/near-gaze`. Read `reports/phase1/brief.md` in full first. Its contract, shared-resource rules, code rules, and evidence rules apply to you, with the changes that this kickoff names. Then read, in this order: `research.md` sections 3.2, 4 (Phase 3), 5, and 6. `reports/phase2/synthetic-baseline.md` and `reports/phase2/matched-render-pilot.md`, which explain why synthetic-only models fail on VRGaze. `reports/phase1/train-eval.md` for the harness. The method section of the DistillGaze paper, saved as text at `reports/phase0/evidence/backbones/arxiv_2604.02509.txt`.

Your slice is `teacher-adaptation`. You may edit only these files:
- `near_gaze/teacher.py`, and `near_gaze/adapt.py` if you need a second module
- `tests/test_teacher.py`, `tests/test_adapt.py`
- config files under `configs/` that start with `teacher_`
- `reports/phase3/teacher-adaptation.md`

Another worker owns the harness files (`near_gaze/train.py`, `evaluate.py`, `splits.py`, `model.py`, `metrics.py`). Import from them. Do not edit them. If you need a change there, say so in your report and work around it inside your own module.

What exists:
- The backbone. The operator approved DINOv2 as the default teacher (Apache 2.0, no terms). `timm` 1.0.31 is in the project environment and offers `vit_small_patch14_dinov2` and `vit_base_patch14_dinov2`. The Hugging Face cache is on `/data`. DINOv3 is off limits until the operator accepts its license. The paper uses DINOv3 ViT-B, so DINOv2 is a departure that your report must state.
- Real images: `data/cache/vrgaze/r200s2`, 626,357 binocular pairs at 200x200, 61 training subjects and 7 official test subjects. The supervised baseline holds out 6 training subjects for validation with `val_subjects = 6` and `split_seed = 0`. Use the same split.
- Synthetic images with labels: `data/cache/rit-eyes/s-general` (48,000 renders, 24 heads, the wrong camera view) and `data/cache/swirski/pilot` (4,000 renders, one head, an estimated VRGaze camera view).
- Reference numbers, frame p50 with both eyes on `label_ok`. Supervised ResNet-18: 2.84 plus or minus 0.13 degrees on the 7 test subjects, 3 seeds. Synthetic-only ResNet-18: 16.84 plus or minus 0.34 degrees on the test subjects from S-General, and 17.12 and 13.89 degrees on the 6 validation subjects from S-General and from the pilot renders. A constant straight-ahead guess: 18.63 degrees.

Rules of the experiment:
- No real gaze label reaches training, and none reaches model selection, in any condition that claims to be label-free. Make a test fail if one does. Phase 2 found that held-out synthetic frames do not track the real error, so state your label-free selection rule before you run, for example a fixed schedule with the last checkpoint.
- Develop on the 6 validation subjects. Touch the 7 test subjects only for the configurations that you fix in writing before you score them, with 3 seeds each.
- Record the batch size, any gradient accumulation, the peak VRAM, and the wall-clock time of every experiment. `research.md` requires all of it. Another worker shares the GPU for a while, and an unrelated process holds about 4.5 GB of VRAM. Say next to each timing number whether the GPU was shared.
- Write a run plan with estimated GPU time before the first run. Keep the whole slice under about 10 GPU hours. If a condition cannot fit in 16 GB or in that budget, say what did not fit and why. That is a result.

What to measure, following `research.md` Phase 3:
1. Condition (a): the frozen backbone with a linear probe trained on synthetic labels.
2. Condition (b): the backbone fine-tuned on synthetic labels only.
3. Condition (c): synthetic labels plus self-distillation on unlabeled real images, following the paper's method as closely as one 16 GB GPU allows. List every departure from the paper.
4. A supervised reference with the same backbone, fine-tuned on real VRGaze labels. Without it nobody can tell the backbone's effect from the method's effect.
5. For each condition, the `evaluate breakdown` view: how far the output follows true yaw and true pitch, and how much of the error is an offset. The pilot model followed only 0.36 of the yaw range and 0.23 of the pitch range. Say whether adaptation changes that.
6. Start with ViT-S. Run ViT-B for the conditions where it matters, if the budget allows.

Decide which synthetic source each condition uses, S-General, the pilot renders, or both, and justify the choice with a short pilot run on the validation subjects.

`research.md` section 6 sets the success test: condition (c) beats condition (b) on held-out subjects, consistently over seeds. Missing it is not a failure of your slice. Report why it was missed and what the bottleneck is.

End your report with what you recommend the project do next, backed by your numbers.

Finish as the brief says, with your report at `reports/phase3/teacher-adaptation.md`.
