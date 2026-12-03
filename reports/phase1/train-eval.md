# Phase 1 slice: train-eval

Goal: build the harness that every later phase reports through, meaning metrics, subject splits, the ResNet-18 baseline, training, and evaluation, and show that it learns on VRGaze. I did not run the three-seed baseline. The commands and the time estimate are under How to run it.

VRGaze has no license. Every number below that comes from VRGaze is research evaluation only.

## What exists

| file | what it does |
| --- | --- |
| `near_gaze/metrics.py` | `summarize(errors, subjects, masks)` gives one summary per named mask. Each summary has the frame mean, the frame p50, p75, and p95, DistillGaze's E50U50, E75U75, and E90U90, the per-subject medians, and their minimum and maximum. |
| `near_gaze/splits.py` | `split_subjects(meta, n_val, seed)` makes the test side from `meta.test_subjects`, draws `n_val` of the remaining subjects for validation with a seed, and trains on the rest. `select_rows(cache, subjects, mask)` returns sorted row indices. A mask name may be `all`, one cache mask, or several joined by `&`, such as `static&label_ok`. |
| `near_gaze/model.py` | `GazeNet` is one ResNet-18 with a one-channel stem, shared by every eye slot. A per-eye head outputs a normalized 3-vector. A mirrored slot passes through `gaze.mirror`. `combine` gives the sample prediction, the normalized mean over eye slots. 11,171,779 parameters. |
| `near_gaze/train.py` | Training in bf16 autocast with AdamW and `OneCycleLR`, GPU-side augmentation, per-epoch validation, the best checkpoint by validation median, and a test evaluation of that checkpoint. |
| `near_gaze/evaluate.py` | Batched reads from the memory-mapped cache, prediction, per-mask metrics, `run` to evaluate a saved run on a cache, and `summary` to print the mean and standard deviation over seeds as Markdown. |
| `configs/vrgaze_supervised.toml` | The baseline on `data/cache/vrgaze/r200s2`. It trains on `label_ok` and evaluates on `label_ok` and `static&label_ok`. |
| `tests/test_{metrics,splits,model,train}.py` | 20 tests. `test_train.py` runs three toy trainings on 4 CPU threads, about 75 s. |

Each run writes `runs/<name>/seed<k>/`, which holds `config.toml`, `log.jsonl` with one line per epoch, `best.pt`, and `metrics.json`. The run is built in `seed<k>.tmp/` and renamed when it finishes. A rerun of a finished seed prints `is finished, skipping`. A crashed seed starts over. `metrics.json` holds the test metrics per mask, `peak_vram_bytes` from `torch.cuda.max_memory_allocated`, `wall_clock_s`, `params`, `seed`, `best_epoch`, the subject lists of each side, and the row counts.

## How to run it

Run the baseline, three seeds, one after another:

```
for s in 0 1 2; do uv run --no-sync python -m near_gaze.train --config configs/vrgaze_supervised.toml --seed $s; done
```

Each seed alone is `uv run --no-sync python -m near_gaze.train --config configs/vrgaze_supervised.toml --seed 0`. Progress goes to stdout and to `runs/vrgaze_supervised/seed<k>.tmp/log.jsonl`, one line per epoch with `val_p50`, `pairs_per_s`, and `data_wait`.

Print the table that `research.md` section 5 asks for:

```
uv run --no-sync python -m near_gaze.evaluate summary runs/vrgaze_supervised
```

Evaluate a saved run on its own cache or on another cache's official test subjects:

```
uv run --no-sync python -m near_gaze.evaluate run runs/vrgaze_supervised/seed0
uv run --no-sync python -m near_gaze.evaluate run runs/vrgaze_supervised/seed0 --cache data/cache/<other>
```

The time estimate is inferred from the two measured smoke epochs. One epoch takes 217 s, which is 209 to 210 s of training and 7 s of validation. 20 epochs plus the test pass take about 73 min per seed, so three seeds take about 3.7 h. Peak VRAM is 2.8 GiB. The estimate assumes nothing else trains on the GPU.

## What I verified

### Metrics, splits, and model (measured, `uv run --no-sync pytest -q`)

The whole suite passes: 49 tests in 76 s, including the other slices' tests.

- `test_metrics.py` checks every percentile and E/U value against values worked out by hand from NumPy's linear interpolation. With subject a at errors 1 to 5 and subject b at 10, 20, and 30, E50U50 is 11.5 while the pooled frame median is 4.5. So the test fails if the two levels are swapped or pooled.
- `test_splits.py` checks that the three sides cover every subject once, that test equals `meta.test_subjects`, that no subject or session has rows on two sides, that the validation draw depends only on the seed, and that `static&label_ok` intersects.
- `test_model.py` checks unit outputs, that a mirrored flag returns `gaze.mirror` of the slot's raw prediction, that a binocular slot equals the single-eye prediction of the same image (the Phase 2 requirement), `combine`, and the parameter count. The count is derived from torchvision's documented 11,689,512.

### The pipeline learns, and the toy test catches a mirror error and a leak (measured, CPU, one run each, 6 epochs)

The toy cache has 32x32 images with a Gaussian pupil that moves with yaw and pitch. Slot 1 holds the mirrored right eye. Five subjects form the training side, and one of them is drawn for validation. The test side has two subjects. `law` follows the same rule as training. `canary` has inverted contrast and yaw-flipped labels, so only a model that trained on it can get it right.

| toy variant | `law` median | `canary` median | test guard: `law` < 1°, `canary` > 5° |
| --- | --- | --- | --- |
| correct | 0.48° | 27.27° | passes |
| mirror flag written as `(False, False)` | 7.68° | 15.74° | fails on `law` |
| canary rows also written under a training subject | 0.37° | 0.68° | fails on `canary` |

All three runs are tests in `tests/test_train.py`. The numbers come from `PYTHONPATH=. uv run --no-sync python data/_scratch/train-eval/margins.py`. The same file also tests rerun-skip, the run directory contents, that `evaluate run` reproduces `metrics.json`, and the summary's mean and sample standard deviation.

### A periodic yaw/pitch head left a 10% error tail (measured, toy, one run each)

My first head predicted yaw and pitch. On the toy, 93 of 960 training rows had errors over 20°, with predicted yaw near ±180°. The function `gaze.from_yaw_pitch` maps (yaw + π, π − pitch) to the same vector as (yaw, pitch), so the loss has several minima, and rows between two of them get wild outputs. With a normalized 3-vector head, 0 of 960 rows exceed 20°, and the held-out `law` median fell from 1.29° to 0.37° at 10 epochs. Scripts: `data/_scratch/train-eval/diag.py` and `diag2.py`.

### Throughput on the real cache (measured, `data/cache/vrgaze/r200s2`, batch 128, 6 loader workers)

| what | pairs/s | notes |
| --- | --- | --- |
| loader only, page cache dropped | 21,320 | 1,627 MiB/s, one pass of 465,152 pairs |
| loader only, warm | 29,961 | 2,286 MiB/s |
| GPU only, full train step on a resident batch | 2,253 to 2,261 | 3 reps of 50 steps, 56.6 to 56.8 ms per step, peak 2.62 to 2.80 GiB |
| end to end, smoke epochs 0 and 1 | 2,213 and 2,226 | data wait 0.53% and 0.57% of epoch time, GPU utilization median 96% over 446 one-second samples |

The GPU limits throughput. End to end is within 2% of GPU only, the loader has 9x headroom even with a cold page cache, and the loop waits on data for 0.5% of the epoch. Per-image standardization, augmentation, and the loss add about 8 ms to a 48.5 ms bare ResNet-18 step (inferred, from separate runs). Load averages ran 8 to 28 from other workers during these runs, which matters little to a GPU-bound loop. Commands: `PYTHONPATH=. uv run --no-sync python data/_scratch/train-eval/real_throughput.py configs/vrgaze_supervised.toml`, and the smoke run below.

The 47.8 GB image file fits in the 76 GiB of free RAM, so epochs after the first read from page cache.

At 400x400 with batch 64, a random-content cache gave 568 pairs/s end to end and 5.1 GiB (measured, one run). Batch 256 at 400x400 ran out of memory, because the desktop holds 4.5 GB of the 16 GB card.

### Smoke run on real held-out subjects (measured, one seed, 2 epochs, not the baseline)

Command: `uv run --no-sync python -m near_gaze.train --config data/_scratch/train-eval/vrgaze_smoke.toml --seed 0`, which is the baseline config with `epochs = 2` and the name `vrgaze_smoke`. It took 443 s, and the output is in `runs/vrgaze_smoke/seed0`. Validation median was 5.09° after epoch 0 and 5.20° after epoch 1, so epoch 0 was kept.

| test, 7 official subjects | frames | frame p50 | frame p95 | E50U50 | E75U75 | E90U90 | subject medians |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `label_ok` | 58,295 | 3.09° | 8.62° | 2.16° | 5.34° | 9.46° | 1.84° to 7.26° |
| `static&label_ok` | 987 | 2.68° | 8.85° | 1.88° | 4.93° | 8.42° | 1.61° to 7.05° |

Reference points on the same `label_ok` test rows, from `PYTHONPATH=. uv run --no-sync python data/_scratch/train-eval/real_checks.py runs/vrgaze_smoke/seed0`:

| predictor | frame p50 | E50U50 |
| --- | --- | --- |
| constant, the mean training direction | 18.63° | 18.79° |
| left eye slot only | 5.28° | 5.42° |
| right eye slot only, mirrored back | 6.33° | 6.16° |
| both eyes, the reported prediction | 3.09° | 2.16° |
| both eyes with the slot 1 flag flipped at evaluation | 12.36° | 12.34° |

- The error falls from 18.6° to 3.1° on subjects the model never saw.
- The mirror convention holds on real data. The right slot's yaw correlates +0.963 with the label yaw, and flipping its flag quadruples the error.
- `evaluate run` reproduced the run's test metrics within 0.002° on `label_ok` and 0.014° on `static&label_ok`. The gap comes from bf16 kernel choice, because only `train` turns on cuDNN autotuning.

## Decisions

- **Training budget: 20 epochs, batch 128, lr 1e-3, AdamW with weight decay 0.05, `OneCycleLR` with 10% warmup.** DistillGaze trains with AdamW, a cosine schedule with 10% warmup, batch 256, and lr 1e-3 down to 1e-5 for up to 50,000 iterations, which is 12.8M samples (arXiv 2604.02509, section 4.2). 20 epochs of 465,188 pairs is 9.3M pairs. GazeShift trains 20 epochs with AdamW and weight decay 0.05 (supplement A.1). The best-validation checkpoint makes extra epochs cost only time. Throughput is flat from batch 64 to 256, so batch size only sets VRAM. 128 needs 2.8 GiB and leaves room for the desktop.
- **Train on `label_ok`, evaluate on `label_ok` and `static&label_ok`.** The adapter owner and the coordinator recommended this. `all` still works as a mask name but is not in the config, because frames before the eye reaches the target carry the target's label, not the gaze.
- **Validation: 6 of the 61 non-test subjects, `split_seed = 0` for every training seed.** Seeds then vary the initialization, augmentation, and data order, and the validation subjects stay fixed (id003, id022, id025, id037, id202, id214). The model is selected by the validation frame median on `label_ok`.
- **Per-eye L1 loss on unit vectors.** Each eye predicts the pair's label on its own, so a model trained on single-eye images is a complete model. The reported prediction is the normalized mean of the eyes, as the kickoff fixes.
- **Random initialization, no ImageNet weights.** The input is one-channel IR. ImageNet weights would add a download and a license question to every result. I did not compare the two.
- **Per-image standardization inside the model.** Every phase that loads a checkpoint gets the same input normalization.
- **Augmentation is DistillGaze's weak pipeline: gamma jitter and random scaling, per eye image.** The paper gives no ranges. I chose gamma log-uniform in 0.7 to 1.4 and scale uniform in 0.9 to 1.1. Later phases can keep the same augmentation, so the baseline differs from them only in data.
- **The image size is the cache's.** The adapter writes 200x200, and the harness has no resize step.
- **No resume inside a run.** A crash costs at most one seed, about 73 min.
- **bf16 autocast only on CUDA.** Tests run in fp32 on the CPU, so they never touch the GPU.

## Open questions

- **Epoch count is not tested beyond 2 epochs.** Validation did not improve from epoch 0 to epoch 1 under a 2-epoch schedule. Read `log.jsonl` of seed 0 before seeds 1 and 2 finish. If the validation median bottoms out early, a lower `epochs` saves time without changing the selected model much (inferred).
- **Binocular averaging cuts error by about 40%** relative to either eye alone (3.09° against 5.28° and 6.33°). My guess is that per-subject eye offsets, such as angle kappa, are mirror-symmetric and cancel in the mean. Phase 2 can train on single eyes, but single-eye numbers must not be compared with binocular ones.
- **Seven test subjects make the tail noisy.** E90U90 and the subject maximum rest on one or two subjects (id225 at 7.26°, id006 at 5.15° in the smoke run). Three seeds measure training noise, not subject sampling.
- **GazeShift's VRGaze numbers are calibrated** (1.54° mean for the supervised per-person model, Table 3). This baseline has no calibration, so `research.md` section 5 keeps them apart.
- **Phase 2 needs a separate evaluation cache.** `train` tests on its own training cache. A run trained on synthetic data and tested on VRGaze needs an `eval_cache` key, which I did not add because no Phase 1 run uses it. Until then, `evaluate run --cache` covers it. It reads mask names from the run's config and raises `KeyError` if the cache lacks one.
- The contract needs no change, and the slice needs no new package.
- `runs/vrgaze_smoke/` (43 MB) is the smoke run and can be deleted after review. Scratch scripts and logs are in `data/_scratch/train-eval/`. I deleted the 11 GB of random-content throughput caches.
