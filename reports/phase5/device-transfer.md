# Phase 5 slice: device-transfer

Goal: measure how far a gaze model made on one device carries over to a device with another camera setup, and how many labeled subjects the new device needs. Source: Project Aria Gen 1 glasses (Nymeria, `data/cache/nymeria/240x320s12`). Target: VRGaze (`data/cache/vrgaze/r200s2`). Every target number is on the 7 official VRGaze test subjects against on-screen-target labels.

Licenses: every number below depends on Nymeria (CC BY-NC 4.0, non-commercial) or VRGaze (no license), most on both. Nymeria labels are a Meta model's output, not targets the subject looked at.

## Result

Unless a row says otherwise, every number is a frame p50 in degrees on the 7 official VRGaze test subjects, on `label_ok` frames (58,295 pairs), against on-screen-target labels. Each is a mean ± sample SD over seeds 0, 1, and 2. All are measured, and the commands are under What I verified. The 9-frame calibration is the per-user affine of Phase 3. It is a separate condition, so it gets its own column or table.

**Conditions 1 to 3**

| # | condition | no calibration | 9-frame affine |
| --- | --- | ---: | ---: |
| 1 | source model on the 36 held-out Nymeria participants, **against Meta-model labels** (personalized rows, 31,648 pairs) | 2.52 ± 0.04 | 1.66 ± 0.00 |
| 2 | no adaptation: the source model on VRGaze as it is | 12.73 ± 0.57 | 4.68 ± 0.46 |
| 3 | AdaBN on unlabeled VRGaze images | 19.04 ± 0.04 | 4.81 ± 0.24 |
| 3 | self-training on unlabeled VRGaze images (EMA teacher, `teacher.py` schedule), then AdaBN | 14.70 ± 1.20 | 3.77 ± 0.10 |
| ref | constant: the mean training direction | 18.63 | |
| ref | Phase 1 supervised ResNet-18, 55 subjects, 20 epochs, best validation epoch | 2.84 ± 0.13 | |

Conditions 2 and 3 run through view s0833, which the labels of the 6 validation subjects picked (step A). The view I wrote down before any run, f0833, uses no target label at all. Through it, conditions 2, 3 AdaBN, and 3 self-training score 19.53 ± 0.52, 23.11 ± 0.13, and 23.77 ± 0.90, which is worse than the constant.

**Conditions 4 and 5, the curve** (`reports/phase5/device-transfer-curve.png`). N is the number of labeled VRGaze training subjects. For each seed, the fine-tuned and scratch runs use the same nested draw of subjects.

| N | labeled pairs, seeds 0/1/2 | fine-tuned from Nymeria | from scratch | scratch minus fine-tuned, paired | source lower on every seed |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | 1,845 / 9,735 / 3,644 | 8.35 ± 1.68 | 13.20 ± 2.94 | 4.85 ± 1.50 | yes |
| 2 | 11,584 / 21,436 / 17,282 | 7.33 ± 1.54 | 10.55 ± 1.37 | 3.22 ± 0.38 | yes |
| 5 | 46,653 / 47,680 / 34,511 | 4.06 ± 0.43 | 5.77 ± 0.35 | 1.71 ± 0.09 | yes |
| 11 | 91,191 / 95,924 / 95,771 | 3.32 ± 0.19 | 4.64 ± 0.32 | 1.33 ± 0.43 | yes |
| 24 | 210,055 / 224,891 / 205,303 | 2.83 ± 0.53 | 3.47 ± 0.56 | 0.64 ± 0.14 | yes |
| 55 | 465,188 | 2.49 ± 0.20 | 2.48 ± 0.02 | -0.01 ± 0.20 | no (seed gaps +0.16, -0.23, +0.03) |

The same runs with the 9-frame affine calibration, a separate condition:

| N | 1 | 2 | 5 | 11 | 24 | 55 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fine-tuned | 4.24 ± 0.43 | 3.43 ± 0.15 | 2.42 ± 0.20 | 1.97 ± 0.05 | 1.66 ± 0.01 | 1.52 ± 0.01 |
| scratch | 5.93 ± 1.40 | 4.75 ± 0.27 | 2.96 ± 0.24 | 2.23 ± 0.13 | 1.85 ± 0.01 | 1.69 ± 0.00 |
| source lower on every seed | yes | yes | yes | yes | yes | yes |

**What it says**

- **The source model stops helping at N\* = 55 subjects (measured, decision rule 5).** Fine-tuning from Nymeria is lower than training from scratch on every seed at every N from 1 to 24. The gap shrinks from 4.85° at N = 1 to 0.64° at N = 24, and at 55 the two tie. So on this grid the source stops helping somewhere between 24 and 55 labeled subjects, which is later than the 11 or 24 I expected. Two numbers qualify this. On the 6 harder validation subjects the source still helps at 55, by 0.56 ± 0.10° on every seed. With the 9-frame calibration it helps on every seed at every N, by 0.17 ± 0.02° at 55.
- **Up to about 11 subjects, the source is worth more than twice the labeled subjects (inferred from the grid points).** Fine-tuned at N = 5 (4.06°) beats scratch at 11 (4.64°). Fine-tuned at 11 (3.32°) beats scratch at 24 (3.47°). Fine-tuned at 24 (2.83°) does not reach scratch at 55 (2.48°).
- **Without adaptation, the source model follows the eye but at the wrong scale and offset (measured).** On VRGaze it correlates with the true gaze at r = 0.97 for yaw and 0.92 for pitch. But its output moves only 0.58× as far as the true yaw and 0.44× as far as the true pitch, and it sits 11.1° low in pitch. Nymeria's training labels average −18.4° pitch and VRGaze's average +0.5° (measured). A 9-frame affine calibration per user takes it from 12.73° to 4.68°.
- **Label-free adaptation does not help without calibration (measured, rule 4).** AdaBN makes things 6.3° worse. It moves the mean predicted pitch on unlabeled VRGaze frames from −10.2° to −17.3°, which is the mean of the Nymeria labels. The likely mechanism (inferred) is that matching the target's feature statistics to the source's also pulls the average output to the source's average label. Self-training is 2.0° worse without calibration but better with it, at 3.77° against 4.68° on every seed. That matches Phase 3: it makes the output follow the eye more closely, but nothing fixes its scale, and the yaw gain drops from 0.58 to 0.20.
- **The view: no flip, scale 0.8333 (measured on the validation subjects, step A).** Nymeria's 240x320 becomes 200x267, and 33 columns are cropped from each side. The flip matters most. Every flipped view loses the yaw signal zero-shot. My written prior chose a flip and was wrong, because both cameras sit on the temple side. A check that reads no label catches this: the correlation between the left eye's and the right eye's predicted yaw is +0.57 to +0.68 for every unflipped view and −0.60 to −0.67 for every flipped one (measured after the fact on the pilot predictions).
- **Reverse direction, VRGaze to Nymeria (measured; every error is against Meta-model labels, on the 36 Nymeria test participants).** The Phase 1 VRGaze model as it is scores 22.13 ± 2.65°, and 21.06 ± 0.18° with AdaBN. Both are worse than the 14.26° of always predicting the Nymeria training mean. With N Nymeria training participants, fine-tuning from VRGaze against scratch gives 10.22 ± 2.57 against 12.71 ± 3.12 at N = 1, 4.86 ± 0.72 against 6.29 ± 1.20 at N = 5, and 3.00 ± 0.09 against 3.28 ± 0.17 at N = 24. That is lower on every seed at every N.
- **Cost (measured).** 96 runs took 8.39 GPU hours, summed from the runs' own wall clocks, within the 10-hour budget. Peak VRAM was 3.88 GiB at batch 128 with no gradient accumulation.
- **Licenses.** Conditions 2, 3, and 4 and the reverse fine-tunes depend on both Nymeria (CC BY-NC 4.0, non-commercial) and VRGaze (no license). Condition 1 and the reverse scratch runs train and score on Nymeria data only. But both use view s0833, and choosing it read VRGaze validation labels. Condition 5 depends on VRGaze only.

## What exists

| file | what it does |
| --- | --- |
| `near_gaze/transfer.py` | The slice. `to_frame` maps a device's images into the common 200x200 frame through a view (flip, scale, centred crop or zero pad), flipping each slot's `mirrored` flag with the image. `Device.split` gives the subject split, drawing a held-out side when the cache names none, and nested draws of N training subjects per seed. `train` runs one of five methods: `source` (supervised on the source, best Nymeria-validation check), `target` (supervised on N target subjects, from `init` or scratch, last step), `none`, `adabn`, and `selftrain` (EMA teacher, binocular pseudo-labels, the annealed weight of `near_gaze/teacher.py`, then AdaBN). `score` writes per-eye predictions and the breakdown of `near_gaze/teacher.py` plus the 9-frame calibration of Phase 3 (`calibrate`). `table`, `curve`, `stops_helping`, and `plot` print the tables, apply decision rule 5, and draw the figure with Pillow. It imports from `teacher.py`, `train.py`, `evaluate.py`, `model.py`, and `splits.py` and changes none of them. |
| `tests/test_transfer.py` | 10 tests, about 70 s on 4 CPU threads. See What I verified. |
| `configs/transfer_pilot.toml`, `transfer_pilot_ft.toml`, `transfer_pilot_scratch.toml` | Step A, the view pilot. |
| `configs/transfer_lr_{finetune,scratch}_{1e-3,3e-4}.toml` | Step C, the learning rate. |
| `configs/transfer_source.toml`, `transfer_prior_source.toml` | Condition 1, and condition 2 when scored on VRGaze. The prior file uses the view written down before any run. |
| `configs/transfer_adabn.toml`, `transfer_selftrain.toml`, and their `transfer_prior_*` twins | Condition 3. |
| `configs/transfer_finetune.toml`, `transfer_scratch.toml` | Conditions 4 and 5, run with `--n`. |
| `configs/transfer_reverse_{none,adabn,finetune,scratch}.toml` | The reverse direction, VRGaze to Nymeria. |
| `reports/phase5/device-transfer.md` | This report. |
| `reports/phase5/device-transfer-curve.png` | The curve of conditions 4 and 5 on the test subjects, without calibration, 20 KB. |

All of these files are new and untracked. `reports/phase5/device-transfer-kickoff.md` was already there, and I did not change it.

Outside the repo are 96 finished runs under `runs/transfer_*/`. Each has `config.toml`, `args.json`, `log.jsonl`, `model.pt`, `metrics.json`, the score JSONs, and per-eye predictions. Under `data/_scratch/device-transfer/` are the queue scripts and their per-run logs in `out/`, the config hashes `*.sha256`, the evidence images, and three scripts that read saved results without the GPU: `scripts/gpu_hours.py`, `scripts/extra.py` (the calibrated, fixation-frame, E50U50, and reverse curves, and the per-seed rule-4 values), and `scripts/side_signal.py` (the camera-side check that reads no label).

## How to run it

Every command runs from the repo root. Put `scripts/gpu.sh` in front of any command that touches the GPU.

```
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_pilot.toml --seed 0 --view s0833
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_source.toml --seed 0
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_adabn.toml --seed 0
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_selftrain.toml --seed 0
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_finetune.toml --seed 0 --n 5
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_scratch.toml --seed 0 --n 5
uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_reverse_none.toml --seed 0
```

The queues that produced this report run these for every seed and N: `data/_scratch/device-transfer/scripts/queue_{a,b,e,g}.sh`, each run through `scripts/run.sh`, which takes the GPU lock once per run. A finished run is skipped on a rerun, and a crashed run starts over.

Tables and the figure:

```
uv run --no-sync python -m near_gaze.transfer table runs/transfer_source runs/transfer_adabn runs/transfer_selftrain --item target:test
uv run --no-sync python -m near_gaze.transfer table runs/transfer_source --item source:test
uv run --no-sync python -m near_gaze.transfer curve runs/transfer_finetune runs/transfer_scratch --item target:test --mask label_ok --figure reports/phase5/device-transfer-curve.png --reference "Phase 1 baseline=2.84" --reference "source, no adaptation=12.73"
uv run --no-sync python -m near_gaze.transfer table runs/transfer_reverse_none runs/transfer_reverse_adabn --item target:test
PYTHONPATH=. uv run --no-sync python data/_scratch/device-transfer/scripts/extra.py
PYTHONPATH=. uv run --no-sync python data/_scratch/device-transfer/scripts/side_signal.py
uv run --no-sync python data/_scratch/device-transfer/scripts/gpu_hours.py
uv run --no-sync pytest -q tests/test_transfer.py
```

None of these need the GPU. They read the saved score JSONs and predictions.

`--item` is `source:val`, `source:test`, `target:val`, or `target:test`. `--mask static&label_ok` gives the fixation frames.

## What I verified

### Plan and expectations, written before the first GPU run (2026-12-03 18:45 KST)

Code and pilot configs at this point: `near_gaze/transfer.py`, `configs/transfer_pilot.toml`, `configs/transfer_pilot_ft.toml`, `configs/transfer_pilot_scratch.toml`. SHA-256 in `data/_scratch/device-transfer/pilot_fixed.sha256`. No GPU run of this slice has happened.

**Common frame.** VRGaze stays at its native 200x200, so a scratch run on its 55 training subjects is the Phase 1 baseline with a shorter schedule. Nymeria enters that frame through a view: an optional left-right flip, a scale, then a centred crop or zero pad. A flip also flips each eye slot's `mirrored` flag, so labels keep meeting predictions in the head frame. The candidates:

| view | flip | scale | Nymeria 240x320 becomes |
| --- | --- | ---: | --- |
| s0625, f0625 | no, yes | 0.625 | 150x200, 25 zero rows above and below |
| s0833, f0833 | no, yes | 0.8333 | 200x267, 33 columns cropped on each side |
| s1000, f1000 | no, yes | 1.0 | the central 200x200 |

Why a flip can matter: in both caches every eye is stored as a left eye. Aria's eye cameras sit on the nose side of each eye (inferred from the Aria hardware description, not checked in the data), and VRGaze's sit on the temple side (`reports/phase1/vrgaze.md`, measured there from pupil roundness). So the camera looks at the stored eye from the image's left in Nymeria and from its right in VRGaze. A flip with the label mirrored keeps every image-to-label relation that is left-right symmetric, such as the pupil moving right as the eye turns left. It changes the ones that are not, such as the pupil rounding out as it turns toward the camera, and the eyelid and nose layout. The toy test `test_only_the_view_that_matches_the_camera_side_and_the_pixel_scale_transfers` builds a source whose only yaw cue is that asymmetric one.

Why these scales: by eye on a few frames, the iris spans about 75 px of Nymeria's 240x320 and 55 to 80 px of VRGaze's 200x200, so the matching scale is about 0.8 to 1.0. 0.625 is the width fit that `reports/phase1/nymeria.md` suggested.

**Prior view, fixed now without any target label: f0833.** It follows from the camera sides and the iris sizes above.

**Splits.**
- VRGaze: the 7 official test subjects, validation id003, id022, id025, id037, id202, id214 (`val_subjects = 6`, `split_seed = 0`), 55 training subjects.
- Nymeria has no test side. `split_seed = 0` draws 36 test and 20 validation participants. The other 180 train. Training and scoring use the personalized-label rows only (`mask_personalized`), one label source per subject: 174,992 training pairs, 18,020 validation, 31,648 test.
- For N labeled VRGaze subjects, seed k takes the first N of a permutation of the 55 training subjects seeded by k. So the draws of one seed are nested, and the fine-tuned and scratch runs of one seed see the same subjects.

**Run plan.** GPU estimates use the Phase 1 rate of about 2,250 pairs/s for GazeNet at 200x200, batch 128, and assume about 2,000 pairs/s for Nymeria, which reads 240x320 and resizes on the GPU.

| step | runs | what | estimate |
| --- | --- | --- | ---: |
| A1 | 6 | `transfer_pilot`: a source model per view, 4,000 steps, best check on Nymeria validation. Scores VRGaze validation zero-shot | 0.5 h |
| A2 | 7 | `transfer_pilot_ft`: each pilot source fine-tuned on N = 2 VRGaze subjects (seed 0 draw), 3,000 steps, last step. `transfer_pilot_scratch`: the same from random weights | 0.4 h |
| B | 3 | `transfer_source`: seeds 0 to 2, 10,000 steps, best check on Nymeria validation. Scores Nymeria test, VRGaze validation and test (condition 2) | 0.65 h |
| C | 4 | learning rate at N = 5, seed 0, validation only: fine-tuned and scratch, each at 1e-3 and 3e-4, 6,000 steps | 0.45 h |
| D | 6 | condition 3: `transfer_adabn` (no training) and `transfer_selftrain` (4,000 steps), seeds 0 to 2 | 0.5 h |
| E | 36 | conditions 4 and 5: N = 1, 2, 5, 11, 24, 55, seeds 0 to 2, fine-tuned and scratch, 6,000 steps each, last step | 3.8 h |
| F | 6 | reverse direction: the Phase 1 VRGaze baseline (`runs/vrgaze_supervised`) on the Nymeria test subjects, as it is and with AdaBN | 0.15 h |
| G | 18 | optional, only if A to F used under 7.5 h: reverse curve, N = 1, 5, 24 Nymeria subjects, from the VRGaze baseline and from scratch | 2 h |

A to F: about 6.5 h. With G: about 8.5 h. The budget is 10 h.

**Fixed now for condition 3, without target labels:** `transfer_selftrain` uses lr 3e-4, 4,000 steps, 64 Nymeria pairs and 64 unlabeled VRGaze pairs per step, an EMA update every step with momentum 0.95 to 0.99, the cosine weight from source labels to pseudo-labels of `near_gaze/teacher.py`, and the teacher's binocular prediction as each eye's pseudo-label (Phase 3 recommended it). Both condition 3 methods end with AdaBN on 32,768 unlabeled pairs of the 55 VRGaze training subjects, all rows, since every VRGaze mask derives from labels. Both keep their last state.

**Decision rules.**
1. View for conditions 4 and 5: the lowest VRGaze validation frame p50 (`label_ok`) after the N = 2 fine-tune of step A2. If the best two are within 0.3°, the lower 9-frame-affine validation p50 of the zero-shot source model of step A1 decides.
2. View for conditions 2 and 3: the prior f0833, because no target label may pick it. If rule 1 picks another view, conditions 4 and 5 use that one, and conditions 2 and 3 are also reported with it, marked as using the labels of the 6 validation subjects for the view.
3. Learning rate (step C): for each initialization, the rate with the lower validation p50. Within 0.2°, keep 1e-3, the baseline's rate.
4. Condition 3 counts as an improvement over condition 2 only if every seed of it is below every seed of condition 2 on test, uncalibrated. The 9-frame calibration is reported apart and never mixed in.
5. The source helps at N if the fine-tuned frame p50 is below the scratch frame p50 on every seed. N*, the N at which it stops helping, is the smallest N of the grid from which on it helps at no larger N. If it still helps at 55, there is no N* on this grid.
6. Test scores come only from configs fixed in writing, with their hashes, before any test score of them is read.

**Expectations** (frame p50 on `label_ok` unless said otherwise):

| condition | expected | reasoning |
| --- | --- | --- |
| 1. source on 36 held-out Nymeria subjects, against model-output labels | 3 to 5° | the public Aria model is 1.8° to 2.9° from Nymeria's general labels, and personalized and general labels differ by 1.9° median. Blinks keep a label. |
| 2. no adaptation, VRGaze test | 12 to 20° | the mean-direction constant scores 18.6°. Other camera angle, illumination, and label frame: Nymeria's pitch median is -18° against 0° in VRGaze. With 9-frame affine calibration: 5 to 9° |
| 3. AdaBN | 1 to 4° below condition 2, still above 10° | batch statistics carry much of the illumination gap |
| 3. self-training | no better than AdaBN uncalibrated, about 1° better calibrated | Phase 3: self-distillation tightens the output but no term sets its scale |
| 5. scratch, N = 1, 2, 5, 11, 24, 55 | 9 to 13, 7 to 10, 4.5 to 6, 3.5 to 4.5, 3.1 to 3.6, 2.9 to 3.2° | per-subject offsets dominate with few subjects. 55 subjects with a 20-epoch schedule scored 2.84° |
| 4. fine-tuned from the source | 2 to 4° below scratch at N = 1 and 2, about 0.5° at 5, within 0.2° from 11 | |
| N* | 11 or 24 | |

### Step A: the view (measured, validation subjects only, one run each, 2026-12-03 19:10 to 21:41 KST)

Commands: `uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_pilot.toml --seed 0 --view <view>`, then `... --config configs/transfer_pilot_ft.toml --seed 0 --view <view> --n 2` and `... --config configs/transfer_pilot_scratch.toml --seed 0 --n 2`. Table: `uv run --no-sync python -m near_gaze.transfer table runs/transfer_pilot/* --item target:val`, and the same with `--item source:val` and with `runs/transfer_pilot_ft/*/n02 runs/transfer_pilot_scratch/n02`. Each pilot source run took 4.3 min including scoring, at 2,180 pairs/s and 3.88 GiB peak. Each N = 2 run took 3.1 min at 3.85 GiB.

| view | Nymeria val p50, model-output labels | VRGaze val p50, zero-shot | zero-shot, 9-frame affine | zero-shot r yaw, r pitch | zero-shot yaw gain, pitch gain | VRGaze val p50 after N = 2 fine-tune | the same, 9-frame affine |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: |
| s0625 | 2.68° | 14.24° | 6.13° | 0.96, 0.85 | 0.59, 0.36 | 7.40° | 4.56° |
| **s0833** | 2.42° | **12.03°** | **5.90°** | 0.95, 0.87 | 0.55, 0.35 | **7.07°** | **4.29°** |
| s1000 | 2.50° | 14.14° | 7.35° | 0.93, 0.82 | 0.50, 0.29 | 7.52° | 4.47° |
| f0625 | 2.67° | 23.03° | 15.82° | -0.18, 0.28 | -0.04, 0.07 | 8.78° | 5.31° |
| f0833 (prior) | 2.47° | 21.91° | 16.81° | -0.06, 0.33 | -0.01, 0.06 | 8.63° | 4.82° |
| f1000 | 2.59° | 22.66° | 15.69° | -0.29, 0.21 | -0.05, 0.04 | 8.31° | 4.71° |
| scratch, no source | | | | | | 10.32° | 6.27° |

What it shows:

- **The flip is wrong.** Every flipped view fails zero-shot: its yaw output does not follow the eye at all (r yaw -0.29 to -0.06) and it scores worse than the 18.6° of a constant. Every view as stored reads both angles (r yaw 0.93 to 0.96), at about half the true range. All six fit Nymeria equally well, 2.42° to 2.68°.
- **Why the prior was wrong (measured, by eye).** `data/_scratch/device-transfer/side_check.png` shows 4 Nymeria and 4 VRGaze slot-0 images at gaze beyond +20° and beyond -20° yaw, picked by label. In both datasets the left eye shows a round, frontal iris when it turns toward +x, the subject's left, which is the temple side, and turns away at -x. So Aria Gen 1's eye camera sits on the temple side too, like VRGaze's, and the images already agree without a flip. My "nose side" for Aria was wrong. I made this check after reading the f0833 and s0833 validation scores.
- **A scale of 0.8333 is best** among the unflipped views on both scores, by 2.1° zero-shot and 0.33° after the N = 2 fine-tune.
- **The source helps at N = 2 even through the wrong flip:** 8.31° to 8.78° flipped against 10.32° from scratch. Pretraining on Aria eyes gives features that fine-tuning can use whatever the view, and the right view adds about 1.5° more.
- Scoring path check: the Phase 1 baseline `runs/vrgaze_supervised/seed0` scored through this module's `none` method gives 4.44° on VRGaze validation, its own recorded best validation median (4.4405°). Config `data/_scratch/device-transfer/check_baseline.toml`.

**Decision (21:42 KST), by rule 1: s0833** (7.07° against 7.40° for the next view, more than 0.3° apart). Conditions 4 and 5 use it. By rule 2, conditions 2 and 3 run through both the prior f0833, which no target label picked, and s0833, which the labels of the 6 validation subjects picked. Configs fixed at 21:42 before any of their runs, SHA-256 in `data/_scratch/device-transfer/fixed_b.sha256`: `transfer_source` and `transfer_prior_source`, `transfer_adabn` and `transfer_prior_adabn`, `transfer_selftrain` and `transfer_prior_selftrain`, `transfer_reverse_none` and `transfer_reverse_adabn` (both through s0833), and the four step-C configs `transfer_lr_*`. GPU time for step A: 0.80 h, summed from the runs' own wall clocks.

The extra prior-view runs cost about 1.1 GPU hours, so step G (the reverse curve) is unlikely to fit the 7.5 h threshold.

### Step C: the learning rate (measured, validation subjects only, seed 0, N = 5, 2026-12-03 23:27 to 2026-12-04 00:26 KST)

Command: `uv run --no-sync python -m near_gaze.transfer train --config configs/transfer_lr_<init>_<lr>.toml --seed 0 --n 5`. The seed-0 draw of 5 subjects is id017, id019, id028, id033, id219. The fine-tuned runs start from `runs/transfer_source/seed0`.

| init | lr | VRGaze val frame p50 | E50U50 | 9-frame affine p50 | logged val p50 at steps 1,500 / 3,000 / 4,500 / 6,000 (8,192 rows) |
| --- | --- | ---: | ---: | ---: | --- |
| source | 1e-3 | 6.86° | 6.08° | 4.03° | 6.90, 6.94, 6.80, 6.86 |
| source | 3e-4 | 6.81° | 6.06° | 3.79° | 6.77, 6.66, 6.73, 6.79 |
| scratch | 1e-3 | 10.39° | 9.51° | 4.60° | 11.68, 10.73, 10.36, 10.31 |
| scratch | 3e-4 | 11.48° | 10.80° | 4.33° | 12.75, 11.77, 11.47, 11.42 |

**Decision (00:27 KST), by rule 3: lr 1e-3 for both.** The fine-tuned pair is 0.05° apart, inside the 0.2° band, so the baseline's rate stays. From scratch, 1e-3 is 1.1° better. `configs/transfer_finetune.toml` and `configs/transfer_scratch.toml` fixed at 00:27 before any of their runs, SHA-256 in `data/_scratch/device-transfer/fixed_e.sha256`. Neither the fine-tuned nor the scratch validation error moves much after step 3,000, so keeping the last step costs little.

### The run record (measured)

- **Every run finished.** All 96 runs logged `exit 0` (`grep -h '^exit' data/_scratch/device-transfer/out/*.log`). No log has a traceback. All four queues logged `done`. The last run ended 2026-12-04 09:00:52 KST.
- **What ran is what was fixed.** `near_gaze/transfer.py` and all 19 hashed configs still match the SHA-256s recorded before their runs: `pilot_fixed` at 18:44, `fixed_b` at 21:42, `fixed_e` at 00:27, and `fixed_g` at 02:28. Command: `sha256sum -c data/_scratch/device-transfer/*.sha256`. The first runs under those hashes started at 19:10, 21:53, 00:49, and 05:36. So no test score was read from a config that was not yet fixed.
- **GPU hours** (`uv run --no-sync python data/_scratch/device-transfer/scripts/gpu_hours.py`, each run's own wall clock including scoring):

| step | runs | GPU h |
| --- | ---: | ---: |
| A, view pilot (`transfer_pilot`, `_ft`, `_scratch`) | 13 | 0.79 |
| B, source models, s0833 and prior f0833 | 6 | 1.08 |
| C, learning rate | 4 | 0.40 |
| D, AdaBN and self-training, both views | 12 | 0.56 |
| E, curve, 6 N × 3 seeds × 2 | 36 | 3.70 |
| F, reverse without labels | 6 | 0.03 |
| scoring-path check | 1 | 0.003 |
| G, reverse curve, 3 N × 3 seeds × 2 | 18 | 1.84 |
| total | 96 | 8.39 |

  Steps A to F used 6.55 h, under the 7.5 h that the plan set for running step G.
- **Run facts.** Batch 128 pairs, no gradient accumulation, GazeNet ResNet-18 with 11,171,779 parameters. The source model ran 10,000 steps in 10.2 min at 2,204 pairs/s, with peak VRAM 3.88 GiB. Its best Nymeria validation check came at step 9,000 for seeds 0 and 1 and at step 8,000 for seed 2. A curve run ran 6,000 steps in 5.85 min at 2,230 pairs/s, with 3.85 GiB peak, and the reverse runs used 3.88 GiB. Self-training ran 4,000 steps in 4.85 min at 1,827 pairs/s, with 3.61 GiB peak. Load average at run start was 2.0 to 3.4, from the `uptime` line in each run log. Separately, a process outside the project holds about 4.4 GiB of the GPU. Command: `uv run --no-sync python -m near_gaze.transfer table runs/transfer_finetune/n* runs/transfer_scratch/n* --item target:test`.

### Step B: the source model, condition 1 (measured)

Command: `uv run --no-sync python -m near_gaze.transfer table runs/transfer_source runs/transfer_prior_source --item source:test`. The 36 held-out Nymeria participants, 31,648 personalized pairs. **The error is against the output of Meta's model, not against where the subject looked.**

| source model | frame p50 / p75 / p95 | E50U50 | 9-frame affine p50 | r yaw, r pitch |
| --- | --- | ---: | ---: | --- |
| view s0833 | 2.52 ± 0.04 / 3.80 ± 0.04 / 6.56 ± 0.19 | 2.40 ± 0.14 | 1.66 ± 0.00 | 0.99, 0.98 |
| view f0833, prior | 2.50 ± 0.02 / 3.75 ± 0.07 / 6.49 ± 0.01 | 2.33 ± 0.01 | 1.65 ± 0.02 | 0.99, 0.98 |

The 2.52° is below the 3 to 5° I expected. It is close to the 1.93° median gap between Nymeria's personalized and general labels. So the model reproduces Meta's labels about as closely as Meta's two label sets agree with each other (inferred).

### Steps B and D: conditions 2 and 3 (measured)

Command: `uv run --no-sync python -m near_gaze.transfer table runs/transfer_source runs/transfer_adabn runs/transfer_selftrain runs/transfer_prior_source runs/transfer_prior_adabn runs/transfer_prior_selftrain --item target:test`. Per-seed values come from `PYTHONPATH=. uv run --no-sync python data/_scratch/device-transfer/scripts/extra.py`.

| condition | view | p50 | p95 | E50U50 | 9-frame affine p50 | yaw gain, pitch gain | r yaw, r pitch | pitch offset |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| 2 none | s0833 | 12.73 ± 0.57 | 26.91 ± 1.36 | 10.23 ± 0.98 | 4.68 ± 0.46 | 0.58, 0.44 | 0.97, 0.92 | −11.1° |
| 3 AdaBN | s0833 | 19.04 ± 0.04 | 33.73 ± 0.92 | 16.70 ± 1.74 | 4.81 ± 0.24 | 0.57, 0.42 | 0.96, 0.91 | −18.3° |
| 3 self-training | s0833 | 14.70 ± 1.20 | 25.31 ± 2.12 | 14.37 ± 1.43 | 3.77 ± 0.10 | 0.20, 0.59 | 0.97, 0.93 | −9.4° |
| 2 none | f0833 prior | 19.53 ± 0.52 | 34.52 ± 1.11 | 20.24 ± 0.29 | 15.37 ± 0.67 | 0.01, 0.06 | 0.07, 0.31 | −9.6° |
| 3 AdaBN | f0833 prior | 23.11 ± 0.13 | 39.44 ± 0.61 | 23.07 ± 0.15 | 15.18 ± 0.60 | −0.01, 0.08 | −0.08, 0.33 | −15.9° |
| 3 self-training | f0833 prior | 23.77 ± 0.90 | 42.88 ± 1.27 | 23.97 ± 0.94 | 11.56 ± 1.41 | 0.00, 0.04 | −0.27, 0.85 | −19.1° |

- **Rule 4, no calibration.** Condition 2 per seed is 12.22, 12.61, and 13.35. AdaBN is 19.02, 19.02, and 19.09, and self-training is 14.53, 13.60, and 15.98. Neither is an improvement. With the 9-frame affine, condition 2 is 4.33, 5.20, and 4.52, and self-training is 3.84, 3.66, and 3.82. Every self-training seed is below every condition-2 seed. That is the calibrated condition, reported apart.
- **Why AdaBN hurts.** I checked this with the label-free diagnostics in each run's `metrics.json`: predicted means on 2,048 unlabeled VRGaze training frames. The mean predicted pitch goes from −10.2° to −17.3° on all three seeds, and the yaw spread within subjects stays at 7.3°. The Nymeria training labels average −18.35° pitch, and the VRGaze training labels average +0.51°. Command: `select_rows` over `transfer_source.toml`'s two devices, then `metrics.yaw_pitch_deg` of `cache.gaze`, run inline. The explanation that AdaBN carries the source's label mean over to the target is inferred. I did not test it by subtracting the means.
- **What self-training does.** On the unlabeled frames, the within-subject SD of predicted yaw falls from 7.2° to 2.9°, and the SD of predicted pitch rises from 5.8° to 8.1°. The median angle between the two eyes' predictions falls from 16.5° to 0.45°, because each eye's pseudo-label is the binocular mean. As in Phase 3, the output follows the eye more closely after a per-user affine fit, but without calibration its scale is worse.
- **Constant references.** Always predicting the mean training direction gives 18.63° on VRGaze test, the same value as Phase 2. On Nymeria test it gives 14.26°, and always predicting straight ahead gives 23.27°. These were computed inline from `cache.gaze` with `gaze.angular_error_deg`.

### Step E: conditions 4 and 5 (measured)

Commands: `uv run --no-sync python -m near_gaze.transfer curve runs/transfer_finetune runs/transfer_scratch --item target:test --mask label_ok`, and the same with `--item target:val`. Calibrated, fixation-frame, and E50U50 tables come from `extra.py`. The test table is under Result.

| N | validation, fine-tuned | validation, scratch | fixation frames (test, `static&label_ok`), fine-tuned | fixation frames, scratch | test E50U50, fine-tuned | test E50U50, scratch |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 9.50 ± 1.36 | 14.69 ± 2.50 | 8.67 ± 1.11 | 12.85 ± 1.66 | 9.44 ± 2.17 | 13.81 ± 2.04 |
| 2 | 8.11 ± 0.78 | 11.68 ± 1.55 | 7.52 ± 1.26 | 11.12 ± 1.14 | 7.88 ± 0.96 | 12.21 ± 2.00 |
| 5 | 6.17 ± 1.25 | 9.45 ± 1.93 | 4.16 ± 0.41 | 5.89 ± 0.38 | 3.87 ± 0.34 | 5.97 ± 0.88 |
| 11 | 5.52 ± 0.31 | 7.47 ± 0.14 | 3.34 ± 0.39 | 4.65 ± 0.24 | 3.53 ± 0.66 | 4.67 ± 0.54 |
| 24 | 5.01 ± 0.42 | 6.26 ± 0.37 | 2.76 ± 0.44 | 3.63 ± 0.26 | 2.57 ± 0.13 | 3.43 ± 0.46 |
| 55 | 4.88 ± 0.12 | 5.44 ± 0.10 | 2.49 ± 0.19 | 2.61 ± 0.10 | 2.42 ± 0.21 | 2.56 ± 0.06 |

- On validation, on fixation frames, and with calibration, the source is lower on every seed at every N, including 55. Only two scores tie at 55: the frame p50 and the E50U50 on all test `label_ok` frames. On the per-seed rule, the E50U50 gives N\* = 55 too.
- **Splits (measured, from each run's `metrics.json`).** For every seed and N, the fine-tuned and scratch runs have the same split, the training set has exactly N subjects, and each N's subjects contain the previous N's. No training subject is a validation or test subject. The scored subjects are id006, id012, id018, id103, id225, id226, and id229. The check is an inline Python over `runs/transfer_{finetune,scratch,reverse_finetune,reverse_scratch}/n*/seed*/metrics.json`. Seed 0 draws id019 and id219 first, seed 1 id009 and id036, and seed 2 id028 and id224.
- **Labeled pairs per subject vary by a factor of 5.** One subject gives 1,845 to 9,735 `label_ok` pairs. This is part of the large SD at N = 1 and 2.
- **Scratch at 55 versus Phase 1.** Scratch at N = 55 scores 2.48 ± 0.02° on test, below the Phase 1 baseline's 2.84 ± 0.13°, with 6,000 steps against 20 epochs. On validation the order flips: 5.44° here against 4.9° at Phase 1's last epochs. Phase 1's validation error moves between 4.4° and 6.3° from epoch to epoch (`runs/vrgaze_supervised/seed*/log.jsonl`), and Phase 1 kept the best of 20 checks. So I read the 0.36° test gap as noise between the two subject groups plus the effect of that selection, not as a better recipe (inferred).

### Steps F and G: the reverse direction (measured; every error is against Meta-model labels)

Commands: `uv run --no-sync python -m near_gaze.transfer table runs/transfer_reverse_none runs/transfer_reverse_adabn --item target:test`, and `extra.py` for the curve. The scores are on the same 36 held-out Nymeria participants as condition 1. The N Nymeria training participants are nested per seed and drawn from the 180.

| condition | p50 | 9-frame affine p50 | r yaw, r pitch | pitch offset |
| --- | ---: | ---: | --- | ---: |
| Phase 1 VRGaze model, as it is | 22.13 ± 2.65 | 10.56 ± 0.17 | 0.74, 0.38 | +20.5° |
| the same, AdaBN on unlabeled Nymeria | 21.06 ± 0.18 | 10.22 ± 0.18 | 0.74, 0.40 | +19.2° |

| N Nymeria participants (pairs) | fine-tuned from VRGaze | scratch | gap, paired | lower on every seed | fine-tuned, 9-frame affine | scratch, 9-frame affine |
| ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 1 (845 to 962) | 10.22 ± 2.57 | 12.71 ± 3.12 | 2.49 ± 0.87 | yes | 5.34 ± 0.68 | 7.09 ± 1.10 |
| 5 (about 4,460) | 4.86 ± 0.72 | 6.29 ± 1.20 | 1.43 ± 0.49 | yes | 2.93 ± 0.17 | 3.49 ± 0.27 |
| 24 (about 22,000) | 3.00 ± 0.09 | 3.28 ± 0.17 | 0.28 ± 0.08 | yes | 2.05 ± 0.02 | 2.11 ± 0.03 |

Transfer is not symmetric. Without labels, the Nymeria model reads VRGaze yaw and pitch at r = 0.97 and 0.92. The VRGaze model reads Nymeria at 0.74 and 0.38. Nymeria has 180 training subjects to VRGaze's 55, and view s0833 was picked for the forward direction. Either could explain the gap, and I did not separate them (not checked).

### A camera-side check that reads no label (measured after the fact)

Command: `PYTHONPATH=. uv run --no-sync python data/_scratch/device-transfer/scripts/side_signal.py`. It reads the step-A pilot predictions on the VRGaze validation subjects (48,302 `label_ok` pairs, seed 0). Both eyes turn together, so the yaw predicted for the left eye should rise and fall with the yaw predicted for the right eye.

| view | r(left, right), predicted yaw | r(left, right), predicted pitch | within-subject SD of predicted yaw, pitch |
| --- | ---: | ---: | --- |
| s0625 | +0.68 | +0.56 | 8.45°, 5.88° |
| s0833 | +0.68 | +0.56 | 8.00°, 5.65° |
| s1000 | +0.57 | +0.57 | 7.50°, 4.82° |
| f0625 | −0.60 | +0.50 | 3.21°, 3.52° |
| f0833 | −0.67 | +0.34 | 2.52°, 2.41° |
| f1000 | −0.64 | +0.27 | 2.45°, 2.87° |

The sign of the left-right yaw correlation separates the two camera sides with no overlap. So does the yaw spread. A rule that read either one would have rejected the flipped prior before any target label was used. This was found after the fact on one seed. The rows come from the `label_ok` mask, but neither statistic reads a gaze value. The check does not separate the scales.

### Expectations against results

| condition | expected before any run | measured |
| --- | --- | --- |
| 1, Nymeria test, model-output labels | 3 to 5° | 2.52 ± 0.04°, better than expected |
| 2, no adaptation | 12 to 20°, 5 to 9° with 9-frame affine | 12.73°, and 4.68° with 9-frame affine |
| 3, AdaBN | 1 to 4° below condition 2 | 6.3° above it |
| 3, self-training | no better than AdaBN without calibration, about 1° better with it | 4.3° better than AdaBN without calibration and 1.0° better with it |
| 5, scratch, N = 1, 2, 5, 11, 24, 55 | 9 to 13, 7 to 10, 4.5 to 6, 3.5 to 4.5, 3.1 to 3.6, 2.9 to 3.2° | 13.20, 10.55, 5.77, 4.64, 3.47, 2.48°. Above the range at N = 1, 2, and 11, near its top at 5, inside it at 24, and below it at 55. |
| 4 minus 5 | 2 to 4° at N = 1 and 2, about 0.5° at 5, within 0.2° from 11 | 4.85, 3.22, 1.71, 1.33, 0.64, −0.01°. The source is worth more than expected. |
| N\* | 11 or 24 | 55 |

### Tests (measured)

- `uv run --no-sync pytest -q tests/test_transfer.py`: 10 passed in 72 s, exit 0, on 2026-12-05.
- The tests cover the following. The view's flip, scale, crop, and pad, with each slot's flag. Nested draws that never touch validation or test subjects. The calibration. Rule 5's N\*. The curve table and a figure under 300 KB. A test that fails if a target label or mask reaches a label-free condition: two target caches with the same images and different labels must give the same weights, for `none`, `adabn`, and `selftrain`. A toy source with its camera on the other side, where only the matching view transfers.
- Full suite `uv run --no-sync pytest -q`: 141 passed in 228 s, exit 0, on 2026-12-05.

## Decisions

- **The view is s0833** (step A, rule 1, decided 2026-12-03 21:42). It was 7.07° on validation after the N = 2 fine-tune, against 7.40° for the next view. Both camera sides are on the temple side, so no flip. A scale of 0.8333 fits Nymeria's 240 px height to 200, and 33 columns are cropped from each side.
- **Conditions 2 and 3 are reported through both views** (rule 2). Through f0833, no VRGaze label touches them. Through s0833, the labels of the 6 validation subjects picked the view, and the s0833 numbers say so.
- **Learning rate 1e-3** for fine-tuned and scratch runs (step C, rule 3, decided 2026-12-04 00:27).
- **Every curve run is 6,000 steps whatever N is, and keeps its last step.** So no subject outside the N picks the model. At small N this makes many passes over few subjects. Validation error barely moves after step 3,000 (step C).
- **The Nymeria split.** 180 training, 20 validation, and 36 test participants, drawn with `split_seed = 0`. Only rows with personalized labels are used, so each subject has one label source.
- **AdaBN reads all rows** of the 55 VRGaze training subjects, because every VRGaze mask is derived from the labels.
- **Step G was run** because steps A to F used 6.55 GPU hours, under the 7.5 h threshold. Its configs were hashed at 02:28 KST, before its first run at 05:36.
- **The figure has no calibrated reference line.** Calibrated numbers are a separate condition, so they appear only in their own tables.

## Open questions

- **Does N\* = 55 hold up?** On test it rests on one of three seeds: fine-tuned and scratch differ by +0.16°, −0.23°, and +0.03°. On validation, with calibration, and on fixation frames, the source still helps at 55. A grid point between 24 and 55, or more seeds at 55, would place N\* more exactly. Each run costs about 6 GPU minutes.
- **Can the pitch prior be fixed with one number per device?** Most of the zero-shot error is the 11° pitch offset and the half-scale output. The label means differ by 18.9° in pitch. Removing that difference, from a handful of labeled frames or from a known mounting angle, might close much of the gap without per-user calibration. This was not tried.
- **Is the AdaBN mechanism right?** That AdaBN carries the source label mean to the target is inferred from the measured shift. It was not tested directly.
- **Why is transfer asymmetric?** Subject count, label kind, and a view tuned for the forward direction could each explain it, and they were not separated.
- **Would a stronger source do better?** Only GazeNet ResNet-18 was tried as a source. A DINOv2 source from Phase 3 was not tried.

## Recommendation

- **To bring up a new device, start from the Aria-trained model and fine-tune it on labeled subjects of the new device.** Without calibration, about 5 labeled subjects give 4.1°, 11 give 3.3°, and 24 give 2.8°. Training from scratch needs about twice as many subjects for the same error, up to 11. By 55 subjects the Aria model adds nothing measurable without calibration, and it still adds 0.17° with calibration.
- **Before training, check the camera side without labels.** Use the left-right correlation of predicted yaw on unlabeled frames from the new device. A wrong flip removes the yaw signal zero-shot. After fine-tuning on 2 subjects it still costs 1.2° on average over the three scales (step A). In this slice, my written prior got the side wrong.
- **Do not use AdaBN or label-free self-training to bring up a device whose label prior differs from the source's.** Without calibration, AdaBN pulled the output to the source's label mean, and self-training shrank the yaw output.
- **If the operator accepts per-user calibration** (pending since 2026-12-03), compare only calibrated conditions: the Aria model with 9 frames per user scores 4.68°, self-training adds about 1° to reach 3.77°, and fine-tuning on 2 or 5 labeled subjects reaches 3.43° or 2.42°.
- **Commit this slice.** Configs and code match their recorded hashes. The test file passes. 96 runs and 8.39 GPU hours sit under `runs/transfer_*` and `data/_scratch/device-transfer/`.
