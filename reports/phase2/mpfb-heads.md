# Phase 2 slice: mpfb-heads

Goal: answer one question. Do renders of many MPFB2 heads (CC0 assets) through the pilot's fitted VRGaze camera
remove the bottleneck of the one-head Swirski pilot? The pilot scores 13.89 ± 0.25° frame p50 on the 6 VRGaze
validation subjects, and its output follows 0.36 of the true yaw and 0.23 of the true pitch.

VRGaze has no license, so every number on VRGaze frames below is research evaluation only. The renders use MPFB 2.0.18
(GPL-3.0 code, not in the output) and the CC0 MakeHuman assets. No number depends on RIT-Eyes or Nymeria. No test
subject was scored, and no Phase 3 teacher condition was rerun.

## Result

**No. By the rule written before the first training run, 20 MPFB heads do not help** (measured, 3 seeds, both eyes,
`label_ok`, the 6 validation subjects). Trained with the pilot's model and schedule on 3,200 renders of 16 heads, the
model scores 14.33 ± 0.61° frame p50, against the pilot's 13.89 ± 0.25°. Its output follows 0.37 of the true yaw, as
the pilot's does (0.36), and 0.08 of the true pitch, less than the pilot's 0.23.

The heads fix one thing: the offsets. The global pitch offset falls from -6.49° to -0.54°, and the per-subject offset
RMS from 5.3° to 2.7°. But the scatter, the output range that is too narrow, was the larger part of the error, and
it stays.

| condition (training renders) | frame p50 | E50U50 | yaw gain | pitch gain | r yaw | r pitch | pitch offset | subject offset RMS | map + offsets removed | held-out renders |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| pilot: 1 Swirski head x 3,200 | 13.89 ± 0.25 | 12.82 ± 0.14 | 0.36 ± 0.02 | 0.23 ± 0.02 | 0.88 ± 0.01 | 0.71 ± 0.02 | -6.49 ± 0.62 | 5.33 ± 0.65 | 7.29 ± 0.29 | 0.58 (own head) |
| **main: 16 MPFB heads x 200** | **14.33 ± 0.61** | 13.60 ± 0.45 | 0.37 ± 0.04 | 0.08 ± 0.04 | 0.86 ± 0.03 | 0.40 ± 0.18 | -0.54 ± 1.11 | 2.72 ± 0.49 | 11.61 ± 1.55 | 2.25 (unseen heads) |
| frame count: 16 heads x 1,000 | 13.53 ± 0.15 | 13.28 ± 0.24 | 0.37 ± 0.01 | 0.17 ± 0.01 | 0.85 ± 0.02 | 0.67 ± 0.02 | +1.98 ± 0.90 | 2.96 ± 0.46 | 9.23 ± 0.27 | 1.69 |
| head count: 64 heads x 50 | 13.98 ± 0.56 | 13.17 ± 0.28 | 0.39 ± 0.01 | 0.06 ± 0.04 | 0.86 ± 0.00 | 0.29 ± 0.23 | +1.71 ± 1.06 | 3.13 ± 0.23 | 11.84 ± 1.46 | 2.13 |
| look-matched: main renders, lower gamma | 13.59 ± 0.69 | 12.83 ± 0.55 | 0.42 ± 0.06 | 0.10 ± 0.03 | 0.88 ± 0.03 | 0.48 ± 0.15 | -1.12 ± 1.53 | 2.90 ± 0.56 | 10.43 ± 1.61 | 2.19 |
| static lids: main heads and gazes, lids not following gaze | 16.31 ± 0.24 | 15.47 ± 0.04 | 0.30 ± 0.01 | -0.08 ± 0.02 | 0.81 ± 0.01 | -0.24 ± 0.06 | -1.03 ± 1.04 | 1.71 ± 0.42 | 13.32 ± 0.45 | 2.08 |
| straight ahead, no image | 18.56 | 19.16 | | | | | | | | |

Degrees except gains and correlations. Gains are the predicted yaw (pitch) per degree of labeled yaw (pitch), and r is
the within-subject correlation, both from `evaluate breakdown`. "Map + offsets removed" is a diagnostic: the frame
p50 after a shared linear map and per-subject offsets fitted on the frames they score. Held-out renders: the frame
p50 at the kept epoch on the heads that pick the epoch. Pilot rows: `reports/phase2/matched-render-pilot.md`.

- **The frame count matters more than the head count past 16 heads** (measured, verdicts by the rules written before
  the runs). Five times the frames of the same heads gives 13.53 ± 0.15°, 0.80° below the main condition. That is
  outside the 0.5° band, so frames do limit the result at 16 heads. It also brings the pitch correlation back to the
  pilot's level (0.67). Four times the heads at the same 3,200 frames gives 13.98 ± 0.56°, 0.35° below the main
  condition, under the 0.5° bar, so more heads do not pay past 16. Both differences are about one to two seed SDs.
- **The pitch signal falls as the frames per head fall.** The pitch correlation is 0.71 for the pilot (one head,
  3,200 frames), 0.67 for 1,000 frames per head, 0.40 for 200 and 0.29 for 50. Yaw holds at 0.85 to 0.88 everywhere
  (measured). Variation between heads seems to cost the vertical reading most (inferred).
- **The yaw gain sits at 0.36 to 0.42 in all six conditions**, across two renderers, 1 to 80 heads, 3,200 to 16,000
  frames, two looks and two lid rigs (measured). What compresses the output is shared by every render tried. The
  MPFB eyes, like the pilot's, move the pupil 1.4 times (yaw) and 1.7 times (pitch) as far per labeled degree as
  VRGaze eyes do. That alone caps a pupil-reading model near gains of 0.72 and 0.58 (measured motion, inferred cap).
- **Neither the camera look nor the lid rig explains it.** The look-matched point (6.9% of pixels clipped instead of
  21.8%, real 4.4%) scores 0.74° below the main condition, short of its 1° rule. Lids that do not follow the gaze
  were meant to test whether the gaze-coupled lid steals the pitch cue. They make pitch worse, not better: the pitch
  correlation goes to -0.24 against the 0.6 the rule asked for. So the lid coupling helps, and something else costs
  the pitch signal.
- **The renders are sound.** Every frame of every cache passed the posed-eye label check (0.01°). On all 4,000 main
  frames the rendered pupil lies a median of 7.5 px (at 400 px) from where the label projects it, against 56 px and
  58 px with the yaw or pitch sign flipped. The gate missed its sheet criterion by one frame (What I verified).

Budget: renders took about 0.6 GPU hours of the 4 allowed, and training with the breakdowns about 1.6 of the 2.

## What exists

| file | what it is |
| --- | --- |
| `scripts/setup_mpfb.sh` | Installs MPFB 2.0.18 into the project's Blender 4.5.17 (user files under `/data/near-gaze/tools/mpfb/blender-user`, never in the home directory) and unpacks the eyes, eyebrows, eyelashes and skins of the CC0 MakeHuman system assets pack. Checks the extension zip against the SHA-256 that extensions.blender.org publishes, pins the pack (no published checksum) to its first download, and writes `/data/near-gaze/tools/mpfb/downloads.tsv` with URL, SHA-256, size and license line. Safe to rerun. Written by the earlier worker on this slice; I reran it (What I verified). |
| `scripts/render_mpfb.py` | Runs inside Blender. Builds one head from MPFB's randomizer with the head's seed, then: the lid rig (`lid_rig`, `set_lids`), shorter lashes (`shorten_lashes`), the eye-region scale (`warp`), the left eye as its own object turned about its rotation centre, a sphere behind the eye cap (`back_of_eye`), and infrared materials (`ir_materials`). Refuses any asset file without its own CC0 line. Renders a head's frames on OptiX and writes a 16-bit PNG and a JSON per frame with Blender's record of the posed eye. Resumes a stopped job. |
| `near_gaze/datasets/mpfb.py` | `plan` draws the heads and each head's frames from a config, each head's frames from its own generator, so the first N frames of a head do not depend on how many the plan holds. `lid_angles` turns a frame's pitch into lid angles. `render` runs Blender, one process per head, `--jobs` at once. `prepare` checks every frame's label against Blender's posed eye (0.01°), applies the pilot's camera look, and writes a cache with one subject per head. |
| `configs/mpfb_vrgaze.toml` | The render config: the pilot's `[camera]`, `[leds]` and `[look]` unchanged, then `[heads]` and `[vary]`. 20 heads, 1,000 planned frames each. |
| `configs/mpfb_vrgaze_heads80.toml` | The same with 80 heads of 50 planned frames. Its first 20 heads and their first 50 frames equal those of `mpfb_vrgaze.toml` (checked). |
| `configs/mpfb_heads20.toml` | Main condition: 20 heads, 200 frames each; 16 heads train, 4 pick the epoch. The pilot's recipe. |
| `configs/mpfb_heads20_frames1000.toml` | Frame-count point: the same heads, 1,000 frames each, 10,000 steps (each epoch draws 3,200 of the 16,000). |
| `configs/mpfb_heads80.toml` | Head-count point: 80 heads, 50 frames each; 64 heads train, 16 pick the epoch. |
| `configs/mpfb_vrgaze_look.toml`, `configs/mpfb_heads20_look.toml` | Look-matched point: the main renders through a camera gamma of 0.5 to 0.8 instead of 0.8 to 1.25. |
| `configs/mpfb_vrgaze_lids.toml`, `configs/mpfb_heads20_lids.toml` | Static-lid point: the main heads and gazes, rendered with lids that do not follow the gaze. |
| `tests/test_mpfb.py` | 12 tests, listed under What I verified. |
| `reports/phase2/mpfb-heads-gate.jpg` | The gate sheet, 189 KB. |
| `reports/phase2/mpfb-heads.md` | This report. |

I changed no file outside this list.

## How to run it

```
bash scripts/setup_render.sh   # Blender 4.5.17, from the pilot
bash scripts/setup_mpfb.sh
uv run --no-sync python -m near_gaze.datasets.mpfb plan --config configs/mpfb_vrgaze.toml --out data/mpfb/main
scripts/gpu.sh uv run --no-sync python -m near_gaze.datasets.mpfb render --src data/mpfb/main --per-head 200
uv run --no-sync python -m near_gaze.datasets.mpfb prepare --src data/mpfb/main --out data/cache/mpfb/h20f200 --per-head 200
for s in 0 1 2; do scripts/gpu.sh uv run --no-sync python -m near_gaze.train --config configs/mpfb_heads20.toml --seed $s; done
uv run --no-sync python -m near_gaze.evaluate summary runs/mpfb_heads20
scripts/gpu.sh uv run --no-sync python -m near_gaze.evaluate breakdown runs/mpfb_heads20
```

The frame-count point renders the same plan further and prepares the first 1,000 frames of each head:

```
scripts/gpu.sh uv run --no-sync python -m near_gaze.datasets.mpfb render --src data/mpfb/main --per-head 1000 --jobs 2
uv run --no-sync python -m near_gaze.datasets.mpfb prepare --src data/mpfb/main --out data/cache/mpfb/h20f1000 --per-head 1000
```

The head-count point has its own plan (`plan --config configs/mpfb_vrgaze_heads80.toml --out data/mpfb/heads80`,
`render --src data/mpfb/heads80 --jobs 2`, `prepare --src data/mpfb/heads80 --out data/cache/mpfb/h80f50`). I copied
the 1,000 frames it shares with the main plan instead of rendering them again
(`data/_scratch/mpfb-heads/w2/run_points.sh`). The gate is `render --per-head 50 --heads 0,1,2,3` on the main plan.

The look-matched point reuses the main renders through its own plan (same scene, another `[look]`): `mkdir -p
data/mpfb/main_look && ln -sfn ../main/frames data/mpfb/main_look/frames`, then `plan --config
configs/mpfb_vrgaze_look.toml --out data/mpfb/main_look` and `prepare --src data/mpfb/main_look --out
data/cache/mpfb/h20f200_look --per-head 200`. The static-lid point is a new render: `plan --config
configs/mpfb_vrgaze_lids.toml --out data/mpfb/lids`, `render --src data/mpfb/lids --per-head 200 --jobs 2`, `prepare
--src data/mpfb/lids --out data/cache/mpfb/h20f200_lids --per-head 200`. Each trains with its `configs/mpfb_heads20_*`
config as above (`data/_scratch/mpfb-heads/w2/run_look.sh`, `run_lids.sh`).

A head takes about 1 s to build. Each Blender process holds about 1.8 GB of GPU memory (the pilot's figure, not
measured again). A `[look]` change needs only `plan` and `prepare`: `plan` keeps the renders when the scene is
unchanged. Evidence scripts and their outputs are under `data/_scratch/mpfb-heads/w2/`. The earlier worker's
calibration renders are under `data/_scratch/mpfb-heads/cal*` and `try*`.

## What I verified

The subsections up to the gate result and the two added points were written before the runs they govern, at the
times they state, and are kept as written. Results follow them.

### Gate rule, written at 13:58 KST on 2026-12-03, before the gate render

Before this point, the earlier worker on this slice and I rendered only calibration grids (60 frames or fewer per
run, under `data/_scratch/mpfb-heads/`). No model has been trained on MPFB renders, and no MPFB render has met a VRGaze
label except to pair frames for looking.

The gate renders the first 50 planned frames of heads 0 to 3 of `data/mpfb/main/plan.json` (200 frames). It goes on to
the full render only if all four hold:

1. **Label check.** `prepare` reads Blender's record of every posed eye and finds it within 0.01° of the frame's
   planned optical axis. All 200 frames must pass.
2. **The label lands on the rendered pupil.** The dark pupil blob is found in at least 80% of the frames. Its
   centroid lies a median of at most 15 px (at 400 px) from Blender's projection of the posed pupil centre. The
   projection of the same frame with the yaw sign flipped, and with the pitch sign flipped, each misses by a median
   at least 2.5 times larger. The 15 px allows for the corneal refraction that the earlier calibration measured
   (12.8 px with the cornea, 6.3 px without).
3. **The sheet.** On a sheet of renders above VRGaze frames of training subjects at the nearest label, the pupil and
   iris sit in the same part of the image and move the same way with the label. At most 2% of the 200 frames show a
   lid cutting through the eyeball, a hole in the face, or a hidden pupil at a label where real eyes show it.
4. **Grey levels.** After the camera look, the p10 and p90 of the frame median grey lie within 10 levels of the real
   frames' (153 and 200).

It stops if the label check fails after one fix, if the pupil is hidden in more than 20% of the frames, or if more than
5% of the frames show artifacts that one round of fixes does not remove.

### Run plan, written at 13:58 KST, before the gate render

| run | frames | GPU estimate |
| --- | ---: | ---: |
| gate: heads 0-3, 50 frames each | 200 | 0.05 h |
| main: heads 0-19, 200 frames each | 4,000 | 0.3 h |
| more frames: heads 0-19, 1,000 frames each | 20,000 | 1.2 h |
| more heads: 80 heads, 50 frames each (second plan) | 4,000 | 0.3 h |
| training: main, 3 seeds | | 0.7 h |
| training: more frames, 3 seeds | | 0.7 h |
| training: more heads, as many seeds as the 2 h training budget leaves | | 0.6 h |

The training recipe is the pilot's (`configs/swirski_pilot.toml`): `GazeNet`, 128 images per step, 10,000 steps,
AdamW at 1e-3, weight decay 0.05, one-cycle, weak augmentation, best epoch picked on held-out renders. A subject is a
head. 4 of 20 heads (16 of 80 for the more-heads point) pick the epoch, so every condition trains on 3,200 frames
except the more-frames point (16,000), and selects on 800 (4,000). Scored on the 6 validation subjects only.

### Expectations and the decision rule, written at 13:58 KST, before any training run

The pilot (one Swirski head, 3,200 training frames): 13.89 ± 0.25° frame p50, yaw gain 0.36 ± 0.02, pitch gain 0.23
± 0.02, within-subject correlations 0.88 and 0.71 (both eyes, `label_ok`, 6 validation subjects, 3 seeds).

Expectations for the main condition (20 MPFB heads, 3,200 training frames from 16 of them): frame p50 between 10° and
13°, yaw gain 0.45 to 0.6, pitch gain 0.3 to 0.45, correlations at least as high as the pilot's. Held-out heads
(renders) between 1° and 4°, worse than the pilot's 0.58° on its own head, since the epoch is picked on unseen heads.

Rule for the verdict, 3 seeds, both eyes, `label_ok`, the 6 validation subjects, gains from `evaluate breakdown`:

- **Many heads remove the bottleneck** if the mean frame p50 is at most 10° and the yaw and pitch gains reach at
  least 0.6 and 0.5.
- **They help but do not remove it** if, short of that, the mean frame p50 is at least 1° below the pilot's (12.89°
  or less, four pilot SDs), or both gains reach 1.5 times the pilot's (0.54 and 0.35).
- **They do not help** otherwise.

For the frame-count point (same 20 heads, 16,000 training frames): if it scores within 0.5° of the main condition,
frames do not limit the result at 16 heads. For the head-count point (80 heads, 3,200 training frames from 64 heads):
if it scores at least 0.5° below the main condition, more heads still pay past 16.

### Gate result, 14:10 KST (measured)

Three rounds of the 200 gate frames. The rule was fixed before the first. Each later round changed only the scene,
never the rule.

| round | change before it | pupil blob found | centroid miss, p50 / p90 (px at 400) | yaw / pitch flipped, p50 | frames hiding the pupil at a label where real eyes show it |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | the lid rig, the lash length, the pupil range, the eye scale range (Decisions) | 96% | 7.2 / 12.9 | 62.3 / 55.5 | not counted: artifacts in about 5 of 56 looked-at frames |
| 2 | a sphere behind the eye cap, no turn for lid tissue inside the eyeball, an upper-lid cap at 26° | 94% | 7.2 / 13.1 | 59.9 / 52.8 | 8 (4%) |
| 3 | rest opening 2° to 8°, upper lid follows gaze up by 1.15, cap at 30° | 96% | 7.2 / 12.7 | 60.6 / 53.6 | 5 (2.5%) |

Round 3, criterion by criterion:

1. **Label check: pass.** `prepare` checked all 200 frames against Blender's record of the posed eye, with no frame
   beyond 0.01°. Command: `uv run --no-sync python -m near_gaze.datasets.mpfb prepare --src data/mpfb/main --out
   data/cache/mpfb/gate --per-head 50 --heads 0,1,2,3`.
2. **The label lands on the rendered pupil: pass.** Blob found in 191 of 200 frames. Centroid a median of 7.2 px
   from Blender's projection of the posed pupil, against 60.6 px with the yaw sign flipped and 53.6 px with the pitch
   sign flipped. The pupil's axis ratio falls as the angle between the optical axis and the camera grows (r = -0.84).
   Command: `PYTHONPATH=. uv run --no-sync python data/_scratch/mpfb-heads/w2/gate_check.py data/mpfb/main`.
3. **The sheet: missed by one frame.** `reports/phase2/mpfb-heads-gate.jpg` shows each head's first 12 frames after
   the camera look (rows 1, 3, 5, 7), each above the VRGaze frame of a training subject at the nearest label (rows 2,
   4, 6, 8). Pupil and iris sit in the same part of the image and move the same way. Of the 9 frames with no blob,
   5 hide the pupil under the upper lid at up-nasal labels (optical yaw -17° to -22°, pitch 18° to 24.5°), 1 is a
   planned squint, and 3 show the pupil but at the image's lower edge or merged with lashes. 5 of 200 is 2.5%,
   against the 2% bar, so round 3 falls between go (at most 2%) and stop (over 5% after one round of fixes).
   The pilot's eyemodel hid the iris at the same labels (`reports/phase2/matched-render-pilot.md`: "When the eye
   looks up and nasal by more than about 25° each way"). These eyes rotate about 1.5 times as far per labeled degree
   as a VRGaze eye, so a real eye at those labels is turned less (pilot measurement, inferred to hold here). I went
   on, because the stop condition did not fire and the cause is the same motion-scale limit the pilot carried, not a
   scene artifact. The coordinator may read this as a soft fail of criterion 3.
4. **Grey levels: pass.** After the camera look, the frame median grey is 156, 177, 199 (p10, p50, p90) against 153,
   178, 200 for 2,000 real training-subject frames. Command: `PYTHONPATH=. uv run --no-sync python
   data/_scratch/mpfb-heads/w2/look_stats.py data/cache/mpfb/gate`.

Known differences the gate does not test (measured on the 200 gate frames after the look against 2,000 real frames,
same command): 21% of a median frame's pixels sit at 250 or more, against 4.4% real and 12% for the pilot. The
skin of an MPFB head is smoother and more even than real skin, so the median-targeting exposure pushes the lit skin
and the sclera into clipping. The glint ring is wider than VRGaze's, 35.7 px median radius against 31 px, because the
eye scale was widened to fit the iris (Decisions).

### Results of the main condition and the two planned points (measured)

Commands: `for s in 0 1 2; do scripts/gpu.sh uv run --no-sync python -m near_gaze.train --config configs/<name>.toml
--seed $s; done`, then `uv run --no-sync python -m near_gaze.evaluate summary runs/<name>` and `scripts/gpu.sh uv run
--no-sync python -m near_gaze.evaluate breakdown runs/<name>`. The outputs are under
`data/_scratch/mpfb-heads/w2/runs/` (`summary_*.md`, `breakdown_*_val.md`, one training log per seed). Frame p50 in
degrees, both eyes, `label_ok`, 48,302 frames of id003, id022, id025, id037, id202 and id214.

| condition | seed 0 | seed 1 | seed 2 | kept epochs | held-out renders | wall clock per seed | rows train / select |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: |
| main (`configs/mpfb_heads20.toml`) | 14.11 | 13.86 | 15.02 | 339, 289, 361 | 2.36, 2.22, 2.17 | 326 to 331 s | 3,200 / 800 |
| frame count (`configs/mpfb_heads20_frames1000.toml`) | 13.69 | 13.40 | 13.49 | 329, 341, 321 | 1.71, 1.74, 1.62 | 431 to 434 s | 16,000 / 4,000 |
| head count (`configs/mpfb_heads80.toml`) | 13.49 | 13.86 | 14.59 | 323, 326, 299 | 2.14, 2.10, 2.16 | 323 to 324 s | 3,200 / 800 |
| look-matched (`configs/mpfb_heads20_look.toml`) | 13.31 | 13.09 | 14.37 | 236, 344, 344 | 2.21, 2.18, 2.19 | 324 to 324 s | 3,200 / 800 |
| static lids (`configs/mpfb_heads20_lids.toml`) | 16.23 | 16.58 | 16.11 | 317, 326, 286 | 1.98, 2.12, 2.15 | 323 to 324 s | 3,200 / 800 |

- Run facts: 128 images per step, no gradient accumulation, 10,000 steps, peak VRAM 2.04 GiB in every run. Each run
  held the project's GPU lock, so no other project job shared the GPU. The process outside the project held about
  4.2 GB. The wall clock is the run's own (`wall_clock_s` in `metrics.json`) and includes the final scoring.
- On `static&label_ok` (709 fixation frames) the main condition scores 14.18 ± 0.36°, the frame-count point 13.79 ±
  0.21°, the head-count point 13.59 ± 0.45°. The pilot scores 12.75 ± 0.27°.
- Per subject, the main condition ranges from 11.83° (id214) to 17.26° (id022). The pilot ranges from 10.9° to
  18.4°.
- Each eye apart (main): left eye (slot 0) 15.50 ± 0.72°, right eye (slot 1) 14.54 ± 0.52°. The model's yaw responds
  to the labeled pitch with opposite signs in the two slots: -0.19 ± 0.03 (slot 0) and +0.22 ± 0.03 (slot 1). The
  pilot's slots show -0.04 and +0.10. The cross-talk cancels in the mean of both eyes, but it is part of why
  the single-eye errors are larger. All MPFB conditions show it (-0.11 to -0.20 in slot 0).

| expectation written before the runs | result |
| --- | --- |
| main frame p50 between 10° and 13° | 14.33 ± 0.61°: worse than expected, and no better than the pilot |
| yaw gain 0.45 to 0.6, pitch gain 0.3 to 0.45 | 0.37 and 0.08: yaw as the pilot, pitch below it |
| correlations at least the pilot's (0.88, 0.71) | 0.86 and 0.40: pitch far below |
| held-out heads between 1° and 4° | 2.17° to 2.36°: as expected |
| verdict | "They do not help": the frame p50 is not 1° below the pilot's, and neither gain reaches 1.5 times the pilot's |
| frame-count point within 0.5° of main means frames do not limit | 0.80° below: frames do limit at 16 heads (about two seed SDs) |
| head-count point at least 0.5° below main means more heads pay | 0.35° below: more heads do not pay past 16 |

### A look-matched point, added at 14:27 KST, before its training

Added after main seed 0 scored 14.11° and before any other result of this slice. The main condition uses the pilot's
camera look unchanged, which clips 21.8% of a median frame's pixels at 250 or more, against 4.4% for real frames
(`data/_scratch/mpfb-heads/w2/look_try.py`, 400 main renders). A gamma drawn from 0.5 to 0.8, instead of the
pilot's 0.8 to 1.25, keeps the frame median grey at 156, 178, 200 (p10, p50, p90) and brings the clipped share to
6.9%. `configs/mpfb_vrgaze_look.toml` holds that look. `configs/mpfb_heads20_look.toml` trains on the same 3,200
renders through it, 3 seeds. Rule: if it scores at least 1° below the main condition, the pilot's look costs accuracy
on these renders. Otherwise the clipping is not what limits the transfer.

Result (measured, same commands): 13.31°, 13.09°, 14.37°, so 13.59 ± 0.69°, 0.74° below the main condition. By the
rule, the clipping is not what limits the transfer. The yaw gain rises a little (0.42 ± 0.06) and the pitch gain
does not (0.10 ± 0.03).

### A static-lid point, added at 15:15 KST, before its render

Added after the main condition's breakdown (3 seeds) and the first seeds of the look and frame-count points, before
any result of the head-count point. The main condition kept the offsets small (global pitch offset -0.54°, pilot
-6.49°) but lost the pitch signal: pitch gain 0.08, within-subject pitch correlation 0.40, against the pilot's 0.23
and 0.71. Yaw held (0.37, r = 0.86). The renders differ from the pilot's in one gaze-coupled cue: the MPFB upper lid
turns with the eye's pitch, while the eyemodel's lids do not move with gaze. A model can read pitch from the rendered
lid, and that cue may not carry to real lids.

`configs/mpfb_vrgaze_lids.toml` renders the same heads, gazes, pupils, cameras and lights with lids that do not
follow the gaze (both follow shares 0), each head's rest opening widened (upper 6° to 16°, lower -8° to 0°) so that
the pupil stays visible over most of the gaze range. Jitter and squints as in the main condition.
`configs/mpfb_heads20_lids.toml` trains on it, 3 seeds. Rule: if the within-subject pitch correlation reaches at least
0.6 and the pitch gain at least 0.15, the gaze-coupled lid is what costs the pitch signal. If the pitch correlation
stays below 0.5, the lids do not explain it.

Result (measured): 16.23°, 16.58°, 16.11°, so 16.31 ± 0.24°, 2° worse than the main condition. The pitch correlation
is -0.24 ± 0.06 and the pitch gain -0.08 ± 0.02. By the rule, the lids do not explain the lost pitch signal: taking the
lid coupling away makes the pitch reading worse, so the coupled lid was helping. The static-lid renders hide the pupil
more often (blob found in 89% of 4,000 frames, against 97% for the main renders,
`data/_scratch/mpfb-heads/w2/runs/pupil_check_lids.txt`). That may account for part of the loss (not separated). The
render took 4.5 min for 4,000 frames with two Blender processes.

### The label check on every frame (measured)

- `prepare` reads Blender's record of each posed eye (`eye_direction`, the posed eye's rest optical axis turned by
  the eye object's rotation) and stops if it points more than 0.01° from the plan's optical axis. It passed every
  frame of every cache: the gate (200), main (4,000), look-matched (4,000), frame-count (20,000), head-count (4,000)
  and static-lid (4,000).
- **The label lands on the rendered pupil in the images.** Over all 4,000 main frames, a dark pupil blob is found
  in 3,862 (97%). Its centroid lies a median of 7.5 px (p90 12.9 px) at 400 px from the projection of the point at
  the head's pupil depth along the frame's optical axis. With the yaw sign flipped the miss is 56.0 px, with the
  pitch sign flipped 57.9 px. My pinhole projection agrees with Blender's to 0.01 px. Command: `MAX_INDEX=200
  PYTHONPATH=. uv run --no-sync python data/_scratch/mpfb-heads/w2/pupil_check.py data/mpfb/main`. The 7.5 px
  includes corneal refraction. An earlier calibration render with the cornea made transparent missed by 6.3 px,
  against 12.8 px with it (`data/_scratch/mpfb-heads/out/nocor_rows.json`, `cal9_rows.json`, earlier lid settings).
- **The pupil looks roundest where the axis points at the camera**: the blob's axis ratio falls as the angle between
  the optical axis and the camera grows (r = -0.75 over the 3,862 frames).
- **The rendered pupil moves in the same image directions as a real one, about 1.4 to 1.7 times as far per labeled
  degree.** Per head, a linear fit of Blender's projected pupil centre on the label gives a median 2.17 px per degree
  of yaw and 2.28 per degree of pitch at 400 px, at -39° and 37° in the image (head-frame yaw). Real left eyes of
  the 55 training subjects give 1.57 and 1.33 px at 141° and 37° in VRGaze's raw yaw, which is positive toward the
  subject's right, so 141° there is -39° in the head frame. The pilot's renders give 2.19 and 2.22 px at -37° and
  36°. So the MPFB eyes carry the pilot's motion-scale mismatch: a model that reads the pupil position should follow
  about 0.72 of the labeled yaw and 0.58 of the labeled pitch on real frames. Commands:
  `PYTHONPATH=. uv run --no-sync python data/_scratch/mpfb-heads/w2/px_per_degree.py data/mpfb/main 200`;
  `uv run --no-sync python -I data/_scratch/matched-render-pilot/scripts/px_per_degree.py`.
- `tests/test_mpfb.py` pins the conversion on 12 real rows from the gate render: the projected label lands within 15 px
  of the rendered pupil (6.4 px median), and a flipped yaw or pitch misses by more than 30 px (67.7 and 50.4). Flipping
  the x axis of `renderer_from_head`, or the sign of kappa in the plan, fails the tests (one run each, by monkeypatch
  in a script, nothing edited).

### Measurements behind the scene settings (measured, label-free unless flagged)

All real frames here are slot-0 frames of the 55 training subjects of `split_subjects(meta, 6, 0)`, from
`data/cache/vrgaze/r200s2`. No validation or test subject was read.

| measure | renders | real | command |
| --- | --- | --- | --- |
| frame median grey after the look, p10/50/90 | 156, 178, 199 (200 gate frames) | 153, 178, 200 (2,000 frames) | `w2/look_stats.py data/cache/mpfb/gate` |
| share of pixels at 250 or more, median frame | pilot look: 21.4% (200 gate frames), 21.8% (400 main frames); look-matched: 6.9% | 4.4% | `w2/look_stats.py`, `w2/look_try.py` |
| dark pupil blob radius at 200 px, p10/50/90 | 6.5, 10.5, 15.1 (199 gate frames) | 6.0, 9.3, 14.6 (376 of 400 frames) | `w2/iris_ratio.py real 400`, `w2/iris_ratio.py data/mpfb/main 200` |
| limbus radius at 200 px, median | 21.0 at eye scale about 0.82 (60 grid frames); 23.5 at 0.82 to 0.98 (199 gate frames) | 24.5 (367 of 400 frames) | `w2/iris_size.py` |
| grey just outside the pupil over the frame median, p50 | 0.72 | 0.89 | `w2/iris_ratio.py` |
| glint ring semi-major axis at 400 px, median | 36.5 px (4,000 main frames) | 31 px (pilot's release-feature count) | `w2/pupil_check.py` |
| pupil centre at 400 px, x and y p5/50/95 | 114, 194, 269 and 162, 234, 324 | 124, 182, 241 and 181, 242, 300 (pilot) | `w2/pupil_check.py` |

`w2/` is `data/_scratch/mpfb-heads/w2/`. Every script there runs as `PYTHONPATH=. uv run --no-sync python <script>`.
Two uses of VRGaze labels, both on training subjects only, as in the pilot. (1) The sheets pair each render
with the real frame at the nearest label, for looking. The lid settings were tuned from those sheets. (2) The pupil
motion per degree reads the release's pupil centres against the labels. No VRGaze label reached a training run or an
epoch choice. `tests/test_mpfb.py` checks that every training config reads only an MPFB cache, opens VRGaze only as
the eval cache, keeps the best epoch on held-out heads, and scores only the 6 validation subjects.

### Assets, licenses and downloads (measured)

`/data/near-gaze/tools/mpfb/downloads.tsv` records each download. There are two files and one index:

| file | URL | SHA-256 | checked against | license line |
| --- | --- | --- | --- | --- |
| `add-on-mpfb-v2.0.18.zip`, 45,956,992 bytes | https://extensions.blender.org/download/sha256:c075b3e9…/add-on-mpfb-v2.0.18.zip | `c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad` | the SHA-256 that https://extensions.blender.org/api/v1/extensions/?blender_version=4.5.17&platform=linux-x64 publishes | code: `blender_manifest.toml` `license = ["SPDX:GPL-3.0-or-later"]`; bundled base mesh `base.obj`: "This asset was explicitly released as CC0 in september 2020." |
| `makehuman_system_assets_cc0.zip`, 280,737,770 bytes | https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip | `b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107` | none is published; pinned to the first download, equal to the eye-assets slice's copy of 2026-12-02 | each used `.mhclo` and `.mhmat`: "This asset was explicitly released as CC0 in september 2020." |
| `index.json` (extension index, metadata only) | the API URL above | not pinned (it changes) | | none (a listing, not an asset) |

- `scripts/render_mpfb.py` reads the CC0 line from every asset file a head uses (eye, lashes and brow `.mhclo`, the
  skin, eye, lash and brow `.mhmat`) and refuses to render a head when one lacks it. Every head built carries the line
  in its `head<N>.json`.
- **One gap, flagged.** MPFB's morph targets (the `.target.gz` files of the extension that shape each head) carry no
  license line of their own. I checked 200 of the 1,258 at random. MPFB's `LICENSE.md` names "Targets and
  modifiers" among the bundled assets "released under CC0 1.0 Universal" (copy in
  `reports/phase2/evidence/head-models/mpfb_license.txt`). That file is in the GitHub repository, not in the
  extension zip. If the coordinator reads "its own license line" per file, the targets fall short.
- I used nothing that needs an account or terms, and I found no asset I wanted that needs either. I did not use
  the extra CC0 skin packs (`skins01`, `skins02`) or the `eyelashes01` pack. The 20 skins of the system pack (no toon,
  no suits) were enough for this test.
- `bash scripts/setup_mpfb.sh` reran at 15:01 KST, between renders: both checksums OK, 229 members unpacked,
  `downloads.tsv` unchanged in URL, SHA-256, size and check columns.

### Tests (measured)

`uv run --no-sync pytest -q tests/test_mpfb.py`: 12 passed in 0.8 s. The tests:
`test_label_lands_on_the_rendered_pupil`, `test_the_pupil_looks_roundest_when_the_label_points_at_the_camera`
(12 real rows), `test_the_upper_lid_follows_the_pitch_and_the_lower_lid_a_share_of_it`,
`test_a_head_and_its_first_frames_do_not_depend_on_how_many_the_plan_holds`,
`test_every_label_is_the_visual_axis_of_its_optical_axis_and_the_scene_is_the_pilots` (also checks that the four
render configs keep the pilot's camera and LEDs, and that only the look-matched one changes the look, only in gamma),
`test_prepare_writes_one_subject_per_head_with_visual_axis_labels`,
`test_prepare_refuses_a_frame_whose_eye_points_elsewhere`, and
`test_training_configs_read_no_real_label_before_the_test_and_score_only_validation_subjects` (5 configs). The whole
suite, `uv run --no-sync pytest -q`: 106 passed in 132 s, after the last run.

### Render cost (measured)

| render | frames | wall clock | processes | rate |
| --- | ---: | ---: | ---: | ---: |
| main, frames 0-199 of 20 heads (less the gate's 200) | 3,800 | 7.5 min | 1 | 8.4 frames/s |
| frame count, frames 200-999 | 16,000 | 16.2 min | 2 | 16.5 frames/s |
| head count, heads 20-79 | 3,000 | 4.0 min | 2 | 12.5 frames/s |
| static lids | 4,000 | 4.5 min | 2 | 14.9 frames/s |

Path tracing takes a median 0.090 s per frame (Blender's render call, 32 samples, 400 px, OptiX). A head builds in
about 1 s. With the gate rounds and the diagnostic grids, renders used about 0.6 GPU hours. Disk: renders 7.8 GB
under `data/mpfb/`, caches 1.4 GB under `data/cache/mpfb/`, runs 0.64 GB, scratch 0.54 GB.

## Decisions

- **I kept the earlier worker's install and head generator.** MPFB 2.0.18 from extensions.blender.org, checked
  against the SHA-256 the site publishes. Each head comes from MPFB's own randomizer with its seed: sex, age (young,
  middle-aged or old), muscle, weight, proportions, a three-way ethnicity mix, 2 to 6 of the 17 eye-region detail
  targets, skin, brows, lashes and iris texture. No hair, teeth, tongue or clothes.
- **The lids turn about the eye's rotation centre, not through MPFB's expression targets.** The earlier worker drove
  the lids with MPFB's `eye-left-opened-up` and `eye-left-closure` targets. In its calibration renders
  (`data/_scratch/mpfb-heads/out/cal2_updown.png`, `cal9_sel.png`) the opened-up target hid the iris for gaze up and
  creased the lid, and the closure target folded the upper lid through the eye for gaze down. A vertex turned about
  the eye centre keeps its distance from it, so a lid that turns with the eye slides over the eyeball. The weights
  fall off away from the lid margin and toward the eye corners. Lid tissue inside the eyeball's sphere stays put.
- **Lid settings come from the side-by-side look and the gate counts, not from a fit to labels.** The sheets that
  guided them pair each render with a training subject's frame at the nearest label (What I verified). The upper lid
  turns 1.15 times the optical-axis pitch for gaze up and 1.0 times for gaze down, capped at 30° (past about 30°
  MPFB's lid flattens into a visor). The lower lid turns 0.2 times for gaze up and 0.4 times for gaze down. Each head draws a
  rest opening (upper 2° to 8°, lower -6° to 2°). Each frame adds a 2° SD jitter, and 10% of frames lower the upper
  lid by up to 12° as a squint.
- **The lashes keep 0.45 to 0.8 of their length per head.** MPFB's lashes are false-lash cards, much longer and
  denser than VRGaze lashes at this distance. Each lid's lashes are one quad ribbon, so each vertex moves toward the
  root vertex of its own column. A first version that pulled the lashes radially toward the eye centre squashed the
  ribbon into a flat band, and I replaced it.
- **A sphere closes the back of the eye.** MPFB's eye shells are front caps that end about 110° from the axis, and
  a turned eye showed the cap's rim through open lids. The sphere sits just inside the cap from 100° back, with the
  head's sclera albedo.
- **The eye-region scale is drawn from 0.82 to 0.98 per head.** MPFB's eye is about 1.2 times a human eye. The
  region within 18 mm of the eye centre shrinks by the scale, fading out by 36 mm. At 0.82 the glint ring matches
  VRGaze's (32 px against 31 px median radius, earlier calibration), but the iris looked 1.17 times smaller than a
  VRGaze iris (median limbus radius 21.0 px against 24.5 px at 200 px, `w2/iris_size.py`). The range covers both. The
  resulting iris widths are 9.1 to 14.5 mm (median 11.4 mm) over the 80 heads, from Blender's build record.
- **Pupil radius 0.9 to 2.3 mm.** The dark pupil blob of real VRGaze frames is 6.0 to 14.6 px in radius at 200 px
  (p10 to p90, `w2/iris_ratio.py real`). A 1.8 mm pupil rendered through this camera measures 11.9 px.
- **The infrared conversion keeps the earlier worker's rule.** Each visible-light texture's red channel, the band
  nearest 850 nm, keeps the texture's structure. A per-material gain puts its median at an infrared albedo drawn per
  head: skin 0.49 to 0.66 (the 850 nm range of NIST's 100-person skin reflectance set, whatever the visible tone),
  sclera 0.45 to 0.65, iris 0.12 to 0.30. Brows and lashes keep their red channel. The sclera and iris ranges are
  choices, not measurements. After the look, the median grey just outside the pupil is 0.72 of the frame median
  (p50 over 199 gate frames), against 0.89 for real frames (`w2/iris_ratio.py`).
- **The camera, LEDs, look, label and kappa are the pilot's, unchanged.** The look-matched point changes only the
  look's gamma range. `tests/test_mpfb.py` checks both.
- **A subject is a head, and the epoch is picked on 4 unseen heads.** The pilot picked on 2 of 10 frame groups of its
  one head. Here the held-out renders are other people.
- **Two Blender processes for the large renders.** One process kept the GPU at about 50% (one reading). Two raised
  the throughput from 8.4 to 12.5 to 16.5 frames per second (Render cost).
- **I went on past the gate although its sheet criterion missed by one frame.** 5 of 200 frames (2.5%, bar 2%) hide
  the pupil at up-nasal labels. The stop condition (over 5% after one round of fixes) did not fire. The cause is the
  same motion-scale limit the pilot carried. The coordinator may treat it as a soft fail.
- **I added two diagnostic points that the kickoff did not ask for**, each with its rule written before it ran:
  the look-matched point (after main seed 0) and the static-lid point (after the main breakdown). Each cost 3 seeds,
  about 16 minutes of GPU, and the static-lid point another 4.5 minutes of render. Both stayed inside the budget.
- **The head-count point reuses the main plan's first 20 heads and their first 50 frames.** The 80-head plan draws
  them identically (checked), so I copied those 1,000 renders instead of rendering them again.

## Open questions

- **What compresses the output?** The yaw gain is 0.36 to 0.42 under every change tried here and in the pilot. Two
  candidates are left, and this slice cannot separate them. (1) The rendered eye moves its pupil 1.4 to 1.7 times as
  far per labeled degree as a VRGaze eye, in both renderers. That could be the eyes' anatomy (pupil 10 to 13 mm from
  the rotation centre), the fitted camera, or how VRGaze turns display targets into angles. It alone would cap the
  gains near 0.72 and 0.58. The pilot's label-scaled run raised its gains by about those factors (0.36 to 0.51,
  0.23 to 0.43) without lowering the error, so the scale accounts for about half (pilot measurement). (2) Something
  shared by every render tried halves the rest. A synthetic-to-real appearance gap is the likely suspect, but it is
  not identified.
- **Why does the vertical reading fall with head variety?** At 3,200 frames the pitch correlation is 0.71 for one
  head, 0.40 for 16 and 0.29 for 64. At 16,000 frames of 16 heads it is back to 0.67. Lids that do not follow gaze
  make it worse (-0.24), so the gaze-coupled lid is not the cause. The model's yaw also picks up the labeled pitch
  with opposite signs in the two eye slots (-0.19 and +0.22), which the pilot showed less (-0.04 and +0.10). That
  looks like a tilt between how rendered and real eyes move in the image, though the pupil-motion directions match
  to 2° (inferred, not tested).
- **Would the calibrated condition rank these sets differently?** Phase 3 scores teachers after a 9-frame per-subject
  calibration. That rewards correlation, not gain. The 16,000-frame set reaches the pilot's correlations (0.85, 0.67
  against 0.88, 0.71) with smaller offsets. I did not score any calibrated condition, because GazeNet runs save no
  predictions and the kickoff leaves Phase 3 to the coordinator.
- **The gate's soft fail.** Over all 4,000 main frames, 138 (3.5%) show no pupil blob, from any cause: the pupil
  hidden at up-nasal labels, squints, the image edge, or lashes merged with the pupil. I did not count the causes
  apart beyond the gate's 200 frames.
- **License reading of MPFB targets.** The `.target.gz` files carry no per-file license line. MPFB's repository
  `LICENSE.md` releases "Targets and modifiers" under CC0 (What I verified).
- **Contract and harness.** No change needed to `near_gaze/cache.py`, `near_gaze/gaze.py` or any file outside my list.
  No new package: Blender's own Python runs `scripts/render_mpfb.py`.
- **Disk.** Renders 7.8 GB under `data/mpfb/`. `data/mpfb/main` frames 200-999 (4.4 GB) serve only the frame-count
  point. `data/_scratch/mpfb-heads/` (0.54 GB) holds evidence scripts, calibration renders and the first gate round.
- Not run: a calibrated score, the label-scaled diagnostic, a fourth frame count, a head count below 16 on MPFB, the
  test subjects.

## Recommendation

Do not replace the pilot's renders with these MPFB renders as the synthetic source for Phase 3 or 4 on the strength of
this result. Many MPFB heads do not remove the bottleneck. With the pilot's recipe they score 14.33 ± 0.61° against
13.89 ± 0.25°, and the output range stays where the pilot's was (yaw gain 0.37 against 0.36).

- **What the heads did buy.** The offsets are gone: the global pitch offset is within ±2° in every MPFB condition
  (pilot -6.5°), and the per-subject offset RMS is 1.7° to 3.1° (pilot 5.3°). An offset-only calibration would gain
  little on these models, because the error that is left is scatter.
- **Heads stop paying past 16; frames still pay.** 64 heads at the same 3,200 frames give 13.98 ± 0.56°.
  The same 16 heads at 16,000 frames give 13.53 ± 0.15°, the best uncalibrated number here and the only MPFB set
  whose correlations match the pilot's. If the coordinator wants a many-head set for the calibrated Phase 3 or 4
  comparison, use that one. It costs 16 minutes of rendering and about 7 minutes per GazeNet seed.
- **The identity count is not the lever.** The yaw gain holds at 0.36 to 0.42 across two renderers, 1 to 80 heads,
  3,200 to 16,000 frames, two camera looks and two lid rigs. About half of that compression is the motion scale
  shared by both renderers' eyes, and the pilot's label-scaled run showed that matching it raises the gains without
  lowering the error. The other half is shared by every render tried, so more CC0 identities will not remove it
  (inferred). Until its cause is found, per-user calibration (Phase 3's 9-frame affine) is the measured way to fix
  the gain. This slice gives the coordinator a second synthetic source for that comparison, not a better
  uncalibrated one.
