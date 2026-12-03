# Phase 3 slice: teacher-adaptation

Goal: answer the project question that Phase 3 owns. Does the DistillGaze recipe work on one 16 GB GPU with synthetic data the public can get, and what error does it reach? The recipe adapts a pretrained backbone with labels from synthetic images only, plus self-distillation on real images whose labels it never reads. I ran it with DINOv2 on VRGaze. The labeled synthetic set is the 4,000 one-head Swirski renders through the estimated VRGaze camera.

VRGaze and RIT-Eyes have no license. Every number below is research evaluation only.

Result, measured on the 7 VRGaze test subjects, both eyes, `label_ok`, frame p50, mean ± sample SD over 3 seeds, ViT-S/14. The probe is deterministic and has one run.

| condition | uncalibrated | 9-frame affine calibration per subject |
| --- | ---: | ---: |
| (a) frozen DINOv2 and a ridge probe on renders | 14.83° | 14.21° |
| (b) DINOv2 fine-tuned on renders | 13.61 ± 0.48° | 5.48 ± 0.44° |
| (c) self-distillation on unlabeled VRGaze frames, plus the renders' labels | 15.41 ± 1.38° | 3.56 ± 0.77° |
| (c) with the paper's per-eye pseudo-labels | 16.04 ± 2.71° | 4.38 ± 0.90° |
| supervised reference: DINOv2 fine-tuned on VRGaze labels | 2.56 ± 0.12° | 1.53 ± 0.01° |

For scale: straight ahead scores 18.63°, the supervised ResNet-18 2.84 ± 0.13°, and the S-General ResNet-18 16.84 ± 0.34°.

- **The recipe fits on one 16 GB card.** ViT-S (c) peaks at 6.51 GiB with 256 images per step in 2 passes. ViT-B (c) peaks at 5.04 GiB in 8 passes per step and trains in 40 min on the free card.
- **(c) fails the success test of `research.md` section 6.** Uncalibrated, every (c) seed is at or above every (b) seed: 14.15°, 15.20°, and 16.89° against 13.23°, 13.47°, and 14.15°. Validation shows the same order.
- **With 9 labeled frames per subject, (c) beats (b) on every seed:** 2.77°, 4.32°, and 3.61° against 5.24°, 5.98°, and 5.21°. Calibration is a separate condition. I added this comparison after seeing validation and before any test score.
- **Why.** Self-distillation makes the output follow the eye more tightly. The within-subject pitch correlation rises from 0.81 to 0.90 on test and from 0.53 to 0.81 on validation. It does not widen the output range, which stays at a third of the true range or less. With my binocular pseudo-label it narrows yaw from 0.41 to 0.29 of the true range. A global pitch offset near -8° stays. No term of the method carries the scale of gaze, so the one rendered head sets it. Nine labeled frames per user restore the scale, and then the tighter output wins.
- **My largest departure is not why (c) fails.** I gave both eyes the teacher's binocular prediction as the pseudo-label. With the paper's per-eye pseudo-labels, 3 seeds on test, (c) scores 16.04 ± 2.71° uncalibrated and 4.38 ± 0.90° calibrated. That is no better uncalibrated, worse calibrated, and twice the seed spread. Its seed 0 had suggested the opposite, which the next two seeds reversed.
- **The pretrained backbone does not fix the transfer.** Fine-tuned on the same renders, ViT-S scores 13.93 ± 0.30° on validation, and ResNet-18 from scratch scored 13.89 ± 0.25° in Phase 2. With real labels ViT-S beats ResNet-18 on test, 2.56 ± 0.12° against 2.84 ± 0.13°, after 0.4 of an epoch against 20.
- **ViT-B gives the same verdict, 3 seeds on test.** Uncalibrated, (c) scores 14.07 ± 1.48° and (b) 12.24 ± 0.12°, and every (c) seed is worse. Calibrated, (c) scores 3.12 ± 0.44° and (b) 4.58 ± 0.29°, and every (c) seed is better. ViT-B is 1.4° better than ViT-S on (b) and 0.4° better on calibrated (c). It is the better teacher backbone, and it fits in 5.04 GiB.

Recommendation (argued at the end): do not expect self-distillation on unlabeled frames to lower the uncalibrated error while one rendered head sets the output scale. Spend the next effort on renders with more heads through the fitted camera. If the product can take a few calibration points per user, use (c) on ViT-B as the Phase 4 teacher, because it is the best teacher here once calibrated. Pick seeds and settings by the spread of predictions on unlabeled real frames, which tracks the gain, not by held-out renders, which do not.

## What exists

| file | what it is |
| --- | --- |
| `near_gaze/teacher.py` | `TeacherNet`: a timm DINOv2 ViT with one input channel, a per-eye head on the class token and the mean patch token, and, for `distill`, a 3-layer projector. It takes the same call as `GazeNet`. `train` runs one of four methods, `probe`, `synft`, `distill`, or `supervised`, for a fixed number of steps and keeps the last step. Each run logs label-free diagnostics every 250 steps, records peak VRAM, wall clock, and the other jobs on the GPU, and ends by scoring the 6 validation subjects. `score --side test` scores the test subjects. `table` prints the scores and run facts over seeds. |
| `tests/test_teacher.py` | 7 tests. The leak test for every method, the mirrored-slot contract, and the ridge fit. |
| `configs/teacher_s_{probe,synft}_{pilot,sgeneral,both}.toml` | ViT-S probe and fine-tune on each synthetic source, for the source pilot. |
| `configs/teacher_s_distill_pilot.toml`, `configs/teacher_s_distill_pilot_pereye.toml` | ViT-S (c), with the binocular and with the per-eye pseudo-label. |
| `configs/teacher_s_supervised.toml` | The ViT-S supervised reference. |
| `configs/teacher_b_{probe,synft,distill}_pilot.toml`, `configs/teacher_b_supervised.toml` | The same for ViT-B. |

Run outputs are under `runs/teacher_*/seed<k>/`: `config.toml`, `log.jsonl`, `model.pt`, `metrics.json`, and per scored side `pred_<side>.npy` and `<side>.json`. Scripts, logs, hashes, and tables are under `data/_scratch/teacher-adaptation/`. DINOv2 weights came from the ungated `timm/vit_{small,base}_patch14_dinov2.lvd142m` repositories into the Hugging Face cache on `/data`.

## How to run it

Train one condition, one seed after another, then score the test subjects and print the tables:

```
for s in 0 1 2; do uv run --no-sync python -m near_gaze.teacher train --config configs/teacher_s_distill_pilot.toml --seed $s; done
uv run --no-sync python -m near_gaze.teacher score runs/teacher_s_distill_pilot/seed0 runs/teacher_s_distill_pilot/seed1 runs/teacher_s_distill_pilot/seed2 --side test
uv run --no-sync python -m near_gaze.teacher table runs/teacher_s_probe_pilot runs/teacher_s_synft_pilot runs/teacher_s_distill_pilot runs/teacher_s_supervised --side test
```

`--mask "static&label_ok"` prints the fixation frames, and `--which student` the (c) student. The calibrated condition, the per-seed table, the training curves, and the label-free spread come from scripts that read the saved predictions and logs:

```
PYTHONPATH=. uv run --no-sync python data/_scratch/teacher-adaptation/scripts/calibrate.py test runs/teacher_s_synft_pilot runs/teacher_s_distill_pilot
PYTHONPATH=. uv run --no-sync python data/_scratch/teacher-adaptation/scripts/per_seed.py test runs/teacher_s_synft_pilot runs/teacher_s_distill_pilot
uv run --no-sync python -I data/_scratch/teacher-adaptation/scripts/curves.py runs/teacher_s_distill_pilot/seed0
uv run --no-sync python -I data/_scratch/teacher-adaptation/scripts/spread.py runs/teacher_s_*/seed[0-9]
```

`bash data/_scratch/teacher-adaptation/scripts/collect.sh test` prints every test table of this report. `data/_scratch/teacher-adaptation/scripts/queue.sh` ran the jobs one after another, and its log is `out/queue.log`. Set `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` when the GPU is shared, as the queue does. A ViT-S (b) run takes 11 min and a (c) run 27 min on a GPU shared with one ResNet-18 training, and half that alone.

## What I verified

The dated subsections below were written at the times they name, on 2026-12-03 KST. Since then only their heading levels changed. Results follow them.

### Run plan and expectations, written at 01:30 before the first training run

#### What I knew at 01:30

- Synthetic-only ResNet-18 on the 6 validation subjects, both eyes, `label_ok`, frame p50: 17.12 ± 0.55° from S-General, 13.89 ± 0.25° from the pilot renders. Straight ahead: 18.56°. The supervised ResNet-18 seed 0 kept an epoch at 4.44° on the same frames. Test subjects: supervised 2.84 ± 0.13°, S-General 16.84 ± 0.34°, straight ahead 18.63°.
- The pilot model follows 0.36 of the yaw range and 0.23 of the pitch range, with within-subject correlations 0.88 and 0.71.
- Raw step costs on the shared GPU, measured at 01:16 with another worker's ResNet-18 training at 98% utilization (`data/_scratch/teacher-adaptation/out/bench_shared.txt`): ViT-S/14 at 224 px trains 523 images/s at 128 images per step and peaks at 6.25 GiB; 256 images per step ran out of memory. A no-grad pass runs 1,708 images/s. ViT-B/14 trains 191 images/s at 64 images per step (7.27 GiB) and runs 690 images/s without gradients. About 8.5 GB of the 16 GB card was free.
- No ViT had been trained or scored on any VRGaze image.

#### Rules fixed now

- **Selection.** Every condition trains a fixed 3,000 steps and keeps the last step. No real label picks a model, an epoch, or a ridge strength. The probe picks its ridge strength on held-out renders, which carry synthetic labels only.
- **Label-free conditions read no real label.** (a), (b), and (c) never read `gaze.npy` of the VRGaze cache or any mask derived from it before scoring. `tests/test_teacher.py` enforces it.
- **Real images for (c)** are every frame of the 55 training subjects. No mask, because `label_ok` and `static` come from the labels.
- **Reported model of (c)** is the EMA teacher, the network the paper names f_t and distills from. The student is scored on validation for information only.
- **Source choice.** (a) and (b) each take the source with the lowest validation frame p50 at seed 0. Within 0.5° I take the pilot, the matched camera. (c) takes the source of (b), because its synthetic term is (b)'s loss, and one distill run per source costs about 35 min that the budget does not have.
- **Test.** I score the 7 test subjects only for configurations named in a later dated paragraph, with 3 seeds each. (a) is deterministic, so one run.
- **Success test, `research.md` section 6.** (c) beats (b) when, on the test subjects, every (c) seed has a lower frame p50 than every (b) seed. A lower mean with overlapping seeds is "not consistent".

#### Run plan with estimated GPU time (shared GPU, from the raw step costs above)

| stage | runs | estimate |
| --- | --- | ---: |
| smoke: 60 steps of `synft` and `distill` to measure the real step | 2 | 5 min |
| source pilot, ViT-S, seed 0, validation: (a) and (b) on pilot, S-General, and both | 3 probes, 3 fine-tunes | 45 min |
| ViT-S (b) seeds 1 and 2 | 2 | 27 min |
| ViT-S (c), 3 seeds, 128 synthetic and 128 real images per step | 3 | 100 min |
| ViT-S supervised reference, 3 seeds | 3 | 40 min |
| test scoring of the fixed configurations | 10 | 12 min |
| ViT-B (a), (b), (c), seed 0, validation | 3 | 140 min |
| total | | about 6.2 h |

That leaves about 3.8 h of the 10 h for failures, ViT-B seeds 1 and 2, and a GPU that stays shared. A (b) step is 128 synthetic images through the student. A (c) step adds 64 real pairs (128 eye images) through the student, and all 256 images through the EMA teacher without gradients, so it costs about 2.6 times a (b) step. Both use 2 micro-batches of gradient accumulation, because 256 images per pass ran out of memory with the other jobs on the card.

#### Expectations

| condition, ViT-S, validation, frame p50 | expectation | reason |
| --- | --- | --- |
| (a) probe | 15° to 19°, gains below 0.3 | DINOv3 probes lose to a small synthetic model in the paper (5.47° against 3.48°, calibrated). Frozen web features of an IR eye seen from below carry little gaze, and the probe fits render features |
| (b) fine-tune, pilot | 11° to 15° | the pretrained prior may help a little, but the pilot ResNet showed one head, not the model, limits transfer |
| (b) fine-tune, S-General | 15° to 17.5° | the camera view is wrong, as for the ResNet |
| (b) fine-tune, both | between the two | S-General adds heads, the pilot adds the view |
| (c) distill | 0° to 2° below (b), gains up a little | pseudo-labels repeat the teacher's compressed output, so most of any gain must come from the feature alignment on real images. I give (c) beating (b) on every seed about a 40% chance |
| supervised reference | 4° to 5.5° | 0.4 of an epoch of real labels from a pretrained ViT; the ResNet baseline kept 4.44° on these frames after many epochs |

- The held-out render error falls below 2° for every fine-tune. If it does not, the run is undertrained and the 3,000 steps are too few.
- The label-free spread of the predictions on real training-subject frames (logged every 250 steps) tracks the gains on validation: a run with a wider spread has larger gains.

### Source decision and the configurations fixed for test, written at 02:17

Seed 0, validation subjects, both eyes, `label_ok`, frame p50: probe 15.03° (pilot), 19.46° (S-General), 15.09° (both); fine-tune 13.68° (pilot), 16.48° (S-General), 13.36° (both). By the rule above, (a) and (b) take the pilot renders: S-General is worse for both, and "both" is within 0.5° of the pilot (0.06° and 0.32°). (c) takes the pilot renders with (b).

These configurations, and only these, go to the 7 test subjects, each with 3 seeds and the last step: `configs/teacher_s_probe_pilot.toml` (deterministic, one run), `configs/teacher_s_synft_pilot.toml`, `configs/teacher_s_distill_pilot.toml` (the EMA teacher), and `configs/teacher_s_supervised.toml`. SHA-256 of the four files and of `near_gaze/teacher.py` at 02:17: `data/_scratch/teacher-adaptation/configs_fixed_0217.sha256`. `teacher_s_distill_pilot` differs from `teacher_s_synft_pilot` only in `method`, `real_batch`, and `ema_every`, so with the same seed both see the same synthetic batches in the same order.

### A calibrated condition, added at 02:47 before any test score

What I had seen: seed 0 of (c) on validation. Its raw frame p50 is 14.12° against 13.68° for (b), but its within-subject pitch correlation is 0.91 against 0.56, and a shared map with subject offsets fitted on the scored frames leaves 3.70° against 8.20°. The paper reports every number after a per-subject calibration on 9 frames (arXiv 2604.02509, sections 4.3 and 5.1), and `research.md` section 5 wants calibration as its own condition.

So every configuration fixed at 02:17 is also scored with a few-frame calibration, by `data/_scratch/teacher-adaptation/scripts/calibrate.py` (SHA-256 in `data/_scratch/teacher-adaptation/calibrate_fixed.sha256`). Per subject, 9 random `label_ok` frames calibrate and the subject's other `label_ok` frames score, averaged over 20 draws. `offset` corrects yaw and pitch by the mean residual of the 9 frames. `affine` fits a 2x3 map from predicted to labeled yaw and pitch on the 9 frames. The calibration reads labels of the scored subject, so these rows are never mixed with the label-free ones. The success test is run twice, uncalibrated as written at 01:30, and with `affine`, by the same every-seed rule. The calibrated test is a second question added after seeing validation, and I report it as that.

### ViT-B and one ablation, fixed at 04:16 before any ViT-B run and before reading a test score

What I had seen: all ViT-S validation results. On validation, 3 seeds each, (c) is worse than (b) uncalibrated (15.24 ± 1.10° against 13.93 ± 0.30°) and better with the 9-frame `affine` calibration (5.74 ± 1.10° against 8.10 ± 0.17°). The test scoring of the 02:17 configurations was running and I had read none of it. The other worker had left the GPU.

- **ViT-B goes to test**, 3 seeds each and the same rules: `configs/teacher_b_probe_pilot.toml` (deterministic), `configs/teacher_b_synft_pilot.toml`, and `configs/teacher_b_distill_pilot.toml`. Each differs from its ViT-S config only in the backbone and in `accumulate` (4 and 8), which keeps 128 and 256 images per step in smaller passes so that a returning job cannot run the card out of memory. Order: probe, (b) seed 0, (c) seed 0, then seeds 1 and 2. If the GPU budget runs out, ViT-B stays on validation and has no test row.
- **ViT-B supervised reference**, `configs/teacher_b_supervised.toml`, seed 0, validation only, after the rest.
- **Ablation of my main departure**, `configs/teacher_s_distill_pilot_pereye.toml`, seed 0, validation only. (c) gives each eye the teacher's binocular prediction as its pseudo-label. The paper gives each eye the teacher's prediction for that eye. The ablation asks whether the gain in correlation comes from the paper's method or from my binocular target. `near_gaze/teacher.py` gained the `pseudo` key for it. With the key absent the code path is the one hashed at 02:17: `data/_scratch/teacher-adaptation/scripts/identity.py` rebuilds the 02:17 file from today's, matches its hash, and trains the toy distill run to the same weights with both (`out/identity.txt`).
- SHA-256 of these five configs and of `near_gaze/teacher.py`: `data/_scratch/teacher-adaptation/configs_fixed_0416.sha256`.

### The paper's per-eye pseudo-labels go to test too, fixed at 04:37

What I had seen: the ablation's seed 0 on validation, and the test scores of the 02:17 configurations. With the paper's per-eye pseudo-labels, seed 0 scores 13.86° uncalibrated and 5.47° with the `affine` calibration, against 14.12° and 4.59° for the binocular (c) of the same seed, and its pitch correlation is 0.80. So the rise in correlation is the paper's method, and my binocular target costs raw error. `configs/teacher_s_distill_pilot_pereye.toml` is the closer replication, so it gets seeds 1 and 2 after the ViT-B queue and goes to test with 3 seeds by the same rules. The config and `near_gaze/teacher.py` are unchanged since 04:16 (`data/_scratch/teacher-adaptation/configs_fixed_0437.sha256`). The 02:17 (c) stays the primary (c) of the success test, because it was fixed first.

### No real label reaches a label-free model (measured)

`tests/test_teacher.py::test_real_labels_reach_only_the_supervised_model` trains every method twice on toy caches. The two real caches hold the same images, but every label, the `label_ok` mask, and the `static` mask differ. For `probe`, `synft`, `distill`, and `distill` with `pseudo = "per_eye"`, the test asserts the same weights in every tensor and the same log at every step, timing aside. It also asserts that the validation scores differ, which shows that scoring reads the labels and training does not. For `supervised` it asserts that the weights differ, so the test can see a model that uses labels.

I broke `near_gaze/teacher.py` three ways in memory, one run each (`PYTHONPATH=. uv run --no-sync python data/_scratch/teacher-adaptation/scripts/leak_sabotage.py`, output `out/leak_sabotage.txt`):

| sabotage | test result |
| --- | --- |
| distill takes the real labels as its pseudo-labels | fails for `distill` |
| distill draws its real frames through the `label_ok` mask | fails for `distill` |
| the label-free diagnostics read `label_ok` frames | fails for `probe`, `synft`, and `distill` |

The first version of the test passed for a wrong reason. Every method's run had the same name, so `train` skipped the second method as finished and compared the first method's weights with themselves. Each toy run now has its own name. `uv run --no-sync pytest -q` passed all 94 tests of the repo in 137 s at 08:35, with the GPU idle.

### Main result, ViT-S, test subjects (measured)

Command: `bash data/_scratch/teacher-adaptation/scripts/collect.sh test`, output `data/_scratch/teacher-adaptation/out/tables_test.md`. Both eyes, `label_ok`, 58,295 pairs of 7 subjects. Mean ± sample SD over 3 seeds. The probe is deterministic and has one run. Every model is the last step of a fixed schedule.

| condition | frame p50 | frame p95 | E50U50 | E90U90 | subject medians, seed 0 |
| --- | ---: | ---: | ---: | ---: | --- |
| (a) probe | 14.83° | 28.43° | 15.53° | 31.79° | 12.7° to 21.9° |
| (b) fine-tune | 13.61 ± 0.48° | 25.90 ± 0.82° | 14.07 ± 0.67° | 27.64 ± 0.87° | 11.2° to 15.9° |
| (c) self-distillation | 15.41 ± 1.38° | 27.02 ± 1.93° | 15.70 ± 1.45° | 27.04 ± 1.60° | 12.6° to 16.8° |
| (c) with per-eye pseudo-labels | 16.04 ± 2.71° | 27.91 ± 4.14° | 16.32 ± 2.49° | 28.19 ± 4.02° | 12.6° to 16.1° |
| supervised reference | 2.56 ± 0.12° | 5.13 ± 0.12° | 2.66 ± 0.28° | 5.57 ± 0.03° | 1.9° to 4.0° |

On `static&label_ok`, 987 fixation pairs, the probe scores 15.82°, (b) 13.22 ± 0.26°, (c) 15.72 ± 1.42°, the per-eye variant 15.93 ± 2.49°, and the supervised reference 2.76 ± 0.11°.

Per seed, test, frame p50 (`data/_scratch/teacher-adaptation/scripts/per_seed.py`, output `out/per_seed_s.md`):

| seed | (b) uncalibrated | (c) uncalibrated | (b) affine | (c) affine |
| --- | ---: | ---: | ---: | ---: |
| 0 | 13.23° | 14.15° | 5.24° | 2.77° |
| 1 | 13.47° | 15.20° | 5.98° | 4.32° |
| 2 | 14.15° | 16.89° | 5.21° | 3.61° |

- **Uncalibrated, the success test is not met.** The rule written at 01:30 needs every (c) seed below every (b) seed. The best (c) seed ties the worst (b) seed at 14.15°, and the (c) mean is 1.8° worse. Validation agrees, 15.24 ± 1.10° against 13.93 ± 0.30°.
- **With the 9-frame affine calibration, the success test is met.** Every (c) seed is below every (b) seed, 4.32° at worst against 5.21° at best. Validation agrees, 5.74 ± 1.10° against 8.10 ± 0.17°, and every (c) seed is below every (b) seed there too. This second test was added after seeing validation, as the 02:47 paragraph says.
- **(c) varies more across seeds** than (b), 1.38° SD against 0.48° uncalibrated. Its seeds differ mostly in output scale. Their yaw gains on validation are 0.34, 0.29, and 0.23, in the order of their errors.
- **The reported (c) model is the EMA teacher.** Its student scores the same on validation, 15.24 ± 1.11° (`--which student`), because by the last step the EMA momentum is 0.99 and the learning rate is 1% of its peak.

### Calibrated condition (measured; it reads labels of the scored subjects)

`PYTHONPATH=. uv run --no-sync python data/_scratch/teacher-adaptation/scripts/calibrate.py test runs/teacher_s_probe_pilot runs/teacher_s_synft_pilot runs/teacher_s_distill_pilot runs/teacher_s_supervised`. Per subject, 9 random `label_ok` frames calibrate and the rest score, mean over 20 draws.

| test, frame p50 | none | offset, 2 numbers per subject | affine, 6 numbers per subject |
| --- | ---: | ---: | ---: |
| (a) probe | 14.83° | 14.52° | 14.21° |
| (b) fine-tune | 13.61 ± 0.48° | 11.79 ± 0.27° | 5.48 ± 0.44° |
| (c) self-distillation | 15.41 ± 1.38° | 13.58 ± 0.84° | 3.56 ± 0.77° |
| supervised reference | 2.56 ± 0.12° | 1.56 ± 0.06° | 1.53 ± 0.01° |

An offset alone barely helps the synthetic models, because most of their error is a range that is too small, not an offset. The affine map rescales the range and takes (c) to 3.56°. For the supervised model, whose range is right, 9 frames of offset already give 1.56°.

### Breakdown: range, correlation, and offsets (measured; correction columns are diagnostics fitted on the scored frames)

`evaluate breakdown` builds a `GazeNet`, so it cannot read these models. `teacher score` writes the same breakdown per seed into `<side>.json`, and `teacher table` prints it (`out/tables_test.md`, `out/tables_val.md`). Gains are the diagonal of the shared map from labeled to predicted yaw and pitch within subjects. The offset share is the global and per-subject offsets' part of the mean squared yaw/pitch residual.

| test, both eyes | yaw gain | pitch gain | r yaw | r pitch | global offset yaw, pitch | offset share | p50, subject offsets removed | p50, map and offsets removed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| (a) probe | 0.31 | 0.17 | 0.73 | 0.55 | -0.3°, -3.1° | 14% | 14.03° | 12.39° |
| (b) fine-tune | 0.41 ± 0.01 | 0.28 ± 0.04 | 0.97 ± 0.01 | 0.81 ± 0.02 | +0.7°, -7.5° | 28 ± 5% | 11.55 ± 0.25° | 4.88 ± 0.38° |
| (c) self-distillation | 0.29 ± 0.06 | 0.23 ± 0.04 | 0.98 ± 0.00 | 0.90 ± 0.05 | +0.4°, -8.7° | 26 ± 5% | 13.41 ± 0.84° | 3.57 ± 0.80° |
| supervised reference | 0.94 ± 0.01 | 0.97 ± 0.01 | 0.99 ± 0.00 | 0.99 ± 0.00 | +0.1°, +0.3° | 41 ± 1% | 1.44 ± 0.06° | 1.36 ± 0.01° |

| validation, both eyes | yaw gain | pitch gain | r yaw | r pitch | p50, map and offsets removed | RMS of per-subject offsets |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Phase 2 pilot ResNet-18 | 0.36 ± 0.02 | 0.23 ± 0.02 | 0.88 ± 0.01 | 0.71 ± 0.02 | 7.29 ± 0.29° | 5.3° |
| (a) probe | 0.30 | 0.10 | 0.65 | 0.28 | 14.32° | 4.1° |
| (b) fine-tune | 0.40 ± 0.01 | 0.18 ± 0.03 | 0.94 ± 0.01 | 0.53 ± 0.04 | 8.62 ± 0.61° | 3.9° |
| (c) self-distillation | 0.29 ± 0.06 | 0.18 ± 0.04 | 0.97 ± 0.00 | 0.81 ± 0.08 | 4.95 ± 1.13° | 1.7° |
| (c) with per-eye pseudo-labels | 0.32 ± 0.07 | 0.17 ± 0.05 | 0.96 ± 0.01 | 0.62 ± 0.16 | 7.12 ± 2.51° | 2.3° |
| supervised reference | 0.94 ± 0.00 | 0.93 ± 0.01 | 0.98 ± 0.00 | 0.97 ± 0.00 | 1.88 ± 0.00° | 2.5° |

- **Adaptation does not widen the range.** The pilot ResNet followed 0.36 of the yaw range and 0.23 of the pitch range. Fine-tuned DINOv2 follows 0.40 and 0.18 on validation, and (c) follows 0.29 and 0.18. On test the gains are 0.41 and 0.28 for (b), and 0.29 and 0.23 for (c). Self-distillation narrows yaw.
- **Self-distillation tightens the output.** Pitch correlation rises from 0.53 to 0.81 on validation and from 0.81 to 0.90 on test. Per-subject offsets shrink from 3.9° to 1.7° RMS on validation, and from 3.2° to 1.3° on test. After a shared map and subject offsets, (c) is at 3.57° on test against 4.88° for (b). What (c) gets wrong is mostly one map that all subjects share, plus a global pitch offset near -8°.
- **Offsets are about a quarter of the squared error** in (b) and (c), as in Phase 2. The global pitch offset grows from -7.5° in (b) to -8.7° in (c) on test, and its cause is still open.
- **The two eyes agree almost perfectly after (c).** On 512 unlabeled training-subject pairs, the median angle between the left-eye and right-eye predictions is 11.2° to 12.1° for (b) and 0.34° to 0.42° for (c). The supervised model sits at 0.91° to 0.97°. The binocular pseudo-label forces this. The per-eye variant leaves 4.0° to 8.7°.

### Why (c) shrinks the range (measured curves, inferred cause)

`uv run --no-sync python -I data/_scratch/teacher-adaptation/scripts/curves.py runs/teacher_s_distill_pilot/seed0` prints the label-free diagnostics logged every 250 steps.

| step | 250 | 750 | 1250 | 1750 | 2250 | 3000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| (c) seed 0, synthetic-label weight | 0.98 | 0.85 | 0.63 | 0.37 | 0.15 | 0 |
| (c) seed 0, within-subject yaw SD on real frames | 5.7° | 5.0° | 4.9° | 4.9° | 4.9° | 4.8° |
| (c) seed 2, the same | 4.0° | 3.4° | 3.3° | 3.3° | 3.3° | 3.3° |
| (b) seed 0, the same | 5.2° | 6.1° | 5.8° | 6.0° | 6.0° | 6.0° |
| (c) seed 0, self-distillation loss | 3.1e-3 | 5.3e-5 | 1.6e-5 | 6.0e-6 | 3.6e-6 | 2.4e-6 |
| (c) seed 0, pseudo-label loss | 0.26 | 0.041 | 0.023 | 0.015 | 0.011 | 0.009 |

- The spread on real frames falls in the first 750 steps, while the synthetic labels still carry 85% to 98% of the loss weight, and then holds. (b) keeps its spread. So the shrinkage comes from the real-image terms early, not from the synthetic labels fading late (inferred from the curves).
- The feature term collapses. The self-distillation loss falls by a factor of about 1,000, and the SD of the projector's output falls from 0.061 to 0.029. The paper says the synthetic labels prevent collapse. Here they keep the backbone useful, but not the projector, so from step 750 the pseudo-labels carry the real-image signal almost alone (inferred from the loss values; an ablation without the feature term was not run).
- A student that sees a strongly augmented image and must match a teacher that saw a weakly augmented one is rewarded for staying near the teacher's mean, so consistency training on images from another domain shrinks the output (inferred; it matches the curves but I did not isolate it). The per-eye variant shrinks a little less, 3.5° to 5.3° of yaw SD at the end against 3.3° to 4.8° for the binocular target.

### The paper's per-eye pseudo-labels (measured)

| validation, frame p50 | uncalibrated | affine calibration | r pitch | yaw gain | eye angle on real frames |
| --- | ---: | ---: | ---: | ---: | ---: |
| (b), 3 seeds | 13.93 ± 0.30° | 8.10 ± 0.17° | 0.53 | 0.40 | 11.6° |
| (c) binocular target, 3 seeds | 15.24 ± 1.10° | 5.74 ± 1.10° | 0.81 | 0.29 | 0.37° |
| (c) per-eye target, 3 seeds | 15.56 ± 2.08° | 7.08 ± 1.51° | 0.62 | 0.32 | 4.0° to 8.7° |

Commands: the `teacher table` and `per_seed.py` lines under How to run it, on `runs/teacher_s_distill_pilot_pereye`. Output `data/_scratch/teacher-adaptation/out/pereye.md`.

| test, frame p50 per seed | 0 | 1 | 2 |
| --- | ---: | ---: | ---: |
| (b), uncalibrated | 13.23° | 13.47° | 14.15° |
| (c) binocular target, uncalibrated | 14.15° | 15.20° | 16.89° |
| (c) per-eye target, uncalibrated | 14.34° | 14.62° | 19.17° |
| (b), affine | 5.24° | 5.98° | 5.21° |
| (c) binocular target, affine | 2.77° | 4.32° | 3.61° |
| (c) per-eye target, affine | 3.39° | 5.14° | 4.61° |

- **The paper's target fails the uncalibrated test as well.** Every per-eye seed is above every (b) seed on test, 14.34° at best against 14.15° at worst.
- **Calibrated, it beats (b) on test by a hair and not on validation.** Its worst test seed, 5.14°, is just below the best (b) seed, 5.21°. On validation its seed 1 scores 8.48° against 8.00° for the best (b) seed.
- **Its gain in correlation is smaller and depends on the seed.** Validation pitch correlation is 0.80, 0.50, and 0.55 for its three seeds, against 0.53 ± 0.04 for (b) and 0.91, 0.77, and 0.76 for the binocular target.
- **Seed 2 shows the failure mode in full.** Its global pitch offset is -14.7° on test and its yaw gain 0.23, so it scores 19.17°. The binocular target's worst seed has -10.2° and 0.23.
- **What the 04:37 paragraph got wrong.** From seed 0 alone I wrote that the correlation gain is the paper's method and that my binocular target costs raw error. Over 3 seeds the paper's target gives a weaker and less reliable correlation gain, and neither target lowers the raw error. The binocular target makes the gain reliable. The rule in that paragraph kept the binocular (c) as the primary (c), so no decision rested on the one-seed reading.

### Source pilot, seed 0, validation (measured)

| source | probe frame p50 | fine-tune frame p50 | fine-tune pitch gain, r pitch | held-out renders, fine-tune |
| --- | ---: | ---: | ---: | ---: |
| pilot renders, 3,200 frames of one head | 15.03° | 13.68° | 0.18, 0.56 | 0.42° |
| S-General, 40,000 frames of 20 heads | 19.46° | 16.48° | 0.05, 0.25 | 4.32° |
| both, half of each step from each | 15.09° | 13.36° | 0.21, 0.66 | 0.49° and 4.38° |

The matched view matters more than the 20 heads of the wrong view, as in Phase 2. Mixing in S-General moved the fine-tune by 0.3°, within the 0.5° rule, so the pilot renders went forward. The S-General probe and fine-tune ended with a global pitch offset of -15° and -12°.

### ViT-B (measured)

Test subjects, both eyes, `label_ok`, 3 seeds, the configurations fixed at 04:16 (`out/tables_test_b.md`, `out/per_seed_b.md`). The GPU was free for every ViT-B run.

| ViT-B, test | frame p50 | E50U50 | affine calibration | yaw gain | pitch gain | r pitch | p50, map and offsets removed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| (a) probe | 13.75° | 14.30° | 12.49° | 0.56 | 0.11 | 0.37 | 12.36° |
| (b) fine-tune | 12.24 ± 0.12° | 12.49 ± 0.64° | 4.58 ± 0.29° | 0.45 ± 0.01 | 0.32 ± 0.02 | 0.86 ± 0.01 | 4.00 ± 0.24° |
| (c) self-distillation | 14.07 ± 1.48° | 14.45 ± 1.12° | 3.12 ± 0.44° | 0.32 ± 0.08 | 0.26 ± 0.01 | 0.94 ± 0.02 | 3.14 ± 0.50° |

| ViT-B seed, test | (b) uncalibrated | (c) uncalibrated | (b) affine | (c) affine |
| --- | ---: | ---: | ---: | ---: |
| 0 | 12.28° | 13.72° | 4.74° | 2.81° |
| 1 | 12.11° | 12.79° | 4.24° | 2.92° |
| 2 | 12.34° | 15.70° | 4.75° | 3.62° |

- **Same verdict as ViT-S.** Uncalibrated, every (c) seed is above every (b) seed, 12.79° at best against 12.34° at worst, so the success test fails. With the affine calibration every (c) seed is below every (b) seed, 3.62° at worst against 4.24° at best. Validation agrees on both: 14.18 ± 1.40° against 12.66 ± 0.45° uncalibrated, and 5.10 ± 0.73° against 6.69 ± 0.20° calibrated.
- **ViT-B is the better backbone for every label-free condition.** Its (b) is 1.4° below ViT-S on test and has a seed SD of 0.12°. Its calibrated (c) is 0.4° below ViT-S. It still follows under half of the true range.
- **With real labels the two backbones tie.** The ViT-B supervised reference, seed 0, scores 4.47° on validation against 4.53 ± 0.01° for ViT-S. It has no test row, as fixed at 04:16.
- **Cost.** ViT-B (b) takes 14.7 min at 445 images/s and peaks at 4.46 GiB in 4 passes per step. ViT-B (c) takes 39.6 min at 329 images/s and peaks at 5.04 GiB in 8 passes per step.

### The label-free spread tracks the gain (measured)

`uv run --no-sync python -I data/_scratch/teacher-adaptation/scripts/spread.py runs/teacher_[sb]_*/seed[0-9]`, output `out/spread_all.md`. The spread is the within-subject SD of the predicted yaw on 512 unlabeled training-subject pairs, at the last step.

- Over all 21 label-free runs, both backbones, the spread correlates with the validation yaw gain at r = 0.93.
- Over the 15 fine-tunes and distills on the pilot renders, it correlates with the frame p50 at r = -0.86 on validation and r = -0.84 on test.
- It ranks the seeds of every (c) family in the order of their errors, on validation and on test. ViT-S binocular: 4.83°, 4.16°, and 3.31° of spread for 14.15°, 15.20°, and 16.89° on test. ViT-S per-eye: 5.26°, 5.05°, and 3.52° for 14.34°, 14.62°, and 19.17°. ViT-B: 5.74°, 3.90°, and 3.82° for 12.79°, 13.72°, and 15.70°.
- The held-out render error does not do this. It is 0.37° to 0.48° for all 15 runs, whose validation errors span 12.24° to 17.89°.
- The pitch spread does not track the pitch gain (r = 0.17), because the probes' pitch output is mostly noise.

This repeats Phase 2's finding that renders cannot pick a model, and it gives a label-free signal that can rank seeds. It would not have changed the success test. The (c) seed with the widest spread scores 14.15° on test, tied with the worst (b) seed. I did not use it to pick anything here.

### Run facts (measured)

`uv run --no-sync python -I data/_scratch/teacher-adaptation/scripts/facts.py runs/teacher_*/seed[0-9]`, output `out/facts.md`. Peak VRAM is `torch.cuda.max_memory_allocated` over training, before scoring. The wall clock is training to the last step, without the scoring pass that follows (about 1 min for ViT-S). "Shared" counts the logged intervals in which `nvidia-smi` listed another worker's compute process.

| run | steps | images per step | passes per step | peak VRAM GiB | training wall clock min | student images/s | logged intervals with another GPU job |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| teacher_b_distill_pilot/seed0 | 3000 | 256 | 8 | 5.04 | 39.5 | 329 | 0 of 14 |
| teacher_b_distill_pilot/seed1 | 3000 | 256 | 8 | 5.04 | 39.5 | 329 | 0 of 14 |
| teacher_b_distill_pilot/seed2 | 3000 | 256 | 8 | 5.04 | 39.7 | 327 | 0 of 14 |
| teacher_b_probe_pilot/seed0 | 0 | 0 |  | 2.10 | 0.2 | 0 | 0 of 3 |
| teacher_b_supervised/seed0 | 3000 | 128 | 4 | 4.46 | 25.6 | 253 | 8 of 14 |
| teacher_b_synft_pilot/seed0 | 3000 | 128 | 4 | 4.46 | 14.7 | 445 | 0 of 14 |
| teacher_b_synft_pilot/seed1 | 3000 | 128 | 4 | 4.46 | 14.7 | 445 | 0 of 14 |
| teacher_b_synft_pilot/seed2 | 3000 | 128 | 4 | 4.46 | 14.7 | 445 | 0 of 14 |
| teacher_s_distill_pilot_pereye/seed0 | 3000 | 256 | 2 | 6.51 | 14.1 | 927 | 0 of 14 |
| teacher_s_distill_pilot_pereye/seed1 | 3000 | 256 | 2 | 6.51 | 14.1 | 928 | 0 of 14 |
| teacher_s_distill_pilot_pereye/seed2 | 3000 | 256 | 2 | 6.51 | 14.0 | 928 | 0 of 14 |
| teacher_s_distill_pilot/seed0 | 3000 | 256 | 2 | 6.51 | 28.0 | 465 | 13 of 14 |
| teacher_s_distill_pilot/seed1 | 3000 | 256 | 2 | 6.51 | 26.4 | 493 | 13 of 14 |
| teacher_s_distill_pilot/seed2 | 3000 | 256 | 2 | 6.51 | 14.1 | 925 | 5 of 14 |
| teacher_s_probe_both/seed0 | 0 | 0 |  | 0.99 | 0.8 | 0 | 3 of 3 |
| teacher_s_probe_pilot/seed0 | 0 | 0 |  | 0.99 | 0.2 | 0 | 3 of 3 |
| teacher_s_probe_sgeneral/seed0 | 0 | 0 |  | 0.99 | 0.8 | 0 | 3 of 3 |
| teacher_s_supervised/seed0 | 3000 | 128 | 2 | 3.40 | 10.9 | 599 | 14 of 14 |
| teacher_s_supervised/seed1 | 3000 | 128 | 2 | 3.40 | 5.4 | 1198 | 0 of 14 |
| teacher_s_supervised/seed2 | 3000 | 128 | 2 | 3.40 | 5.4 | 1198 | 0 of 14 |
| teacher_s_synft_both/seed0 | 3000 | 128 | 2 | 3.40 | 11.9 | 596 | 14 of 14 |
| teacher_s_synft_pilot/seed0 | 3000 | 128 | 2 | 3.40 | 11.2 | 582 | 13 of 14 |
| teacher_s_synft_pilot/seed1 | 3000 | 128 | 2 | 3.40 | 10.9 | 604 | 14 of 14 |
| teacher_s_synft_pilot/seed2 | 3000 | 128 | 2 | 3.40 | 11.0 | 597 | 14 of 14 |
| teacher_s_synft_sgeneral/seed0 | 3000 | 128 | 2 | 3.40 | 11.8 | 596 | 14 of 14 |

The other job in the ViT-S rows was the head-count worker's ResNet-18 training, and once the full pytest run. In the `teacher_b_supervised` row it was my own ViT-B test scoring. Every ViT-B run of (a), (b), and (c) and every per-eye run had the card alone, apart from the desktop.

- **What limits the speed.** The GPU. Data wait is 0.06% to 0.5% of each interval, and `nvidia-smi` reads 93% to 99% utilization in every interval. The one-minute load average at the start of each run was 2.5 to 13.3 on 24 cores (`out/queue.log`), which a GPU-bound loop does not feel. On a free GPU ViT-S trains 1,198 images/s in 64-image passes. At about 6 GMAC per forward pass of 257 tokens, forward and backward come to about 43 TFLOP/s (inferred from the parameter count, not profiled). With the other worker's ResNet-18 on the card, the same step ran 582 to 604 images/s, half the speed.
- **Batch and accumulation.** Every ViT-S step takes 128 labeled images, plus 128 real eye images in (c), in 2 passes. 256 images in one ViT-S pass ran out of memory at 01:16 with 8.5 GB free. The paper's batch is 256 for 50,000 iterations. Mine is 128 labeled images for 3,000 steps, so the labeled images seen are 3% of the paper's.
- **GPU time.** The jobs sum to 7.39 h (`uv run --no-sync python -I data/_scratch/teacher-adaptation/scripts/gpu_time.py`, output `out/gpu_time.txt`), within the 10 h budget. The ViT-B test scoring overlapped the ViT-B supervised run by about 20 min, so the card was in use for about 7.2 h of wall clock, 01:16 to 08:32. The 01:30 plan estimated 6.2 h for less work. ViT-B seeds 1 and 2, the per-eye runs, and the ViT-B supervised run added the rest.

### Expectations against results

| expectation written at 01:30 | result on validation | verdict |
| --- | --- | --- |
| (a) 15° to 19°, gains below 0.3 | 15.03°, gains 0.30 and 0.10 | as expected |
| (b) pilot 11° to 15° | 13.93 ± 0.30°, no better than the ResNet's 13.89° | as expected |
| (b) S-General 15° to 17.5° | 16.48° | as expected |
| (b) both, between the two | 13.36°, slightly below the pilot | wrong |
| (c) 0° to 2° below (b), gains up a little | 1.3° above (b), yaw gain down from 0.40 to 0.29. Calibrated, 2.4° below | wrong uncalibrated |
| supervised 4° to 5.5° | 4.53 ± 0.01° | as expected |
| held-out renders below 2° | 0.37° to 0.48° for every fine-tune and distill on the pilot renders | as expected |
| the label-free spread tracks the gains | r = 0.93 for yaw over 21 runs, r = 0.17 for pitch | yes for yaw, no for pitch |

## Decisions

### Departures from DistillGaze section 3.2 and section 4.2

| the paper | here | why |
| --- | --- | --- |
| DINOv3 ViT-B/16, 86M parameters | DINOv2 ViT-S/14 (21.5M with the head) and ViT-B/14 (85.4M), LVD-142M weights | the operator has not accepted the DINOv3 license. DINOv2 is Apache 2.0 |
| 320x240 Aria eye images, 20x15 patches of 16 px | the 200x200 VRGaze cache image, resized to 224, 16x16 patches of 14 px. One input channel, timm's summed RGB filters. Per-image standardization, as `GazeNet` does, not ImageNet statistics | the cache is 200 px, and 224 is DINOv2's training size |
| a binocular head on concatenated features, yaw and pitch per eye | a per-eye head on each eye's class token and mean patch token, a unit 3-vector for the pair's label, as `GazeNet` does | both synthetic sets render one eye, so a binocular head could not train on them |
| smooth L1 with outlier rejection, k, β, and γ not given | L1 on unit vectors, as the harness does | the paper does not give the constants |
| each eye's pseudo-label is the teacher's prediction for that eye | each eye's pseudo-label is the teacher's binocular prediction. `pseudo = "per_eye"` gives the paper's | the pair has one label. The paper's target, run as an ablation with 3 seeds, scores no better uncalibrated and worse calibrated |
| up to 50,000 iterations of 256, AdamW, cosine with 10% warm-up, learning rate 1e-3 to 1e-5 | 3,000 steps of 128 labeled images, plus 128 real eye images in (c). Learning rate 1e-4 for the backbone and 1e-3 for the head and projector, cosine with 10% warm-up to 1% of the peak | the GPU budget. 1e-3 on all of a pretrained ViT would overwrite the prior that the method relies on (not tested) |
| EMA every 100 iterations, momentum 0.95 to 0.99 | EMA every 6 steps, momentum 0.95 to 0.99 on a cosine | keeps the paper's 500 updates per run, so the teacher lags by the same share of training |
| λ_SynSup annealed on a cosine, end value not given | cosine from 1 to 0 | the paper says training shifts to self-distillation |
| projector of three linear layers with GELU, widths not given | 2048, 2048, 256. The squared L2 loss is averaged over the 256 dimensions | widths not given |
| strong augmentation: weak plus MTF, motion blur, compression, brightness, contrast, glint inpainting, shadows, coarse dropout, each with probability 0.3 | weak plus Gaussian blur, a shadow ramp, coarse dropout, and sensor noise, each with probability 0.3. The same strong augmentation for (b), (c), and the supervised reference | per-image standardization undoes brightness and contrast. The rest was not built |
| one batch of 256 | 2 passes of gradient accumulation for ViT-S, 4 and 8 for ViT-B | memory next to other jobs |
| 165,000 renders of 998 subjects matched to the device | 4,000 renders of one head through a camera fitted without labels | the only matched renderer available |
| 1,825 unlabeled real subjects, every 10th frame | 507,636 unlabeled pairs of the 55 VRGaze training subjects, every frame of the cache | the dataset |
| every number calibrated per subject on 9 frames | uncalibrated, plus a separate 9-frame calibration | `research.md` section 5 |

### Other choices

- **One fixed schedule for every condition, last step kept.** Phase 2 showed that held-out renders do not track the real error, and the 0.37° to 0.48° held-out render errors here say the same.
- **(b) uses the same strong augmentation as the student of (c)**, so (b) and (c) differ only in the real-image terms. With the same seed they also see the same synthetic batches in the same order.
- **The supervised reference uses the recipe of (b)** with the training subjects' `label_ok` pairs in place of renders: 3,000 steps of 64 pairs, 0.4 of an epoch. It shows what the backbone does with real labels on the same budget.
- **The probe is a closed-form ridge regression** on standardized features, deterministic. Its strength comes from held-out renders, a grid of 8 values from 1e-6 to 10 times the frame count.
- **Every condition scores the label_ok frames only.** Both eval masks are subsets of them.
- **I did not change `near_gaze/train.py` or `near_gaze/evaluate.py`.** `teacher.py` imports `augment`, `predict`, `autocast`, and `metrics`, and copies the 15 lines of `evaluate.breakdown_run` that take a model, because `breakdown_run` builds a `GazeNet` (see Open questions).

## Open questions

- **Harness change requests.** `evaluate._open_run` always builds a `GazeNet`. A config key that names the model class would let `evaluate run`, `summary`, and `breakdown` read these runs and remove `_breakdown` from `teacher.py`. `train.py` has no gradient accumulation and reads one cache, so `teacher.py` has its own loop. `teacher.py` imports the private `evaluate._cell`.
- **The output scale.** No term of the method sets how far the output moves per degree. A label-free fix would need a fact about the device, such as the angular layout of the calibration targets, to rescale the predicted spread. Not tried.
- **The -8° global pitch offset** of every pilot-trained model is still unexplained, as in Phase 2.
- **The feature term collapsed** in every (c) run. A run without it would show whether it does anything here. Not run.
- **Not run:** DINOv3, the paper's 50,000 iterations, other end values of λ_SynSup, (c) on S-General or on both sources, other input sizes, the paper's learning rate of 1e-3 on the backbone, more seeds of the source pilot.
- **Calibration protocol.** The paper keeps 9 frames per recording for "test-time personalization" and does not say how it fits them. Mine draws 9 random `label_ok` frames per subject. Fixation targets chosen to span the field may calibrate the affine map better.
- **Tests write to the system temporary folder** through pytest's `tmp_path`, as the other slices' tests do. The toy caches are a few hundred KB.
- **Hashes.** After the last run I corrected one usage line in the docstring of `near_gaze/teacher.py`, so the file no longer matches the 04:16 and 04:37 hash files. The file that every run from 04:16 on used is kept as `data/_scratch/teacher-adaptation/teacher_at_0437.py`, which matches them, and `diff` against it shows the one line. Runs before 04:16 used the 02:17 file, which `identity.py` shows trains the same weights.
- **Contract.** I needed no change to `near_gaze/cache.py` or `near_gaze/gaze.py`. `timm` was already in the environment. No new package.
- **Disk.** `runs/teacher_*` holds 5.9 GB in 13 experiments, mostly checkpoints at 86 MB per ViT-S model and 342 MB per ViT-B model, and (c) keeps both teacher and student. `data/_scratch/teacher-adaptation/` holds 298 MB, most of it the two smoke runs under `smoke_runs/`, which can be deleted.

## Recommendation

The recipe runs on one 16 GB card, and with the synthetic data the public can get it does not lower the uncalibrated error. Its value here is a tighter teacher for a calibrated product. These recommendations follow from the numbers above.

1. **Do not expect self-distillation on unlabeled frames to lower the uncalibrated error while one head makes the renders.** On test it is worse than fine-tuning for both backbones and for both pseudo-label targets, on every seed: ViT-S 15.41 ± 1.38° against 13.61 ± 0.48°, ViT-B 14.07 ± 1.48° against 12.24 ± 0.12°. No term of the method sets the output scale. The renders set it at a third of the true range, and they set a pitch offset near -8°. The real-image terms tighten the output around that scale and shrink it further.
2. **Make the next synthetic set vary the subject, through the fitted VRGaze camera.** This is Phase 2's recommendation, and this phase adds a reason. Every label-free model here gets the output scale and the pitch offset wrong in the same way, and those are what the renders decide. More frames of the one head did not help in Phase 2, and the S-General head-count slice halved the unseen-head error with 16 heads against 1 at the same 2,000 frames.
3. **If a short per-user calibration is acceptable, use (c) on ViT-B as the Phase 4 teacher.** With 9 labeled frames per user it scores 3.12 ± 0.44° on test, against 4.58 ± 0.29° for ViT-B (b) and 1.53° for the supervised ViT-S. Every (c) seed beats every (b) seed calibrated, on both backbones and both sides. The paper reports only calibrated numbers. Phase 4 should report its student with and without the same calibration. A calibration that spans the field, such as a 9-point target grid, may beat my random frames (not tested).
4. **Keep the binocular pseudo-label.** Over 3 seeds the paper's per-eye target is no better uncalibrated, worse calibrated (4.38 ± 0.90° against 3.56 ± 0.77° on test), and twice as variable.
5. **Pick label-free runs by the spread of their predictions on unlabeled real frames.** It ranks the seeds of every (c) family in the order of their test errors, and over 15 runs it correlates with the test frame p50 at r = -0.84. Held-out renders do not rank anything. The seeds of one (c) configuration differ by 2.7° to 4.8° on test, so a label-free pick among seeds is worth a few extra seeds.
6. **Prefer ViT-B to ViT-S for the teacher.** It is better in every label-free condition, 1.4° on (b) and 0.4° on calibrated (c), and a (c) run takes 40 min and 5.04 GiB on the free card. DINOv3 ViT-B, the paper's backbone, waits on the operator's license decision.
7. **Ask the harness owner for a model hook in `evaluate._open_run`**, so that `evaluate run`, `summary`, and `breakdown` can read these runs and `teacher.py` can drop its copy of the breakdown.
