# Phase 2 slice: head-count

Goal: put a number on what a single synthetic head costs. The only commercially clean renderer has one head. This slice trains `GazeNet` on 1, 2, 5, 10, and 20 RIT-Eyes S-General heads and tests every model on the same 4 unseen heads.

RIT-Eyes has no license. Every number below is research evaluation only.

Result (measured, 20 runs, test heads 7, 12, 15, and 18, last epoch, the same 9,360 steps in every run): one training head gives 6.24 ± 1.28° frame p50 over 5 seeds, each seed a different head, against 4.20 ± 0.04° for 20 heads. That is 1.49 times, and the single heads range from 4.82° to 7.74°. Two heads give 4.81 ± 0.95°, five 4.71 ± 0.20°, and ten 4.23 ± 0.09°. The cost of one head sits more in the tail than in the median: p95 17.8° against 8.5°. It also sits in what a per-person calibration cannot remove: with each test head's constant offset taken out, one head leaves 5.16° and 20 heads 1.97°, 2.6 times. The control, one head's 2,000 images spread over 16 heads, scores 3.77 ± 0.05° and closes 61% of the offset-free gap. So most of the cost comes from having one head, not from having 2,000 images.

What it means for the project: on unseen synthetic heads, a single head costs about 2° of median error, about doubles the tail, and depends on which head it is. A handful of distinct heads removes most of the cost. Next to the 16.8° that a 20-head model loses on VRGaze, the head count is a second-order problem, and the camera match comes first. Once the renders match the camera, a one-head renderer will need appearance variety inside its head (inferred from the control; not tested). The last section says what the curve does not tell.

## What exists

| file | change |
| --- | --- |
| `near_gaze/splits.py` | `split_subjects` takes three optional arguments. `test` names the subjects to test on, and they never train or validate. The dataset's own test subjects never train either. `n_train` keeps that many training subjects, the first of a shuffle seeded by `train_seed`, so the draws of one seed are nested. `n_val = 0` now leaves no validation side instead of raising. `sample_rows(cache, rows, per_subject, seed)` draws the same number of rows from each subject. |
| `near_gaze/train.py` | Four optional config keys. `train_subjects` passes `n_train` with the run seed as `train_seed`. `frames_per_subject` keeps that many rows of each training subject, drawn with the run seed. `epoch_rows` sets the images per epoch: each epoch joins whole shuffles of the training rows until it has enough, so every image appears equally often. `keep = "last"` keeps the last epoch, and with `val_subjects = 0` the run validates nothing and logs `val_p50` as `null`. `keep = "best"`, the default, refuses a config with no validation side. `eval_subjects` without `eval_cache` now also holds those subjects out of training and validation. |
| `near_gaze/evaluate.py` | Unchanged. `run`, `summary`, and `breakdown` already report on a config's `eval_subjects`. |
| `configs/riteyes_heads_{01,02,05,10,20}.toml` | The curve. Each trains on that many heads and tests on heads 7, 12, 15, and 18. |
| `configs/riteyes_heads_16_frames_2000.toml` | The control: 16 heads with 125 images each, 2,000 images in all, as many as one head has. |
| `tests/test_splits.py` | 4 new tests. One assertion of an existing test changed, explained under What I verified. |
| `tests/test_train.py` | 2 new tests. `write_toy` takes `test_subjects`, and its default writes the same cache as before. |

Run outputs are under `runs/riteyes_heads_*/`. Scripts, logs, and evidence are under `data/_scratch/head-count/`.

## How to run it

Train one point of the curve, one seed after another. The one-head point has 5 seeds, the others 3:

```
for s in 0 1 2 3 4; do uv run --no-sync python -m near_gaze.train --config configs/riteyes_heads_01.toml --seed $s; done
```

The same loop over seeds 0 to 2 with `riteyes_heads_02`, `_05`, `_10`, `_20`, and `_16_frames_2000` gives the other points. Each seed takes 9,360 steps whatever the number of heads. Print one point with the harness, its per-head offsets, or the whole curve:

```
uv run --no-sync python -m near_gaze.evaluate summary runs/riteyes_heads_01
uv run --no-sync python -m near_gaze.evaluate breakdown runs/riteyes_heads_01
PYTHONPATH=. uv run --no-sync python data/_scratch/head-count/scripts/curve.py
PYTHONPATH=. uv run --no-sync python data/_scratch/head-count/scripts/offsets.py
```

The diagnostics predict all 24 heads with every finished model, then split the test error by label range, glasses, and gaze angle:

```
PYTHONPATH=. uv run --no-sync python data/_scratch/head-count/scripts/diagnose.py riteyes_heads_01 riteyes_heads_02 riteyes_heads_05 riteyes_heads_10 riteyes_heads_20 riteyes_heads_16_frames_2000
PYTHONPATH=. uv run --no-sync python data/_scratch/head-count/scripts/tail.py
```

The queue that produced this report, with a GPU memory check before each job, is `data/_scratch/head-count/scripts/queue.sh`. Its log is `data/_scratch/head-count/out/queue.log`, and each job's output is next to it. The outputs of the scripts above are in `data/_scratch/head-count/out/`.

## What I verified

### Expectations written before any GPU run

I wrote this subsection at 20:41 KST on 2026-12-02. The six `configs/riteyes_heads_*.toml` files and the harness were fixed at 20:40 (SHA-256 in `data/_scratch/head-count/configs_fixed.sha256`). No head-count model had been trained.

What I knew: the primary experiment (`runs/riteyes_synthetic`, 20 heads) scored 4.155°, 4.299°, and 4.203° frame p50 on heads 7, 12, 15, and 18 at its last epoch, seeds 0 to 2 (`log.jsonl`, epoch 59), so the seed SD there is 0.07°. Its training loss at the last epoch was 0.019 to 0.020, about 1° on its own training images. Head 3 is rendered with yaw from -19.5° to +39.8° and pitch from -40.0° to +19.6°, and the other 23 heads with ±30° (`reports/phase1/rit-eyes.md`). Seed 0 draws head 3 as its single head.

Test heads 7, 12, 15, 18, frame p50, last epoch, mean over seeds:

| heads | expectation | reason |
| --- | --- | --- |
| 20 | 4.0° to 4.4°, each seed within 0.15° of the primary's last epoch | the same rows, data order, and steps as the primary, so only GPU nondeterminism differs |
| 10 | 4.4° to 5.5° | half the heads, still varied in appearance |
| 5 | 5° to 7° | |
| 2 | 6° to 10° | |
| 1 | 8° to 14°, seed SD of at least 1° | the model learns one iris, one lid, one skin, and the test heads differ in each |
| 1, head 3 alone | 2° to 4° above the other single heads | about a third of the test frames have a yaw or a pitch outside its labels |

The 16-head control with 125 images per head, 2,000 in all as in one head: 5° to 7°, much closer to the 20-head point than to the 1-head point. Spread over many heads, the same number of images teaches the gaze cues that survive a change of head.

On the 4 validation heads (6, 11, 14, 19), which only log a curve: at 1 head, the last epoch is at most 15% worse than the best epoch.

Decision rules:

- If 1 head is at most 1.5 times the 20-head error, a single head costs little on unseen synthetic heads, and the Swirski pilot can go ahead as planned.
- If 1 head is 2 times the 20-head error or more, one head carries a large cost. Then the control decides what the cost is. If the control sits nearer the 20-head point, the cost is head appearance, and more renders of the same head will not remove it (inferred). The Swirski pilot must then vary appearance inside its one head (iris texture, skin, lids, pupil size) or the project needs more heads. If the control sits nearer the 1-head point, the cost is the number of images, and a renderer with one head and many images can close most of it.
- A difference smaller than the larger of the two seed SDs is not a difference.

After 20:40 I changed one docstring line in `near_gaze/splits.py` and nothing else in the harness or the configs (`data/_scratch/head-count/harness_final.sha256`).

### The existing configs give the same results as before (measured)

- `data/_scratch/head-count/scripts/identity.py` trains three toy configs with the harness as it was before this slice (a copy in `data/_scratch/head-count/orig/`, taken before my first edit) and with the harness now: the supervised path of `configs/vrgaze_supervised.toml` with 0 and with 2 loader workers, and the synthetic-to-real path of `configs/riteyes_*.toml`, with an eval cache and diagnostic `eval_subjects` of that cache. In all three, `log.jsonl` without its timing fields, `metrics.json` without `wall_clock_s`, and every tensor in `best.pt` are equal bit for bit, and the run folders hold the same files. Command: `uv run --no-sync python data/_scratch/head-count/scripts/identity.py` (`data/_scratch/head-count/out/identity.txt`).
- Each side runs in a subprocess started with `python -P`, and the script asserts which `near_gaze` it imported. Without `-P`, `python -c` puts the working directory first on `sys.path`, so both sides import the repository's harness whatever `PYTHONPATH` says. I measured this with a stub package. `data/_scratch/synthetic-baseline/scripts/identity.py` runs `python -c` from the repository root, so the bit-for-bit result in `reports/phase2/synthetic-baseline.md` compared the new harness with itself (inferred from the same mechanism; I did not rerun that script).
- Every assertion of the existing tests in `tests/test_train.py` is unchanged. In `tests/test_splits.py`, `test_validation_must_leave_training_subjects` asserted that `n_val = 0` raises. It now asserts that `n_val = -1` raises, and the new `test_zero_validation_subjects_leave_no_validation_side` states what 0 means now. No existing config sets `val_subjects = 0`.
- `uv run --no-sync pytest -q` passed 81 tests in 160 s on the CPU at 20:49, after my harness edits, and 93 tests in 132 s at 03:51 after all runs, other slices' new tests included (`data/_scratch/head-count/out/pytest_full_final.txt`).

### The new keys do what they say (measured)

The new test `test_a_run_holds_out_named_subjects_of_its_own_cache_and_can_keep_its_last_epoch` trains on a toy cache with no official test side, names the `law` and `canary` subjects as the test side, keeps 48 rows of each training subject, sets 960 images per epoch and `val_subjects = 0`, and keeps the last epoch. `data/_scratch/head-count/scripts/sabotage.py` runs it against the harness and against four copies, each with one line broken (`data/_scratch/head-count/out/sabotage.txt`, one run each):

| harness | test | `law` median | `canary` median | what the test saw |
| --- | --- | ---: | ---: | --- |
| unchanged | passes | 0.45° | 26.03° | 5 training subjects, 240 rows, epoch 5 kept |
| named subjects train | fails | 0.39° | 0.79° | `law` and `canary` in the training side, and the canary learned |
| `epoch_rows` ignored | fails | 1.18° | 26.18° | 240 images per epoch instead of 960 |
| `keep = "last"` keeps the first epoch | fails | 1.62° | 26.67° | epoch 0 kept |
| `frames_per_subject` ignored | fails | 0.44° | 27.42° | 1,200 rows instead of 240 |

The split tests check that named test subjects never train or validate over 5 seeds, that the dataset's own test subjects never train, that the 1-, 2-, 5-, and 8-subject draws of one seed are nested and that seeds draw differently, and that `sample_rows` keeps exactly the asked number of each subject's rows.

### Every run took the same number of steps (measured)

Every `log.jsonl` of every head-count run has 60 epochs, in each epoch `pairs_per_s × train_s` is 39,936 images, 156 steps of 256, and every run kept epoch 59. The training row counts in `metrics.json` are 2,000, 4,000, 10,000, 20,000, 40,000, and 2,000 for the control. A one-head epoch therefore shows 1,936 of its images 20 times and 64 of them 19 times. Command: `PYTHONPATH=. uv run --no-sync python data/_scratch/head-count/scripts/steps.py` (`data/_scratch/head-count/out/steps.txt`).

### The 20-head point reproduces the primary (measured)

`riteyes_heads_20` trains on the same 40,000 rows in the same order as `riteyes_synthetic` and keeps its last epoch. Its epoch-0 training loss was 0.38764 against the primary's 0.38752 for seed 0. Its test frame p50 is 4.21°, 4.16°, and 4.23° for seeds 0 to 2, so each seed lands within 0.14° of the primary's last epoch, as I expected. The primary's own last-epoch validation p50 on the same 4 heads was 4.155°, 4.299°, and 4.203°. The run-to-run gap comes from bf16 kernels and cuDNN autotuning, not from the data path (inferred: the two runs share rows, order, and seed, and the gap is of the size the primary's own seeds show).

### The curve (measured)

Command: `PYTHONPATH=. uv run --no-sync python data/_scratch/head-count/scripts/curve.py` (`data/_scratch/head-count/out/curve.md`). Every run is a model at its last epoch, tested on the 8,000 renders of heads 7, 12, 15, and 18, single eye. The ratio column divides each seed's p50 by the 20-head mean, so its SD is the SD of that point alone.

| config | heads | training images | seeds | frame p50 | frame p95 | E50U50 | E90U90 | p50 / 20-head p50 | wall clock per run, GPU shared (min) | peak VRAM (GiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| riteyes_heads_01 | 1 | 2,000 | 5 | 6.24 ± 1.28 | 17.77 ± 7.51 | 6.27 ± 1.41 | 16.34 ± 7.46 | 1.49 ± 0.30 | 22.1 ± 4.2 | 2.79 ± 0.00 |
| riteyes_heads_02 | 2 | 4,000 | 3 | 4.81 ± 0.95 | 11.38 ± 0.33 | 4.93 ± 0.72 | 10.42 ± 0.46 | 1.15 ± 0.23 | 19.7 ± 1.7 | 2.79 ± 0.00 |
| riteyes_heads_05 | 5 | 10,000 | 3 | 4.71 ± 0.20 | 8.82 ± 0.34 | 4.76 ± 0.22 | 8.27 ± 0.28 | 1.12 ± 0.05 | 20.4 ± 0.6 | 2.79 ± 0.00 |
| riteyes_heads_10 | 10 | 20,000 | 3 | 4.23 ± 0.09 | 7.77 ± 0.76 | 4.18 ± 0.36 | 7.57 ± 0.87 | 1.01 ± 0.02 | 20.5 ± 0.4 | 2.79 ± 0.00 |
| riteyes_heads_20 | 20 | 40,000 | 3 | 4.20 ± 0.04 | 8.46 ± 0.14 | 3.93 ± 0.01 | 8.17 ± 0.13 | 1.00 ± 0.01 | 21.7 ± 4.7 | 2.79 ± 0.00 |
| riteyes_heads_16_frames_2000 | 16 | 2,000 | 3 | 3.77 ± 0.05 | 9.18 ± 0.23 | 3.59 ± 0.08 | 7.82 ± 0.33 | 0.90 ± 0.01 | 16.5 ± 9.1 | 2.79 ± 0.00 |

Per run, with the training heads of each seed (`data/_scratch/head-count/out/curve.md`):

| config | seed | training heads | test p50 | head 7 | head 12 | head 15 | head 18 | last train loss | best validation p50, at epoch | last validation p50 |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| riteyes_heads_01 | 0 | 3 | 7.74 | 7.28 | 7.66 | 10.47 | 6.61 | 0.0072 | 8.16 at 38 | 8.61 |
| riteyes_heads_01 | 1 | 2 | 4.82 | 4.55 | 5.50 | 4.50 | 4.32 | 0.0065 | 5.51 at 31 | 5.61 |
| riteyes_heads_01 | 2 | 17 | 5.16 | 4.90 | 3.75 | 6.53 | 6.14 | 0.0074 | 5.17 at 53 | 5.25 |
| riteyes_heads_01 | 3 | 20 | 6.22 | 6.38 | 8.66 | 5.39 | 4.84 | 0.0072 | 6.44 at 39 | 6.77 |
| riteyes_heads_01 | 4 | 22 | 7.28 | 8.80 | 9.93 | 5.08 | 7.07 | 0.0074 | 8.24 at 31 | 8.45 |
| riteyes_heads_02 | 0 | 3, 20 | 5.85 | 6.27 | 8.21 | 5.01 | 3.88 | 0.0100 | 5.20 at 31 | 6.02 |
| riteyes_heads_02 | 1 | 2, 21 | 4.00 | 2.87 | 3.57 | 5.13 | 4.81 | 0.0099 | 4.45 at 44 | 4.58 |
| riteyes_heads_02 | 2 | 10, 17 | 4.58 | 4.57 | 2.89 | 5.38 | 6.23 | 0.0102 | 4.53 at 30 | 4.80 |
| riteyes_heads_05 | 0 | 1, 3, 4, 17, 20 | 4.60 | 5.17 | 5.68 | 4.08 | 2.98 | 0.0125 | 3.80 at 33 | 4.09 |
| riteyes_heads_05 | 1 | 2, 10, 17, 21, 23 | 4.59 | 4.03 | 3.94 | 5.26 | 5.59 | 0.0146 | 4.41 at 54 | 4.54 |
| riteyes_heads_05 | 2 | 3, 9, 10, 17, 23 | 4.94 | 5.44 | 5.61 | 3.86 | 4.60 | 0.0150 | 4.64 at 19 | 4.81 |
| riteyes_heads_10 | 0 | 10 heads | 4.26 | 4.85 | 4.58 | 4.05 | 3.62 | 0.0163 | 3.58 at 45 | 3.65 |
| riteyes_heads_10 | 1 | 10 heads | 4.12 | 3.55 | 5.30 | 4.01 | 3.54 | 0.0163 | 4.10 at 50 | 4.14 |
| riteyes_heads_10 | 2 | 10 heads | 4.30 | 6.26 | 6.08 | 2.82 | 2.27 | 0.0168 | 4.00 at 37 | 4.14 |
| riteyes_heads_20 | 0 | 20 heads | 4.21 | 6.76 | 4.70 | 2.87 | 3.14 | 0.0196 |  |  |
| riteyes_heads_20 | 1 | 20 heads | 4.16 | 6.71 | 4.54 | 2.83 | 3.32 | 0.0202 |  |  |
| riteyes_heads_20 | 2 | 20 heads | 4.23 | 6.88 | 4.54 | 3.10 | 3.32 | 0.0194 |  |  |
| riteyes_heads_16_frames_2000 | 0 | 16 heads | 3.72 | 3.54 | 4.83 | 3.48 | 3.14 | 0.0092 | 4.30 at 38 | 4.47 |
| riteyes_heads_16_frames_2000 | 1 | 16 heads | 3.78 | 3.51 | 4.82 | 3.68 | 3.14 | 0.0097 | 4.12 at 29 | 4.30 |
| riteyes_heads_16_frames_2000 | 2 | 16 heads | 3.82 | 3.67 | 4.71 | 3.67 | 3.22 | 0.0093 | 4.18 at 35 | 4.39 |

Per-head offsets split the same error (command: `PYTHONPATH=. uv run --no-sync python data/_scratch/head-count/scripts/offsets.py`, `data/_scratch/head-count/out/offsets.md`). Each correction is fitted on the frames it is scored on, so the corrected columns are diagnostics. "Head offsets removed" subtracts each test head's mean yaw and pitch residual, which is what a per-person calibration would remove. The RMS terms split the mean square of the yaw and pitch residual exactly: global offset, per-head offsets around it, and the scatter of frames around their head's offset. Gain is predicted yaw per labeled yaw, and pitch per labeled pitch, within a head.

| config | seeds | frame p50 | p50, head offsets removed | p95, head offsets removed | RMS global offset | RMS head offset | RMS scatter | yaw gain | pitch gain | r yaw | r pitch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| riteyes_heads_01 | 5 | 6.24 ± 1.28 | 5.16 ± 1.54 | 15.38 ± 5.05 | 3.79 ± 2.78 | 2.46 ± 0.28 | 7.95 ± 2.35 | 0.81 ± 0.10 | 0.75 ± 0.10 | 0.92 ± 0.06 | 0.93 ± 0.05 |
| riteyes_heads_02 | 3 | 4.81 ± 0.95 | 3.32 ± 0.34 | 9.54 ± 0.57 | 2.77 ± 1.34 | 2.50 ± 0.11 | 5.34 ± 0.28 | 0.90 ± 0.03 | 0.91 ± 0.02 | 0.97 ± 0.01 | 0.97 ± 0.00 |
| riteyes_heads_05 | 3 | 4.71 ± 0.20 | 2.58 ± 0.02 | 6.93 ± 0.24 | 2.22 ± 0.02 | 3.27 ± 0.26 | 4.00 ± 0.02 | 0.94 ± 0.01 | 0.97 ± 0.01 | 0.98 ± 0.00 | 0.99 ± 0.00 |
| riteyes_heads_10 | 3 | 4.23 ± 0.09 | 2.12 ± 0.10 | 5.60 ± 0.22 | 1.80 ± 1.04 | 3.25 ± 0.22 | 3.19 ± 0.12 | 0.97 ± 0.01 | 1.00 ± 0.02 | 0.99 ± 0.00 | 0.99 ± 0.00 |
| riteyes_heads_20 | 3 | 4.20 ± 0.03 | 1.97 ± 0.05 | 5.06 ± 0.14 | 1.84 ± 0.04 | 3.73 ± 0.06 | 2.87 ± 0.05 | 0.98 ± 0.00 | 1.00 ± 0.00 | 0.99 ± 0.00 | 0.99 ± 0.00 |
| riteyes_heads_16_frames_2000 | 3 | 3.77 ± 0.05 | 3.20 ± 0.05 | 8.91 ± 0.20 | 0.91 ± 0.17 | 1.80 ± 0.04 | 5.05 ± 0.12 | 0.91 ± 0.01 | 0.93 ± 0.01 | 0.97 ± 0.00 | 0.98 ± 0.00 |

- **Most of the median cost goes by 2 heads, and most of the tail cost by 5.** Frame p50 falls from 6.24° at 1 head to 4.81° at 2, 4.71° at 5, 4.23° at 10, and 4.20° at 20. Frame p95 falls from 17.77° to 11.38°, 8.82°, 7.77°, and 8.46°. From 10 to 20 heads neither moves beyond seed spread.
- **The error that a per-head offset cannot explain keeps falling to 20 heads.** With head offsets removed, the p50 is 5.16°, 3.32°, 2.58°, 2.12°, and 1.97°, and the scatter RMS falls from 7.95° to 2.87°. The raw curve flattens after 5 to 10 heads because a constant offset per test head, 3.3° to 3.7° RMS, takes over. Head 7 alone carries -5.1° of yaw and -3.9° of pitch at 20 heads, the same in all 3 seeds (`data/_scratch/head-count/out/breakdown_riteyes_heads_20.md`).
- **So the raw p50 order of 2, 5, 10, and 20 heads and the control depends on the offsets of 4 test heads.** That is why the control beats 20 heads in raw p50 (3.77° against 4.20°) and loses with offsets removed (3.20° against 1.97°). Its offsets on these 4 heads are small, 1.80° RMS against 3.73°.
- **The one-head point hides a wide spread.** Its 5 seeds give 4.82° to 7.74° in p50 and 12.7° to 30.8° in p95. Without head 3, the p95 averages 14.5°, 1.7 times the 20-head p95.
- **A second set of unseen heads agrees.** Heads 6, 11, 14, and 19 are unseen by every run up to 16 heads. At the last epoch they score 6.94 ± 1.56° at 1 head, 5.13 ± 0.78° at 2, 4.48 ± 0.36° at 5, 3.98 ± 0.28° at 10, and 4.38 ± 0.08° for the control (`log.jsonl`, epoch 59). On every unseen head that is not a test head, 19 of them for a one-head model, the one-head models score 6.97 ± 1.09° (`data/_scratch/head-count/out/diagnose.md`). The 4 test heads are slightly easy for a one-head model.

### Against the expectations

| point | expected frame p50 | measured frame p50 | verdict |
| --- | --- | --- | --- |
| 20 heads | 4.0° to 4.4°, each seed within 0.15° of the primary | 4.20 ± 0.04°, seeds +0.05°, -0.14°, +0.03° from the primary | as expected |
| 10 heads | 4.4° to 5.5° | 4.23 ± 0.09° | lower: no cost against 20 heads |
| 5 heads | 5° to 7° | 4.71 ± 0.20° | lower |
| 2 heads | 6° to 10° | 4.81 ± 0.95° | lower |
| 1 head | 8° to 14°, seed SD at least 1° | 6.24 ± 1.28° | lower; the spread as expected |
| head 3 alone | 2° to 4° above the other single heads | 7.74° against 5.87° for the other four | +1.9°, just under the range; head 22, with the full range, scores 7.28° |
| control | 5° to 7°, much nearer 20 heads than 1 head | 3.77 ± 0.05° | the direction held, and it passed the 20-head point |
| validation heads, 1 head | last epoch at most 15% worse than the best | 1.6% to 5.6% worse | as expected |

I overrated the median cost of few heads by about a factor of two. The model learns cues that carry over between heads faster than I thought.

By the decision rules I wrote:

- The raw p50 ratio, 1.49 ± 0.30, sits on the 1.5 line. The single heads run from 1.15 to 1.84 times the 20-head p50, so the first rule holds for the average head and fails for 2 of 5. The p95 ratio, 2.1 (1.7 without head 3), and the ratio with head offsets removed, 2.6, pass the second rule's bar of 2. I read this as a small median cost and a large cost in the tail and in what a calibration cannot remove.
- The control sits beyond the 20-head point in raw p50, and 61% of the way from 1 head to 20 heads with head offsets removed: (5.16 − 3.20) / (5.16 − 1.97). By the second rule, most of the cost is having one head, not having 2,000 images.

### What limits the one-head number

The one-head point is 6.24 ± 1.28° frame p50 over 5 seeds. I checked seven candidates.

- **Which head trains (measured, the largest term).** Heads 2, 17, 20, 22, and 3, each alone, score 4.82°, 5.16°, 6.22°, 7.28°, and 7.74°. The SD over these 5 runs, 1.28°, is about 30 times the 20-head seed SD of 0.04°. With the first 3 seeds the mean was 5.91 ± 1.60°, and the 2 extra seeds moved it by 0.33°. A one-head renderer draws one point from this spread, and nothing here says where the Swirski head falls.
- **The gaze range of head 3 (measured).** 23.4% of the test frames have a yaw or a pitch outside head 3's labels. Its model errs 17.52° on those frames and 6.45° on the rest, and its p95 of 30.8° comes from them. Head 22 has the full range and scores 7.28°, so the range explains head 3's tail, not the one-head cost.
- **The model memorizes its head (measured).** Every one-head model scores 0.12° to 0.13° frame p50 on its own 2,000 training images and 6.97 ± 1.09° on the unseen heads that are not test heads. The 20-head models score 0.44° to 0.47° on their own images. The one-head number is a generalization gap, not an undertrained model.
- **Not the epoch (measured).** On validation heads 6, 11, 14, and 19, the last epoch of each one-head run is 1.6% to 5.6% worse than its best epoch, 0.08° to 0.45°. An epoch choice on other heads would not change the picture.
- **Not mostly an offset (measured, diagnostic).** At 20 heads, a constant offset per test head carries most of the error: 3.73° RMS per head against 2.87° of scatter, and removing the offsets leaves 1.97°. At one head the scatter is 7.95° RMS against 2.46° per head, the model follows 0.81 of the yaw and 0.75 of the pitch, and removing the offsets leaves 5.16°. A per-person calibration would take a 20-head model from 4.20° to about 2.0°, and a one-head model only from 6.24° to about 5.2° (inferred from the offset split; calibration on real points is a separate condition in `research.md` section 5).
- **The number of images, in part (measured).** The control has as many images as one head. With head offsets removed it scores 3.20 ± 0.05°, against 5.16° for one head and 1.97° for 20 heads. Spreading the same 2,000 images over 16 heads closes 61% of that gap. The rest needs more images, but S-General has 2,000 renders per head, so this set cannot say whether more renders of one head would close it.
- **Glasses and far gaze carry the tail (measured).** For one head, the p95 is 19.81 ± 8.13° on frames with glasses and 15.18 ± 6.06° without, and 20.05 ± 8.71° for gaze 20° or more from straight ahead against 14.11 ± 4.70° within 20°. At 20 heads these subsets differ by less than 1° (`data/_scratch/head-count/out/tail.md`). The one-head model fails most where frames and reflections cover the eye or the iris turns under the lids (inferred).

### Run facts (the GPU was shared for every timing)

Command: `PYTHONPATH=. uv run --no-sync python data/_scratch/head-count/scripts/facts.py` (`data/_scratch/head-count/out/facts.txt`).

| run | value |
| --- | --- |
| runs | 20, each 9,360 steps: 5 seeds of 1 head, 3 seeds of every other point |
| parameters | 11,171,779 |
| peak VRAM, `torch.cuda.max_memory_allocated` | 2.79 GiB in every run |
| GPU memory of the process, `nvidia-smi` | 3,598 and 4,068 MiB in two readings during the first 8 runs, 3,040 MiB in every reading of the last 12, which ran with `expandable_segments` |
| wall clock per run, GPU shared | 11.2 to 29.2 min, median 20.3 min |
| epoch, training and validation, GPU shared | median 20.4 s over 1,200 epochs, 10.1 s at the fastest, 34.7 s at the slowest |
| time waiting for data | median 1.5%, at most 4.2% of training time |
| load average at job starts and ends | 3.5 to 29.0 |

- The GPU was shared for every timing above. My runs shared it with the supervised baseline seeds 1 and 2 until 01:00, Swirski pilot trainings, a teacher training from about 01:34, and Blender renders (`data/_scratch/head-count/out/queue.log`). The fastest epochs, 10.1 s, came when my run was alone on the GPU, against 9.05 s for the primary unshared.
- The GPU limits the speed. The loop waits for data 1.5% of the time, so sharing the GPU sets the wall clock, and a run alone takes about 10 minutes (inferred from the fastest epochs).
- The primary's peak of 3.85 GiB on the same model, batch, and training images comes from its VRGaze test pass, which reads 256 pairs, 512 images, per batch (inferred: these runs test 256 single-eye images per batch and peak at 2.79 GiB). That answers the peak VRAM question in `reports/phase2/synthetic-baseline.md`.

## Decisions

- **The test heads are 7, 12, 15, and 18, named with `eval_subjects`.** They are the heads that picked the primary's epoch, so the 20-head point can be checked against the primary's own logs. The harness now holds named subjects of the training cache out of training and validation. Before this slice, a config that named `eval_subjects` without `eval_cache` would have trained on them. No existing config did.
- **Every run keeps its last epoch.** 24 heads less 4 test heads leaves 20, so the 20-head point has no head left to choose an epoch with. One rule for every head count keeps the points comparable. `OneCycleLR` anneals the rate to near zero by the last step, so the last epoch is where the schedule ends, not a random point. A one-head renderer has no second head to choose with either. The cost: in the primary, the last epoch scored 4.16° to 4.30° on these heads, and the epoch these heads chose scored 3.93° to 4.08°. That chosen number was optimistic, because it was picked on the heads it was scored on.
- **Heads 6, 11, 14, and 19 log a validation curve for every count up to 16 and choose nothing.** The curve shows how much an epoch choice on unseen heads would have helped. The cost: the 1-, 2-, 5-, and 10-head draws come from 16 heads, not 20, so these 4 heads never train alone.
- **Every run takes 9,360 steps, the primary's count.** `epoch_rows = 40000` makes every epoch 40,000 images, 156 steps of 256, whatever the number of heads, so all runs share the same 60 epochs and the same `OneCycleLR` schedule. An epoch joins whole shuffles of the training rows: one head's 2,000 images appear 20 times per epoch, 20 heads' 40,000 once. For 20 heads this is exactly the primary's data order. Setting `epochs` per head count instead would give 1,337 epochs of 7 steps for one head, 9,359 steps instead of 9,360, and a validation pass every 7 steps.
- **The training heads are a seeded draw, nested within a seed.** For counts up to 10, the run seed shuffles the 16 heads left after the test and validation heads, and a run with n heads trains on the first n. So seed 0 trains on head 3, then heads 3 and 20, then 5 heads that hold both. Differences between head counts within one seed are then paired. Seeds 0 to 4 draw 5 different single heads: 3, 2, 17, 20, and 22.
- **Head 3 stays in the draw.** Its gaze range is shifted, and seed 0 draws it as the single head. Leaving it out would pick heads by hand. I report it apart, and the head-count claim does not rest on it.
- **The control spreads one head's image count over 16 heads.** It tests whether the one-head cost comes from the number of heads or from the number of images. The 125 images of each head are a seeded draw.
- **The one-head point has 5 seeds, the others 3.** After seed 1, the spread between single heads was clearly the largest term in the curve, and with 3 seeds one third of the one-head mean would rest on head 3 and its shifted range. Seeds 3 and 4 add heads 20 and 22, for 2 more runs of about 20 minutes each on the shared GPU.
- **I report the error with head offsets removed next to the raw error.** At 20 heads, a constant offset per test head carries most of the error, so the raw p50 ranks points with many heads by the offsets of 4 test heads. The offset-free p50 ranks them by what the model reads from the eye. It comes from the harness's own `breakdown`, fitted on the frames it scores, and it is a diagnostic, not a result.
- **GPU sharing.** The queue started a job only when at least 5 GiB of GPU memory was free and no other head-count job ran. At 00:03 I stopped my idle queue, put the 1-head seeds and the control first, lowered the floor to 4.6 GiB, and ran the last 12 jobs with `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`, which cut the process from about 3.6 to 3.0 GiB. At 02:20 a 7 GiB teacher run left 4.4 GiB free. Each next job replaced the one that had just finished at the same 3.0 GiB, so I lowered the floor to 4.3 GiB, and free memory stayed at the 1.36 GiB it was before. I stopped no other process. The allocator setting changes where tensors live, not what they hold (inferred). The 20-head seed 2, run with it, lands 0.03° from the primary's seed 2, and the control seeds run with it agree with the one run without it within 0.1°.

## Open questions

- **Can appearance variety inside one head stand in for more heads?** The control says images spread over heads beat images from one head. It does not say whether random iris textures, skin, lids, and eyeball sizes inside the one Swirski head would do the same. A Swirski set with and without that variety, scored on the same 6 VRGaze validation subjects, would tell (not run).
- **Would more renders of one head help?** S-General has 2,000 renders per head, and every one-head model fits them to 0.12°. A one-head renderer can make far more. Swirski at 2,000 and at 20,000 renders, all else equal, would tell (not run).
- **Where the per-head offsets come from.** At 20 heads, head 7 sits at -5.1° yaw and -3.9° pitch in every seed. A difference between the eye geometry of the head models and the label axis would do it, like angle kappa in people (inferred, not checked). If real people carry offsets of this size, per-person calibration removes most of what 20 heads leave, and it stays a separate condition as `research.md` section 5 says.
- **Four test heads are few.** The raw p50 order of 2, 5, 10, and 20 heads and the control rests on the offsets of 4 heads. The offset-free p50, the 4 validation heads, and the 19 unseen non-test heads all order the points by head count, and the one-head point is worse on the wider set (6.97° against 6.24°).
- **The supervised baseline seeds ran on three harness versions.** Seed 0 ran on the Phase 1 harness, seed 1 on the synthetic-baseline harness, and seed 2, started at about 22:09, on this slice's harness. This slice's harness equals the synthetic-baseline harness bit for bit on the supervised toy configs. The synthetic-baseline report's own identity check imported the same package on both sides (see What I verified), so I ran mine against its Phase 1 snapshot, `data/_scratch/synthetic-baseline/orig/near_gaze`. The Phase 1 harness and this slice's harness give equal logs, metrics, and weights bit for bit on the supervised toy config with 0 and 2 loader workers (measured, `uv run --no-sync python data/_scratch/head-count/scripts/identity.py data/_scratch/synthetic-baseline/orig/near_gaze phase1`, `data/_scratch/head-count/out/identity_phase1.txt`). So the three seeds trained the same recipe, as far as a toy config shows. This is closed unless the coordinator wants it on the real cache.
- **Another slice calls `split_subjects`.** `near_gaze/teacher.py`, written during this slice, calls it with `synthetic_holdout` and `val_subjects` as `n_val`. With 0 it now gets an empty side where it used to get a `ValueError`. Every `configs/teacher_*.toml` sets 1 or more, so no run changes (measured, `rg -n "synthetic_holdout|val_subjects" configs/teacher_*.toml`), and the whole suite, its tests included, passes.
- **Contract.** I needed no change to `near_gaze/cache.py` or `near_gaze/gaze.py`, and no new package.
- **Disk.** `runs/riteyes_heads_*` holds 20 runs of 43 MB each, 0.86 GB. `data/_scratch/head-count/` holds about 0.7 GB, most of it the toy caches under `identity*/` and `sabotage/`, which the scripts rebuild and which can be deleted.

## What the curve does and does not tell the project

It tells, for unseen heads of one synthetic renderer:

- One head costs about 2° of median error, about twice the tail, and 2.6 times the error left after a per-head offset. The cost depends on the head: 0.6° to 3.5° in the median over 5 heads.
- Two heads remove most of the median cost, and five most of the tail cost. A renderer with a handful of distinct heads gets close to 20.
- At a fixed number of images, more heads help more than more images of the same heads. The control beats 20 heads in raw median and goes 61% of the way from one head to 20 with offsets removed.
- The model memorizes one head almost perfectly (0.12°) and generalizes from it poorly, and an earlier epoch would not have helped.

It does not tell:

- **Anything about real eyes.** Every number is a synthetic model scored on synthetic heads from the same renderer, camera model, and lighting. Real people may differ from each other more or less than RIT-Eyes heads do (not checked). On VRGaze, the 20-head model already loses 16.8° to the domain gap (`reports/phase2/synthetic-baseline.md`), and how the head-count cost adds to that gap is unknown.
- **How good the Swirski head is.** It is another renderer's head, and it may fall anywhere in the 4.8° to 7.7° spread of single S-General heads, or outside it.
- **Whether more renders or appearance randomization of one head close the gap.** Neither is testable on S-General. Both are under Open questions.
- **The cost at a matched camera.** These heads are seen by a frontal or side visible-light camera, not the VRGaze infrared view from below. The ranking of heads and the size of the cost may change with the view (not checked).
