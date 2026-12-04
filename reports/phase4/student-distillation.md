# Phase 4 slice: student-distillation

Goal: answer the project question that Phase 4 owns. Does a student of at most 1M parameters, one backbone shared by both eyes, keep its teacher's accuracy on held-out VRGaze subjects, and what does it cost to run? The teachers are the Phase 3 DINOv2 models. `teacher_b_distill_pilot` (ViT-B, condition (c)) never read a real label. `teacher_s_supervised` (ViT-S) was fine-tuned on real VRGaze labels and serves as a reference.

VRGaze has no license. Every number below depends on it and is research evaluation only.

## Result

Measured on the 7 VRGaze test subjects, both eyes, `label_ok` (58,295 pairs), frame p50, mean ± sample SD over 3 seeds. Student seed k learns from teacher seed k. The calibrated column is the Phase 3 9-frame affine calibration, a separate condition. Every student is a ResNet-18 at quarter width, 711,331 parameters, one backbone shared by both eyes.

| condition | teacher, uncalibrated | student, uncalibrated | ratio per seed | teacher, calibrated | student, calibrated | ratio per seed | success test |
| --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| label-free: `teacher_b_distill_pilot` → `student_b_distill` | 14.07 ± 1.48° | 14.30 ± 1.50° | 1.015 to 1.018 | 3.12 ± 0.44° | 3.28 ± 0.43° | 1.044 to 1.062 | met, both |
| reference: `teacher_s_supervised` → `student_s_distill` | 2.56 ± 0.12° | 2.70 ± 0.06° | 1.016 to 1.114 | 1.53 ± 0.01° | 1.85 ± 0.01° | 1.199 to 1.227 | met uncalibrated, not calibrated |
| reference: real labels, no teacher → `student_labels` | 2.56 ± 0.12° | 2.82 ± 0.05° | 1.068 to 1.159 | 1.53 ± 0.01° | 1.93 ± 0.07° | 1.195 to 1.303 | not met |

- **The label-free student keeps its teacher's accuracy, with and without calibration (measured).** It copies the teacher to a median 0.53 ± 0.05° on every test frame, and that is small next to the teacher's own 14° and 3.1°. No real label reached its training, its schedule, or the choice of its architecture.
- **With a good teacher, the 0.7M student keeps the median and loses the tail (measured).** Distilled from the real-label ViT-S, it is within 11% of its teacher uncalibrated. Calibrated it is 21% worse, and its frame p95 rises from 5.13° to 7.40°. On the 6 validation subjects it is 39% worse uncalibrated, 6.28 ± 0.24° against 4.53 ± 0.01°. Its extra error sits in a few unseen subjects: id103 2.3° → 5.5° and id229 3.5° → 5.5°, while id018 and id226 improve. That is why the pooled test median hides it.
- **The bottleneck is how far a small CNN trained on 55 subjects carries to new subjects. It is not distillation, and size is only part of it (measured, cause inferred).** At the same size, distillation from the ViT-S teacher beats the real labels on four of the five summaries: 2.70° against 2.82°, p95 7.40° against 8.31°, calibrated 1.85° against 1.93°, validation 6.28° against 6.85°. E50U50 goes the other way, 2.70° against 2.62°. The student copies its teacher 5 times more closely on the subjects it trained on than on new ones: 0.43° against 2.13° on test (fit table below). Making the student 16 times wider closes 39% of the validation gap to the teacher: 6.10° at 0.7M, 5.73° at 2.8M, 5.49° at 11.2M, against 4.53°.
- **Head ablation (research.md section 3.4).** By the rule fixed before the runs, the 3-degree bins head makes no consistent difference to the test median in the two distillation chains, and is worse with real labels (2.98 ± 0.15° against 2.82 ± 0.05°). It does lower the tail wherever the targets span the full gaze range: test p95 6.41° against 7.40° from the ViT-S teacher and 7.42° against 8.31° from labels, validation p50 5.39° against 6.28° and 5.40° against 6.85°.
- **Cost of the student (measured).** 711,331 parameters, 0.57 GFLOPs per binocular pair at 200 x 200, and 15.2 ms per pair on one performance core of an Intel Core Ultra 9 285K, batch 1 pair (21.8 ms on an efficiency core). The ViT-B teacher takes 85.4M parameters, 92.3 GFLOPs, and 707 ms. Training one student takes 11.6 min and 3.8 GiB on the RTX 5080.

The slice used 6.0 GPU hours of the 8-hour budget. Every number depends on VRGaze, which has no license. The label-free chain also depends on the Swirski renders (MIT code, CC0 head) and DINOv2 (Apache 2.0) through its teacher. No number depends on RIT-Eyes or Nymeria.

## What exists

Files I created. I changed no other file in the repo.

| file | what it is |
| --- | --- |
| `near_gaze/student.py` | `StudentNet`: a timm CNN with one input channel, shared by both eyes, a per-eye head (`direct` unit vector or 3-degree `bins`), and for feature distillation a projector that only training uses. `cache-teacher` writes each teacher seed's per-eye predictions and features for every pair of the cache. `train` trains a student on teacher targets or real labels for a fixed number of steps, keeps the last step, and scores validation. `score`, `table`, and `compare` give the scores, the 9-frame calibration, and the per-seed success test. `cost` gives parameters, FLOPs, and one-thread CPU time. |
| `tests/test_student.py` | 15 tests. The label-free chain from teacher to cached targets to student, for both heads and with feature distillation. The real-label student does read labels. `label_free` refuses labels and a supervised teacher. Cached targets sit on their rows. Mirrored slots. Every untrained student looks straight ahead. The bins head. The calibration undoes any affine distortion. Every `configs/student_*.toml` has at most 1M parameters at inference. |
| `configs/student_pilot_{resnet18q,mbv2,mnas,lcnet}.toml` | The four pilot backbones, seed 0, label-free. |
| `configs/student_pilot_resnet18q_{feat,100px}.toml` | The two pilot follow-ups. |
| `configs/student_{b_distill,s_distill,labels}{,_bins}.toml` | The six main conditions. |
| `reports/phase4/student-distillation.md` | This report. |

Outputs, all under `/data` through the repo's symlinks:

- `runs/student_targets/<teacher>/seed<k>/`: `pred.npy` float32 [626,357, 2, 3], `feat.npy` float16 [626,357, 2, D], and `info.json`. 17 GB for the six teacher seeds.
- `runs/student_*/seed<k>/`: `config.toml`, `log.jsonl`, `model.pt` (2.9 MB), `metrics.json`, `pred_<side>.npy`, `<side>.json`.
- `data/_scratch/student-distillation/`: scripts, queue logs, tables (`out/`), the config hashes, the superseded runs, and the smoke runs.

## How to run it

Cache a teacher, train the three seeds of a condition, score the test subjects, and print the tables and the success test:

```
uv run --no-sync python -m near_gaze.student cache-teacher runs/teacher_b_distill_pilot --seeds 0 1 2
for s in 0 1 2; do uv run --no-sync python -m near_gaze.student train --config configs/student_b_distill.toml --seed $s; done
uv run --no-sync python -m near_gaze.student score runs/student_b_distill/seed0 runs/student_b_distill/seed1 runs/student_b_distill/seed2 --side test
uv run --no-sync python -m near_gaze.student table runs/teacher_b_distill_pilot runs/student_b_distill runs/student_b_distill_bins --side test
uv run --no-sync python -m near_gaze.student compare runs/teacher_b_distill_pilot runs/student_b_distill runs/student_b_distill_bins --side test
uv run --no-sync python -m near_gaze.student cost --config configs/student_b_distill.toml --teacher runs/teacher_b_distill_pilot/seed0 runs/teacher_s_supervised/seed0
```

Run every GPU command through `scripts/gpu.sh`. `bash data/_scratch/student-distillation/scripts/queue.sh "<cmd>" ...` runs a list of commands that way, one lock per command, with `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`. A main run takes about 12 min on a free GPU and a test scoring about 20 s per seed. `bash data/_scratch/student-distillation/scripts/collect.sh` prints the pilot table, the main tables on both sides, the per-seed success tests, and the GPU time. The diagnostics run on their own, each through the GPU lock:

```
scripts/gpu.sh env PYTHONPATH=. uv run --no-sync python data/_scratch/student-distillation/scripts/size_check.py data/_scratch/student-distillation/configs/student_size_half.toml 0
scripts/gpu.sh env PYTHONPATH=. uv run --no-sync python data/_scratch/student-distillation/scripts/fit_gap.py runs/student_b_distill runs/student_s_distill runs/student_labels runs/student_size_half
PYTHONPATH=. uv run --no-sync python data/_scratch/student-distillation/scripts/leak_sabotage.py
PYTHONPATH=. uv run --no-sync python data/_scratch/student-distillation/scripts/init_check.py configs/student_pilot_mnas.toml
```

## What I verified

The dated subsections below were written at the times they name, on 2026-12-03 KST. The subsections marked measured were written on 2026-12-04 after the last run, from the commands they name.

### Run plan and expectations, written at 18:38 before the first experiment run

#### What I knew at 18:38

- Teachers, 7 test subjects, `label_ok`, both eyes, frame p50, 3 seeds, recomputed by `near_gaze.student table` from the saved Phase 3 predictions: `teacher_b_distill_pilot` 14.07 ± 1.48° uncalibrated and 3.12 ± 0.44° with the 9-frame affine calibration; `teacher_s_supervised` 2.56 ± 0.12° and 1.53 ± 0.01°. On the 6 validation subjects: 14.18 ± 1.40° and 5.10 ± 0.73°; 4.53 ± 0.01° and 2.56 ± 0.02°. These match `reports/phase3/teacher-adaptation.md` to the hundredth, so my reimplementation of the calibration is the Phase 3 one.
- The supervised ResNet-18 baseline (11.2M parameters) scores 2.84 ± 0.13° on test. Its validation error stopped improving after 3 epochs.
- Costs measured at 18:25 on an idle CPU (load average 1.3 on 24 cores), one thread, one pair of 200 x 200 images, timm backbones with one input channel and a linear head of 3 outputs (`data/_scratch/student-distillation/scripts/arch_cost.py`):

| backbone | parameters | GFLOPs per pair | CPU ms per pair, p50 |
| --- | ---: | ---: | ---: |
| ResNet-18 at quarter width, channels 16-32-64-128 | 711,331 | 0.570 | 13.5 |
| MobileNetV2 x0.5 | 691,235 | 0.322 | 9.7 |
| MnasNet-small | 752,963 | 0.235 | 4.2 |
| LCNet x0.5 | 603,555 | 0.143 | 2.6 |
| MobileNetV3-small x0.75 | 1,019,659 | 0.136 | 2.8 |

- MobileNetV3-small x0.75 is over 1M, so it is out.
- GPU throughput at 18:35, GPU free (`data/_scratch/student-distillation/out/smoke.txt`, `out/bench_teacher.txt`): ViT-B teacher, no gradients, 699 pairs/s; ViT-S 1,859 pairs/s. Students training 256 pairs per step, bf16, weak augmentation: ResNet-18 quarter 4,440 pairs/s at 3.8 GiB peak, LCNet x0.5 6,660 pairs/s at 3.3 GiB, MobileNetV2 x0.5 2,790 pairs/s at 8.6 GiB. The data loader waits under 0.3% of each interval, so the GPU bounds the speed.
- The three smoke runs (300 steps each) trained on real labels to measure speed. They printed a training loss and a validation error. I fixed the four pilot candidates from the cost table before the smoke runs and changed nothing after them. MobileNetV2's loss had not started to fall at step 300.

#### Rules fixed now

- **Pairing.** Student seed k learns from teacher seed k. Every student keeps the last step of a fixed schedule.
- **No real label in the label-free chain.** `student_b_*` configs set `label_free = true`. The code refuses a teacher whose method read real labels and refuses `targets = "labels"`. The teacher's outputs are cached once from images only, over every frame of the cache, and the student trains on every frame of the 55 training subjects with no mask, because every mask is derived from labels. `tests/test_student.py` trains the whole chain, teacher, cached outputs, and student, on two caches with the same images and different labels and masks, and asserts the same student weights.
- **Architecture pilot.** Seed 0, `teacher_b_distill_pilot` seed 0, 4,000 steps of 256 pairs, direct head, 200 px. Candidates: ResNet-18 quarter, MobileNetV2 x0.5, MnasNet-small, LCNet x0.5. The criterion is label-free: the median angle between the student's and the teacher's binocular predictions on every frame of the 6 validation subjects. Among the candidates within 10% of the lowest angle, I take the one with the lowest CPU time. The pilot table also shows the validation error against labels, for information only.
- **Two follow-ups on the chosen backbone,** same schedule and criterion. (i) Feature distillation, `feature_weight = 0.1`: a projector that only training uses regresses the teacher's standardized per-eye features (class token and mean patch token). Adopted if it lowers the angle by 10% or more. (ii) 100 px input, the cache image averaged 2 x 2 inside the model. Adopted if its angle is within 5% of the 200 px angle, because it cuts the FLOPs by about 4.
- **Main conditions,** 3 seeds each, 12,000 steps of 256 pairs (about 6 epochs of the 507,636 training pairs), the pilot's backbone and input, AdamW at 1e-3 with a one-cycle schedule, weight decay 0.05, weak augmentation:

| condition | targets | head |
| --- | --- | --- |
| `student_b_distill` | `teacher_b_distill_pilot`, every training frame | direct |
| `student_b_distill_bins` | the same | 3-degree bins |
| `student_s_distill` (reference: its teacher read real labels) | `teacher_s_supervised`, every training frame | direct |
| `student_s_distill_bins` | the same | 3-degree bins |
| `student_labels` (reference) | real labels, `label_ok` training frames | direct |
| `student_labels_bins` | the same | 3-degree bins |

- **Test.** I score the 7 test subjects only with these six configurations, fixed in a dated paragraph after the pilot and before any test score.
- **Success test, `research.md` section 6.** Per seed, the student's test frame p50 divided by its teacher seed's. Met when every seed's ratio is at most 1.15. For `student_b_distill` I run it twice, uncalibrated and with the 9-frame affine calibration, and never mix the two. For `student_s_distill` the uncalibrated test is the one that counts.
- **Bottleneck.** If `student_labels` is within 15% of `teacher_s_supervised` (2.94° or less on the mean), the student's size is not the bottleneck. If `student_s_distill` misses the test and `student_labels` sits within one seed SD of it, the size is the limit. If `student_labels` is clearly below `student_s_distill`, distillation loses accuracy. If `student_s_distill` passes and `student_b_distill` misses calibrated, the loss is specific to copying the label-free teacher.
- **Head ablation.** Per chain, bins is better (worse) when every bins seed is below (above) every direct seed on test. Otherwise "no consistent difference". The deployed student keeps the direct head unless bins is better in the label-free chain.
- **Calibration** is the Phase 3 one: per subject, 9 random `label_ok` frames fit a 2 x 3 affine map from predicted to labeled yaw and pitch, the subject's other `label_ok` frames score, mean of 20 draws.

#### Run plan with estimated GPU time

| stage | runs | estimate |
| --- | --- | ---: |
| cache `teacher_b_distill_pilot` seed 0 over 626,357 pairs | 1 | 15 min |
| pilot, 4 backbones, 4,000 steps, with validation scoring | 4 | 20 min |
| pilot follow-ups on the chosen backbone | 2 | 8 min |
| cache `teacher_b_distill_pilot` seeds 1 and 2, `teacher_s_supervised` seeds 0 to 2 | 5 | 47 min |
| main conditions, 6 x 3 seeds, 12,000 steps | 18 | 2.4 to 5.4 h, by backbone |
| test scoring | 18 | 10 min |
| total | | 3.9 to 6.9 h |

The budget is 8 h. If the chosen backbone is slow enough that the main stage would push the total past 7.5 h, the bins head runs on the label-free chain and the real-label chain only, and `student_s_distill_bins` is dropped.

#### Expectations

| condition, test, frame p50 | expectation | reason |
| --- | --- | --- |
| pilot | every backbone within 1° to 2° of the teacher. ResNet-18 quarter closest, LCNet farthest by about 20% | dense convolutions fit more per parameter than depthwise ones |
| `student_b_distill`, uncalibrated | 13° to 16°, ratio at most 1.15 on every seed with probability 0.75 | the student copies the teacher's compressed range and pitch offset, which dominate its error |
| `student_b_distill`, calibrated | 3.3° to 4.0° against 3.12°, ratio at most 1.15 with probability 0.5 | calibration removes the shared range and offset, so what is left is the student's copy error on top of the teacher's scatter |
| `student_s_distill` | 2.7° to 3.1° against 2.56°, ratio at most 1.15 with probability 0.5 | a 0.6M network fitting a 22M one on 507,636 pairs |
| `student_labels` | 2.9° to 3.4° | the 11.2M ResNet-18 reached 2.84° with epoch selection by validation labels; this student is 16 times smaller and keeps its last step |
| `student_s_distill` against `student_labels` | 0.1° to 0.4° lower | soft targets on every frame, including the frames that `label_ok` drops |
| bins against direct | no consistent difference, within 0.2°, probability 0.7 | the near-eye labels are dense and bounded within 25°, so the classification term has little to fix |
| calibrated `student_s_distill` and `student_labels` | 1.6° to 1.9° | the teacher is at 1.53° |

### The head now starts straight ahead, and the pilot runs again, written at 20:00

What I had seen: the first three pilot runs. ResNet-18 quarter agreed with its teacher to 0.81° and LCNet x0.5 to 1.23° on the validation frames. MnasNet-small sat at 169°: its training loss stayed at 2.00 from step 500 to step 4,000, and every prediction pointed backward. MobileNetV2 x0.5 had shown the same loss in the smoke run. I stopped the queue before the MobileNetV2 pilot run.

- **Cause (measured).** At the seed-0 initialization, in train mode, 100% of the initial per-eye outputs of ResNet-18 quarter, MnasNet-small, and MobileNetV2 x0.5 point backward (z < 0), and 18% of LCNet's (`data/_scratch/student-distillation/scripts/init_check.py`). The direct head normalizes its output and takes L1 against unit vectors near +z. Over the back hemisphere that loss is nearly flat at about 2, so a network that starts there can stay. ResNet-18 quarter left the plateau and MnasNet-small did not.
- **Rejected causes.** A dead backbone: the features vary across images, with SD across images 0.25 to 0.40 of the mean absolute feature. Divergence: the loss was flat at 2.00, not rising, and nothing was NaN.
- **Fix.** The head starts with zero weights. The direct head's bias is (0, 0, 1), and the bins head's bias is zero, so uniform bins give an expected angle of 0. Every untrained student now predicts straight ahead for every image. That is a prior every VRGaze label satisfies, since all of them lie within 25° of +z. `tests/test_student.py::test_an_untrained_student_looks_straight_ahead_whatever_the_image` fails on the old initialization in all 4 of its cases and passes now.
- **The pilot runs again** for all four backbones with the new initialization. The rule, the schedule, and the configs are unchanged. The three old runs moved to `data/_scratch/student-distillation/superseded_runs/` and decide nothing. The fix touches only the initialization, so the teacher caches stay valid.

### Pilot decision and the configurations fixed for test, written at 21:00

What I had seen: the six pilot runs on validation below, and no test score of any student.

| seed 0, validation, 6 subjects | agreement with the teacher, every frame, p50 | p95 | parameters | CPU ms per pair | training min | peak VRAM GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ResNet-18 quarter | 0.64° | 1.36° | 711,331 | 13.5 | 3.9 | 3.79 |
| MobileNetV2 x0.5 | 0.90° | 2.18° | 691,235 | 9.7 | 6.4 | 8.61 |
| LCNet x0.5 | 1.00° | 2.28° | 603,555 | 2.6 | 2.7 | 3.26 |
| MnasNet-small | 1.10° | 2.38° | 752,963 | 4.2 | 4.2 | 4.03 |
| ResNet-18 quarter, feature distillation | 0.63° | 1.33° | 711,331 | 13.5 | 3.9 | 3.80 |
| ResNet-18 quarter, 100 px input | 0.98° | 2.11° | 711,331 | 3.4 | 1.5 | 1.07 |

- **Backbone: ResNet-18 at quarter width.** It has the lowest angle, and no other backbone is within 10% of it. It is the slowest on the CPU, at 13.5 ms per pair on one thread.
- **No feature distillation.** It moves the angle from 0.64° to 0.63°, under the 10% the rule needs. The projector fits the teacher's features (the feature loss falls from 0.62 to 0.13), and the predictions do not follow better.
- **200 px input.** At 100 px the angle is 54% worse, beyond the 5% the rule allows.
- Validation errors against labels, for information only: every pilot student scores 14.2° to 14.6° uncalibrated, as its teacher seed does. The 9-frame calibration gives 4.4° to 4.9°.

These six configurations, and only these, go to the 7 test subjects, 3 seeds each, the last step: `configs/student_b_distill.toml`, `configs/student_b_distill_bins.toml`, `configs/student_s_distill.toml`, `configs/student_s_distill_bins.toml`, `configs/student_labels.toml`, `configs/student_labels_bins.toml`. They share every key except the name, the head, and the targets block. SHA-256 of the six files and of `near_gaze/student.py` at 21:00: `data/_scratch/student-distillation/configs_fixed_2100.sha256`. A copy of the module is kept as `data/_scratch/student-distillation/student_at_2100.py`.

GPU time so far: 1.65 h (queue logs, plus about 5 min of benchmarks). The main stage is estimated at 18 x 12.3 min = 3.7 h, so all six conditions fit in the budget.

### Two validation-only diagnostics, added at 21:58 before any test score of a reference chain

What I had seen: the test scores of `student_b_distill` (the label-free chain), and on validation seed 0 of `student_s_distill`. That student agrees with its teacher to 2.23° on every validation frame, against 0.47° for the label-free student. It scores 6.10° against its teacher's 4.53°. Its training loss was still falling at step 12,000 (0.025), while its validation agreement had stopped near 2.2° from step 7,000.

- **Fit against generalization.** `data/_scratch/student-distillation/scripts/fit_gap.py` measures each main student's agreement with its teacher on 16,384 pairs of the training subjects and on every pair of the validation and test subjects. Images and cached teacher outputs only. If the training-subject agreement is far below the validation one, the student fits the teacher but does not carry the fit to new subjects.
- **Size check.** The `student_s_distill` recipe at ResNet-18 half width (2,809,475 parameters) and full width (11,171,779, the size of the Phase 1 baseline). Seed 0, teacher seed 0, validation only, never scored on test. `data/_scratch/student-distillation/scripts/size_check.py` lifts the 1M cap for its own process. Its configs are in `data/_scratch/student-distillation/configs/`, so `configs/student_*.toml` keep the cap that the test enforces. Rule: if the validation error falls toward the teacher's 4.53° as width grows, the student's size is a bottleneck. If it stays near the quarter-width error, it is not.
- Estimated GPU time: 45 min for the two size runs and 5 min for the fit diagnostic, which brings the slice to about 6.2 h.

### No real label reaches the label-free chain (measured)

`tests/test_student.py::test_the_label_free_chain_trains_the_same_student_whatever_the_real_labels` builds two toy caches with the same images and different labels, `label_ok` masks, and `static` masks. On each one it trains a toy label-free teacher (`near_gaze.teacher`, method `distill`), caches that teacher's outputs, and trains a student with `label_free = true`. It runs for the direct head, the bins head, and with feature distillation. It asserts equal weights in every tensor and an equal log at every step, timing aside, and different validation scores. The real-label student of the same test does end with different weights.

I broke `near_gaze/student.py` three ways in memory, one at a time (`PYTHONPATH=. uv run --no-sync python data/_scratch/student-distillation/scripts/leak_sabotage.py`, output `out/leak_sabotage.txt`):

| sabotage | the test |
| --- | --- |
| the student learns the real labels instead of the teacher's outputs | fails on the weights |
| the student draws its frames through the `label_ok` mask | fails on the weights |
| the logged agreement uses `label_ok` validation frames | fails on the log |

The cached teacher outputs sit on the right rows. For all six teacher seeds, the cached prediction at every validation and test `label_ok` row equals the prediction that Phase 3 saved, to 0.0000° (`out/cache_check.txt`). A unit test checks the same alignment on a toy cache.

### Main results, test subjects (measured)

Command: `bash data/_scratch/student-distillation/scripts/collect.sh`, output `data/_scratch/student-distillation/out/tables.md`. Both eyes, `label_ok`, 58,295 pairs of 7 subjects, mean ± sample SD over 3 seeds, the last step of every run. Agreement is the median angle between the student's and its teacher's binocular predictions on every test frame.

| condition | frame p50 | frame p95 | E50U50 | calibrated p50 | yaw gain | pitch gain | agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `teacher_b_distill_pilot` | 14.07 ± 1.48° | 24.22 ± 2.50° | 14.45 ± 1.12° | 3.12 ± 0.44° | 0.32 | 0.26 | |
| `student_b_distill` | 14.30 ± 1.50° | 24.53 ± 2.51° | 14.71 ± 0.85° | 3.28 ± 0.43° | 0.31 | 0.25 | 0.53 ± 0.05° |
| `student_b_distill_bins` | 14.14 ± 1.47° | 24.38 ± 2.51° | 14.51 ± 1.13° | 3.29 ± 0.35° | 0.32 | 0.25 | 0.47 ± 0.04° |
| `teacher_s_supervised` | 2.56 ± 0.12° | 5.13 ± 0.12° | 2.66 ± 0.28° | 1.53 ± 0.01° | 0.94 | 0.97 | |
| `student_s_distill` | 2.70 ± 0.06° | 7.40 ± 0.39° | 2.70 ± 0.17° | 1.85 ± 0.01° | 0.90 | 0.94 | 2.12 ± 0.16° |
| `student_s_distill_bins` | 2.71 ± 0.02° | 6.41 ± 0.44° | 2.71 ± 0.16° | 1.83 ± 0.01° | 0.91 | 0.94 | 1.51 ± 0.16° |
| `student_labels` | 2.82 ± 0.05° | 8.31 ± 0.68° | 2.62 ± 0.10° | 1.93 ± 0.07° | 0.90 | 0.93 | |
| `student_labels_bins` | 2.98 ± 0.15° | 7.42 ± 0.17° | 2.99 ± 0.34° | 1.94 ± 0.02° | 0.91 | 0.94 | |
| for scale: ResNet-18 11.2M on real labels, Phase 1 | 2.84 ± 0.13° | 5.90 ± 0.39° | 2.56 ± 0.23° | | | | |

The same on the 6 validation subjects (48,302 pairs):

| condition | frame p50 | frame p95 | E50U50 | calibrated p50 | agreement |
| --- | ---: | ---: | ---: | ---: | ---: |
| `teacher_b_distill_pilot` | 14.18 ± 1.40° | 25.07 ± 2.48° | 13.89 ± 1.24° | 5.10 ± 0.73° | |
| `student_b_distill` | 14.38 ± 1.40° | 25.21 ± 2.46° | 14.11 ± 1.22° | 5.18 ± 0.89° | 0.61 ± 0.12° |
| `student_b_distill_bins` | 14.35 ± 1.37° | 25.08 ± 2.28° | 13.94 ± 1.15° | 5.33 ± 0.81° | 0.57 ± 0.10° |
| `teacher_s_supervised` | 4.53 ± 0.01° | 8.76 ± 0.13° | 3.58 ± 0.03° | 2.56 ± 0.02° | |
| `student_s_distill` | 6.28 ± 0.24° | 11.21 ± 0.45° | 4.76 ± 0.12° | 3.01 ± 0.01° | 2.46 ± 0.34° |
| `student_s_distill_bins` | 5.39 ± 0.11° | 9.85 ± 0.04° | 4.34 ± 0.16° | 3.02 ± 0.10° | 1.75 ± 0.13° |
| `student_labels` | 6.85 ± 0.11° | 11.63 ± 0.25° | 5.22 ± 0.19° | 3.02 ± 0.11° | |
| `student_labels_bins` | 5.40 ± 0.15° | 10.25 ± 0.08° | 4.44 ± 0.28° | 3.08 ± 0.05° | |

### The success test, per seed (measured)

Command: `uv run --no-sync python -m near_gaze.student compare <teacher> <students> --side test`. Test, frame p50, the student's divided by its own teacher seed's.

| chain | seed 0 | seed 1 | seed 2 | calibrated, seed 0 | seed 1 | seed 2 | verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `student_b_distill` | 1.018 | 1.016 | 1.015 | 1.062 | 1.056 | 1.044 | met, both |
| `student_b_distill_bins` | 1.007 | 1.006 | 1.003 | 1.096 | 1.061 | 1.021 | met, both |
| `student_s_distill` | 1.016 | 1.042 | 1.114 | 1.199 | 1.227 | 1.204 | met uncalibrated |
| `student_s_distill_bins` | 1.039 | 1.027 | 1.112 | 1.183 | 1.208 | 1.189 | met uncalibrated |
| `student_labels` against `teacher_s_supervised` | 1.068 | 1.082 | 1.159 | 1.195 | 1.303 | 1.287 | not met |
| `student_labels_bins` against `teacher_s_supervised` | 1.111 | 1.185 | 1.193 | 1.277 | 1.269 | 1.263 | not met |

### Where the reference student loses: a few unseen subjects (measured)

Per-subject median error on test, `label_ok`, both eyes, mean over 3 seeds (`runs/*/seed*/test.json`):

| model | id006 | id012 | id018 | id103 | id225 | id226 | id229 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `teacher_s_supervised` | 1.83° | 2.15° | 2.60° | 2.32° | 3.59° | 3.87° | 3.54° |
| `student_s_distill` | 2.69° | 2.33° | 1.66° | 5.50° | 4.72° | 2.06° | 5.49° |
| `student_labels` | 2.59° | 2.19° | 1.82° | 5.48° | 6.13° | 2.02° | 7.12° |
| ResNet-18 11.2M on real labels, Phase 1 | 3.12° | 2.19° | 2.91° | 2.50° | 4.94° | 1.61° | 2.66° |

- Both 0.7M students fail on the same subjects, id103 and id229, where the teacher and the 11.2M ResNet-18 do not. They beat the teacher on id018 and id226. The pooled frame median of 7 subjects lets these cancel, and the uncalibrated success test of `student_s_distill` passes through that cancellation. The calibrated test, the p95, and the validation subjects do not cancel, and all three show the loss.
- The student's departures from its teacher are mostly offsets per subject. On validation, `student_s_distill` seed 0 is worse than its teacher on 5 of 6 subjects (id003 6.6° → 8.3°, id022 4.1° → 6.5°, id214 1.3° → 2.9°).

### Fit against generalization (measured)

`scripts/gpu.sh env PYTHONPATH=. uv run --no-sync python data/_scratch/student-distillation/scripts/fit_gap.py runs/student_* `, output in `out/queue_fit.log`. The median angle between each student and its teacher, on 16,384 pairs of the training subjects that the student trained on, and on every pair of the unseen validation and test subjects. Students of real labels are compared with `teacher_s_supervised` of the same seed.

| student | training subjects, p50 | validation, p50 | test, p50 | test p95 | test p50 / training p50 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `student_b_distill` | 0.14° (0.12 to 0.16) | 0.61° (0.47 to 0.69) | 0.53° (0.50 to 0.58) | 1.20° | 3.8 |
| `student_b_distill_bins` | 0.28° (0.26 to 0.30) | 0.57° (0.47 to 0.67) | 0.48° (0.43 to 0.51) | 1.10° | 1.7 |
| `student_s_distill` | 0.43° (0.42 to 0.43) | 2.46° (2.23 to 2.85) | 2.13° (2.01 to 2.31) | 4.80° | 5.0 |
| `student_s_distill_bins` | 0.47° (0.47 to 0.48) | 1.75° (1.60 to 1.85) | 1.51° (1.35 to 1.67) | 3.90° | 3.2 |
| `student_labels` | 0.63° (0.60 to 0.65) | 2.94° (2.78 to 3.23) | 2.38° (2.26 to 2.54) | 5.80° | 3.8 |
| `student_labels_bins` | 0.65° (0.64 to 0.66) | 1.91° (1.77 to 2.06) | 1.77° (1.68 to 1.84) | 5.13° | 2.7 |

- **Every student copies its teacher far more closely on the subjects it trained on.** The gap is 4 times in the label-free chain and 5 times from the ViT-S teacher. On new subjects the ViT-S student is 2.1° from its teacher, and on training subjects 0.43°. On the frames it trained on, the student can follow the teacher to 0.43°. What it lacks is the teacher's transfer to people it has not seen.
- The label-free teacher's outputs span about a third of the gaze range, so the same relative gap costs fewer degrees. That is part of why the label-free chain passes (inferred).
- In the label-free chain the bins head copies training subjects less closely (0.14° → 0.28°) and new subjects slightly more closely (0.53° → 0.48° on test). It narrows the gap from the ViT-S teacher from 5 times to 3.2 times. Its gain is in generalization, not in fit.
- The real-label student sits 0.63° from the ViT-S teacher on training subjects and 2.4° on test, further than the distilled student on both.

### Size check, validation only (measured)

One seed (0), distilled from `teacher_s_supervised` seed 0 with the `student_s_distill` recipe. Never scored on test. One seed per width, so read the trend, not the hundredths.

| student | parameters | agreement with the teacher, training subjects | agreement, every validation frame | validation frame p50 | training min | peak VRAM GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ResNet-18 quarter width (`student_s_distill` seed 0) | 711,331 | 0.43° | 2.23° | 6.10° | 11.6 | 3.79 |
| ResNet-18 half width | 2,809,475 | 0.37° | 1.74° | 5.73° | 14.4 | 3.93 |
| ResNet-18 full width | 11,171,779 | 0.33° | 1.50° | 5.49° | 22.8 | 5.43 |
| the teacher, ViT-S | 21.5M | | | 4.53° | | |

By the rule fixed at 21:58, size is a bottleneck, but only a partial one. A width 16 times larger closes 0.61° of the 1.57° validation gap, 39%. The training-subject fit barely moves, 0.43° to 0.33°, so the gain is in transfer to new subjects. Even at 11.2M the student follows its teacher 4.5 times less closely on new subjects than on training ones (`out/fit_size.txt`; the fit script also measured agreement on test images, which uses no labels, and I leave it out because the size check was fixed as validation-only). For scale, the Phase 1 ResNet-18 trained on labels for 20 epochs ends at 4.89° to 4.98° on these subjects (its last epochs, `runs/vrgaze_supervised/seed*/log.jsonl`).

### Head ablation (measured)

The rule fixed at 18:38 compares test frame p50 across seeds: bins is better or worse only if every bins seed is below or above every direct seed.

| chain | direct seeds | bins seeds | verdict by the rule | p95, direct → bins | validation p50, direct → bins |
| --- | --- | --- | --- | --- | --- |
| label-free | 13.97, 12.99, 15.93° | 13.82, 12.86, 15.74° | no consistent difference | 24.53 → 24.38° | 14.38 → 14.35° |
| from the ViT-S teacher | 2.65, 2.76, 2.70° | 2.71, 2.73, 2.70° | no consistent difference | 7.40 → 6.41° | 6.28 → 5.39° |
| real labels | 2.79, 2.87, 2.81° | 2.90, 3.15, 2.89° | bins worse | 8.31 → 7.42° | 6.85 → 5.40° |

- In the label-free chain the teacher seeds alone span 12.8° to 15.7°, so a rule across seeds cannot see a difference of 0.2°. Paired with the same teacher seed, bins is lower on all three seeds, by 0.13° to 0.19° uncalibrated. Calibrated, it is higher on two (I did not fix a paired rule, so this is a description, not a verdict).
- Bins lowers the tail and the validation error wherever the targets span the full range of gaze, and raises the test median with real labels. The deployed student keeps the direct head, as the 18:38 rule says, because bins is not better in the label-free chain.
- Calibrated, the two heads are within 0.1° in every chain.

### Cost on a CPU (measured)

Command: `CUDA_VISIBLE_DEVICES= taskset -c <core> uv run --no-sync python -m near_gaze.student cost --config <configs> --teacher <teacher runs>`, outputs `data/_scratch/student-distillation/out/cost_pcore.jsonl`, `cost_final.jsonl`, and `cost_teacher_pcore.jsonl`. Input: one binocular pair, batch 1, two 200 x 200 images scaled to [0, 1], through to the two gaze vectors, standardization and normalization included. PyTorch 2.14 eager, float32, one thread, 200 timed runs after 20 warm-up runs (5 for the teachers). CPU: Intel Core Ultra 9 285K. Cores 0 to 7 are performance cores and 8 to 23 efficiency cores. Measured at 04:40 with a load average of 2.6 to 3.0 on 24 cores, the Phase 5 worker's training job running on the GPU.

| model | parameters | GFLOPs per pair | ms per pair, performance core (cores 2 and 5), p50 | ms per pair, efficiency core (core 20), p50 |
| --- | ---: | ---: | ---: | ---: |
| **the student**: ResNet-18 quarter width, direct head | 711,331 | 0.570 | 15.2 and 15.9 | 21.8 |
| the student with the bins head | 718,168 | 0.570 | 15.2 and 15.1 | 22.2 |
| pilot: LCNet x0.5 | 603,555 | 0.143 | 2.9 | 4.6 to 4.7 |
| pilot: ResNet-18 quarter width at 100 px | 711,331 | 0.156 | 3.9 | 5.4 to 5.6 |
| teacher ViT-S/14 at 224 px | 21,480,579 | 24.3 | 182 | |
| teacher ViT-B/14 at 224 px | 85,428,483 | 92.3 | 707 | |

- The student needs 120 times fewer parameters, 162 times fewer FLOPs, and about 46 times less CPU time than the ViT-B teacher it learns from in the label-free chain.
- FLOPs count a multiply-add as 2, so the student takes 0.285 GMAC per pair. The teachers' counts include attention, counted on explicit matmuls because the counter does not see the fused CPU kernel.
- The core type matters more than the load: the same model takes 15 ms on a performance core and 22 ms on an efficiency core. The pilot's cost column (13.5 ms) came from `arch_cost.py`, which timed the backbone and a linear layer without the standardization and normalization, at 18:25 on an idle machine. Every model above was run unpinned at 23:58 with a load of 2.4 to 7.1 as well. The student took 15.7 ms there (`out/cost_busy.jsonl`).

### Run facts (measured)

| run | steps x pairs per step | peak VRAM GiB | training min | pairs/s | data wait |
| --- | --- | ---: | ---: | ---: | ---: |
| each of the 18 main runs | 12,000 x 256, no accumulation | 3.79 | 11.6 to 11.9 | 4,310 to 4,420 | under 1% |
| each pilot run | 4,000 x 256 | 1.07 to 8.61 | 1.5 to 6.4 | 2,680 to 11,100 | under 2% |
| caching one ViT-B teacher seed | 626,357 pairs, no gradients | 2.13 | 15.0 | 691 to 694 | |
| caching one ViT-S teacher seed | 626,357 pairs, no gradients | 0.99 | 5.7 | 1,818 to 1,827 | |

- What limits the speed: the GPU. After step 1,000 of the main runs, the data loader waits at most 0.21% of a logged interval, and `nvidia-smi` reads 91% to 98% utilization (198 intervals). Each job held the project GPU lock, so no other project job shared the card. The 4.4 GB desktop process outside the project stayed.
- GPU time: 5.88 h in the queue logs (`uv run --no-sync python -I data/_scratch/student-distillation/scripts/gpu_time.py data/_scratch/student-distillation/out/queue_*.log`), plus about 5 min for the benchmarks and smoke runs, the second size fit, and the `false` check. About 6.0 h of the 8 h budget. 0.24 h of it went to the three pilot runs with the backward initialization (11.2 min) and the first fit diagnostic (3.1 min), whose size part failed. The Phase 5 worker held the lock in between, so the wall clock ran from 18:39 to 04:52.
- Disk: `runs/student_targets/` holds 17 GB, `runs/student_*` 178 MB, `data/_scratch/student-distillation/` 24 MB.
- **A bug in my queue script.** The queue logs before 04:35 on 2026-12-04 print `exit 0` whatever the job's status, because `$(date)` reset `$?` before `echo` read it. I fixed the script and checked that `exit 1` now shows for a failing command. I also checked that every expected output exists: `metrics.json` and `val.json` for every pilot, main, and size run, `test.json` for every main run, and `info.json` for every teacher cache. The one job that failed under the bug is the first fit diagnostic on the two size runs, which needed the wider backbones. I reran it separately (`out/fit_size.txt`).

### Expectations against results

| expectation written at 18:38 | result | verdict |
| --- | --- | --- |
| pilot: every backbone within 1° to 2° of the teacher, ResNet-18 quarter closest, LCNet about 20% farther | 0.64° to 1.10°. ResNet-18 quarter closest. LCNet 57% farther, and MobileNetV2 and MnasNet in between | right order, gaps larger |
| `student_b_distill` uncalibrated 13° to 16°, ratio at most 1.15 with probability 0.75 | 14.30 ± 1.50°, ratios 1.015 to 1.018 | as expected |
| `student_b_distill` calibrated 3.3° to 4.0°, ratio at most 1.15 with probability 0.5 | 3.28 ± 0.43°, ratios 1.044 to 1.062 | better than expected |
| `student_s_distill` 2.7° to 3.1°, ratio at most 1.15 with probability 0.5 | 2.70 ± 0.06°, met uncalibrated | as expected, but the pass rests on subjects that cancel |
| `student_labels` 2.9° to 3.4° | 2.82 ± 0.05° | slightly better |
| `student_s_distill` 0.1° to 0.4° below `student_labels` | 0.12° below | as expected |
| bins against direct, no consistent difference within 0.2° | none in two chains, bins worse by 0.16° with labels, and a large gain in p95 and on validation | half right: I did not expect the tail |
| calibrated `student_s_distill` and `student_labels` 1.6° to 1.9° | 1.85° and 1.93° | at the top of the range or above it |

## Decisions

### Departures from DistillGaze section 3.3 and section 4.2

| the paper | here | why |
| --- | --- | --- |
| an FBNet student of 256K parameters with a binocular head on concatenated features | ResNet-18 at quarter width, 711,331 parameters, one backbone shared by both eyes and a per-eye head, as `GazeNet` and the Phase 3 teachers | the brief caps the student at 1M. The label-free pilot picked the backbone among four. FBNet is not in timm at this size |
| the student starts from a model pretrained on synthetic data | random initialization, with the head starting straight ahead | Phase 3 showed that the one-head renders set a compressed scale and a pitch offset. Starting from that was not tested |
| the teacher and an EMA student see weakly augmented images during training | the teacher's outputs are cached once, on the unaugmented images. The student sees the weak pipeline (gamma and scaling) | the kickoff allows the cache. Running ViT-B online would cost its 15-min pass each epoch |
| the student sees the strong pipeline | weak | the student trains on real frames of the target device, so no render-to-real gap needs bridging. Not tested |
| VIC-KD feature loss plus pseudo-labels, plus self-distillation from an EMA student, mixed by a cosine on λ_t | pseudo-labels only: each eye learns the teacher's prediction for that eye, L1 on unit vectors. A feature regression was tried in the pilot and gained nothing. No EMA student | in the paper's Tab. 2 the student of pseudo-labels alone is at 1.59° E50U50 against 1.44° for the full method. My feature term moved the pilot's agreement from 0.64° to 0.63° |
| smooth L1 with outlier rejection, constants not given | L1 on unit vectors | as in Phase 3 |
| up to 50,000 iterations of 256, learning rate from 1e-3 to 1e-5 | 12,000 steps of 256 pairs (512 eye images), AdamW at 1e-3, one-cycle with 10% warm-up | the GPU budget |
| 9 frames per recording for test-time personalization | 9 random `label_ok` frames per subject, an affine map on yaw and pitch, mean of 20 draws | the Phase 3 definition, reimplemented and matched to the hundredth |

### Other choices

- **Student seed k learns from teacher seed k.** The success test compares each student seed with its own teacher seed, so a lucky teacher seed cannot hide a weak student.
- **Every frame of the training subjects for the teacher chains,** 507,636 pairs, with no mask. `label_ok` and `static` come from the labels, and the teacher's targets do not need them. The real-label chain uses the 465,188 `label_ok` pairs, as the Phase 1 baseline does.
- **The last step of a fixed schedule for every condition,** so no real label picks a model, and the three chains get the same treatment.
- **The bins head** has 28 bins of 3° over ±42° per angle, in each eye slot's own image frame (a mirrored slot's yaw is negated). Its loss is cross-entropy on the bin that holds the target plus L1 in degrees on the softmax expectation, weight 1. The targets are the teacher's angles or the label's. Bins add 6,837 parameters to the head.
- **The pilot's criterion is agreement with the teacher, not error against labels.** The success test asks whether the student keeps its teacher's accuracy. The angle between student and teacher bounds the extra error by the triangle inequality, and it needs no label, so the label-free chain stays label-free through the choice of architecture.
- **FLOPs** count a multiply-add as 2, from `torch.utils.flop_counter`. For the ViT teachers the count runs with unfused attention, because the counter does not see the fused CPU kernel. That adds 1.2 GFLOPs per ViT-S image, in line with an analytic count.

## Open questions

- **Validation and test disagree for the reference chain.** `student_s_distill` is 39% above its teacher on the 6 validation subjects and 6% above on the 7 test subjects. Its extra error comes in per-subject offsets on a few subjects, so 6 or 7 subjects give a noisy estimate. The uncalibrated pass on test should be read with the calibrated test, the p95, and validation, which all miss.
- **More unlabeled subjects (not run).** What the student loses is the transfer to unseen subjects. The cheapest lever this points to is distillation on unlabeled frames of more people on the same device. The paper distills on 1,825 subjects, against 55 here. VRGaze has no more training subjects, so this needs another source of frames from the target device.
- **Not run:** the paper's EMA student and VIC-KD loss, a student pretrained on renders, the strong augmentation for the student, schedules longer than 12,000 steps, other learning rates, other bin widths, and a paired rule for the head ablation. The pilot used one seed.
- **The bins head's effect on the tail is not explained.** It lowers p95 by about 1° and the validation median by 0.9° to 1.5° in both full-range chains, and raises the test median with real labels. One reading is that cross-entropy on bins limits how far one subject's unfamiliar images can pull the output (inferred, not tested).
- **`GazeNet` has the same initialization risk.** Its head is a randomly initialized linear layer before the normalization. At seed 0, a ResNet-18 at quarter width started with 100% of its outputs pointing backward, and only left that plateau by chance. The Phase 1 baseline trained fine, but a head that starts straight ahead would remove the risk. This is a change request for `near_gaze/model.py`, which I do not own.
- **CPU timings are for a desktop x86 core** (Intel Core Ultra 9 285K, one thread, PyTorch eager, float32). A device CPU, an int8 model, or a compiled runtime would differ. Not measured.
- **Harness.** `evaluate._open_run` still builds a `GazeNet`, so `evaluate run`, `summary`, and `breakdown` cannot read these runs. `student.py` reuses `teacher._breakdown`, `_per_eye`, `_batches`, and `_gpu_state`, which are private names in a file I do not own.
- **Tests write to the system temporary folder** through pytest's `tmp_path`, as the other slices' tests do. The toy caches are a few hundred KB.
- **The labels student keeps `label_ok` frames only.** The distilled students also see the frames that `label_ok` drops, about 8% of the training pairs. Part of their gain over the labels student may come from those frames (not separated).

## Recommendation

The student is not the weak link of the label-free recipe today. It will become one once the teacher is good, through the subjects it has not seen.

1. **Keep the 0.7M ResNet-18 at quarter width as the device model of the label-free recipe, and spend the next effort on the teacher.** It keeps the label-free teacher within 2% uncalibrated and within 6% after the 9-frame calibration, on every seed. The recipe's error is the teacher's: 14° uncalibrated, set by the one-head renders (Phase 3). A better student would not move it.
2. **Plan for the student to cost accuracy once the teacher is good.** Distilled from a ViT-S that read real labels, the same student keeps the median (2.70° against 2.56°) but is 21% worse calibrated, 44% worse at p95, and 39% worse on the validation subjects. The loss sits in a few unseen subjects, where its median error per subject reaches 5.5°, against 2.3° to 3.5° for the teacher.
3. **Fight that loss with more subjects, not more parameters.** The student fits its teacher on training subjects 5 times more closely than on new ones. A 16 times wider student closes only 39% of the validation gap, and a 0.7M student of real labels does worse than distillation. Distill on unlabeled frames of as many wearers of the target device as can be recorded. They need no labels, and that is where the teacher's pretrained prior helps.
4. **Try the bins head where the tail matters.** It lowered p95 by about 1° and the validation median by 0.9° to 1.5° with full-range targets, and gave the same calibrated error. It also raised the test median with real labels, and by the fixed rule it did not win, so the default stays the direct head. A paired comparison over more seeds would settle it.
5. **Budget about 0.6 GFLOPs and 15 ms per frame on one desktop core for the student.** If a device needs less, LCNet x0.5 (0.14 GFLOPs, 2.9 ms) or a 100 px input (0.16 GFLOPs, 3.9 ms) cut the cost 4 times. In the pilot their angle to the teacher was about 55% larger, 1.0° against 0.64°.
6. **Start every unit-vector gaze head straight ahead.** Two of the four pilot backbones never left a backward start. The change is three lines, and `near_gaze/model.py` should take it too.
