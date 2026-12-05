# Follow-up slice: appearance-gap

Goal: find which difference in look between the renders and real VRGaze frames compresses the output of every model
trained on the renders (yaw gain 0.35 to 0.42 on real frames), or show that none of the plain ones does.

VRGaze has no license, so every number on VRGaze frames below is research evaluation only. The renders use MPFB 2.0.18
(GPL-3.0 code, not in the output) with the CC0 MakeHuman assets, and the Swirski eyemodel (MIT code, CC0 head). No
number depends on RIT-Eyes or Nymeria. No test subject was scored. No Phase 3 teacher or Phase 4 student was rerun.

## Result

**None of the plain differences in look compresses the output** (measured, 3 seeds each, both eyes, `label_ok`, the 6
validation subjects). I ranked the label-free differences between renders and real frames, matched the four largest
toward real frames one at a time, and retrained the reference recipe on each rebuilt set. The yaw gain stayed at 0.34
to 0.40 against the reference's 0.37. By the rule written before the first factor, none is a cause:

| training set (16 heads x 1,000 frames) | frame p50 | E50U50 | yaw gain | pitch gain | r yaw | r pitch | pitch offset | subject offset RMS | map + offsets removed | real model's yaw gain on the set |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reference (`mpfb_heads20_frames1000`) | 13.53 ± 0.15 | 13.29 ± 0.24 | 0.37 ± 0.01 | 0.17 ± 0.01 | 0.85 ± 0.02 | 0.67 ± 0.02 | +1.98 ± 0.90 | 2.96 ± 0.46 | 9.23 ± 0.27 | 0.38 ± 0.08 |
| 1 sharpness: camera blur matched | **13.01 ± 0.45** | 12.59 ± 0.40 | 0.39 ± 0.05 | 0.19 ± 0.02 | 0.87 ± 0.04 | 0.71 ± 0.09 | +1.60 ± 1.43 | 2.96 ± 0.44 | 7.99 ± 1.10 | 0.42 ± 0.07 |
| 1 sharpness, 5 seeds | **12.91 ± 0.43** | 12.46 ± 0.57 | 0.40 ± 0.04 | 0.19 ± 0.02 | 0.87 ± 0.03 | 0.71 ± 0.07 | +1.07 ± 1.24 | 2.96 ± 0.31 | 8.09 ± 0.79 | |
| 2 glint ring: 4 mm LEDs, 64 samples | 13.52 ± 0.31 | 13.24 ± 0.34 | 0.39 ± 0.02 | 0.15 ± 0.03 | **0.89 ± 0.00** | 0.62 ± 0.09 | +1.75 ± 0.77 | 2.96 ± 0.31 | 9.23 ± 1.01 | 0.45 ± 0.08 |
| 3 iris-sclera contrast matched | 13.77 ± 0.55 | 13.47 ± 0.41 | 0.39 ± 0.03 | 0.12 ± 0.04 | 0.86 ± 0.02 | 0.49 ± 0.13 | +3.99 ± 0.77 | 3.45 ± 0.42 | 10.72 ± 1.10 | 0.38 ± 0.07 |
| 4 noise matched | 13.91 ± 0.67 | 13.37 ± 0.26 | 0.34 ± 0.03 | 0.15 ± 0.04 | 0.84 ± 0.04 | 0.67 ± 0.10 | +1.29 ± 0.71 | 2.96 ± 0.66 | 9.36 ± 1.43 | 0.38 ± 0.08 |

Degrees except gains and correlations, mean ± SD over seeds, from `evaluate summary` and `evaluate breakdown`
(reference row: `reports/phase2/mpfb-heads.md`'s run files, parsed by the same `row.py`). Gains are predicted yaw
(pitch) per labeled degree, within subject. The last column is step 1's diagnostic on each set: the supervised VRGaze
model's yaw gain against the render labels.

- **The yaw gain does not move.** With the label-scale slice's cap (a model that reads eye rotation perfectly has a
  VRGaze-label gain near 0.85 in yaw and 0.83 in pitch), every set here reaches 0.40 to 0.47 of the cap in yaw and
  0.14 to 0.23 in pitch. Gains as measured, nothing rescaled.
- **The compression runs both ways** (step 1). The real-label model follows the MPFB renders at a yaw gain of 0.38
  (0.56 on the pilot). A pupil reader would give 1.38 there, so it reads the renders at 0.28 of the scale, harder than
  the synthetic model reads real frames (0.51). No factor makes the renders read like real eyes to it: 0.38 to 0.45.
- **What the four differences were** (step 2, two-sample KS distance D against 2,000 real frames): no glint ring (D
  0.66), sharper edges (0.60), a 2.3 times stronger iris-sclera edge (0.56), and a wider noise range (0.56). How much of
  the frame the eye fills (0.08), the pupil size (0.05) and the brightness (0.07) do not differ. Clipping (0.55) was
  ruled out by an earlier slice. The lashes and brows (0.50) came fifth and are untested.
- **Sharpness is the one factor that lowers the error**, by 0.62° over 5 seeds (12.91 ± 0.43°, reference 13.53 ±
  0.15°). It does so through a tighter reading, not a wider one: r rises to 0.87 and 0.71, and the error after a
  shared linear map falls from 9.23° to 8.09°. The glints raise the yaw correlation to 0.89 at the same error.
- No second factor helps, so the combined run of step 5 did not trigger.
- Reading (inferred): no single plain cue carries the compression. A model trained on either domain reads the other at
  a fraction of the scale, and fixing the largest differences one at a time narrows none of them. That fits an output
  that shrinks toward its training mean whenever its input leaves the training distribution, not a missing cue.

GPU: about 3.2 h of the 5 h (renders 1.08 h and training 1.91 h by the runs' own clocks, including factor 1's two
extra seeds; diagnostics, breakdowns and trial renders about 0.24 h, partly estimated from wall time under the lock).
Licenses: every number on VRGaze frames depends on VRGaze (no license, research only); the renders use CC0 MakeHuman
assets and the MIT Swirski eyemodel (pilot rows of steps 1 and 2). Nothing depends on RIT-Eyes or Nymeria. No test
subject was scored.

## What exists

| file | what it is |
| --- | --- |
| `configs/mpfb_app_blur_vrgaze.toml`, `configs/mpfb_app_blur_heads20_frames1000.toml` (new) | Factor 1, sharpness: the reference renders through a camera blur of 1.5 to 3.0 px at 400 px; the reference recipe on that cache. |
| `configs/mpfb_app_glints_vrgaze.toml`, `configs/mpfb_app_glints_heads20_frames1000.toml` (new) | Factor 2, glints: the reference heads and frames rendered with 4 mm LEDs at 64 samples; the reference recipe. |
| `configs/mpfb_app_iris_vrgaze.toml`, `configs/mpfb_app_iris_heads20_frames1000.toml` (new) | Factor 3, iris-sclera contrast: iris albedo 0.30 to 0.50, sclera albedo 0.25 to 0.45; the reference recipe. |
| `configs/mpfb_app_noise_vrgaze.toml`, `configs/mpfb_app_noise_heads20_frames1000.toml` (new) | Factor 4, noise: the reference renders through camera noise of 0.006 to 0.012; the reference recipe. |
| `tests/test_mpfb.py` (changed) | 3 new tests (9 cases): every `mpfb_app_*_vrgaze.toml` is declared with the keys it changes; each changes only its declared keys of `configs/mpfb_vrgaze.toml` and draws the same heads and frames; each training config reads no real label, scores only the 6 validation subjects, and is the reference recipe on its own cache. Each new test fails when its behaviour breaks (`mutate_tests.py`). |
| `reports/followup/appearance-gap.md` (new) | This report. |
| `reports/followup/appearance-gap-look.jpg` (new, 256 KB) | Six real training-subject frames, then the same six planned render frames as the reference set and as each factor's set, all at 200 px after each set's camera look. |

No code changed: `scripts/render_mpfb.py` and `near_gaze/datasets/mpfb.py` already read every key the factors change,
so every existing config still gives the same plan and the same cache (the plan-hash test passes unchanged). Outside
the repo: renders `data/mpfb/app_glints` (20,000 frames), `data/mpfb/app_iris` (20,000), and the look-only plans
`data/mpfb/app_blur`, `data/mpfb/app_noise` (their `frames` link to `data/mpfb/main/frames`); caches
`data/cache/mpfb/app_{blur,glints,iris,noise}_h20f1000`; runs `runs/mpfb_app_*_heads20_frames1000/`; scripts, trial
renders, logs and outputs under `data/_scratch/appearance-gap/`.

## How to run it

All commands from the repo root. A look factor needs only `plan` and `prepare` on the reference renders:

```
mkdir -p data/mpfb/app_blur && ln -sfn ../main/frames data/mpfb/app_blur/frames
uv run --no-sync python -m near_gaze.datasets.mpfb plan --config configs/mpfb_app_blur_vrgaze.toml --out data/mpfb/app_blur
uv run --no-sync python -m near_gaze.datasets.mpfb prepare --src data/mpfb/app_blur --out data/cache/mpfb/app_blur_h20f1000 --per-head 1000
for s in 0 1 2; do scripts/gpu.sh uv run --no-sync python -m near_gaze.train --config configs/mpfb_app_blur_heads20_frames1000.toml --seed $s; done
uv run --no-sync python -m near_gaze.evaluate summary runs/mpfb_app_blur_heads20_frames1000
scripts/gpu.sh uv run --no-sync python -m near_gaze.evaluate breakdown runs/mpfb_app_blur_heads20_frames1000
```

The same with `noise`. A render factor (`glints`, `iris`) plans into its own folder and renders first:

```
uv run --no-sync python -m near_gaze.datasets.mpfb plan --config configs/mpfb_app_glints_vrgaze.toml --out data/mpfb/app_glints
scripts/gpu.sh uv run --no-sync python -m near_gaze.datasets.mpfb render --src data/mpfb/app_glints --per-head 1000 --jobs 3
```

then `prepare`, train, `summary` and `breakdown` as above. `data/_scratch/appearance-gap/render_set.sh <factor> 3` and
`run_factor.sh <factor>` run these steps. The diagnostics (no training):

```
scripts/gpu.sh env PYTHONPATH=. uv run --no-sync python data/_scratch/appearance-gap/real_on_renders.py <out.json> <cache> [...]
PYTHONPATH=. uv run --no-sync python data/_scratch/appearance-gap/probe_bins.py data/mpfb/main data/_scratch/appearance-gap/pred_h20f1000
PYTHONPATH=. uv run --no-sync python data/_scratch/appearance-gap/look_gap.py <out.npz> 2000 real <cache> [...]
PYTHONPATH=. uv run --no-sync python data/_scratch/appearance-gap/rank.py <out.npz> [set ...]
PYTHONPATH=.:data/_scratch/appearance-gap uv run --no-sync python data/_scratch/appearance-gap/calibrate_look.py data/mpfb/main '{"blur_px": [1.5, 3.0]}'
PYTHONPATH=.:data/_scratch/appearance-gap uv run --no-sync python data/_scratch/appearance-gap/calibrate_render.py data/mpfb/main <trial render dir> [...]
PYTHONPATH=. uv run --no-sync python data/_scratch/appearance-gap/figure.py reports/followup/appearance-gap-look.jpg
```

A trial render plans a scratch config (`data/_scratch/appearance-gap/cfg/*.toml`) into `try_<name>` and renders
`--per-head 25 --heads 0,2,4,6,8,10,12,14 --jobs 2` under the lock.

## What I verified

The subsections below that say "written before" were written at the time they state, before the run they govern, and
are kept as written. Results follow them.

### Run plan, written at 08:50 KST on 2026-12-05, before any GPU run

| step | what | GPU estimate |
| --- | --- | ---: |
| 1 | the supervised VRGaze model (3 seeds) on three render caches, and on the 6 validation subjects as a reference | 0.05 h |
| 2 | label-free image statistics of renders and real frames | CPU only |
| 3 | small test renders for a render-side factor (at most 200 frames each) | 0.15 h |
| 3 | up to 3 new renders of 20 heads x 1,000 frames, 2 Blender processes (the earlier sets took about 20 min each) | 1.0 h |
| 3 | up to 4 factors x 3 seeds of the recipe of `configs/mpfb_heads20_frames1000.toml` (431 s per seed) | 1.45 h |
| 5 | the factors that help, together: one render and 3 seeds | 0.7 h |
| 3, 5 | `evaluate breakdown` for each condition | 0.1 h |
| | total | about 3.5 h of the 5 h |

A factor that changes only the image runs at `prepare` time (the camera look) and needs no render. Every condition is
scored on the 6 validation subjects (id003, id022, id025, id037, id202, id214), both eyes, `label_ok`, with the
reference set's recipe: GazeNet, 128 images per step, 10,000 steps, AdamW at 1e-3, weight decay 0.05, one-cycle, weak
augmentation, the epoch picked on the 4 held-out heads (5, 9, 11, 14), 16 heads x 1,000 frames training.

Reference set (`configs/mpfb_heads20_frames1000.toml`, `reports/phase2/mpfb-heads.md`): 13.53 ± 0.15° frame p50, yaw
gain 0.37, pitch gain 0.17, within-subject correlations 0.85 and 0.67.

### 1. The real model on the renders: what each outcome means, written at 08:50 KST, before the run

The diagnostic trains nothing. It runs the three seeds of the supervised VRGaze model (`runs/vrgaze_supervised`,
trained on real labels of 55 subjects) on every frame of three render caches and compares its output with the render
labels: the pilot (`data/cache/swirski/pilot`, 1 Swirski head, 4,000 frames), the MPFB set
(`data/cache/mpfb/h20f1000`, 20 heads x 1,000), and the anatomical-eye set (`data/cache/mpfb/geo_h20f1000`, same heads
and frames). A render cache holds one left-eye slot, which the model reads as it reads slot 0 of a real pair. For each
cache and seed: the 2x2 map from labeled to predicted yaw and pitch within each group (a head, or a tenth of the
pilot), the within-group correlations, the global offset and the frame p50. The same numbers for slot 0 on the 6
validation subjects are the reference for how the model reads real eyes.

**What a model that reads the pupil as on real eyes would give.** The rendered pupil moves farther per labeled degree
than a real one (measured in `reports/phase2/mpfb-heads.md` and `reports/phase2/eye-geometry.md`, Blender's pupil
against the release's pupil centres of the 55 training subjects, 1.57 px per degree of yaw and 1.31 of pitch at 400
px). So the expected gains are the rendered over the real pupil travel:

| cache | yaw: rendered px/deg | expected yaw gain | pitch: rendered px/deg | expected pitch gain |
| --- | ---: | ---: | ---: | ---: |
| pilot | 2.19 | 1.39 | 2.22 | 1.69 |
| MPFB | 2.17 | 1.38 | 2.28 | 1.74 |
| anatomical eye | 2.17 | 1.38 | 1.74 (0.763 of MPFB) | 1.33 |

This ratio already holds whatever makes real pupils move less per labeled degree (the label scale that another worker
is checking, or the anatomy), because both travels are per labeled degree of their own data. Call the measured gain
over the expected gain rho. The synthetic model on real frames has rho = 0.37 / (1 / 1.38) = 0.51 in yaw.

Rules, on the MPFB set, mean over 3 seeds:

- **A. The real model reads the renders at full scale** if rho_yaw is at least 0.8 and r_yaw at least 0.8. The cue the
  real model uses is present and legible in the renders, so the compression runs one way: the synthetic model leans
  on cues that renders show and real frames show weakly or not at all. The first suspects are then the render-only
  strengths: the bright sclera against the iris, and the dark lashes and brows.
- **B. The compression is symmetric** if rho_yaw is at most 0.6 and r_yaw at least 0.7. A model trained on either domain
  follows the other at about half scale (0.51 the other way). Then the compression belongs to the domain shift as a
  whole (outputs shrink toward the training mean when the input falls outside the training images), and closing any
  large look difference should raise the gain.
- **C. The real model cannot read the renders** if r_yaw is below 0.5. Its cue is missing from the renders. The first
  suspect is the glint ring: a model trained on real frames can read the pupil against the glints, and the renders
  show almost none.
- Otherwise the result lies between A and B and I report it as partial.
- The anatomical-eye set checks that the model reads the pupil: if it does, its pitch gain there is about 0.76 of the
  MPFB set's, as the rendered pitch travel is.
- A global offset above 5° says the real model puts the renders' rest gaze elsewhere: camera or eye placement, not the
  look. I note it and do not act on it.

**Expected** (inferred, before the run): between A and B. The supervised model was trained on 55 people and should read
the pupil robustly, so r_yaw 0.8 to 0.9, but the renders are far outside its training images, so rho_yaw 0.6 to 0.85
(yaw gain 0.8 to 1.2). Pitch gain below yaw gain, as for every model here.

### 1. Result (measured, 08:52 KST)

Command: `scripts/gpu.sh env PYTHONPATH=. uv run --no-sync python data/_scratch/appearance-gap/real_on_renders.py
data/_scratch/appearance-gap/real_on_renders.json data/cache/swirski/pilot data/cache/mpfb/h20f1000
data/cache/mpfb/geo_h20f1000`. Mean ± SD over the 3 seeds of `runs/vrgaze_supervised`. Gains and r within each group
(a head, a tenth of the pilot, a validation subject), from `near_gaze.metrics.offsets`. Offsets are prediction minus
label. 34 s of GPU, peak VRAM 1.62 GiB, under the project lock. Per-frame predictions are in
`data/_scratch/appearance-gap/pred_*.npz`.

| frames the real model reads | frames | yaw gain | pitch gain | r yaw | r pitch | offset yaw | offset pitch | frame p50 | rho yaw | rho pitch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| real: validation subjects, slot 0, `label_ok` | 48,302 | 0.93 ± 0.02 | 0.91 ± 0.01 | 0.97 ± 0.00 | 0.96 ± 0.00 | +0.65 ± 0.12 | -1.89 ± 0.46 | 4.78 ± 0.16 | | |
| pilot renders | 4,000 | 0.56 ± 0.05 | 0.58 ± 0.02 | 0.75 ± 0.02 | 0.75 ± 0.03 | -4.40 ± 0.35 | +5.91 ± 1.08 | 12.00 ± 0.37 | 0.40 | 0.34 |
| MPFB renders | 20,000 | 0.38 ± 0.08 | 0.37 ± 0.02 | 0.66 ± 0.07 | 0.56 ± 0.01 | +0.26 ± 0.75 | +9.44 ± 2.64 | 14.78 ± 1.48 | 0.28 | 0.21 |
| anatomical-eye renders | 20,000 | 0.39 ± 0.08 | 0.38 ± 0.02 | 0.68 ± 0.07 | 0.58 ± 0.01 | +0.35 ± 0.74 | +9.40 ± 2.62 | 14.83 ± 1.36 | 0.28 | 0.29 |

Cross terms (yaw from pitch, pitch from yaw) are within ±0.03 except the pilot's yaw from pitch, -0.12 ± 0.02.

- **The compression runs both ways, and harder this way** (measured). The real model follows the MPFB renders at
  0.28 of the scale a pupil reader would give (rho_yaw), against 0.51 for the synthetic model on real frames. Its yaw
  gain on the MPFB renders, 0.38, is the synthetic model's gain on real frames (0.37). By the rules, the pilot is B
  (rho 0.40, r 0.75) and the MPFB set lies between B and C (rho 0.28, r_yaw 0.66, short of B's 0.7). It is not A: no
  set is read at full scale.
- **The real model does not read the rendered pupil's travel** (measured). On the anatomical-eye set the rendered pitch
  travel is 0.76 of the MPFB set's, yet the real model's pitch gain is the same (0.38 against 0.37). On real eyes the
  same model follows 0.91 to 0.93 of the label at r = 0.96 to 0.97.
- **The real model reads the renders' rest gaze about 9° higher** (+9.4° pitch offset on MPFB, +5.9° on the pilot).
  By the rule, that is camera or eye placement, not the look; I note it and do not act on it.
- Reading (inferred): the renders lie as far outside the real model's training images as the real frames lie outside
  the synthetic model's, and in both directions the out-of-distribution input shrinks the output toward the training
  mean. That is rule B's meaning: closing a large look difference should raise the gain. It does not name the
  difference, so step 2 ranks them.

**What within the MPFB set goes with a higher gain of the real model** (measured, the same predictions; command
`PYTHONPATH=. uv run --no-sync python data/_scratch/appearance-gap/probe_bins.py data/mpfb/main
data/_scratch/appearance-gap/pred_h20f1000`; it reads the plan's draws and rebuilds each frame's camera-look draws from
its seed). Within-head yaw gain by terciles of each per-frame draw, pooled over seeds:

| draw | low third | middle third | high third |
| --- | ---: | ---: | ---: |
| camera gamma (0.80 to 1.25) | 0.40 | 0.39 | 0.36 |
| blur (0 to 1.5 px at 400) | 0.38 | 0.38 | 0.39 |
| noise (0 to 0.03) | 0.39 | 0.38 | 0.38 |
| target median grey (150 to 205) | 0.38 | 0.38 | 0.39 |
| LED strength (0.5 to 2 times) | 0.38 | 0.39 | 0.38 |
| radial falloff strength (0.4 to 1.5) | 0.35 | 0.38 | 0.42 |
| pupil radius (0.9 to 2.3 mm) | 0.34 | 0.39 | 0.42 |
| upper lid (-37° to +30°) | 0.27 | 0.46 | 0.42 |

Across the 20 heads (one value per head, pooled over seeds) the yaw gain ranges from 0.24 to 0.52. It rises with the
head's iris albedo (r = +0.43 for yaw, +0.54 for pitch) and falls with its lash length (r = -0.28 and -0.33); sclera
albedo (-0.09), skin albedo (+0.25) and eye scale (+0.24) matter less. Twenty heads make these correlations rough
(inferred). The blur, noise and exposure the camera look draws per frame do not move the real model's reading at all.

### 2. How the renders differ from real frames (measured, label-free, 09:00 KST)

Command: `PYTHONPATH=. uv run --no-sync python data/_scratch/appearance-gap/look_gap.py
data/_scratch/appearance-gap/look_gap.npz 2000 real data/cache/mpfb/h20f1000 data/cache/swirski/pilot
data/cache/mpfb/geo_h20f1000`, then `rank.py data/_scratch/appearance-gap/look_gap.npz` (output `rank.txt` next to
it). 2,000 random slot-0 frames of the 55 training subjects of `split_subjects(meta, 6, 0)` and 2,000 random frames of
each render cache, all as the model sees them (200 px, after the camera look). No gaze label is read. The definitions
are in the script's docstring; in short:

- **glints**: bright spots within 35 px of the dark pupil blob that peak at 200 or more, stand 70 grey levels above a
  ring 3.5 to 5.5 px around them, cover at most 30 px and are at most 1.6 times as long as wide. Checked by eye on 16
  frames (`glint_sheet.png`): it finds 2 to 7 of the ring's 8 to 10 glints in real frames and the odd bright iris fibre
  in renders. A looser first version counted the bright fibres of the MPFB iris textures as glints.
- **iris-sclera**: on lateral arcs (±35° about the image direction the pupil moves with yaw, 39° below horizontal),
  the median grey from the pupil edge + 3 px to 20 px (iris) and from 32 to 40 px (sclera), on an image with glints
  opened away; contrast = (sclera - iris) / (sclera + iris). **limbus step**: the largest outward rise of the arc-mean
  grey, over the frame's grey SD (what the model sees after its per-image standardisation).
- **dark lines**: black top-hat (7x7 closing minus the image) away from the pupil: its mean over the frame median, and
  the share of pixels where it exceeds 0.3 of the median (lashes, brows, lid creases).
- **sharpness**: p99 of the Sobel gradient over (p95 - p5) of the grey levels. **noise**: Immerkaer's estimate on the
  30% flattest pixels (grey levels; it also counts fine skin texture). **vignetting**: corner over centre mean, and the
  share of pixels at 5 or less. **clip**: share at 250 or more. **eye in the frame**: limbus radius (px) along the same
  arcs. **pupil**: the dark blob's radius (px).

Ranked by the two-sample Kolmogorov-Smirnov distance D between real frames and the MPFB set (0: same distribution, 1:
no overlap); D for the pilot in the last columns. Grey ratios are over the frame median.

| statistic | D, MPFB | real p10 / p50 / p90 | MPFB p10 / p50 / p90 | D, pilot | pilot p50 | same direction in both sets |
| --- | ---: | --- | --- | ---: | ---: | --- |
| sharpness | 0.60 | 1.00 / 1.30 / 1.77 | 1.45 / 1.87 / 2.40 | 0.06 | 1.34 | no (pilot matches) |
| glints | 0.57 | 1 / 4 / 8 | 0 / 0 / 4 | 0.50 | 1 | yes, fewer |
| limbus step | 0.56 | 0.048 / 0.089 / 0.180 | 0.099 / 0.204 / 0.383 | 0.36 | 0.154 | yes, stronger |
| noise (grey levels) | 0.56 | 1.95 / 2.44 / 3.12 | 1.26 / 4.15 / 7.26 | 0.57 | 4.12 | yes, wider and higher |
| clip | 0.55 | 0.006 / 0.044 / 0.154 | 0.025 / 0.209 / 0.340 | 0.34 | 0.121 | yes, more |
| dark-line share | 0.50 | 0.002 / 0.009 / 0.027 | 0.009 / 0.029 / 0.058 | 0.39 | 0.002 | no (pilot has fewer) |
| iris-sclera contrast | 0.45 | -0.04 / 0.07 / 0.25 | 0.04 / 0.22 / 0.45 | 0.09 | 0.08 | no (pilot matches) |
| black share | 0.41 | 0.045 / 0.107 / 0.190 | 0.009 / 0.048 / 0.144 | 0.25 | 0.068 | yes, fewer black pixels |
| iris grey | 0.36 | 0.51 / 0.83 / 1.02 | 0.28 / 0.60 / 1.01 | 0.18 | 0.85 | no (pilot matches) |
| vignetting (corner / centre) | 0.33 | 0.22 / 0.32 / 0.44 | 0.16 / 0.39 / 0.74 | 0.24 | 0.30 | no (opposite sides) |
| sclera grey | 0.31 | 0.73 / 0.97 / 1.11 | 0.55 / 1.02 / 1.35 | 0.19 | 1.01 | |
| dark-line mean | 0.24 | 0.025 / 0.041 / 0.058 | 0.027 / 0.049 / 0.074 | 0.22 | 0.032 | no |
| eye in the frame (limbus radius, px) | 0.08 | 15.4 / 29.5 / 41.9 | 15.0 / 27.3 / 44.2 | 0.24 | 23.9 | |
| frame median grey | 0.07 | 153 / 178 / 200 | 156 / 178 / 200 | 0.07 | 178 | |
| pupil radius (px) | 0.05 | 5.8 / 9.3 / 14.4 | 5.3 / 9.6 / 15.4 | 0.26 | 7.5 | |

The anatomical-eye set gives the same order within 0.04 of every D. The pupil blob is found in 94% of real frames, 98%
of MPFB frames and 83% of pilot frames; the eye-region statistics cover those frames. A glint's size is left out: the
detector finds glints in only 48% of MPFB frames, and those are mostly iris fibres.

- **Four differences are near-tied at the top for the MPFB set** (D 0.55 to 0.60, about 0.03 apart with 2,000 frames a
  side, inferred): the renders are sharper, show no glint ring, have a 2.3 times stronger iris-sclera edge, and carry
  noise drawn over a much wider range than real frames show. Clipping is next; the look-matched point of
  `reports/phase2/mpfb-heads.md` already brought it from 21.8% to 6.9% without moving the gain (yaw 0.42 ± 0.06, "not a
  cause" by its rule), so I do not test it again.
- **Three plain suspects show no difference**: how much of the frame the eye fills (D 0.08), the pupil size (0.05)
  and the overall brightness (0.07).
- **Which differences every render set shares** (measured): the compression is the same in the pilot and the MPFB
  sets, so its cause should differ from real frames in the same direction in both. Glints, noise, the limbus step,
  clipping and the black share do; sharpness, the iris-sclera contrast and the iris grey do not (the pilot matches real
  frames on them), and the dark lines go opposite ways.

### 3. The factors, the verdict rule and the stop rule, written at 09:13 KST, before the first factor's training

**The four factors, largest D first** (MPFB set, the set being rebuilt): sharpness (0.60), the glint ring (0.57), the
iris-sclera edge (limbus step 0.56, with the iris-sclera contrast 0.45 and the iris grey 0.36), and noise (0.56).
Clipping (0.55) was tested before, so the next untested one, the lashes and brows (dark-line share 0.50), is the first
left out. Each factor changes one thing and rebuilds the 20-head 1,000-frame set, which trains with the reference
recipe (3 seeds).

How each factor's change is set (no gaze label, 400 frames of the main renders, or 200-frame trial renders of heads 0,
2, ..., 14, frames 0 to 24; `calibrate_look.py`, `calibrate_render.py`): the change must bring its own statistic's D to
at most half its old value. Sharpness: a camera blur of 1.5 to 3.0 px at 400 instead of 0 to 1.5 brings the median
sharpness from 1.85 to 1.31 (real 1.30), D 0.56 to 0.07. It also halves the dark-line share's D (0.50 to 0.16) and
lowers the limbus step's (0.54 to 0.44), since blur thins lashes and softens the limbus. Noise: a sigma of 0.006 to
0.012 instead of 0 to 0.03 brings the noise estimate from 3.50 to 2.54 (real 2.44), D 0.50 to 0.08.

**Verdict rule, the same for every factor** (3 seeds, both eyes, `label_ok`, the 6 validation subjects, gains from
`evaluate breakdown`; the reference set: 13.53 ± 0.15°, yaw gain 0.37 ± 0.01, pitch gain 0.17 ± 0.01):

- **A cause** if the mean yaw gain reaches at least 0.47 and the mean frame p50 falls to 13.03° or less. 0.47 is 0.10
  above the reference, ten of its seed SDs and above the 0.36 to 0.42 of every condition tried so far. 13.03° is 0.5°
  below the reference, about three of its seed SDs.
- **Moves the gain, not the error** if the yaw gain reaches 0.47 and the frame p50 does not fall to 13.03°.
- **Moves pitch only** if the yaw gain stays below 0.47 and the pitch gain reaches 0.25 (0.08 above the reference).
- **Not a cause** otherwise.

A look that no longer compresses the output would not give a gain of 1: the rendered pupil moves 1.38 times as far per
labeled degree as a real one, which caps a pupil reader's yaw gain on real frames near 0.72 (measured travel, inferred
cap). That is the same cap of 0.74 to 0.85 that the label-scale worker is checking, seen from the render side. I report
every gain as measured.

(Added at 09:36 KST, after the coordinator's message; nothing above changed.) The label-scale slice
(`reports/followup/label-scale.md`) puts one labeled VRGaze degree at about 0.85 degree of eye rotation in yaw (0.80 to
0.90) and 0.83 in pitch. So a model that reads the rotation perfectly has a VRGaze-label gain near 0.85 and 0.83. That
is the cap this report uses from here on; no gain is rescaled by it.

**Stop rule** (written before the first factor):

1. Stop all runs when my GPU use reaches 4.5 h, and report what is done.
2. Drop a factor, untested, if after one fix its rebuilt set fails `prepare`'s label check or its change does not bring
   its own statistic's D to half its old value.
3. Stop and look for the cause before any further run if a factor run's held-out renders score above 3° (the reference
   scores 1.62 to 1.74°): the training broke, not the look.
4. A factor that reaches "a cause" does not stop the others: the coordinator needs to know which of the four matter.

### Factor 1: sharpness, written at 09:13 KST, before its training

Change: `[look] blur_px` from 0 to 1.5 px to 1.5 to 3.0 px (Gaussian sigma at 400 px, before the 2x2 reduction), so the
renders are as sharp as real frames. Same renders, new camera look: `configs/mpfb_app_blur_vrgaze.toml` and
`configs/mpfb_app_blur_heads20_frames1000.toml`.

Expected (inferred): not a cause. The pilot is as sharp as real frames (D 0.06) and compresses the same, and within
the MPFB set the real model's gain on the renders does not change with the blur each frame draws (0.38, 0.38, 0.39 by
terciles). Yaw gain 0.35 to 0.42, frame p50 13.2° to 13.9°. A blurrier render could cost some pitch correlation,
since the lids carry part of the pitch cue.

### A correction to the glint statistic, made at 09:38 KST, after factor 1 started and before any result of it

The first glint detector measured a glint's size and elongation over its whole 9x9 window, so a second glint inside
the window made the first fail. Rendered glints sit closer together than real ones, so they failed more often. It now
measures the 4-connected spot that holds the peak (`own_spot` in `look_gap.py`; the first version is kept as
`look_gap_v1.py`). I reran the step-2 statistics with it on the same frames. Only the glint rows change: real frames
show a median of 5 glints (p10 1, p90 9; before 4), the MPFB set 0, and D rises from 0.57 to 0.66. **The glint ring
is now the largest difference, ahead of sharpness (0.60).** Factor 1 was already running; the order of testing does
not change what is tested.

### Factor 2: the glint ring, written at 10:00 KST, before its training

Change: `[leds] size` from 1 to 4 mm (the radius of each LED; a glint's size in the cornea grows with it) and
`[camera] samples` from 32 to 64. The cornea is a glass shader, which reflects only about 2% of camera samples, so at
32 samples a 4 mm glint renders as scattered white pixels; at 64 it is a solid disc (`peek_led4_samples.png`: the same
frames at 32, 64 and 128 samples). Same heads, gazes, lids, pupils, cameras and LED positions; a new render
(`configs/mpfb_app_glints_vrgaze.toml`, `data/mpfb/app_glints`).

Calibration on 200 trial frames (heads 0, 2, ..., 14, frames 0 to 24, `calibrate_render.py`): the glint count goes from
a median of 0 to 2 (real 5), D 0.69 to 0.43, and a glint covers 14 px at half height (real 10). 6 mm gives the same
count with 19 px glints, and 8 mm gives larger glints that the detector rejects (D 0.56). A control render with 1 mm
LEDs at 64 samples moves no statistic by more than 0.03 in D, so the extra samples alone change nothing the
statistics see.

**This misses my halving bar (D 0.33)**, and stop rule 2 says to drop such a factor. I test it anyway, and flag the
departure. By eye the 4 mm renders after the camera look show a ring of 2 to 7 solid glints of the real size
(`glint_sheet_led4.png`, `glint_sheet_led6.png`). Most glints the detector misses sit on the bright, fibrous MPFB iris
textures, where they fail its contrast test against the surrounding ring (`glint_why.py`: 4,552 of 7,318 bright local
maxima near the pupil fail it). The iris texture belongs to factor 3. If the glint factor is dropped, the strongest a
priori suspect goes untested.

Expected (inferred): not a cause, about one chance in four that it is. For a cause: glints are the one structure every
real frame shows near the pupil and the MPFB renders lack. Against: the pilot renders show some glints (median 2, D
0.51) and compress the same (yaw gain 0.36). Yaw gain 0.35 to 0.45, frame p50 13.0° to 14.0°. The glints move with the
cornea, so they may add a pitch cue: pitch gain up to 0.22.

Before its training I also run the real model on the new renders (no training, as in step 1). If its yaw gain on them
rises from 0.38 to 0.5 or more, the real model reads the glints, which would support the factor whatever the training
gives.

### Factor 3: the iris-sclera contrast, written at 10:03 KST, before its training and before any result of factor 2

By then I had seen factor 1's frame p50 (13.01 ± 0.45°, from `evaluate summary`) but not its gains. The same holds for
factor 2's paragraph above, written at 10:00.

Change: `[heads] iris_albedo` from 0.12 to 0.30 to 0.30 to 0.50, and `sclera_albedo` from 0.45 to 0.65 to 0.25 to 0.45.
Each head draws them from the same random numbers as before, so every other draw is unchanged. A new render at 32
samples (`configs/mpfb_app_iris_vrgaze.toml`, `data/mpfb/app_iris`).

Calibration on the same 200 trial frames, four settings tried (`try_irisA` to `try_irisD`; this is `try_irisC`): the
iris-sclera contrast goes from a median of 0.18 to 0.08 (real 0.07), D 0.41 to 0.17; the iris grey from 0.67 to 0.81 of
the frame median (real 0.83), D 0.30 to 0.24; the limbus step from 0.19 to 0.14 (real 0.09), D 0.54 to 0.38. The
contrast halves its D; the limbus step, by which I ranked the factor, does not. No setting I tried took the step's D
below 0.38: the rest of the step is the edge's sharpness (blur alone takes its D from 0.54 to 0.44) and the dark limbal
ring that the MPFB iris textures carry. I test it with that shortfall flagged, as for factor 2.

Expected (inferred): not a cause. Against: the pilot matches real frames on this contrast (D 0.09) and compresses the
same. For: across the 20 MPFB heads, the real model reads the renders at a higher gain where the head's iris is
brighter (r = +0.43). Yaw gain 0.35 to 0.45, frame p50 13.0° to 14.0°. I also run the real model on the new renders
before training, with the same reading as for factor 2.

### Factor 4: noise, written at 10:06 KST, before its training, with factor 1's frame p50 known and nothing else

Change: `[look] noise` from 0 to 0.03 to 0.006 to 0.012 (Gaussian sigma on the 0 to 1 scale, at 200 px). Same renders,
new camera look (`configs/mpfb_app_noise_vrgaze.toml`). Calibration on 400 main frames: the noise estimate goes from a
median of 3.50 to 2.54 grey levels (real 2.44), D 0.50 to 0.08. The rest of the statistics stay within 0.04 in D.

Expected (inferred): not a cause. The pilot carries the same noise range and compresses the same, and within the MPFB
set the real model's gain does not change with the noise each frame draws (0.39, 0.38, 0.38 by terciles). The weak
augmentation adds no noise, so the narrower range removes some variety: yaw gain 0.35 to 0.42, frame p50 13.3° to
13.9°.

### Factor 1 result: sharpness is not a cause (measured, 10:32 KST)

Commands: `data/_scratch/appearance-gap/run_factor.sh blur` (prepare, 3 seeds of `near_gaze.train`, `evaluate
summary`, `evaluate breakdown`), then `PYTHONPATH=. uv run --no-sync python data/_scratch/appearance-gap/row.py
<summary> <breakdown>`. Outputs in `data/_scratch/appearance-gap/runs/`. Seeds 12.61, 12.94, 13.50° frame p50; kept
epochs 287, 332, 359; held-out renders 1.66 to 1.74°; 128 images per step, no accumulation, peak VRAM 2.04 GiB, 522 to
560 s per seed by the run's own clock (the reference took 431 s; the CPU load average was 8 to 11 from other jobs, and
this recipe reads its batches on the CPU).

- 13.01 ± 0.45° frame p50, 0.52° below the reference: it meets the error bar (13.03°).
- Yaw gain 0.39 ± 0.05, short of 0.47; pitch gain 0.19 ± 0.02, short of 0.25. **By the rule, not a cause.**
- What the blur does improve is how closely the output follows the eye: r 0.87 and 0.71 (reference 0.85 and 0.67), and
  the frame p50 after a shared linear map and subject offsets falls from 9.23 to 7.99°. Five of six subjects improve,
  by 0.3 to 1.0° (id022 holds at 15.2°). The output still spans the same narrow range.
- As expected: the expectation was "not a cause, yaw gain 0.35 to 0.42"; the frame p50 came in 0.2° below the
  expected 13.2° to 13.9°.

### Step 5 rule, written at 11:04 KST, before any training result of factors 2 to 4

A factor **helps** if it meets either half of the cause rule: a mean frame p50 of 13.03° or less, or a mean yaw gain of
0.47 or more. Factor 1 helps by the first half. If at least one more factor helps, I train once, 3 seeds, on all the
factors that help together. Look factors join through `[look]`, so with only the glint renders among them no new render
is needed. With both the glint and the iris-sclera factor, the combination needs a new render with both scene changes
(about 41 min at 64 samples). Rule for the combination: the same verdicts as
for one factor. If it scores at least 0.3° below its best single factor, the factors add up.

### Factor 2 result: the glint ring is not a cause (measured, 12:02 KST)

Same commands with `glints`. Seeds 13.21, 13.82, 13.53°; kept epochs 340, 361, 317; held-out renders 1.70 to 1.72°;
peak VRAM 2.04 GiB; 454 to 498 s per seed.

- 13.52 ± 0.31° frame p50, the reference's 13.53°. Yaw gain 0.39 ± 0.02, pitch gain 0.15 ± 0.03. **By the rule, not a
  cause**, and it does not help.
- The yaw correlation rises from 0.85 to 0.89 ± 0.00 (the highest of any MPFB condition), and the pitch correlation
  falls from 0.67 to 0.62. The glints make the output follow the eye more tightly in yaw, at the same narrow range.
- As expected ("not a cause, yaw gain 0.35 to 0.45"); the pitch cue I allowed for did not appear.

### Factor 3 result: the iris-sclera contrast is not a cause (measured, 12:15 KST)

Seeds 13.21, 14.30, 13.79°; kept epochs 317, 331, 282; held-out renders 1.76 to 1.86°; 454 to 462 s per seed.

- 13.77 ± 0.55° frame p50, 0.24° above the reference. Yaw gain 0.39 ± 0.03, pitch gain 0.12 ± 0.04. **By the rule,
  not a cause**, and it does not help.
- The pitch reading gets worse: r 0.49 ± 0.13 (reference 0.67), pitch offset +3.99° (+1.98°). With the iris close to
  the sclera in grey, the dark pupil and the lids carry the vertical cue, and the bright sclera above and below the
  iris no longer frames it (inferred).
- As expected for the yaw gain and the verdict; the frame p50 is inside the expected 13.0° to 14.0°.

### Factor 4 result: noise is not a cause (measured, 12:02 KST)

Seeds 13.37, 13.70, 14.66°; kept epochs 317, 332, 321; held-out renders 1.63 to 1.72°; 456 to 535 s per seed.

- 13.91 ± 0.67° frame p50, 0.38° above the reference. Yaw gain 0.34 ± 0.03, pitch gain 0.15 ± 0.04, r 0.84 and 0.67.
  **By the rule, not a cause.** The narrower noise range costs a little, as expected.

### Two more seeds of factor 1, written at 12:05 KST, before they run

Factor 1 is so far the only factor that helps, and it clears the error bar by 0.02° on 3 seeds (12.61, 12.94, 13.50°;
reference 13.69, 13.40, 13.49°). Before more GPU goes to it or into a later MPFB set, I add seeds 3 and 4 of
`configs/mpfb_app_blur_heads20_frames1000.toml` (about 18 min of GPU). The verdict stays the 3-seed one written above.
The 5-seed mean says whether the gain in error is real: if it stays at 13.1° or below (more than 0.4° under the
reference), blur helps; if it rises above 13.3°, the 3-seed result was luck. I do not add seeds to the reference
runs, which belong to `reports/phase2/mpfb-heads.md`.

### Factor 1 with 5 seeds (measured, 12:27 KST)

Seeds 3 and 4: 13.10 and 12.38° (kept epochs 319 and 267, held-out renders 1.69 and 1.65°, 456 and 476 s). Over 5 seeds
12.91 ± 0.43°, 0.62° below the reference: by the rule written at 12:05, blur helps. `evaluate breakdown` over the 5
seeds (`breakdown_mpfb_app_blur_5seeds_val.md`, 49 s of GPU): yaw gain 0.40 ± 0.04, pitch gain 0.19 ± 0.02, r 0.87 and
0.71. The verdict stays "not a cause".

### The factor sets as built (measured, label-free, 10:45 KST)

The full sets, 2,000 random frames each against the same 2,000 real frames (`look_gap.py
data/_scratch/appearance-gap/look_gap_factors.npz 2000 real data/cache/mpfb/app_blur_h20f1000 ...`, then `rank.py`;
output `rank_factors.txt`). D of each factor's own statistic, and of the statistics it also moved by 0.05 or more:

| set | own statistic: D before, after | real p50 | set p50 | other statistics moved (D before, after) |
| --- | --- | ---: | ---: | --- |
| 1 sharpness (`app_blur`) | sharpness 0.60, 0.08 | 1.30 | 1.34 | dark-line share 0.50, 0.18; limbus step 0.56, 0.48; glints 0.66, 0.88 (blur flattens the few bright spots) |
| 2 glints (`app_glints`) | glints 0.66, 0.41 | 5 | 2 (p90 6) | glint size, 13.8 px against real 10 |
| 3 iris-sclera (`app_iris`) | iris-sclera contrast 0.45, 0.24; limbus step 0.56, 0.42 | 0.07; 0.089 | 0.13; 0.154 | iris grey 0.36, 0.21; sclera grey 0.31, 0.25; glints 0.66, 0.77 (a brighter iris hides the odd spot the detector found) |
| 4 noise (`app_noise`) | noise 0.56, 0.14 | 2.44 | 2.63 | none |

Both render sets passed `prepare`'s label check on all 20,000 frames. Render time with 3 Blender processes under the
lock: glints 40.9 min (64 samples), iris-sclera 23.7 min (32 samples).

**The real model on the glint renders** (measured, 10:55 KST, `real_on_renders.py
data/_scratch/appearance-gap/real_on_app_glints.json data/cache/mpfb/app_glints_h20f1000`, 30 s of GPU): yaw gain 0.45 ±
0.08 (0.38 on the reference renders), pitch gain 0.41 ± 0.02 (0.37), r 0.72 ± 0.05 and 0.58 ± 0.02 (0.66 and 0.56),
pitch offset +8.6° (+9.4°), frame p50 13.43 ± 1.48° (14.78°). It reads the glint renders a little better, short of
the 0.5 I set before the run.

The same check on the two look sets (11:13 KST, `real_on_app_blur_noise.json`, 34 s): on the blurred renders yaw gain
0.42 ± 0.07, pitch 0.40 ± 0.04, r 0.69 and 0.58; on the noise set 0.38 ± 0.08, 0.38 ± 0.03, r 0.66 and 0.55, the
reference renders' values. On the iris-sclera set (11:15 KST, `real_on_app_iris.json`, 29 s): 0.38 ± 0.07, 0.37 ±
0.03, r 0.66 and 0.55, also unchanged.

### Tests and checks (measured)

- `uv run --no-sync pytest -q tests/test_mpfb.py`: 31 passed in 9.7 s, exit 0, after the last edit (12:35 KST). The
  plan-hash test of the four existing render configs passes unchanged.
- `uv run --no-sync pytest -q`: 150 passed in 227 s (12:22 KST). The only later edit was to `tests/test_mpfb.py`, rerun
  above.
- Each new test fails when its behaviour breaks: a config declared with the wrong keys, a declared key the config does
  not change, an undeclared config, and a training config with another learning rate
  (`PYTHONPATH=. uv run --no-sync python data/_scratch/appearance-gap/mutate_tests.py`, by monkeypatch, nothing edited).
- Every frame of both new render sets passed `prepare`'s check against Blender's posed eye (0.01°).
- Every factor run's held-out renders scored 1.63 to 1.86°, inside stop rule 3's 3° (reference 1.62 to 1.74°).
- `reports/followup/appearance-gap-look.jpg` is 256 KB; I looked at it.

## Decisions

- **I ranked the differences by the Kolmogorov-Smirnov distance between 2,000 real and 2,000 rendered frames.** It is
  bounded, needs no common unit, and does not care which way a difference points. The statistics are taken on the
  200 px images the model reads, after the camera look.
- **I tested the four largest untested differences and left out clipping**, which `reports/phase2/mpfb-heads.md`
  already tested (look-matched point, "not a cause"). The lashes and brows (dark-line share, D 0.50) came fifth and
  are untested.
- **I corrected the glint detector once**, at 09:38, after factor 1 had started and before any result: it measured a
  glint's shape over a window that could hold a second glint. The correction moved glints from second to first in the
  ranking. I report both versions (`look_gap_v1.py`, `look_gap.py`).
- **I tested the glint and iris-sclera factors although their own statistic missed the halving bar** (glints D 0.66
  to 0.41, limbus step 0.56 to 0.42; the iris-sclera contrast itself went 0.45 to 0.24). Stop rule 2 says to drop
  such a factor. I judged the shortfall to come from the measure (glints hidden in bright iris texture) and from
  another factor (edge sharpness), and that dropping the two strongest render-side suspects would leave the question
  open. Flagged where each factor is written up.
- **Glints are rendered, not painted on.** Larger LEDs and more samples keep each glint where the cornea puts it and
  hide it where a lid or the face blocks the LED. Painting glints onto the images would have cost no GPU, but it needs
  the cornea's shape and the lids' cover per frame, which only the renderer has. The render cost 41 min of GPU.
- **Every factor uses keys the renderer and the adapter already read** (`[look] blur_px` and `noise`, `[heads]
  iris_albedo` and `sclera_albedo`, `[leds] size`, `[camera] samples`). So I changed no code, and every existing config
  gives the same plan and cache by construction. The new tests pin what each new config changes.
- **The real model on each factor's renders** was not asked for. It costs 30 s of GPU per set and says, without
  training, whether a change makes the renders read more like real eyes to a model trained on real eyes.
- **Three Blender processes for the full renders**, against two in the earlier slices: 8.1 frames per second at 64
  samples (glints) and 14.0 at 32 (iris-sclera). I did not time two processes at 64 samples.
- **The factor seeds ran interleaved**: each run took the GPU lock once, so the seeds of factors 2 to 4 alternated.
  Every run had the GPU to itself while it held the lock.

## Open questions

- **What compresses the output, if no plain look difference does?** Step 1 says the compression is symmetric: each
  domain's model reads the other at a fraction of the scale. Untested here: the lashes and brows (D 0.50, fifth), the
  sclera still clipping white in many iris-set frames (sclera grey D 0.25 after the change), skin texture, and the
  real model's +9° pitch offset on the renders, which points at the camera or eye placement rather than the look.
- **Would blur and glints together score better after calibration?** Both raise the correlation (r yaw 0.87 and 0.89)
  without moving the gain, and Phase 3's 9-frame calibration rewards correlation. The step-5 rule did not trigger, so I
  did not run it, and GazeNet runs save no predictions to calibrate.
- **The glint ring is only part-matched.** The renders show a median of 2 detected glints against 5 in real frames
  (D 0.41). The rest sit on bright MPFB iris textures or behind lids. A full match would need darker, smoother irises
  or brighter glints, which overlaps factor 3.
- **The iris-sclera factor moved the pitch reading** (r 0.67 to 0.49) though it was meant as a yaw-neutral look
  change. Why is inferred, not tested.
- Contract and harness: no change needed to `near_gaze/cache.py`, `near_gaze/gaze.py`, `near_gaze/train.py` or
  `near_gaze/evaluate.py`. No new package.

## Recommendation

Stop testing plain look differences one at a time as the way to fix the gain. The four largest, each matched toward
real frames, leave the yaw gain at 0.34 to 0.40 (reference 0.37, cap 0.85), and the step-1 diagnostic shows the same
compression in the other direction.

- **Keep the camera blur for later MPFB sets** (`[look] blur_px = [1.5, 3.0]`, `configs/mpfb_app_blur_vrgaze.toml`):
  it costs nothing (a `prepare` run), takes 0.62° off the uncalibrated error over 5 seeds and tightens the reading. It
  does not concern the Phase 3 teacher or the Phase 4 student: they trained on the Swirski pilot, which is already as
  sharp as real frames (D 0.06). So nothing here asks for a rerun of either, and no test subject needs scoring.
- **To fix the gain without labels, act on the output scale, not the look.** The outputs follow the eye at r 0.85 to
  0.89 and only their range is short. A label-free rescale from one fact about the device, such as the angular layout
  of the display targets (listed in `docs/topics/synthetic-real-gap.md` as untried), would test that directly.
  Until then, Phase 3's 9-frame calibration remains the measured fix.
- If the coordinator wants one more look test, the next is the lashes and brows (D 0.50, untested), or blur and glints
  together scored after the 9-frame calibration.
