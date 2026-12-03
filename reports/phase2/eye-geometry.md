# Phase 2 slice: eye-geometry

Goal: test one cause shared by every synthetic render so far. Every model trained on them moves its yaw output over
about 0.4 of the real range. The premise from the coordinator: a rendered pupil travels 1.4 (yaw) to 1.7 (pitch) times
as far per labeled degree as a real one, and per iris diameter the real eyes look anatomical while the rendered eyes do
not.

VRGaze has no license, so every number on VRGaze frames below is research evaluation only. The renders use MPFB 2.0.18
(GPL-3.0 code, not in the output) and the CC0 MakeHuman assets, and the Swirski eyemodel (MIT code, CC0 head). No
number depends on RIT-Eyes or Nymeria. No test subject was scored, and no Phase 3 teacher condition was rerun.

## Result

**The eye geometry is not what compresses the output** (measured, 3 seeds, both eyes, `label_ok`, the 6 validation
subjects). By the rule written before the training runs, the verdict is "not a cause". The premise held only in part,
and correcting the part that held changed nothing:

| condition | frame p50 | E50U50 | yaw gain | pitch gain | r yaw | r pitch | pitch offset | subject offset RMS | map + offsets removed | held-out renders |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| uncorrected: 16 MPFB heads x 1,000 (`mpfb_heads20_frames1000`) | 13.53 ± 0.15 | 13.28 ± 0.24 | 0.37 ± 0.01 | 0.17 ± 0.01 | 0.85 ± 0.02 | 0.67 ± 0.02 | +1.98 ± 0.90 | 2.96 ± 0.46 | 9.23 ± 0.27 | 1.62 to 1.74 |
| **anatomical eye: same heads and frames (`mpfb_geo_heads20_frames1000`)** | **13.71 ± 0.46** | 13.23 ± 0.39 | 0.35 ± 0.02 | 0.15 ± 0.05 | 0.83 ± 0.02 | 0.61 ± 0.13 | +4.14 ± 0.42 | 4.04 ± 0.61 | 9.59 ± 1.38 | 1.83 to 1.92 |

Degrees except gains and correlations, from `evaluate breakdown` (uncorrected row: `reports/phase2/mpfb-heads.md`).
Held-out renders: frame p50 on the 4 heads that pick the epoch, range over seeds.

- **What the premise got right** (measured). Per iris width and labeled degree, rendered pupils move 1.4 to 1.5 times
  as far as real ones in yaw and 1.7 in pitch, with one image procedure on both (section 1). The Swirski eye is not
  anatomical: its pupil swings 1.35 (yaw) and 1.75 (pitch) times as far per iris width as an anatomical eye's.
- **What it got wrong** (measured geometry against two cited sources, Ohlendorf et al. 2022 and Aguirre 2019). The
  MPFB eye is anatomical for yaw: 1.04 times. The real eyes are the ones off anatomy: their pupils move about 0.74 to
  0.85 as far per labeled degree as an anatomical eye's, on both axes. The MPFB eye's one real defect is pitch: it
  turns about one centre, while real eyes turn up and down about a centre 2.8 mm further forward, which makes its pitch
  travel 1.34 times too large. That defect is the whole gap between the pitch factor (1.7) and the yaw factor (1.4):
  real pupils move 0.84 as far per degree of pitch as of yaw, the two-centre anatomy predicts 0.83, and MPFB gave 1.05.
- **The correction worked on the renders and not on the model** (measured). With a second centre of rotation and
  anatomical iris widths, the rendered pupil's pitch travel fell to 0.76 of before with yaw unchanged. Its pitch-to-yaw
  ratio became 0.81, and its iris-normalised pitch travel went from 1.74 to 1.25 times the real one. Yet the model's
  pitch gain stayed at 0.15 ± 0.05 (0.17), and the frame p50 rose by 0.18°, within the seed spread. A model that read
  the pupil's position linearly would have raised its pitch gain by 1.3 times. So what compresses the output is not how
  far the rendered pupil moves (inferred).
- **What else explains the factor of 1.4** (inferred, section 2). In yaw the factor splits into about 1.12 from the
  limbus detector reading MPFB irises short, 1.04 from the MPFB eye, and 1.18 to 1.35 on the real side. On the real
  side the two candidates are VRGaze's labels overstating the eye's turn (the paper converts the target's position on
  the display to angles "from the known geometry of the headset") and centres of rotation nearer the pupil than
  Ohlendorf's sample. Either caps a perfect pupil reader at gains of 0.74 to 0.85. The measured 0.35 to 0.37 needs
  another factor of about 0.45, which no geometry change touched: the appearance gap between renders and real images
  is still the main suspect, as `reports/phase2/mpfb-heads.md` concluded.

Budget: about 0.7 GPU hours of the 2 allowed (gate and renders 0.34 h, training 0.36 h, breakdown under 0.01 h).

## What exists

| file | what it is |
| --- | --- |
| `near_gaze/datasets/mpfb.py` (changed) | `eye_offset`: the eye's shift when it turns up and down about a centre in front of its yaw centre. `plan` writes, only when the config asks, each head's `iris_diameter_mm` (from its own generator, so no other draw moves) and each frame's `eye_offset_mm` and `lid_pivot_mm`. A config without the two new keys gives the same plan byte for byte. |
| `scripts/render_mpfb.py` (changed) | Moves the eye by the frame's `eye_offset_mm` and turns the lids about `lid_pivot_mm` (both zero when absent). A head with `iris_diameter_mm` gets the eye-region scale that gives its iris that width, measured on a throwaway copy of the eyes before the warp (`iris_diameter_mm()`); the build record keeps the scale used. |
| `tests/test_mpfb.py` (changed) | 3 new tests (8 cases): the four existing render configs give their plans byte for byte (SHA-256), the corrected config changes only the eye keys, and the offset turns a pupil 11.7 mm out through 11.7 mm for yaw and 8.9 mm for pitch. The new configs joined the two existing config checks. 22 tests. |
| `configs/mpfb_geo_vrgaze.toml` (new) | The render config: `configs/mpfb_vrgaze.toml` plus `[heads] iris_diameter_mm = [10.2, 12.1]` and `[vary] vertical_centre_mm = 2.8`. |
| `configs/mpfb_geo_heads20_frames1000.toml` (new) | The training config: `configs/mpfb_heads20_frames1000.toml` on the corrected cache. |
| `reports/phase2/eye-geometry-limbus.jpg` (new, 186 KB) | Top: 6 real training-subject frames with the limbus circle the detector finds. Bottom: 6 MPFB renders with the projected limbus (yellow) and the detector's circle (red). |
| `reports/phase2/eye-geometry.md` (new) | This report. |

I changed no other file in the repo. Outside it: renders `data/mpfb/geo/` (plan, 20,000 frames, head records), caches
`data/cache/mpfb/geo_gate` and `data/cache/mpfb/geo_h20f1000`, runs `runs/mpfb_geo_heads20_frames1000/`, and evidence
scripts, outputs and the fetched source pages under `data/_scratch/eye-geometry/`. Disk: renders 5.5 GB, caches 0.77
GB, runs 0.13 GB, scratch 9 MB.

## How to run it

```
uv run --no-sync python -m near_gaze.datasets.mpfb plan --config configs/mpfb_geo_vrgaze.toml --out data/mpfb/geo
scripts/gpu.sh uv run --no-sync python -m near_gaze.datasets.mpfb render --src data/mpfb/geo --per-head 1000 --jobs 2
uv run --no-sync python -m near_gaze.datasets.mpfb prepare --src data/mpfb/geo --out data/cache/mpfb/geo_h20f1000 --per-head 1000
for s in 0 1 2; do scripts/gpu.sh uv run --no-sync python -m near_gaze.train --config configs/mpfb_geo_heads20_frames1000.toml --seed $s; done
uv run --no-sync python -m near_gaze.evaluate summary runs/mpfb_geo_heads20_frames1000
scripts/gpu.sh uv run --no-sync python -m near_gaze.evaluate breakdown runs/mpfb_geo_heads20_frames1000
```

`data/_scratch/eye-geometry/run_train.sh` runs the last four steps. The measurements of the premise need no GPU:
`probe_swirski.py` and `probe_swirski2.py` run in Blender on the eyemodel scene (`blender -b --disable-autoexec
<eyemodel>/Swirski-EyeModel.blend --python <script>`), `probe_mpfb.py` in Blender with
`BLENDER_USER_RESOURCES=/data/near-gaze/tools/mpfb/blender-user` (`-- data/mpfb/main/plan.json <out.json>`), and the
rest as `PYTHONPATH=. uv run --no-sync python data/_scratch/eye-geometry/<script>`: `geo_ratio.py`, `ratio.py
real|mpfb|pilot <out.json>`, `validate_chord.py mpfb|pilot`, `real_travel.py`, `roundness.py real|mpfb|pilot`,
`visible_iris.py <render dir>`, `magnification.py`. `ratio.py real` takes several minutes on the CPU.

## What I verified

### 1. The premise, measured before any render (2026-12-03, before 17:23 KST)

All evidence scripts are under `data/_scratch/eye-geometry/` and run from the repo root as `PYTHONPATH=. uv run
--no-sync python data/_scratch/eye-geometry/<script>`. Real frames are slot 0 (left eye) of the 55 training subjects of
`split_subjects(meta, 6, 0)` in `data/cache/vrgaze/r200s2`; no validation or test subject was read.

**Anatomy, from fetched sources** (pages saved under `data/_scratch/eye-geometry/src/`):

- Centre of rotation. Ohlendorf, Schaeffel and Wahl 2022, "Positions of the horizontal and vertical centre of rotation
  in eyes with different refractive errors", Ophthalmic Physiol Opt 42:376–383 (PMC9303901, CC BY 4.0). Measured from
  the lateral displacement of the pupil centre, which is what an eye camera sees: "The mean horizontal centre of
  rotation (COR) of the right eye for a saccade from 0° to ±11.9° was 15.3 ± 1.5 mm behind the corneal apex, while the
  average vertical COR for the same angle of eccentricity was 12.5 ± 1.4 mm, indicating that the horizontal COR was
  2.8 ± 1.7 mm behind the vertical COR." Their distances are from "the plane of the entrance pupil", converted with
  "The literature states that the plane of the entrance pupil is 3.6 mm behind the corneal apex." So the apparent pupil
  swings through 15.3 − 3.6 = 11.7 mm for yaw and 12.5 − 3.6 = 8.9 mm for pitch. The same paper: "Empirical studies
  suggested that the COR, on average, is located 13–15 mm behind the corneal vertex", and Fry and colleagues found 14.9
  and 12.3 mm. Their 59 eyes had axial lengths of 21 to 27 mm, so an eyeball radius of about 10.5 to 13.5 mm.
- Iris. Aguirre 2019, "A model of the entrance pupil of the human eye", Sci Rep 9:9360 (PMC6597540): "The horizontal
  visible iris diameter (HVID) has been reported to be 11.8 mm", and from 461 people "a mean visible iris radius of
  5.91 mm and a standard deviation of 0.28 mm. After accounting for corneal magnification, the radius of the iris in
  the model is set to 5.57 mm." The iris plane is "3.9 mm posterior to the anterior surface of the cornea". A search
  also returned Rüfer et al. 2005 (white-to-white 11.71 ± 0.42 mm, Orbscan II); PubMed refused the fetch, so that value
  is from the search summary only (not checked).
- From these: pupil swing over visible iris width is 11.7 / 11.8 = 0.99 for yaw and 8.9 / 11.8 = 0.75 for pitch, in
  mm per mm. The coordinator's constants (10 mm, 11.7 mm, 0.015 per degree) were close for the iris and low for the
  horizontal centre.

**The two Blender scenes** (measured; `probe_swirski.py`, `probe_swirski2.py` in Blender on
`Swirski-EyeModel.blend`; `probe_mpfb.py` builds each of the 20 heads of `data/mpfb/main/plan.json` with
`scripts/render_mpfb.py`'s own `build()`, output `mpfb_geom.json`, summary `summ_mpfb.py`):

| mm | Swirski eye (pilot) | MPFB eye, 20 main heads, median (range) | anatomy |
| --- | ---: | ---: | ---: |
| rotation centre to pupil centre | 12.0 | 11.7 (10.3 to 14.0) | 11.7 for yaw, 8.9 for pitch (apparent) |
| corneal apex to rotation centre | 13.5 | 15.0 (13.6 to 18.3) | 15.3 ± 1.5 for yaw, 12.5 ± 1.4 for pitch |
| corneal apex to pupil | 1.5 | 3.4 (2.9 to 4.4) | 3.6 (entrance pupil, as Ohlendorf use it); iris plane 3.9 |
| iris diameter, under the cornea | 9.4 | 11.4 (10.1 to 14.1) | 11.1 (5.57 × 2); seen through the cornea 11.8 |
| pupil swing / iris diameter | 1.28 | 1.02 (0.97 to 1.05) | 0.99 yaw, 0.75 pitch |
| eyeball (sclera) radius | 12.0 | 13.5 | about 10.5 to 13.5 |
| cornea radius | 7.8 | 6.7 (5.6 to 7.7) | 7.6 (Ohlendorf's assumed value) |
| centres of rotation | one | one | two, 2.8 ± 1.7 mm apart |

- Swirski: the pupil disc sits on the 12.0 mm eyeball sphere, 1.5 mm behind the apex. The iris texture turns to
  sclera between 4.0 and 4.75 mm from the axis, and the iris ring vertices sit at 4.64 to 4.71 mm.
- MPFB: values after the head's eye-region scale (0.82 to 0.98). The pupil is the inner shell's point at the iris
  texture's pupil, the iris width is the build record's (`iris_diameter_mm`), the rotation centre is MPFB's
  `joint-l-eye`. The sclera sphere's centre sits 0.5 mm in front of the rotation centre.
- Camera magnification (`magnification.py`): the pilot camera, 331.9 px focal at 400 px, is 27.5 mm from the Swirski
  pupil and 27.7 mm from the MPFB pupil, so 12.1 and 12.0 px per mm at the pupil (9.0 at the rotation centre). Over
  the main frames' own cameras (headset shift), 10.5 to 13.6 px per mm (p10 to p90).

**The same quantity through the same cameras, from geometry** (`geo_ratio.py`: each eye model posed at every main-plan
frame's gaze and projected through that frame's camera, no corneal refraction; per head, a linear fit of the
projected pupil on the label, and the median chord of the limbus along the fitted yaw direction through the pupil):

| eye model | yaw px/deg | pitch px/deg | limbus chord, px at 400 | yaw travel / chord, per deg | pitch travel / chord |
| --- | ---: | ---: | ---: | ---: | ---: |
| anatomy (two centres, visible iris 11.8 mm) | 2.13 | 1.76 | 129.6 | 0.0162 | 0.0134 |
| MPFB, each head's own eye | 2.17 | 2.28 | 123.0 | 0.0169 | 0.0179 |
| Swirski | 2.18 | 2.35 | 99.3 | 0.0218 | 0.0235 |

Measured on the MPFB plan; the projection matches Blender's own record of the pupil to 0.001 px
(`validate_chord.py`).

**The same quantity in images** (`ratio.py real|mpfb|pilot`). Travel: per group (a real session, a rendered head, a
tenth of the pilot's head), a linear fit of the pupil centre on the label. Chord: on the 200 px cache image, a
Daugman-style search (`limbus.py`) for the circle around the pupil whose two lateral arcs (±35° about the yaw line)
show the largest outward rise in grey, after a 9 px grey opening removes glints and the pupil is filled with iris
grey; the chord is that circle's length along the yaw line through the pupil, median over 12 to 30 frames per group.

| frames | groups | yaw px/deg | pitch px/deg | limbus chord, px at 400 | yaw travel / chord | pitch travel / chord |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| real VRGaze, training subjects (release pupil centres) | 319 sessions | 1.57 | 1.31 | 114.7 (IQR 99 to 132) | 0.0138 (IQR 0.0125 to 0.0156) | 0.0117 |
| MPFB main renders, Blender's pupil | 20 heads | 2.17 | 2.28 | 107.5 | 0.0195 | 0.0202 |
| MPFB main renders, dark pupil blob in the image | 20 heads | 2.37 | 2.36 | 107.5 | 0.0212 | |
| pilot renders, Blender's pupil (light-iris frames for the chord) | 10 | 2.15 | 2.19 | 84.3 | 0.0250 | 0.0249 |

- The image chord on renders reads short: per MPFB head a median 0.89 of the projected limbus (0.65 to 1.09; 107.5
  against 123.0 px over heads), and 0.85 for the pilot (84.3 against 99.3). Per frame it scatters widely (MPFB p25 to
  p75 0.84 to 1.13, `validate_chord.py mpfb 200`). The cause is the MPFB iris textures, not the material's limbus: in
  the red channel the blue, green and deep-blue irises are dark inside with a bright outer ring (albedo about 0.36
  after the material's gain, against 0.07 inside and 0.46 sclera) and a dark limbal ring at the nominal limbus
  (`visible_iris.py data/mpfb/main`, which rebuilds each head's rendered iris albedo from its texture and
  `ir_materials`). The search can stop at the ring's inner edge. The material's sclera cap is never reached there, so
  the rendered iris does end at the projected limbus. The projected chord is the rendered iris width; the detector's
  is a lower bound.
- On real frames the search fits the visible iris in 10 of 12 frames I checked by eye; the two misses draw a circle
  larger than the eye and fall out in the per-session median (`ruler.py real`, sheets `ruler_real_*.png`). My own
  reading of the same frames against a ruler gave chords of 55 to 80 px at 200 (110 to 160 at 400).
- The release's pupil centres are at 400 px and agree with my own blob centroids to 0.9 px; the blob gives the same
  travel, 1.59 and 1.36 px per degree (`real_travel.py`).
- **Flagged label use.** The travel on real frames reads the labels of training subjects, as the earlier slices did.
  No label of a validation or test subject was read, and none reached any render or training choice.
- The earlier limbus measure behind the premise (`data/_scratch/mpfb-heads/w2/iris_size.py`, median grey in full
  rings) gave limbus radii of 24.5 px (real) and 23.5 px (MPFB) at 200 px, diameters of 98 and 94 px at 400. The
  real irises measure 115 px with the detector and 110 to 160 px by ruler, and the MPFB irises project to 123 px: the
  full ring crosses the lids, which the lateral arcs avoid.

### 2. What I found (written at 17:23 KST, before any render; the detector paragraph above and the yaw split below were revised at 17:32, before any training run)

- **The Swirski eye is not anatomical** (measured). Its pupil sits 12.0 mm from the rotation centre but only 1.5 mm
  behind the corneal apex, and its iris is 9.4 mm wide. Per iris width its pupil moves 1.35 times (yaw) and 1.75 times
  (pitch) as far as an anatomical eye's.
- **The MPFB eye is anatomical for yaw and not for pitch** (measured geometry against the cited anatomy). Per iris
  width its pupil moves 1.04 times an anatomical eye's for yaw. It turns about one centre, while a real eye turns up
  and down about a centre 2.8 mm further forward, so for pitch its pupil moves 1.34 times as far.
- **The factor in yaw is mostly on the real side, not in the MPFB eye** (measured parts, inferred attribution).
  With one detector on both, MPFB renders move the pupil 0.0195 iris widths per labeled degree of yaw (0.0212 with the
  image pupil) and real VRGaze eyes 0.0138: 1.41 to 1.54 times, as the premise said. That factor splits three ways:
  1. The detector reads MPFB irises 0.89 short (above), which alone makes the renders look 1.12 times further off.
  2. The MPFB eye's geometry: 0.0169 against the anatomy's 0.0162 through the same cameras, 1.04 times.
  3. The real eyes: 0.0138 / 0.0162 = 0.85 of an anatomical eye if the detector reads real irises true, 0.74 if it
     reads them as short as it reads MPFB irises. My ruler readings of real irises (110 to 160 px, against the
     detector's median 115) favour the lower end.
  So real pupils move about 0.74 to 0.85 as far per labeled degree as an anatomical eye's would, and the MPFB eye
  accounts for 1.04 of the factor.
- **The real pitch-to-yaw ratio is the anatomical one** (measured). Real pupils move 1.31 / 1.57 = 0.84 as far per
  degree of pitch as of yaw. The two-centre anatomy predicts 1.76 / 2.13 = 0.83 through this camera, the MPFB eye 1.05
  and the Swirski eye 1.08. So the extra factor in pitch (1.7 against 1.4) is the missing vertical centre, and the
  rest of the factor scales both axes alike.
- So the premise holds in part. For yaw, it is false for the MPFB eye: the rendered eye is anatomical and the real
  pupil moves less per labeled degree than anatomy predicts. For pitch, the MPFB eye is off by the missing vertical
  centre. What else can scale both axes of the real eyes alike, by about 0.74 to 0.85 (inferred, not tested):
  1. VRGaze's labels may overstate the eye's turn. The paper: "Gaze labels correspond to the 2D Point of Regard (PoR)
     of the moving target on the VR display. These coordinates are computed from the known geometry of the
     headset." A display-to-angle conversion that is off by 1.2 to 1.4 would do it, and no image cue can check it
     without a second label source.
  2. The anatomy sources span it: centres of rotation of 13 to 15.3 mm behind the apex give a yaw swing of 9.4 to
     11.7 mm. The low end gives a ratio of 0.80 of the value used here.
  3. Fixation scatter in the labels shrinks a fitted slope, but the settled frames' residual is about 1.3°
     (`reports/phase1/vrgaze.md`), too small to matter over ±25°.
- A label-free cross-check that I could not make decisive (`roundness.py`): the pupil's axis ratio changes 0.0086 per
  labeled degree in real frames, 0.0110 in MPFB renders and 0.0085 in pilot renders. Corneal refraction and the
  different mean viewing angles (mean axis ratio 0.72 real, 0.65 MPFB) change this slope as much as the effect, so it
  neither confirms nor rules out item 1. It does show the real eyes' roundness changing most with yaw (+0.0070 per
  degree, −0.0048 for pitch) and the MPFB eyes' with pitch (+0.0038, −0.0104), so the rendered camera may sit lower and
  less temporal than the real one (not tested further).

Because the MPFB eye is not anatomical in pitch, the kickoff's step 3 applies to that part: correct the eye and refit
what the old geometry forced. The correction cannot move the yaw factor, which the measurements put on the real side.
The run below tests whether the pitch part costs accuracy.

### 3. The correction (no VRGaze label used)

- **A vertical centre of rotation 2.8 mm in front of the horizontal one** (`[vary] vertical_centre_mm = 2.8`, from
  Ohlendorf et al.). The plan adds to each frame the eye's offset, `near_gaze.datasets.mpfb.eye_offset`: the eye turns
  by yaw about the head's vertical through the old centre and by pitch about the left-right axis through the forward
  centre. The lids turn about the forward centre too (`lid_pivot_mm`), so a lid that follows the pitch moves with the
  eye. A pupil 11.7 mm in front of the old centre then swings through 11.7 mm for yaw and 8.9 mm for pitch
  (`test_the_pupil_turns_about_the_horizontal_centre_for_yaw_and_a_forward_centre_for_pitch`).
- **Each head's eye region scaled to an anatomical iris width** (`[heads] iris_diameter_mm = [10.2, 12.1]`, Aguirre:
  5.57 mm radius under the cornea, the population's SD of 0.28 mm visible). This refits what the old geometry forced:
  the old scale range 0.82 to 0.98 came from a glint-ring match at 0.82 and an iris measure biased by the lids at 0.98,
  and it gave irises of 9.1 to 14.5 mm. The renderer measures each head's unscaled iris on a copy of the eyes and
  takes the scale that gives the target.
- **Kept:** the MPFB eye's own pupil depth (its yaw swing per iris width is within 4% of the anatomy), its cornea
  (6.7 mm against 7.6 to 7.8, see Open questions), its iris material, the camera, LEDs, look, kappa, lids, heads, gazes
  and frames. The camera needs no refit for the image scale (label-free): the rendered irises project to 123 px at 400
  (median over heads) and real irises measure 115 px with the detector and 110 to 160 px by ruler, so the renders sit
  within about 10% of real eyes in size. The new iris widths shrink the median eye by about 2%.
- The corrected plan (`configs/mpfb_geo_vrgaze.toml`) draws the same heads and frames as `configs/mpfb_vrgaze.toml`;
  only the new keys differ (`test_the_anatomical_eye_changes_only_the_eye`). Every existing render config still gives
  its plan byte for byte (`test_every_existing_render_config_still_gives_the_same_plan`, SHA-256 of the four plans on
  disk).

### Run plan, written at 17:24 KST, before the first GPU run

| run | frames | GPU estimate |
| --- | ---: | ---: |
| gate: heads 0 to 3, first 50 frames of the corrected plan | 200 | 0.05 h |
| corrected set: 20 heads, 1,000 frames each | 20,000 | 0.35 h (2 Blender processes) |
| training, `configs/mpfb_geo_heads20_frames1000.toml`, seeds 0, 1, 2 | | 0.40 h |
| `evaluate summary` and `breakdown` | | 0.05 h |
| total | | about 0.85 h of the 2 h budget |

The recipe is that of the uncorrected set (`configs/mpfb_heads20_frames1000.toml`): `GazeNet`, 128 images per step,
10,000 steps, AdamW at 1e-3, weight decay 0.05, one-cycle, weak augmentation, epoch picked on 4 held-out heads, 16 heads
x 1,000 frames training. Scored on the 6 validation subjects, both eyes, `label_ok`.

### Gate rule, written at 17:24 KST, before the gate render

The full render goes on only if, on heads 0 to 3 x 50 frames:

1. `prepare` finds every frame's posed eye within 0.01° of its optical axis.
2. Blender's projected pupil moves, per labeled degree, 0.70 to 0.90 times as far for pitch as for yaw (anatomy 0.83
   through this camera, uncorrected MPFB 1.05).
3. Every head's built iris is within 3% of its target width.
4. On a sheet of the frames, at most 5 of 200 show a lid cutting into the eyeball, a gap between lid and eyeball, or
   a hidden pupil at a gaze where the uncorrected frame shows it.

It stops if the label check fails after one fix, or more than 5% of frames show artifacts after one round of fixes.

### Gate result, 17:27 KST (measured): pass, one round

1. **Label check: pass.** `prepare --src data/mpfb/geo --out data/cache/mpfb/geo_gate --per-head 50 --heads 0,1,2,3`
   checked all 200 frames.
2. **Pitch against yaw travel: pass.** Per head, Blender's projected pupil moves 0.79 (median of 0.78, 0.60, 0.81,
   0.80) as far per degree of pitch as of yaw, against 1.04 (1.02, 0.81, 1.06, 1.13) for the same heads and frames
   uncorrected: 0.76 times, the 8.9 / 11.7 of the anatomy. Yaw travel is 2.27, 2.43, 2.25, 1.79 px per degree against
   2.24, 2.21, 2.28, 2.08; the changes follow each head's new eye scale. The image directions of both travels are
   unchanged per head. Command: `gate_travel.py data/mpfb/main data/mpfb/geo 0,1,2,3 50`.
3. **Iris widths: pass.** Built 11.07, 11.99, 11.10, 10.28 mm against targets 11.05, 11.81, 11.19, 10.26 (within
   1.5%), at eye scales 0.864, 0.975, 0.940, 0.805 (`head00N.json` in `data/mpfb/geo/frames`).
4. **The sheet: pass.** `gate_sheet_0.png` and `gate_sheet_1.png` put the 64 gate frames with the largest pitch
   (18° to 28°) above and below their uncorrected twins after the camera look. No lid cuts the eyeball and no gap
   opens between lid and eyeball. The dark pupil blob is found in 197 of 200 frames in both sets
   (`gate_blobs.py`); the misses are up-nasal labels (yaw −17° to −22°, pitch 21° to 25°) with the pupil under the
   upper lid in both versions (`gate_misses.png`), the case the uncorrected gate already had.

New tests fail when their behaviour breaks (`mutate_tests.py`, by monkeypatch, nothing edited): a pivot behind the
centre or no offset fails the pitch test, and an old plan that gains a key fails the plan-hash test.

### The corrected set and the checks after the fit (measured, 17:49 to 17:55 KST)

- **Render.** 20 heads x 1,000 frames, 2 Blender processes: 17:27:48 to about 17:31 and 17:32:30 to 17:49:18 (see
  Decisions for the stop), about 20 minutes, plus 22 s for the gate. The project lock was held; the process outside the
  project held about 4.2 GB. `prepare` checked every one of the 20,000 frames against Blender's posed eye (0.01°) and
  wrote `data/cache/mpfb/geo_h20f1000` (17:49:41 to 17:53:27).
- **Iris widths** (`post_render.py`): built 10.27 to 12.15 mm (median 11.17), against 10.07 to 14.11 (median 11.42)
  uncorrected. 18 heads land within 2% of their target. Head 13 is 3.1% over and head 14 9.2% over (11.28 against
  10.33 mm): MPFB built that eye so large that its front lies past the 18 mm where the region scale starts to fade, so
  the scale bites less there. Both stay inside the drawn range. Eye scales 0.717 to 0.975.
- **Pupil travel** (Blender's projection, frames 0 to 199 per head): per head, corrected over uncorrected, yaw 0.998
  and pitch 0.763 (anatomy 8.9 / 11.7 = 0.761). Pitch over yaw per head 0.81, against 1.07 uncorrected, 0.83 for the
  anatomy and 0.84 for real eyes.
- **Image measures, same detector as section 1** (`post_fit.py`, renders' own labels; the real column is the training
  subjects' values from section 1, a flagged use of their labels as a check after the fit):

| | uncorrected | corrected | real |
| --- | ---: | ---: | ---: |
| iris chord, px at 400 (label-free) | 111.2 | 109.4 | 114.7 |
| pupil blob found, frames 0 to 199 of each head | 3,927 of 4,000 | 3,954 of 4,000 | |
| yaw travel / chord, per degree | 0.0192 | 0.0185 | 0.0138 |
| pitch travel / chord, per degree | 0.0203 | 0.0146 | 0.0117 |
| renders over real, yaw / pitch | 1.39 / 1.74 | 1.34 / 1.25 | |

  The correction removes most of the pitch excess and leaves the yaw factor, as section 2 predicted. The image size
  of the eye moved by 2%, so the camera needed no refit.

### Expectations and the decision rule, written at 17:24 KST, before any training run

The uncorrected set (`configs/mpfb_heads20_frames1000.toml`, 3 seeds): 13.53 ± 0.15° frame p50, yaw gain 0.37, pitch
gain 0.17, within-subject correlations 0.85 and 0.67.

Expected for the corrected set: the rendered pupil moves 0.76 as far per degree of pitch and about as far per degree
of yaw (the iris refit shrinks the median eye by about 2%). If a pupil-reading model's gain scales with real over
rendered pupil travel, the pitch gain rises by up to 1.3 times, to about 0.20 to 0.23, and the yaw gain stays at 0.36
to 0.40. The correlations stay near 0.85 and 0.67. The frame p50 moves by less than 0.5°: 13.0° to 13.8°.

Rule, 3 seeds, both eyes, `label_ok`, the 6 validation subjects, gains from `evaluate breakdown`:

- **The eye geometry was a cause of the narrow output** if the mean frame p50 is at most 13.03° (0.5° below the
  uncorrected set, about three of its seed SDs) and a gain rises at least 1.2 times (yaw at least 0.44 or pitch at
  least 0.20).
- **It shapes the pitch reading but does not limit accuracy** if the pitch gain reaches at least 0.20 while the frame
  p50 stays above 13.03°.
- **It is not a cause** otherwise.

By the measurements above, I expect the second verdict and the yaw gain unchanged.

### Results of the training runs (measured, 17:53 to 18:15 KST)

Commands: `data/_scratch/eye-geometry/run_train.sh` (the training, summary and breakdown commands of How to run it).
Outputs: `data/_scratch/eye-geometry/runs/` (`summary_*.md`, `breakdown_*_val.md`, one log per seed) and
`runs/mpfb_geo_heads20_frames1000/seed{0,1,2}/metrics.json`. Frame p50 in degrees, both eyes, 48,302 `label_ok` frames
of id003, id022, id025, id037, id202 and id214.

| condition | seed 0 | seed 1 | seed 2 | kept epochs | held-out renders | wall clock per seed | rows train / select |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: |
| uncorrected (`mpfb_heads20_frames1000`, from `reports/phase2/mpfb-heads.md`) | 13.69 | 13.40 | 13.49 | 329, 341, 321 | 1.71, 1.74, 1.62 | 431 to 434 s | 16,000 / 4,000 |
| anatomical eye (`mpfb_geo_heads20_frames1000`) | 13.18 | 14.05 | 13.89 | 311, 353, 310 | 1.92, 1.83, 1.86 | 430 to 433 s | 16,000 / 4,000 |

- Run facts: 128 images per step, no gradient accumulation, 10,000 steps, peak VRAM 2.04 GiB in every run. Each run
  held the project's GPU lock; the process outside the project held about 4.2 GB. The wall clock is the run's own
  (`wall_clock_s`). `uptime` load 2.9 to 3.9 at the start (17:53), with my own image checks on the CPU for the first
  minute of seed 0. The same 16 heads train and the same 4 (heads 5, 9, 11, 14) pick the epoch as in the uncorrected
  runs.
- `static&label_ok` (709 fixation frames): 13.86 ± 0.45°, against 13.79 ± 0.21° uncorrected.
- Per subject the change runs both ways: id003 13.25 to 12.82, id214 11.34 to 11.27, id022 15.26 to 17.00, id202 13.13
  to 13.55 (both eyes, means over seeds).
- The global pitch offset doubles, from +1.98 ± 0.90° to +4.14 ± 0.42°: the model now reads real eyes as looking
  higher. A smaller rendered travel per degree turns any fixed difference in where the pupil sits into more degrees,
  which fits an offset growing while the gain does not (inferred).
- The cross-talk between the eye slots stays: the model's yaw takes −0.22 (slot 0) and +0.23 (slot 1) of the labeled
  pitch, against −0.20 and +0.24 uncorrected. The pitch centre is not its cause.

| expectation written before the runs | result |
| --- | --- |
| frame p50 between 13.0° and 13.8° | 13.71 ± 0.46°: as expected |
| pitch gain 0.20 to 0.23 | 0.15 ± 0.05: no rise; the rendered pitch travel fell to 0.76 and the model did not follow |
| yaw gain 0.36 to 0.40 | 0.35 ± 0.02: at the low edge, unchanged within seeds |
| correlations near 0.85 and 0.67 | 0.83 ± 0.02 and 0.61 ± 0.13: as before within seeds |
| verdict: "shapes the pitch reading but does not limit accuracy" | "not a cause": the frame p50 is not 0.5° lower and the pitch gain stays below 0.20 |

## Decisions

- **The comparison quantity is pupil travel per labeled degree over the iris chord along the yaw line**, not over the
  full limbus diameter. The chord and the yaw travel lie on one image line, so the camera's foreshortening cancels to
  first order, and lateral arcs avoid the lids. The coordinator's ratio used limbus radii from full rings, which the
  lids cut short (for real eyes a 98 px diameter at 400 px, against a 115 px chord by the detector and 110 to 160
  px by ruler).
- **The anatomy is Ohlendorf et al. 2022 for the centres of rotation and Aguirre 2019 for the iris**, because
  Ohlendorf measured the centre from the displacement of the pupil centre in camera images, the quantity at issue, and
  gives the horizontal and vertical centres apart. Older values (13 to 15 mm) are within its spread and listed as the
  main alternative explanation.
- **I corrected the MPFB eye although its yaw geometry is anatomical**, because its pitch is not, and the kickoff's step
  3 covers any departure from anatomy. The correction cannot move the yaw factor; the run tests whether the pitch part
  costs accuracy, which the measurements alone cannot say.
- **The vertical centre is applied by an offset from the plan**, so the geometry lives in tested Python, not in
  Blender. The offset is relative to a straight-ahead eye, not to each MPFB eye's rest axis (up to 7.6° temporal and
  10° down); at rest the eye then sits up to 0.5 mm off its old place, which I judged too small to matter.
- **The lids pivot on the vertical centre**, so a lid that follows the pitch moves with the eye. A rest opening of up to
  8° then moves the lid margin by at most 0.4 mm relative to the old rig.
- **The iris widths are drawn, not fixed**, from 10.2 to 12.1 mm (11.15 ± 0.55 mm), the population spread of Aguirre's
  visible radius taken under the cornea. The old range gave 9.1 to 14.5 mm.
- **I kept the MPFB cornea** (6.7 mm radius against about 7.6 to 7.8): changing it moves the glints and the apparent
  pupil, and the yaw gain did not differ between the Swirski eye (cornea 7.8 mm) and the MPFB eye, so it is not the
  shared cause. Listed under Open questions.
- **I stopped the full render at 17:31 after 3 minutes and resumed it at 17:32** without any change. I had suspected the
  iris material's sclera cap of hiding the outer iris in 4 heads; rebuilding each head's rendered albedo from its
  texture showed the cap is never reached and the limbus stays at the nominal width (`visible_iris.py`). The frames
  rendered before the stop are from the same plan and code.
- **No VRGaze label shaped the correction.** Labels of training subjects entered only the measurement of real pupil
  travel (as in the earlier slices) and the checks after the fit, each flagged.

## Open questions

- **Why do real pupils move only 0.74 to 0.85 as far per labeled degree as an anatomical eye's, on both axes?** Two
  candidates are left (section 2): VRGaze's conversion from display position to angle overstating the turn, or a real
  population whose centres of rotation sit nearer the pupil than Ohlendorf's 59 eyes. A check needs a second angle
  source: a model eye that predicts the pupil's roundness against its angle through a real cornea (Aguirre's
  gkaModelEye, MATLAB, not tried) would turn the roundness slopes of `roundness.py` into an angle scale.
- **The rendered camera may sit lower and less temporal than VRGaze's** (inferred from `roundness.py`): real pupils
  get rounder mostly with yaw (+0.0070 per degree, −0.0048 for pitch), MPFB pupils mostly with pitch (+0.0038,
  −0.0104), pilot pupils the same way (+0.0022, −0.0082). The pilot's camera fit fixed the camera's azimuth about the
  lens at 45° below temporal from a photo; its label check preferred about 39°. Not tested here.
- **The MPFB cornea is 6.7 mm in radius** (5.6 to 7.7), against 7.6 to 7.8 for real corneas, so its glints sit closer
  together per mm of eye and its centre of curvature lies 8.4 mm in front of the rotation centre against about 7.5.
  The pupil-to-glint vector then moves 0.79 as far per degree as an anatomical eye's (11.7 − 8.4 against 11.7 − 7.5
  mm, inferred). Not corrected.
- **The limbus detector is a lower bound on rendered irises** (0.89 per head) because of the bright outer ring of the
  blue and green MPFB textures, and its bias on real irises is not known better than "between unbiased and as short as
  on renders". A hand-labelled set of real limbus points would pin the real-eye factor (0.74 to 0.85) down.
- **Two heads miss their iris target** (13 by 3.1%, 14 by 9.2%) because their eyes reach past the region scale's
  uniform zone; widening the zone for large MPFB eyes would fix it.
- **Head 14 picks the epoch.** It is one of the 4 held-out heads, so its iris (9.2% over target) never trained.
- Contract and harness: no change needed to `near_gaze/cache.py`, `near_gaze/gaze.py` or any file outside my list.
  `uv run --no-sync pytest -q tests/test_mpfb.py`: 22 passed, exit 0. `uv run --no-sync pytest -q`: 116 passed in 150 s
  at 17:33 and in 137 s at 18:18, after the runs.

## Recommendation

Stop treating the rendered eye's geometry as the cause of the narrow output. Made anatomical, the MPFB eye gives the
same model within seed noise: 13.71 ± 0.46° against 13.53 ± 0.15°, yaw gain 0.35 against 0.37, pitch gain 0.15
against 0.17.

- **Correct the record of the premise.** `report.md` says the real eyes match anatomy and the renders do not. Measured
  with an iris width that the lids do not cut, it is the other way round for the MPFB eye in yaw: the renders are
  anatomical (1.04) and the real pupils move 0.74 to 0.85 as far per labeled degree as anatomy predicts. Only the
  Swirski eye (1.35) and the MPFB eye's single centre of rotation (pitch, 1.34) are off.
- **Keep the two new keys for later MPFB renders** if a renderer change is made anyway. They make the rendered pupil's
  pitch-to-yaw motion match real eyes (0.81 against 0.84) at no render cost, but they buy no accuracy, so they are no
  reason to re-render.
- **The narrow output has two parts that geometry does not touch.** About 0.74 to 0.85 sits in the real data (the
  labels' angle scale or the population's anatomy) and caps any uncalibrated model trained on exact rendered angles.
  The rest, about 0.45, is a response of the model to real images that changing the rendered pupil's travel did not
  move. The appearance gap is the candidate left; Phase 3's 9-frame calibration remains the measured way to fix the
  gain.
- If the coordinator wants the real-side factor pinned down, the cheapest step is a model eye that predicts pupil
  roundness against angle through a real cornea, turning `roundness.py`'s slopes into an angle scale for VRGaze's
  labels. It needs no new data and no GPU.

