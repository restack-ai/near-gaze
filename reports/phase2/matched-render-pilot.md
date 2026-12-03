# Phase 2 slice: matched-render-pilot

Goal: answer one question. Does a render that matches the VRGaze camera transfer to real VRGaze images? Phase 2
found that RIT-Eyes S-General does not. Trained on it, `GazeNet` scores 17.12 ± 0.55° frame p50 on the 6 VRGaze
validation subjects, against 18.56° for a constant guess. No S-General frame shows the VRGaze view.

Result (measured, 3 seeds, both eyes, `label_ok`, the 6 validation subjects): `GazeNet` trained on 4,000 Swirski
renders through the estimated VRGaze camera (3,200 train, 800 pick the epoch) scores 13.89 ± 0.25° frame p50 and 12.82
± 0.14° E50U50. S-General scores 17.12 ± 0.55° and 16.52 ± 0.15° on the same frames. By the rule I wrote before the
first run, the transfer is partial, better than 15° and worse than 10°. The matched view gives the model a pitch
signal (within-subject correlation 0.71, S-General 0.11) and a stronger yaw signal (0.88, S-General 0.70). But its
output spans a third of the true yaw range and a quarter of the pitch range. Offsets carry a quarter of the squared
error, and a linear map carries almost all the rest. Neither four times the frames nor labels scaled to the real pupil
motion changes the number.

Recommendation: stop. One matched head is not enough, and a larger render of it would not help. Keep the fitted
camera, and spend the next render on more heads and eyes (Recommendation, at the end).

The camera was fitted without gaze labels. I used labels of training subjects three times, each flagged below: to
check the fit afterwards, for a label-fitted camera that I did not use, and for one diagnostic run.

VRGaze has no license. Every number on VRGaze images below is research evaluation only. The renderer is the
Swirski eyemodel: MIT code and a CC0 head.

## What exists

| file | what it is |
| --- | --- |
| `scripts/setup_render.sh` | Installs Blender 4.5.17 LTS from blender.org under `/data/near-gaze/tools/`, after `sha256sum -c` against the published `blender-4.5.17.sha256`, and clones the eyemodel pinned to `68d9111` (the merge of the Blender 4.x port, pull request #6). Safe to rerun. |
| `scripts/render_swirski.py` | Runs inside Blender. Sets the scene up once and renders every frame of a plan in one process, on OptiX. Follows the repository's `blender_script.py.template`, but loads the `.blend` with `--disable-autoexec`. Writes a 16-bit PNG and a JSON per frame with Blender's own record of the posed eye bone and the projected pupil. Resumes a stopped job. |
| `near_gaze/datasets/swirski.py` | `plan` draws each frame's scene from a config. `render` runs Blender processes and restarts one that runs out of GPU memory. `prepare` checks every frame's label against Blender's eye bone, draws the camera look, and writes a cache: 200x200, one eye slot, `mirrored=(False,)`, `label_kind="rendered"`, the visual axis as the label and the optical axis as `extra_optical_axis`. `--first N` keeps the first N planned frames, and `--label-scale` scales the label's yaw and pitch for the diagnostic. |
| `tests/test_swirski.py` | 6 tests, listed under What I verified. |
| `configs/swirski_vrgaze.toml` | The estimated VRGaze camera, the LED ring, the variation ranges, and the camera look. |
| `configs/swirski_pilot.toml` | The primary experiment. `configs/swirski_pilot_{1k,2k}.toml` train on the first 1,000 and 2,000 frames with the same number of steps. `configs/swirski_pilot_scaled.toml` is a diagnostic that scales the labels (see the expectations). |

Outside the repo: Blender and the clone under `/data/near-gaze/tools/`, the 4,000 renders under
`data/swirski/pilot/` (1.0 GB), the caches under `data/cache/swirski/`, run outputs under `runs/swirski_*`, and
evidence scripts and their outputs under `data/_scratch/matched-render-pilot/`.

## How to run it

```
bash scripts/setup_render.sh
uv run --no-sync python -m near_gaze.datasets.swirski plan --config configs/swirski_vrgaze.toml --out data/swirski/pilot
uv run --no-sync python -m near_gaze.datasets.swirski render --src data/swirski/pilot --jobs 1
uv run --no-sync python -m near_gaze.datasets.swirski prepare --src data/swirski/pilot --out data/cache/swirski/pilot
for s in 0 1 2; do uv run --no-sync python -m near_gaze.train --config configs/swirski_pilot.toml --seed $s; done
uv run --no-sync python -m near_gaze.evaluate summary runs/swirski_pilot
uv run --no-sync python -m near_gaze.evaluate breakdown runs/swirski_pilot
```

The data-size points and the diagnostic use caches built from the same renders, then train like the primary:

```
uv run --no-sync python -m near_gaze.datasets.swirski prepare --src data/swirski/pilot --out data/cache/swirski/pilot_1k --first 1000
uv run --no-sync python -m near_gaze.datasets.swirski prepare --src data/swirski/pilot --out data/cache/swirski/pilot_2k --first 2000
uv run --no-sync python -m near_gaze.datasets.swirski prepare --src data/swirski/pilot --out data/cache/swirski/pilot_scaled --label-scale 1.49,1.71
uv run --no-sync python -m near_gaze.train --config configs/swirski_pilot_1k.toml --seed 0
```

Each Blender process holds about 1.8 GB of GPU memory. A second process may cut the render time when the GPU has
room (not measured). A change to `[look]` needs only `plan` and `prepare` again, because `plan` keeps the renders
when the scene is unchanged. The camera fit that produced `configs/swirski_vrgaze.toml` is
`data/_scratch/matched-render-pilot/scripts/fit_camera.py`. How the camera was estimated gives its command.

## What I verified

### Expectations written before any training run

Written at 21:02 KST on 2026-12-02. The dated paragraphs after the expectations came later, each before the first
training run at 22:30. At 21:02, `configs/swirski_pilot.toml` was written and the scene of
`configs/swirski_vrgaze.toml` was fixed. Its `[look]` section changed at 21:04, 21:06, and 21:27 (see Fixes from the
side-by-side look). The 4,000-frame render was running. No model had been trained on the pilot renders, and no
prediction on a VRGaze image existed. Two CPU smoke runs of 2 epochs on 180 renders, scored only on renders, had
checked the pipeline.

What I knew: S-General scores 17.12 ± 0.55° frame p50 on the 6 validation subjects (both eyes, `label_ok`). Straight
ahead scores 18.56° there. The supervised seed 0 kept an epoch at 4.44° on the same frames. The label-free camera
fit, checked afterwards against the labels of the 8,245 training frames it used, follows 0.73 of the labeled yaw and
0.52 of the labeled pitch within a session. The renders use that camera, so the rendered eye moves its pupil
about 1.4 times (yaw) and 1.9 times (pitch) as far per labeled degree as the real eyes do. A predictor that outputs
the label scaled by (0.73, 0.52) scores 6.73° on these frames.

Rule for the verdict, 3 seeds, both eyes, `label_ok`, frame p50 on the 6 validation subjects:

- **Matched renders transfer** if the mean is at most 10°, which is 7° below S-General, and the within-subject
  correlation of predicted with labeled yaw and of predicted with labeled pitch are both at least 0.8.
- **They do not transfer** if the mean is at least 15° or the pitch correlation is below 0.5, which is where
  S-General sits (17.12°, pitch correlation 0.11).
- Between the two, the transfer is partial, and the breakdown says what limits it.

Expectations:

- Frame p50 between 7° and 12°. The gain mismatch alone costs 6.7°, so the raw number cannot go much below that.
- Yaw gain near 0.7 and pitch gain near 0.5, with both correlations above 0.8. The error after a shared linear map
  and per-subject offsets far below the raw error.
- A global pitch offset near -1.7°: the camera check put the label 3.2° above the optical axis, and the renders
  use a population kappa of 1.5°. Per-eye yaw offsets near -3.6° (left slot) and +3.6° (right slot) for the same
  reason (5° kappa against 1.4°), cancelling in the mean of both eyes.
- Held-out renders: frame p50 between 1° and 4° at the kept epoch.

Added at 21:07, before any training run, for the data-size points (`configs/swirski_pilot_{1k,2k}.toml`, 1 seed
each): if the 1,000-frame model scores within 1° of the 4,000-frame model on the validation subjects, the number of
frames is not what limits the transfer, and a larger render of the same head would not help much.

Corrected at 21:16, before any training run. The label check above included frames that `label_ok` drops, and
label noise in those frames flattens a fitted slope. On the 7,060 `label_ok` frames of the same fit, the fitted
optical axis follows 0.86 of the labeled yaw and 0.59 of the labeled pitch (correlations 0.66 and 0.68), and sits
1.1° temporal and 3.1° below the label. So the expected gains are near 0.85 for yaw and 0.6 for pitch, and the
gain-only reference with (0.86, 0.59) scores 5.29°. The verdict rule does not change.

Added at 21:29, before any training run. The renders move the pupil 2.34 px per labeled degree of yaw and 2.28 of
pitch at 400 px, measured on 10 renders through the nominal camera. Real left eyes of the 55 training subjects move
it 1.57 and 1.33 px (median over 337 sessions, `label_ok` frames), in the same directions to within 1°. So the
rendered pupil moves 1.49 times (yaw) and 1.71 times (pitch) as far per labeled degree, and a model that reads
the pupil position should follow about 0.67 of the labeled yaw and 0.58 of the labeled pitch. A diagnostic run,
`configs/swirski_pilot_scaled.toml`, trains on the same renders with each label's yaw and pitch scaled by 1.49 and
1.71. It uses VRGaze labels of training subjects, so it is not a label-free result. Expectation: gains near 1 and a
frame p50 at least 2° below the primary, if the pupil position carries most of what the model reads. If the frame
p50 does not drop, the rendered and real eyes differ in more than the motion scale.

Changed at 22:11, before any training run. The supervised baseline started its seed 2 at 22:09, so the GPU held two
other trainings and the desktop, with 3.6 GB free once the render ends. A step of 256 images peaked at 3.85 GiB in
the S-General runs. All `configs/swirski_pilot*.toml` now take 128 images per step: 25 steps per epoch, 10,000
steps for the primary, close to the S-General runs' 9,360. The data-size points keep 10,000 steps. Nothing else in
the recipe or in the expectations changes.

### Primary result: the 6 validation subjects, 3 seeds (measured)

Commands: the training loop under How to run it (run by `data/_scratch/matched-render-pilot/scripts/run_all.sh` and
`run_rest.sh`, log `data/_scratch/matched-render-pilot/runs/queue.log`), then `evaluate summary` and `evaluate
breakdown` on `runs/swirski_pilot` (`runs/summary_pilot.md`, `runs/breakdown_pilot_val.md` under the same folder).
Both eyes, 48,302 `label_ok` frames of id003, id022, id025, id037, id202, and id214. No test subject was scored.

| model | frame p50 | frame p95 | E50U50 | subject medians |
| --- | ---: | ---: | ---: | --- |
| matched renders, 3,200 training frames | 13.89 ± 0.25° | 29.45 ± 1.54° | 12.82 ± 0.14° | 10.9° to 18.4° |
| S-General, 40,000 training frames (`reports/phase2/synthetic-baseline.md`) | 17.12 ± 0.55° | 32.59 ± 0.59° | 16.52 ± 0.15° | 13.0° to 19.6° |
| straight ahead, no image (`out/references_val.txt`) | 18.56° | 29.17° | 19.16° | |
| supervised baseline, seed 0, at the epoch these frames picked | 4.44° | | | |

- **By the rule written before the runs, the transfer is partial.** The frame p50 of 13.89° lies between the
  10° that would count as transfer and the 15° that would count as none. The yaw correlation reaches 0.88, above the
  bar of 0.8. The pitch correlation reaches 0.71, below 0.8 but far above S-General's 0.11.
- The matched renders beat S-General by 3.2° in frame p50 and 3.7° in E50U50, each more than five seed SDs, on a tenth
  of the frames.
- On `static&label_ok` (709 fixation frames) the pilot scores 12.75 ± 0.27° frame p50.
- Every seed learned the render task. The 800 held-out renders score 0.58°, 0.58°, and 0.59° at the kept epochs
  369, 388, and 397 of 400.
- Run facts: 808 to 1,034 s per seed, 1,435 to 2,107 images per second in training, peak VRAM 1.48 to 2.04 GiB, all
  with the GPU shared by the supervised seed 2 and another worker's training.

### The model follows the eye at a third of the range (measured; correction rows are diagnostics)

Each correction is fitted on the frames it is scored on, as in `reports/phase2/synthetic-baseline.md`. Same frames
for both models.

| both eyes, `label_ok`, 3 seeds | matched renders | S-General |
| --- | ---: | ---: |
| frame p50, raw | 13.89 ± 0.25° | 17.12 ± 0.55° |
| minus the global offset | 13.07 ± 0.05° | 16.46 ± 0.43° |
| minus subject offsets | 12.32 ± 0.23° | 15.77 ± 0.48° |
| minus a shared linear map and subject offsets | 7.29 ± 0.29° | 13.91 ± 1.28° |
| predicted yaw per labeled yaw | 0.36 ± 0.02 | 0.20 ± 0.00 |
| predicted pitch per labeled pitch | 0.23 ± 0.02 | 0.01 ± 0.07 |
| within-subject correlation, yaw | 0.88 ± 0.01 | 0.70 ± 0.03 |
| within-subject correlation, pitch | 0.71 ± 0.02 | 0.11 ± 0.30 |
| global offset, yaw and pitch | +0.78 ± 0.23°, -6.49 ± 0.62° | +0.94 ± 0.25°, -4.65 ± 4.47° |
| RMS of the residual: global, subject, scatter | 6.5°, 5.3°, 14.4° | 5.2°, 5.2°, 18.1° |
| RMS inside the scatter: shared map, what is left | 13.8°, 4.1° | 17.5°, 4.4° |
| left eye (slot 0) frame p50, yaw offset | 13.78 ± 0.45°, -3.37 ± 0.96° | 18.09 ± 0.70°, +2.73 ± 1.69° |
| right eye (slot 1) frame p50, yaw offset | 15.42 ± 0.42°, +4.95 ± 0.51° | 18.66 ± 0.52°, -0.87 ± 1.50° |
| slot 0 pitch per labeled yaw (cross-talk) | -0.01 ± 0.02 | -0.20 ± 0.04 |

- **The predictions follow the eye.** Within a subject, predicted yaw correlates 0.88 with the label and predicted
  pitch 0.71. S-General had no pitch signal (0.11). The matched view gave the model one.
- **But the output spans a third of the yaw range and a quarter of the pitch range.** Squared, the residual is 15%
  global offset, 10% subject offsets, and 74% scatter, and 92% of the scatter is the shared linear map. What a
  linear map cannot fix is 4.1° RMS. A shared map and subject offsets, fitted on these frames, bring the frame p50
  to 7.29°. That row is a diagnostic, not a result. It shows what a per-user calibration could reach (see
  `research.md` section 5, which keeps calibration separate).
- **The motion scale explains about half of the compression.** The rendered pupil moves 1.49 times (yaw) and 1.71
  times (pitch) as far per labeled degree as a real one, which alone would give gains of 0.67 and 0.58. The
  measured gains are 0.36 and 0.23, so another factor of about 0.5 (yaw) and 0.4 (pitch) comes from somewhere else.
  A model that sees out-of-domain images often shrinks its output toward the training mean (inferred, not tested).
- **The per-eye yaw offsets have the size and sign the label convention predicts.** The renders use a kappa of 5°,
  and the camera check put VRGaze's label 1.1° nasal of the optical axis, so the expectation was about -4° in the
  left slot and +4° in the right slot. The pilot gives -3.4° and +5.0°, and the mean of both eyes cancels them to
  +0.8°.
- **The pitch offset of -6.5° is larger than the -1.6° the camera check predicted.** It is stable over seeds (SD
  0.6°) and varies by subject from -12.6° to +4.0°. The model reads real eyes as looking lower than they do. I did
  not find the cause.
- **The camera turn is gone.** S-General's left eye mixed -0.20 of yaw into pitch. The pilot mixes -0.01.

### More frames and a matched motion scale do not help (measured, 1 seed each)

Same validation frames, both eyes, `label_ok`. Each row trains 10,000 steps of 128 images.

| run | training renders | frame p50 | frame p95 | E50U50 | held-out renders |
| --- | ---: | ---: | ---: | ---: | ---: |
| `swirski_pilot_1k`, seed 0 | 800 | 13.70° | 25.07° | 13.04° | 1.44° |
| `swirski_pilot_2k`, seed 0 | 1,600 | 13.39° | 25.79° | 12.77° | 0.87° |
| `swirski_pilot`, seed 0 | 3,200 | 13.64° | 27.88° | 12.98° | 0.58° |
| `swirski_pilot`, 3 seeds | 3,200 | 13.89 ± 0.25° | 29.45 ± 1.54° | 12.82 ± 0.14° | 0.58° to 0.59° |
| `swirski_pilot_scaled`, seed 0: labels scaled by 1.49 (yaw) and 1.71 (pitch) | 3,200 | 14.54° | 34.75° | 12.74° | 0.95° (scaled degrees) |

- **Frames are not what limits the transfer.** Four times the renders cut the held-out render error from 1.44° to
  0.58°, but leave the VRGaze error where it was: 13.70° with 800 training renders, 13.39° with 1,600, and
  13.89 ± 0.25° with 3,200. By the rule written before the runs (within 1°), a larger render of this head would not
  help much.
- **Matching the motion scale does not help either.** With the labels scaled so that the rendered pupil moves as far
  per labeled degree as a real one, the frame p50 is 14.54°, not the 2° drop the expectation asked for. Per subject
  it helps id202 (11.0° to 7.3°) and hurts id037 (17.7° to 25.2°) and id025 (14.5° to 18.5°), because scaling the
  output also scales each subject's offset. So the compression is not only the eyemodel's pupil motion. I dropped scaled
  seeds 1 and 2 at 23:35 because seed 0 had answered the question, and ran its breakdown on that one seed
  (`runs/breakdown_pilot_scaled_val.md`). The gains rise as the scale predicts, from 0.36 to 0.51 for yaw and from
  0.23 to 0.43 for pitch, with the same correlations (0.85 and 0.71). But the offsets grow with them. The global
  pitch offset goes from -6.5° to -10.3°, and the subject offsets from 5.3° to 9.4° RMS. With each subject's offset
  removed, the scaled model reaches 9.12° against the primary's 12.32°, so a one-point calibration would favour it
  (diagnostic, 1 seed).
- The breakdowns of the data-size points (`runs/breakdown_pilot_{1k,2k}_val.md`, 1 seed each) show the same
  compression at every size. For 800, 1,600, and 3,200 training renders, the yaw gain is 0.32, 0.35, and 0.36, and the
  pitch gain 0.29, 0.27, and 0.23. The pitch correlation falls from 0.83 and 0.81 to 0.71 ± 0.02. More renders of one
  face seem to tie the model's pitch to cues of that face (inferred from one seed per size).
- For comparison, another slice is measuring the same question inside S-General
  (`runs/riteyes_heads_*/seed0/metrics.json`, seed 0, work in progress, `reports/phase2/head-count.md`). On 4 unseen
  S-General heads, 2,000 frames of 1 head score 7.74°, and 2,000 frames spread over 16 heads score 3.72°. There too
  the number of heads, not of frames, sets the error.

### Expectations against results

| expectation written before the runs | result |
| --- | --- |
| frame p50 between 7° and 12° | 13.89 ± 0.25°: worse than expected |
| yaw gain near 0.7 (0.85 after the correction), pitch gain near 0.5 (0.6) | 0.36 and 0.23: half of what the motion scale predicts |
| both correlations above 0.8 | yaw 0.88, pitch 0.71: pitch misses |
| error after a shared map and subject offsets far below the raw error | 7.29° against 13.89°: as expected |
| global pitch offset near -1.7° | -6.49°: almost four times larger |
| per-eye yaw offsets near -3.6° and +3.6°, cancelling in the mean | -3.37° and +4.95°, +0.78° in the mean: as expected |
| held-out renders between 1° and 4° | 0.58° to 0.59°: better than expected |

### How the camera was estimated (measured; the fit used no gaze label)

The release publishes no camera numbers. It does publish, for every image, the pupil centre and 10 glints with a
visibility flag (`metadata_train_features.csv`). Those positions, the eyemodel's own eye, and one fact from the
headset photo (CVPR supplement Fig. 9: the camera sits at the lower outer corner of the lens ring) fix the camera.

Evidence that needs no fit, from 201,732 left-eye frames of the 55 training subjects (every 5th pair;
`data/_scratch/matched-render-pilot/scripts/ring_stats.py`, output `out/ring_stats.txt`):

- The glint ring has a median radius of 31 px at 400 px and an axis ratio of 0.78. Its centre sits within 3 px of
  the pupil centre.
- The 10 glints form two groups of five, about 30° apart, with gaps of about 58° at the top and bottom of the image.
  So the LEDs ring the lens with a gap at the camera and one opposite it.
- Per-subject median ring radii span 27 to 54 px (5th to 95th percentile over subjects), and per-subject median
  pupil positions span 61 px in x and 80 px in y. The headset sits differently on each subject by millimetres.

The fit (`data/_scratch/matched-render-pilot/scripts/fit_camera.py`, output `out/fit_L.txt` and
`out/camera_fit_L.json`):

- Model, in the eyemodel frame: the eyemodel's cornea sphere (radius 7.92 mm, centre 5.58 mm along the optical
  axis), a pupil centre at a fitted depth along the optical axis, 10 point LEDs on a ring around the lens axis, a
  pinhole camera, and an eye position per session (the headset comes off between sessions). Each glint is the point
  of the cornea sphere where the LED reflects into the camera.
- Unknowns: camera position, aim, roll, and focal length; ring depth, radius, and LED azimuths; pupil depth; eye
  position per session; optical-axis yaw and pitch per frame. No gaze label enters.
- Data: 8,250 left-eye frames, 150 from each of the 55 training subjects (338 sessions), each with at least 6
  visible glints. No frame of the 6 validation or 7 test subjects.
- Gauge: the images fix the camera relative to the eye, but not the head's "forward" and "up". The fit takes the lens
  axis as forward and puts the camera azimuth at 45° below the temporal horizontal, from the photo.
- Command: `uv run --no-sync python -I data/_scratch/matched-render-pilot/scripts/fit_camera.py --eye L --steps 3000
  --per-subject 150` (64 s on 4 CPU threads).

| result | value |
| --- | --- |
| residual, pupil centre, p50 and p95 | 0.50 px, 1.14 px at 400 px |
| residual, visible glints, p50 and p95 | 1.84 px, 7.2 px |
| camera position from the mean eye centre | 36.7 mm away: 30.7 mm forward, 14.6 mm temporal, 13.9 mm down; 33° off the forward axis |
| camera aim | at a point 11.6 mm in front of the eye centre and 2.8 mm up: it looks up and nasally |
| field of view | 62° (focal length 332 px at 400 px) |
| roll | the head's "up" appears 34° counter-clockwise from image right, the head's temporal side at -33° |
| LED ring | radius 20.6 mm, 31.8 mm in front of the eye centre; azimuths 112°, 80°, 48°, 15°, -17°, -70°, -103°, -136°, 192°, 161° |
| fitted pupil depth | 11.3 mm in front of the eye centre (the eyemodel's pupil sits at 12.0 mm) |
| eye position per session, SD | 2.1, 3.3, 2.7 mm (left-right, forward-back, up-down) |

Checks:

- The mirrored right eye (`--eye Rf`, `out/fit_Rf.txt`) gives the same camera. The forward vector matches to 0.01
  and the up vector to 0.02. The focal length is 1.5% shorter, the LED azimuths agree within 2.5°, and the residuals
  are the same (0.50 px pupil, 1.89 px glint). One rendered left-eye camera serves both eye slots.
- The azimuth gauge cannot be read from the images. With the camera at -35°, -45°, or -55°, the glint residual is
  1.84 px each time (`out/fit_L_az-35.txt`, `out/fit_L_az-55.txt`).
- **Check against labels, after the fit (a departure from label-free; labels of training subjects only).** I read
  the target labels of the 7,060 fitted frames that pass `label_ok` and compared them with each frame's fitted
  optical axis, within each session. The fitted yaw follows the labeled yaw at a gain of 0.86 and the fitted pitch
  the labeled pitch at 0.59, with correlations of 0.66 and 0.68 and a residual of 4.5° p50. The mirrored right eye
  gives 0.92 and 0.61. So the eyemodel's eye, seen through the fitted camera, moves its pupil about 1.2 times (yaw)
  and 1.7 times (pitch) as far per labeled degree as a VRGaze eye does. The fitted per-frame gaze is noisy, so these
  gains carry a few hundredths of uncertainty at least (not measured). Measured on rendered images instead, the
  ratios are 1.49 and 1.71 (the note at 21:29 above).
- The label check also reads the azimuth gauge. The antisymmetric part of the map is a turn of -5.5° with the camera
  at -45°, +3.5° at -35°, and -15.6° at -55°. The labels prefer about -39°. The renders use -45°, so their label
  frame sits about 5° turned from VRGaze's, which costs about 0.1° per degree of gaze off centre (inferred).
- The mean fitted optical axis sits 1.1° temporal and 3.1° below the label.
- **A label-fitted camera (departure, not used).** Fitting the same model with each frame's gaze fixed to its label
  plus a per-session offset matches the labeled pupil motion: 1.40 px per degree of yaw and 1.41 of pitch, against
  1.57 and 1.33 on the training subjects (`out/px_per_degree.txt`). But it needs a 75° field of view, and through it
  the eyemodel's eye covers about half the width of a real VRGaze eye
  (`data/_scratch/matched-render-pilot/cmp1/compare.png`). The eyemodel's eye cannot match both the real eye size and
  the real pupil motion per labeled degree. I kept the label-free camera, which gets the size closer, and wrote the
  gain mismatch into the expectations.

### The label is the visual axis, and the conversion holds on rendered frames (measured)

The eyemodel aims the eye's optical axis at the target. VRGaze labels are fixation targets, which a real eye fixates
with its visual axis. So the cache label is the visual axis, which is the optical axis turned in the eye's own frame
by a population angle kappa, 5° nasal and 1.5° up (the values of Guestrin and Eizenman 2006). No VRGaze label sets it.
`extra_optical_axis` keeps the optical axis. The camera check above puts the mean VRGaze label 1.1° nasal and 3.1° up
from the fitted optical axis, so the population kappa is about 4° off in yaw for each eye. That offset has opposite
signs in the two eye slots and cancels in the mean of both eyes.

- **Every rendered frame is checked.** `prepare` reads Blender's posed eye bone from each frame's JSON, maps it to
  the head frame, and stops if it points more than 0.01° from the plan's optical axis. All 4,000 frames passed, in
  every cache built from them.
- **The label lands on the rendered pupil** (`test_label_lands_on_the_rendered_pupil`). 10 frames rendered through
  the pilot camera at the labels of real training frames. A point 12 mm along each frame's optical axis, projected
  through the configured camera, lands a median 3.8 px from the centroid of the rendered pupil blob at 400 px. With
  the yaw sign flipped the miss is 49 px, with the pitch sign flipped 54 px. The rows are in the test.
- **The pupil looks roundest where the label points at the camera**
  (`test_the_pupil_looks_roundest_when_the_label_points_at_the_camera`). This check needs no camera model. Over the
  same 10 frames, the axis ratio of the pupil blob falls as the angle between the optical axis and the direction to
  the camera grows (r = -0.83), and the roundest pupil (0.95) belongs to the frame whose axis points 7° from the
  camera.
- Breaking the conversion fails the tests. Flipping the x axis of `head_from_renderer` fails 3 of the 6 tests, and
  flipping the sign of kappa fails `test_the_visual_axis_sits_nasal_and_up_by_kappa` (one run each, then restored).
- The pupil appears at 12 mm in the render and at a fitted 11.3 mm in the camera fit. So the rendered pupil moves
  about 6% more per degree than the fitted model eye does (inferred from the two depths).
- `tests/test_swirski.py` also checks that `prepare` writes one unmirrored left-eye slot with the visual-axis label
  and the optical axis as an extra, applies the exposure, and refuses a frame whose eye bone points elsewhere.
  `uv run --no-sync pytest -q` passed all 87 tests of the repo in 171 s at 23:56, with the GPU and CPU shared.

### Fixes from the side-by-side look (measured by eye, with the image statistics measured)

Each row is one comparison of renders above real training-subject frames at the same label, the fix it led to,
and the image that shows it. All images are under `data/_scratch/matched-render-pilot/`.

| what the comparison showed | fix | image |
| --- | --- | --- |
| The label-fitted camera (75° field of view) shows the eye at about half the width of a real one, with the whole brow and nose in frame. | Use the label-free camera (62°). | `cmp1/compare.png` |
| Only 3 of 10 glints render. The fitted LED ring lies inside the eyemodel's brow and cheek, so the skin blocks 7 LEDs. | Push each LED 1.8 times farther out along its line from the cornea centre. 4 to 8 glints render, at the positions the fit predicts. | `look2/zoom.png`, `look2/zoom2.png` |
| Lids close to a slit at closedness 0.5, and pupils of 3 mm radius fill the iris. | Closedness 0 to 0.3, pupil radius 1.0 to 2.5 mm. | `look1/raw.png` |
| Gain up to 4 turns most frames white. | Gain 1.3 to 2.6. | `look1/grid.png` |
| The renders are lit evenly to the corners. Real frames fall to black at the edges: 11% of real pixels are at most 5, against 4% of rendered ones. | A radial falloff with a random centre, strength, and power. | `cmp2/compare.png`, `cmp2/compare_look2.png` |
| The first 1,000 pilot frames vary in brightness three times as widely as real frames: per-frame median grey 94 to 227 (10th to 90th percentile) against 156 to 199. LED power and gain multiply. | An exposure that puts each frame's median on a target drawn from 150 to 205, as an auto-exposed camera does. The renders then give 156 to 200. | `out/pairs_1k.png`, `out/pairs_1k_b.png` |
| The final pilot frames next to real ones. | None. This is the comparison image for the report. | `out/pairs_pilot.png` |

Image statistics of the final pilot cache against 2,000 real slot-0 frames of training subjects, 10th/50th/90th
percentile over frames (`PYTHONPATH=. uv run --no-sync python data/_scratch/matched-render-pilot/scripts/look_stats.py
data/cache/swirski/pilot`, output `out/look_stats.txt`):

| statistic | renders | real |
| --- | --- | --- |
| median grey level | 156, 178, 200 | 153, 178, 200 |
| share of pixels at 250 or more | 0.4%, 12.3%, 28.3% | 0.6%, 4.4%, 15.4% |
| share of pixels at 5 or less | 2.6%, 6.8%, 16.1% | 4.5%, 10.7%, 19.0% |
| pupil centre x at 400 px, 5th/50th/95th percentile | 111, 194, 273 | 124, 182, 241 |
| pupil centre y | 164, 233, 314 | 181, 242, 300 |

The rendered skin is smoother than real skin, so more of it clips. The rendered pupil position comes from Blender's
projection, the real one from the release. The medians agree. The rendered spread is wider because the rendered
pupil moves farther per labeled degree (see the expectations).

What the pilot does not fix, because one head cannot:

- The eyemodel's iris is 9.5 mm across, against about 11.7 mm for a human iris, so the rendered iris is about 0.8
  times the width of a real one through the same camera.
- The eyemodel's lower lid covers the lower third of the iris from this low camera, so the lower glints of the ring
  are hidden. Real VRGaze eyes show most of the ring (glint visibility 51% to 90% by LED in the release).
- When the eye looks up and nasal by more than about 25° each way, the eyemodel's upper lid hides the iris. A real
  eye at that label still shows its pupil (`out/pairs_smoke.png`, first column).
- One skin, one brow, one set of lashes.

### How long a frame takes (measured, GPU shared)

- The 4,000 frames took 84 min 11 s in one Blender process, 1.26 s per frame, from 21:04:48 to 22:29:00
  (`data/swirski/pilot/render_main.log`). The GPU was shared the whole time with the supervised baseline (seed 1,
  then seed 2) and another worker's training, at 99% utilization (`nvidia-smi`), and the load average read 5 to 10
  on 24 cores at five checks.
- Blender's own log splits each frame (median over the first 1,326 frames). The scene update, BVH build, and
  device upload take 0.43 s before the first sample. Path tracing 32 samples at 400 px takes 0.81 s (0.62 to 0.87
  s, 10th to 90th percentile). The PNG write takes 0.01 s.
- The path tracing time does not follow the sample count. 5 frames at 200 px and 64 samples and 5 frames at 200 px
  and 16 samples both took 1.2 to 1.3 s per frame (`t5`, `t6` under `data/_scratch/matched-render-pilot/`). With
  the GPU at 99% for other jobs, the Cycles kernels wait for their share of the GPU, and that wait sets the time
  (inferred from the two tests and the utilization). On a free GPU a frame should take less (not measured).
- The Blender process used 6.4 s of CPU time in 5 s of wall time (`/proc/<pid>/stat`), so about 1.3 cores.
- Each process holds 1.8 GB of GPU memory. A second process ran out of memory twice while the GPU held the other
  jobs, so I did not measure two processes side by side.
- Disk: 260 KB per 16-bit PNG at 400 px, 1.0 GB for 4,000 frames. The 200 px cache is 153 MB.

## Decisions

- **The camera comes from a label-free fit.** It reproduces the released pupil and glint positions to 0.5 px and
  1.8 px at 400 px. A fit that also used the labels matched the pupil motion per labeled degree but shrank the
  rendered eye to about half the width of a real one, because the eyemodel's eye has a smaller iris for its size
  than a human eye. I checked the label-free camera against labels of training subjects afterwards and wrote the
  gain mismatch it showed into the expectations.
- **The camera azimuth gauge is the photo's 45°.** The images cannot set it. The label check prefers about 39°, a
  turn of about 5° in the label frame.
- **The label is the visual axis with a population kappa of 5° nasal and 1.5° up.** No VRGaze label sets it.
  `extra_optical_axis` keeps the optical axis, so a later phase can apply another kappa to the cache without a new
  render.
- **The LEDs sit 1.8 times farther out along their line from the resting cornea centre than the fit put them.** The
  fitted ring cuts into the eyemodel's brow and cheek, where Blender blocks the light, so only 3 of 10 glints rendered.
  A glint depends on the direction from the cornea to its LED, so the push keeps the glints where the fit put them.
  It also spreads the light more evenly over the face, which the radial falloff in `[look]` puts back.
- **The camera look is drawn at `prepare`, not at render time.** The falloff, exposure, gamma, blur, and noise come
  from `[look]` with each frame's seed. A look change costs one `prepare` run, 34 s on the CPU for 4,000 frames,
  instead of an 84-minute render on the shared GPU. The exposure sets each frame's median grey level to a target
  drawn from the range of real frames, so LED power and iris texture no longer change the overall brightness.
- **Every frame draws its own headset shift**, normal with the per-session SD of the camera fit (2.1, 3.3, 2.7 mm).
  The cache's 10 "subjects" are frame index modulo 10, so the 2 held-out groups that pick the epoch come from the
  same distribution as the 8 that train.
- **Lids, pupil, iris, and LED power vary in ranges set from the side-by-side look.** Closedness 0 to 0.3 (the
  eyemodel's lids cover the lower iris at 0 already), pupil radius 1.0 to 2.5 mm (VRGaze pupils are about a third of
  the iris diameter), both iris textures, and LED power 0.5 to 2 times.
- **Labels cover yaw and pitch in [-27°, 27°]**, a square slightly wider than the VRGaze label range (within 25°).
- **The training recipe is the supervised one, with 128 images per step.** AdamW at 1e-3, weight decay 0.05, a
  one-cycle schedule, weak augmentation, and 400 epochs of 25 steps, 10,000 steps in all. The S-General runs took
  9,360 steps of 256. The step holds 128 because a step of 256 did not fit next to two other trainings (see the
  change at 22:11). The kept epochs, 369, 388, and 397 of 400, sit at the end of the schedule, where the learning
  rate anneals.
- **Render at 400 px, reduce to 200 px with a 2x2 box**, as the VRGaze cache halves its frames. On the shared GPU, 16
  and 64 samples at 200 px took the same time in a 5-frame test, so the larger render looked cheap. I did not time
  200 px against 400 px at the same settings.
- **One Blender process.** Each holds 1.8 GB of GPU memory, and with the supervised baseline and another worker's
  training on the GPU, a second process ran out of memory twice. `render` restarts a part that fails and resumes.

## Open questions

- **The eyemodel's eye is not a VRGaze eye.** Through the fitted camera its pupil moves 1.49 times (yaw) and 1.71
  times (pitch) as far per labeled degree as real pupils do, and its iris is about 0.8 times the width. I cannot
  tell from this data how much of the motion gap is the eyemodel's anatomy (a pupil 12 mm from the rotation
  centre) and how much is how VRGaze turns display points into angles. A second eye asset with human proportions
  would separate the two. Not searched: CC0 or MIT eye assets.
- **The azimuth gauge.** The photo puts the camera at about 45° below the temporal horizontal. The labels of training
  subjects prefer about 39°. A label-free recipe needs one more fact about the headset, for example the LED layout
  from the manufacturer, or a label-free cue for "up", such as the line between the eye corners.
- **The lids.** The eyemodel's lower lid hides the lower glints from this camera, and its upper lid hides the iris for
  gaze up and nasal beyond about 25° each way. The rig has no lid opening wider than its rest pose.
- **Why the output shrinks.** The motion scale explains about half of the compression. The rest is untested. Two
  cheap tests on the existing renders: strong augmentation, and a model that sees the real images without labels
  (Phase 3). The global pitch offset of -6.5° is also unexplained.
- **Harness.** It lacks gradient accumulation. With it, a step could have kept 256 images in two passes of 128 when
  the shared GPU had no room for 256. Otherwise it needed nothing: `eval_cache` and `eval_subjects` did the
  cross-cache test. Another worker changed `near_gaze/train.py` and `near_gaze/splits.py` during this slice (new
  optional keys). A CPU smoke run of my config before and after the change gave the same validation error to the
  last digit (27.35° at epoch 1), so my runs took the old path.
- **Contract.** I needed no change to `near_gaze/cache.py` or `near_gaze/gaze.py`, and no new package. Blender's own
  Python runs `scripts/render_swirski.py`, so the project environment gains nothing.
- **Disk.** Blender and the clone take 1.2 GB under `/data/near-gaze/tools/`, the renders 1.1 GB, the four caches
  421 MB, the runs 259 MB, and `data/_scratch/matched-render-pilot/` 211 MB, most of it a 98 MB feature file and
  the look tests, which can be deleted.
- **Not run.** Strong augmentation on the pilot, a render with the label-fitted camera, two Blender processes side by
  side, a render on a free GPU, scaled-label seeds 1 and 2, and second seeds for the data-size points.

## Recommendation

Stop scaling the one-head render. One matched head is not enough, and more frames of it would not move the number.
Keep the matched camera, because it is the part that worked.

- **The matched view is necessary.** Through the estimated VRGaze camera, 4,000 renders of one head beat 40,000
  S-General renders by 3.2° frame p50 (13.89 ± 0.25° against 17.12 ± 0.55°) and give the model a pitch signal
  (within-subject correlation 0.71 against 0.11). The camera turn that S-General's left eye showed is gone.
- **It is not sufficient with one head.** The model follows real eyes (yaw correlation 0.88) but outputs a third of
  the yaw range and a quarter of the pitch range, so the raw error stays at 13.9°, far from the supervised 4.4°.
- **Frames do not help.** 800 training renders score 13.70°, 1,600 score 13.39°, and 3,200 score 13.89 ± 0.25°.
  A large render of this head, for example the 40,000 frames of S-General, would cost about 14 h of one Blender
  process on the shared GPU (1.26 s per frame, measured) and 10 GB of disk, and the curve says it would not pay.
- **Matching the pupil motion does not help the raw number.** Scaling the labels to the real motion per degree
  gives 14.54°. It raises the gains as predicted, but it scales the per-subject offsets with them. The rest of the
  compression comes from how the eyemodel's single face and eye look, which no camera setting changes (inferred
  from the results above).
- **What to do instead.** The next render should vary the subject, not the frame count. It needs more heads and eyes
  with human proportions (a larger iris, a pupil nearer the rotation centre, lids that open wider), through the same
  fitted camera. Phase 0 did not search for more CC0 or licensed heads (its open question 7), so this needs an asset
  search and the operator's choice of license. Inside S-General, 16 heads at the same 2,000 frames halve the error on
  unseen heads against 1 head (3.72° against 7.74°, the head-count slice, seed 0). With 20 heads of 1,000 frames each,
  the render would take about 7 h of one process on a shared GPU (inferred from 1.26 s per frame).
- **A cheaper use of the pilot.** The pilot model is the first synthetic-only model with a pitch signal on VRGaze.
  A shared linear map and a per-subject offset, fitted on the same frames, bring it to 7.3°. That is a diagnostic,
  not a calibrated result, but it says what the predictions carry. Phase 3 could start its self-distillation from
  this model instead of from S-General (not tested).
