# Phase 2 slice: synthetic-baseline

Goal: measure the starting point of the project's recipe. A `GazeNet` trained on RIT-Eyes S-General renders alone is tested on the 7 official VRGaze test subjects. The gap between that number and the supervised baseline is the yardstick for every later phase.

RIT-Eyes and VRGaze have no license. Every number below is research evaluation only.

Result (measured, 3 seeds, both eyes, `label_ok`): frame p50 16.84 ± 0.34°, E50U50 17.60 ± 0.94°. A predictor that ignores the image gets 18.63° and 19.06°. The supervised baseline's seed 0 gets 2.99° and 2.52°, so the gap is 13.85° in frame p50 and 15.08° in E50U50. That is one seed. Seeds 1 and 2 are still training, and the three-seed baseline will set the final gap. The synthetic model transfers almost nothing. On VRGaze its predictions follow a quarter of the true yaw and none of the true pitch. Offsets explain less than a quarter of the error.

Recommendation: S-General is not a usable starting point for the adaptation phase on VRGaze. Nothing inside the set moved the number, so the project needs renders that match the VRGaze camera. The last section gives the evidence and two cheap checks for the one-head Swirski renderer.

## What exists

| file | change |
| --- | --- |
| `near_gaze/train.py` | Three optional config keys. `eval_cache` names a cache that training never reads, and the test runs on it. `eval_subjects` names non-test subjects for a diagnostic. `augment` is `none`, `weak`, or `strong`, and `weak` is the default and the Phase 1 pipeline. The eval cache opens only after the last epoch and after `best.pt` is reloaded. `metrics.json` gains `eval_dataset` only when the config names an `eval_cache`, and its `split.test` lists the reported subjects. |
| `near_gaze/evaluate.py` | `eval_side(config)` picks the reported cache and subjects for `train`, `run`, and `breakdown`. `predict` returns per-eye predictions. `run` takes `--subjects`. The new `breakdown` command evaluates every finished seed again and prints per-eye and binocular errors, the errors after each correction of `metrics.offsets`, the offset statistics, and per-subject offsets, as mean ± sample SD over seeds. `summary` names the eval dataset when there is one. |
| `near_gaze/splits.py` | `eval_subjects(meta, names)` returns the official test subjects, or a named list that holds no test subject and no unknown subject. A `!` before a mask name negates it, as in `!glasses`. |
| `near_gaze/metrics.py` | `summary` is the one-set summary that `summarize` already used, now public. `offsets(pred, label, subjects)` splits the yaw and pitch residual into a global offset, per-subject offsets, a linear map shared by all subjects, and what is left, and returns the three corrected predictions. |
| `configs/riteyes_synthetic.toml` | The primary experiment. |
| `configs/riteyes_{camera_below,no_glasses,aug_none,aug_strong}.toml` | The diagnostics. Each changes one key of the primary and reports on the 6 VRGaze validation subjects. |
| `tests/test_{train,splits,metrics}.py` | 10 new tests, listed under What I verified. `tests/test_model.py` is unchanged. |

`near_gaze/model.py` is unchanged. Run outputs, logs, and evidence scripts are under `runs/riteyes_*/` and `data/_scratch/synthetic-baseline/`.

## How to run it

Train the primary experiment, three seeds, one after another:

```
for s in 0 1 2; do uv run --no-sync python -m near_gaze.train --config configs/riteyes_synthetic.toml --seed $s; done
```

Print the harness table, then the per-eye table and the offset breakdown on the test subjects:

```
uv run --no-sync python -m near_gaze.evaluate summary runs/riteyes_synthetic
uv run --no-sync python -m near_gaze.evaluate breakdown runs/riteyes_synthetic
```

Run a diagnostic the same way with its config, for example `configs/riteyes_aug_strong.toml`, and print its breakdown with `uv run --no-sync python -m near_gaze.evaluate breakdown runs/riteyes_aug_strong`. To score the primary model on the same validation subjects as the diagnostics:

```
uv run --no-sync python -m near_gaze.evaluate breakdown runs/riteyes_synthetic --subjects id003,id022,id025,id037,id202,id214
```

`--subjects` refuses a test subject. The whole queue that produced this report, with a GPU check before each job, is `data/_scratch/synthetic-baseline/scripts/run_all.sh`. Its log is `data/_scratch/synthetic-baseline/out/queue.log`, and each job's output is next to it.

## What I verified

### Expectations written before any GPU run


I wrote this subsection at 16:43 KST on 2026-12-02. The six `configs/riteyes_*.toml` files were fixed at 16:37 (SHA-256 in `data/_scratch/synthetic-baseline/configs_fixed.sha256`). No synthetic model had been trained, and I had seen no prediction on a VRGaze image.

What I knew: the label ranges (S-General yaw and pitch within ±30°, VRGaze within ±25°), the supervised smoke run (3.09° frame p50, 2.16° E50U50 on `label_ok`), the constant predictor (18.63° frame p50), and the image sheet `data/_scratch/synthetic-baseline/look.png`. The sheet shows the gap in camera geometry. S-General looks at a centred eye from the front or the side in visible light. VRGaze looks up from below at a steep angle in infrared, with the eye off centre, the axes of pupil motion turned by 30° to 60° in the image, a ring of glints, and black corners.

Primary, test subjects, both eyes, `label_ok`:

- Frame p50 between 8° and 16°. If the renders transfer nothing, the error sits near the constant predictor's 18.6°.
- Each eye alone is worse than both eyes. The two eye slots carry global yaw offsets of opposite sign, from angle kappa and vergence, and these cancel in the mean of the two eyes.
- The within-subject map from labeled to predicted yaw and pitch is far from the identity: gains below 1 and cross-talk between yaw and pitch from the turned camera. The error after removing a shared map and per-subject offsets is well below the raw error.
- Predicted yaw correlates positively with labeled yaw. A negative correlation means a sign error in an adapter.

Diagnostics, VRGaze validation subjects, each against the primary config on the same subjects:

| diagnostic | expectation | reason |
| --- | --- | --- |
| `camera_below`: only frames with the camera below the eye centre, 26,474 frames | binocular p50 at most 10% lower, possibly within seed spread | VRGaze looks steeper than any S-General frame, so the filter moves the training poses only part of the way and drops a third of the frames |
| `no_glasses`: frames without eyeglasses, 20,093 frames | no change beyond seed spread | glasses cost capacity but do not bias the label, and the filter halves the frames |
| `aug_none` | 5% to 20% higher error than weak | the model fits render statistics more closely |
| `aug_strong`: wider gamma and scale, shift, blur, sensor noise | 10% to 25% lower error than weak | noise and blur cover the render-to-sensor gap, and the shift covers the off-centre eye |

One diagnostic came later. At 17:43, after I had read the seed 0 test result of the primary, I added a test-time turn of the VRGaze images (`data/_scratch/synthetic-baseline/scripts/rotate.py`). It scores the primary models on the validation subjects with each image turned by -45°, 0°, +30°, +45°, or +60° counter-clockwise. A +45° turn lines the VRGaze axes of pupil motion up with the render axes. Expectation written before its run: if the camera roll is a main cause of the gap, +45° lowers the error by at least a quarter against 0°, and the -45° control raises it.

Decision rule for the recommendation:

- S-General is usable as it is if the binocular `label_ok` frame p50 is at most twice the supervised smoke value (about 6°) and the yaw and pitch correlations are at least 0.9.
- If the raw error is far above that and removing a shared map and per-subject offsets brings it within twice the supervised value, the gap is camera geometry. Renders that match the VRGaze camera are the fix.
- If the error stays above twice the supervised value even after that correction, the image features do not transfer. Then the image domain, meaning infrared, glints, and sensor noise, matters as much as the geometry.

### The harness change leaves `configs/vrgaze_supervised.toml` as it was (measured)

- `data/_scratch/synthetic-baseline/scripts/identity.py` copies the five original harness files into a separate package and trains the toy supervised config with the old and the new harness, seed 0, with 0 and with 2 loader workers. In both cases `log.jsonl` without its timing fields, `metrics.json` without `wall_clock_s`, and every tensor in `best.pt` are equal bit for bit, and the run folders hold the same four files. Command: `PYTHONPATH=. uv run --no-sync python data/_scratch/synthetic-baseline/scripts/identity.py`.
- The six original tests in `tests/test_train.py` keep their assertions. I changed `write_toy` so that it can write a single-eye cache and wrong labels. With its default arguments it writes caches that are byte-identical to the old function's, checked for the plain, mirror-flag, and leak variants (one-off check, command in my log, not kept as a script).
- Three things change for that config, and none of them touches a number. The eval cache is opened again after training. `metrics.json` holds the same keys. `evaluate summary` prints the same table.
- The supervised seed 0 process loaded the old harness before I edited it. Its loader workers start by `fork`, so they never read the new files (Python 3.11, start method `fork`, measured).

### No VRGaze label reaches the optimizer or the epoch choice (measured)

The rule is structural. `train` opens the eval cache only after the last epoch and after it has reloaded `best.pt`. `tests/test_train.py::test_eval_labels_reach_neither_the_optimizer_nor_the_epoch_choice` checks it by behavior. It trains twice on the same single-eye toy cache with two eval caches that differ only in their labels, the second with every yaw flipped. Per-epoch `train_loss` and `val_p50`, the kept epoch, and every weight must be equal, and the test errors must differ.

I broke the harness two ways to see that the test fails (`PYTHONPATH=. uv run --no-sync python data/_scratch/synthetic-baseline/scripts/leak_sabotage.py`, one run each):

| harness | logs equal | kept epoch | weights equal | held-out median, correct vs flipped eval labels | test fails |
| --- | --- | --- | --- | --- | --- |
| unchanged | yes | 4 and 4 | yes | 0.78° vs 23.80° | no |
| validation scored on the eval cache | no | 3 and 0 | no | 1.08° vs 24.47° | yes |
| training on the eval cache | no | 5 and 5 | no | 0.48° vs 0.44° | yes |

`--subjects` and `eval_subjects` refuse any test subject (`test_a_diagnostic_reports_on_named_subjects_and_never_on_test_subjects`, `test_reports_go_to_the_test_subjects_unless_a_diagnostic_names_others`). Every diagnostic config names the 6 validation subjects, so no diagnostic run computed a test number.

### The new code paths work (measured)

- A single-eye model trained on one toy cache and tested on both eyes of another gets 0.78° on the held-out subject that follows the training rule and 23.37° on the canary (`test_a_single_eye_model_from_one_cache_is_tested_on_both_eyes_of_another`).
- `metrics.offsets` matches values worked out by hand: the global, subject, and scatter terms, their square sum of 15 deg², a recovered map of [[0.5, 0.2], [-0.1, 1.0]], and r = -1 for a flipped yaw sign (`tests/test_metrics.py`).
- `breakdown` on the Phase 1 smoke run reproduces the numbers its report gives: both eyes 3.09°, left slot 5.28°, right slot 6.33°, E50U50 2.17° against 2.16° (`data/_scratch/synthetic-baseline/out/breakdown_smoke_test.md`).
- `breakdown` on the supervised seed 0, run on the CPU from a copy of the run whose config says `device = "cpu"`, reproduces its `metrics.json`: 2.99° frame p50 and 2.52° E50U50 (`data/_scratch/synthetic-baseline/out/breakdown_supervised_seed0_test.md`, 12 minutes on 8 threads while the baseline seed 1 trained on the GPU).
- `uv run --no-sync pytest -q` passed 75 tests in 118 s at 20:25, all slices included. An earlier run at 16:46 had one failure in `tests/test_nymeria.py`, another slice's test that reads a fetch in progress. It passed in both later runs, and it imports none of the files I changed.

### Primary result: synthetic training, 7 VRGaze test subjects (measured)

Command: the loop under How to run it, then `uv run --no-sync python -m near_gaze.evaluate summary runs/riteyes_synthetic` (`data/_scratch/synthetic-baseline/out/summary_synthetic.md`). Every run trained 60 epochs on 40,000 renders, kept an epoch by the 4 held-out heads, and tested 66,604 pairs.

| both eyes, 3 seeds, mean ± SD | frames | frame p50 | frame p95 | E50U50 | E75U75 | E90U90 | subject medians |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| synthetic, `label_ok` | 58,295 | 16.84 ± 0.34° | 32.61 ± 0.77° | 17.60 ± 0.94° | 26.21 ± 0.38° | 34.76 ± 0.61° | 15.17° to 20.39° |
| synthetic, `static&label_ok` | 987 | 17.51 ± 0.50° | 33.51 ± 0.73° | 18.04 ± 0.85° | 26.75 ± 0.21° | 34.64 ± 0.45° | 14.94° to 20.63° |
| no image, straight ahead, `label_ok` | 58,295 | 18.63° | 30.06° | 19.06° | | | |
| supervised baseline, seed 0 only, `label_ok` | 58,295 | 2.99° | 6.33° | 2.52° | 4.30° | 6.93° | 1.58° to 5.33° |
| supervised baseline, seed 0 only, `static&label_ok` | 987 | 2.76° | 6.31° | 2.39° | 3.92° | 6.14° | 1.50° to 5.28° |

The straight-ahead row comes from `data/_scratch/synthetic-baseline/scripts/constant.py`. The mean direction of the RIT-Eyes training labels gives the same 18.65°.
The supervised rows come from `runs/vrgaze_supervised/seed0/metrics.json`. Seeds 1 and 2 were still training when I wrote this.

| run | value |
| --- | --- |
| parameters | 11,171,779 |
| peak VRAM, `torch.cuda.max_memory_allocated` | 3.85 GiB in each seed |
| wall clock per seed | 601 s, 606 s, 608 s |
| kept epoch, of 0 to 59 | 29, 40, 37 |
| held-out heads, frame p50 of one eye at the kept epoch | 3.93°, 4.07°, 4.07° |

- Per-subject medians, mean over seeds: id006 16.29°, id012 20.26°, id018 15.59°, id103 18.54°, id225 18.62°, id226 16.44°, id229 17.01°. No subject is near the supervised range.
- The p95 of 32.6° is worse than the straight-ahead predictor's 30.1°.
- The model learned the render task. On the 4 held-out S-General heads it reaches 3.9° to 4.1°, and the validation curve was flat for the last 20 epochs (`runs/riteyes_synthetic/seed*/log.jsonl`). So the 16.8° is a domain gap, not an untrained model.
- Each epoch took 9.05 s at a median of 4,370 to 4,400 renders/s, with 2.0% to 2.6% of the time spent waiting for data. The GPU limits the speed. `nvidia-smi` read 96% utilization once during seed 0. The load average was 1.8 to 5.2. A seed is 590 to 598 s of epochs plus about 10 s of startup and test.
- The peak VRAM is over the whole run. I did not check whether training or the test pass, which runs 256 pairs and so 512 images per batch, sets it.

### Per-eye and binocular errors (measured)

Slot 0 is the left eye. Slot 1 is the right eye, stored mirrored and mapped back. Command: `uv run --no-sync python -m near_gaze.evaluate breakdown runs/riteyes_synthetic` (`data/_scratch/synthetic-baseline/out/breakdown_synthetic_test.md`).

| `label_ok`, test | synthetic frame p50 | synthetic E50U50 | supervised seed 0 frame p50 | supervised seed 0 E50U50 |
| --- | ---: | ---: | ---: | ---: |
| both eyes | 16.84 ± 0.34° | 17.60 ± 0.94° | 2.99° | 2.52° |
| left eye, slot 0 | 17.05 ± 0.37° | 17.03 ± 0.41° | 4.56° | 4.39° |
| right eye, slot 1 | 18.44 ± 0.41° | 20.08 ± 0.18° | 5.47° | 5.29° |

The mean of the two eyes cuts the synthetic frame p50 by 1% against the left eye and 9% against the right. For the supervised seed 0 the cut is 34% and 45%, close to the 40% that the Phase 1 smoke run showed. The two eyes share most of the synthetic error, so the mean cannot cancel it. The next subsection shows why.

### Where the error comes from (measured; every row with a correction is a diagnostic)

Each correction is fitted on the frames it is scored on. These are not calibrated results, and `research.md` section 5 keeps calibration as a separate condition. The residual is predicted minus labeled yaw and pitch, in degrees. The shares split its mean square exactly: global offset, plus per-subject offsets around it, plus the scatter of frames around their subject's offset. The scatter splits again into a linear map shared by all subjects and what is left. Commands: the `breakdown` above and `PYTHONPATH=. uv run --no-sync python data/_scratch/synthetic-baseline/scripts/shares.py runs/riteyes_synthetic` (`data/_scratch/synthetic-baseline/out/shares_synthetic_test.md`).

| both eyes, `label_ok`, test, 3 seeds | value |
| --- | --- |
| global offset, yaw and pitch | +0.53 ± 0.64°, -6.96 ± 3.81° |
| share of the mean squared residual: global, per subject, scatter | 15 ± 12%, 8 ± 6%, 76 ± 7% |
| share inside the scatter: shared linear map, what is left | 73 ± 5%, 4 ± 2% |
| frame p50: raw, minus global offset, minus subject offsets | 16.84 ± 0.34°, 15.62 ± 0.85°, 15.17 ± 0.60° |
| frame p50 after a shared map and subject offsets | 11.74 ± 1.87° |
| map: predicted yaw per labeled yaw, predicted pitch per labeled pitch | 0.27 ± 0.01, 0.03 ± 0.09 |
| within-subject correlation, yaw and pitch | 0.86 ± 0.02, 0.20 ± 0.39 |
| within-subject SD of the prediction against the label, yaw | 4.30° against 13.86° |
| the same, pitch | 3.35° against 13.76° |

- **The error is not mostly an offset.** Removing every subject's own offset leaves 15.17°, so offsets explain less than a quarter of the squared residual. The kickoff's guess, that axis and camera differences cause a fixed offset, holds only for that quarter. For comparison, in the supervised seed 0 the offsets carry 49% of the squared residual (RMS 1.66° global, 2.19° per subject, 2.83° scatter), and removing subject offsets cuts its frame p50 from 2.99° to 1.60°.
- **The model barely responds to the eye on VRGaze.** Its yaw moves 0.27° per degree of true yaw, and its pitch does not follow true pitch at all. The predictions spread over a third of the label range in yaw and a quarter in pitch, and the pitch spread is mostly noise. Most of the "scatter" is the true gaze range that the model does not see. That is why even a shared map leaves 11.7°: no linear map can recover a pitch that the prediction does not carry.
- **The yaw sign is right.** The yaw correlation is +0.86, so the VRGaze adapter and the RIT-Eyes adapter agree on the sign of yaw. This closes open question 3 of `reports/phase1/rit-eyes.md`.
- **The global pitch offset is not stable.** It is -6.96 ± 3.81° over seeds and -1° to -12° over subjects. A pitch output with no gaze signal settles at a level that each seed sets (inferred).
- **Each eye carries a yaw offset that the other cancels.** The left slot sits at +3.50 ± 0.89° and the right at -2.45 ± 0.46°, and the mean of both is +0.53°. The signs match angle kappa between an optical-axis label and a target label. The supervised seed 0 shows the same pattern, +2.07° and -1.91°, though it trained on target labels. So I cannot pin the offsets on the label axis (not checked further).
- **Each eye mixes yaw into pitch with the opposite sign.** Predicted pitch moves -0.19 per degree of yaw in the left slot and +0.21 in the right. In VRGaze a horizontal eye movement moves the pupil diagonally in the image, and the render-trained model reads part of it as vertical (inferred). The two signs cancel in the mean of both eyes.

Test-time turn of the VRGaze images, validation subjects, both eyes, `label_ok`, 3 seeds (`PYTHONPATH=. uv run --no-sync python data/_scratch/synthetic-baseline/scripts/rotate.py runs/riteyes_synthetic`, `data/_scratch/synthetic-baseline/out/rotate_synthetic.txt`):

| counter-clockwise turn | -45° | 0° | +30° | +45° | +60° |
| --- | ---: | ---: | ---: | ---: | ---: |
| frame p50 | 18.60 ± 0.20° | 17.17 ± 0.53° | 16.59 ± 0.34° | 16.54 ± 0.24° | 16.27 ± 0.28° |
| E50U50 | 18.85 ± 0.13° | 16.56 ± 0.10° | 15.56 ± 0.58° | 16.38 ± 0.57° | 17.05 ± 0.76° |

The turn that lines up the axes helps by 4%, not by the quarter I set as the bar, and the opposite turn hurts by 8%. The camera roll is a real but small part of the gap. The 0° row matches the `breakdown` of the same models on the same subjects, 17.12 ± 0.55°.

### Diagnostics on the 6 validation subjects (measured, 3 seeds each)

These runs report on id003, id022, id025, id037, id202, and id214, the validation side of `configs/vrgaze_supervised.toml`, never on test subjects. Each changes one key of the primary. The primary row is the primary models scored on the same subjects. Commands: `bash data/_scratch/synthetic-baseline/scripts/run_all.sh` ran the 12 trainings and the `breakdown` of each experiment (`data/_scratch/synthetic-baseline/out/breakdown_*_val.md`), and `PYTHONPATH=. uv run --no-sync python data/_scratch/synthetic-baseline/scripts/compare.py` collects them (`data/_scratch/synthetic-baseline/out/compare_val.md`). Both eyes, `label_ok`, 48,302 frames.

| config | expectation before the run | frame p50 | change | E50U50 | p50, subject offsets removed | pitch per labeled pitch | pitch r | verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| primary | | 17.12 ± 0.55° | | 16.52 ± 0.15° | 15.77 ± 0.48° | 0.01 ± 0.07 | 0.11 ± 0.30 | |
| `camera_below` | at most 10% lower, possibly within seed spread | 17.36 ± 0.19° | +1.4% | 17.20 ± 0.44° | 16.11 ± 0.19° | -0.03 ± 0.03 | -0.12 ± 0.12 | no gain, within seed spread |
| `no_glasses` | no change beyond seed spread | 17.19 ± 0.68° | +0.4% | 17.12 ± 0.56° | 16.24 ± 0.77° | 0.00 ± 0.04 | 0.02 ± 0.20 | as expected |
| `aug_none` | 5% to 20% higher | 17.38 ± 0.11° | +1.5% | 17.21 ± 0.34° | 15.98 ± 0.18° | 0.01 ± 0.02 | 0.04 ± 0.10 | smaller than expected, within seed spread |
| `aug_strong` | 10% to 25% lower | 16.68 ± 0.78° | -2.6% | 16.30 ± 0.25° | 14.98 ± 0.55° | 0.08 ± 0.03 | 0.25 ± 0.12 | far smaller than expected, within seed spread |

- Every change lands within one seed SD of the primary. The largest, strong augmentation, moves the frame p50 by 0.44° against a primary SD of 0.55°. On `static&label_ok` (709 frames) the five configs span 16.40° to 17.11°.
- No change gives the model a pitch signal. Strong augmentation raises the pitch gain from 0.01 to 0.08 and the pitch correlation from 0.11 to 0.25. That is the only movement in the right direction, and it is too small to matter.
- Each diagnostic learned the render task as well as the primary. The kept epochs scored 3.96° to 4.42° on the held-out heads.
- Run facts: `camera_below` trained on 26,474 renders and took 418 to 498 s per seed, `no_glasses` 20,093 renders and 323 to 330 s, `aug_none` 579 to 584 s, and `aug_strong` 619 to 623 s. Peak VRAM was 3.85 GiB in all 12 runs, so a step of fixed shape sets it, not the number of training frames (inferred).
- The evidence does not support any of the four as a fix. I did not change the primary after seeing them.

## Decisions

- **The eval cache opens only after training.** Training and the epoch choice then cannot read a VRGaze label, whatever the config says. The test above checks the behavior, so a later refactor that moves the open earlier and uses the labels fails it.
- **`metrics.json` keeps its shape when no `eval_cache` is set.** The supervised seeds 1 and 2 then write the same keys as seed 0. A cross-cache run adds `eval_dataset`, and `split.test` lists the subjects it reports on.
- **The epoch is chosen on 4 held-out S-General heads, 7, 12, 15, and 18, with `split_seed = 0` for every seed.** This matches the supervised baseline, where seeds vary the training and the validation side stays fixed. Head 3, with its shifted gaze range, trains.
- **60 epochs, batch 256 single-eye images, and otherwise the supervised recipe.** 256 eye images per step equal the supervised 128 pairs. 60 epochs are 9,360 steps and took 10 minutes per seed. The held-out-head curve was flat for the last 20 epochs, so more epochs would not change the kept model much (inferred from the logs).
- **All frames and weak augmentation in the primary.** The primary is the published set with the supervised recipe, so it differs from the supervised baseline only in its training data. The diagnostics test the filters and the augmentation, and I did not change the primary after seeing them.
- **Offsets are means of the yaw and pitch residual.** With means, the global, per-subject, and scatter terms add up exactly in mean square. A median would be more robust to blink frames but loses that sum.
- **I added the shared linear map to the breakdown.** Without it, three quarters of the error would read as frame-to-frame scatter. The map shows that this "scatter" is the true gaze range that the predictions do not follow. That is a systematic failure, not noise.
- **Each diagnostic has 3 seeds and reports only on the 6 validation subjects through `eval_subjects`.** No test number exists for any diagnostic.
- **The strong augmentation is set from the measured gaps in `reports/phase1/rit-eyes.md` and not tuned.** The values are gamma 0.5 to 2.0, scale 0.8 to 1.25, shift up to 10% of the side, blur sigma up to 1.5 px, and noise sigma up to 0.05.
- **The test-time turn is a scratch script, not a harness option.** It is a one-off question about this model and this camera.

## Open questions

- **The final yardstick needs baseline seeds 1 and 2.** With seed 0 alone the gap is 13.85° in frame p50 and 15.08° in E50U50 on the same 58,295 `label_ok` test frames. When the three seeds finish, run `uv run --no-sync python -m near_gaze.evaluate summary runs/vrgaze_supervised` and `uv run --no-sync python -m near_gaze.evaluate breakdown runs/vrgaze_supervised` to get the gap and the per-eye and offset rows in the same format.
- **Model selection without real labels does not track the real error.** The held-out S-General heads reach 4° at every kept epoch while VRGaze stays at 17°, and the strong-augmentation run kept epoch 12. Phase 3 needs a label-free selection signal on real images. One candidate is the angle between the left-eye and right-eye predictions on unlabeled VRGaze pairs (not checked).
- **One head is untested.** The Swirski renderer has one head, and S-General's in-domain error rests on 20 training heads. Training on 1, 2, 5, and 20 S-General heads and testing on the same 4 held-out heads would put a number on that cost. Each run takes a few minutes on the GPU. The harness draws the training heads with `val_subjects` and cannot yet name them, so the runs need a small config change (not run).
- **The per-eye yaw offsets of opposite sign** match angle kappa in sign, but the supervised seed 0 has them too. Their cause is open.
- **Peak VRAM** is 3.85 GiB over a whole run. I did not check whether training or the test pass sets it. Either way it leaves more than 7 GiB free next to the 4.5 GB desktop.
- **Contract.** I needed no change to `near_gaze/cache.py` or `near_gaze/gaze.py`, and no new package.
- **Disk.** The five `runs/riteyes_*` folders hold 15 runs of 43 MB each. `data/_scratch/synthetic-baseline/` holds 459 MB, most of it toy caches under `identity/` and `leak/`, which can be deleted.

## Recommendation

Do not start the adaptation phase from the pre-rendered S-General set. The project needs renders that match the VRGaze camera. Before the operator commits to the one-head Swirski renderer, two small checks should show whether one matched head is enough.

- **S-General gives no usable start on VRGaze.** Trained on it alone, `GazeNet` reaches 16.84 ± 0.34° frame p50 on the test subjects. Ignoring the image gives 18.63°, and the supervised seed 0 gives 2.99°. By the rule I wrote before the runs, this is the third case: after a shared map and per-subject offsets the error is still 11.74°, far above twice the supervised value.
- **The error is not an offset that adaptation or calibration could remove.** Offsets carry less than a quarter of the squared error. The model follows a quarter of the true yaw and none of the true pitch. Self-distillation on unlabeled VRGaze images refines what the synthetic teacher already predicts, and this teacher predicts no pitch to refine (inferred).
- **Nothing inside S-General moves the number.** Camera-below frames, no glasses, no augmentation, and strong augmentation all land within one seed SD of the primary, 3 seeds each. Turning the images to line up the camera roll helps 4%. The model learns the render task to 4° on unseen heads, so the gap is the view and the image, not the model (inferred). No S-General frame shows the VRGaze view, which looks from steeply below at an off-centre eye in infrared with a ring of 10 glints and black corners (inferred from images, `data/_scratch/synthetic-baseline/look.png` and `reports/phase1/rit-eyes.md`).
- **What this slice could not test is a matched render.** The Swirski eyemodel renderer is the only commercially clean option, and it has one head. Two checks would tell the operator whether that is enough, and neither needs a large rendering job:
  1. The head-count curve on S-General under Open questions. If 1 head gives much more than 4° on unseen heads, a one-head render set will carry that cost on VRGaze too.
  2. A pilot of a few thousand Swirski renders with the VRGaze camera pose, infrared lighting, and a 10-LED glint ring, trained with a `configs/riteyes_*`-style config and scored on the 6 validation subjects. If it does not clearly beat 17°, one matched head is not enough, and the operator would need a renderer with more heads under a license the operator accepts.

