# Follow-up slice: label-scale

Goal: find out whether a labeled VRGaze degree is larger than a degree of eye rotation, and by how much on each axis.

Licenses: every number on VRGaze frames or labels depends on VRGaze (no license; research evaluation only). Every
Nymeria number also depends on Nymeria (CC BY-NC 4.0; its labels are a Meta model's output). The RIT-Eyes row of the
last table depends on RIT-Eyes (no license). No test subject was read or scored. No GPU was used.

## Result

**VRGaze labels overstate eye rotation.** One labeled VRGaze degree is about 0.85 degree of rotation in yaw (range
0.80 to 0.90) and about 0.83 in pitch (range 0.78 to 0.89). Put the other way round, the labels are about 1.18 (yaw)
and 1.2 (pitch) times the rotation. By the rule I wrote before measuring, pitch passes "VRGaze labels overstate".
Yaw does not pass the rule's comparison with Nymeria (0.93 against a bar of 0.90). The yaw verdict therefore rests on
the absolute reading and on the bound on the method's own bias. Details:

- **Label-free rotation, measured.** The eye's rotation comes from the pupil's image ellipse: its circle normal under
  exact perspective, with corneal refraction undone (Mathur et al. 2013). No label enters that step. Regressed on the
  labels within each session, it gives:

  | dataset | subjects | eye-sessions | frames | rotation per labeled degree, yaw [95% CI] | pitch [95% CI] |
  | --- | ---: | ---: | ---: | --- | --- |
  | VRGaze, training subjects | 55 | 603 | 24,269 | 0.822 [0.805, 0.838] | 0.797 [0.781, 0.813] |
  | Nymeria, training participants | 162 | 315 | 28,066 | 0.884 [0.868, 0.901] | 0.925 [0.909, 0.941] |
  | ratio VRGaze / Nymeria | | | | 0.930 [0.905, 0.954] | 0.862 [0.839, 0.885] |

  The intervals come from a bootstrap over subjects. ![per-subject values](label-scale-k.png)
- **The method's own bias, bounded.** I ray-traced a schematic human cornea at each dataset's camera geometry (inferred
  from a model). For a true 1, the method reads 0.95 in VRGaze's geometry and 0.92 to 0.93 in Nymeria's. That model
  eye flattens the pupil about 4.5% more than the 30 measured eyes of Mathur et al. Scaled to them, the readings are
  about 0.99 and 0.97. Dividing the measured values by these bounds gives the best estimates above for VRGaze. For
  Nymeria it gives 0.91 to 0.96 (yaw) and 0.95 to 0.99 (pitch). So **Nymeria's labels sit within about 5% of
  anatomy, and VRGaze's are the ones that depart.**
- **The camera behind VRGaze's number, checked without the label scale (measured).** The fit residual in label units is smallest
  at 1.025 times the 332 px focal length of the Phase 2 label-free camera fit. A focal ±10% off moves VRGaze's value
  by −4% / +3%.
- **The Phase 5 cross gains cannot size the label scale (measured, step 2).** On validation sides, the Nymeria model
  follows 0.53 (yaw) and 0.39 (pitch) of VRGaze's labels. The VRGaze model follows 0.38 and 0.30 of Nymeria's. Their
  product is 0.200 ± 0.006 (yaw) and 0.114 ± 0.019 (pitch). That is 0.22 and 0.13 of the in-domain product. If only
  the labels differed, it would be near 1. The image gap compresses each transfer gain about two-fold.
- **How VRGaze makes a label (step 3; quotes, and measured on the labels).** The paper says only that the target's point of regard is converted "from the
  known geometry of the headset". The released fixation labels sit exactly on atan(k / 36.8) per axis, k = −17 to 17,
  in degrees (max deviation 0.00005°). That is a planar target grid read as two tangents. The GazeShift code holds an
  unused grid of 32 cells to a 45° edge, which would give atan(k / 32), and no conversion that gives 36.8. The
  reference point is stated nowhere.
- **The adapter (step 3, measured).** `near_gaze/datasets/vrgaze.py` reads the pair as azimuth and elevation, as GazeShift's own
  evaluation code does. The grid says it is two tangents. The two readings differ by a median of 0.14° and at most
  2.04° (corners). The eye's measured rotation fits the tangent reading better (7 standard errors). Under it, VRGaze's
  pitch reads 0.821 instead of 0.797. Yaw and all signs are unchanged.
- **What it changes (step 5, diagnostic only; saved gains divided by the estimate above).** A model that read rotation
  perfectly would have a VRGaze label gain of about 0.85 (yaw) and 0.83 (pitch), not 1. Read against rotation, the
  models trained on the project's matched renders (the pilot and the MPFB sets) follow 0.41 to 0.46 of the yaw
  rotation, against 0.35 to 0.39 of the labels. RIT-Eyes S-General follows 0.24. The Phase 3 (b) and (c) teachers
  follow 0.34 to 0.53, and the ViT-B linear probe 0.66. The Nymeria model follows 0.63 (yaw) and 0.47 (pitch). The label scale explains about a sixth of the yaw gap of the render models. The
  rest is the image gap, as `reports/phase2/eye-geometry.md` concluded.

## What exists

| file | what it is |
| --- | --- |
| `reports/followup/label-scale.md` | This report. |
| `reports/followup/label-scale-k.png` (48 KB) | Rotation per labeled degree, per VRGaze subject and per Nymeria participant, both axes, with the method's bias band. |
| `reports/followup/label-scale-fits.jpg` (113 KB) | Fitted pupil ellipses on VRGaze crops (top two rows, `id008` left eye, 400 px) and Nymeria frames (bottom, `aimee_davis`, both eyes). |

I changed no code or config in the repo and used no GPU. Scripts and intermediate files are under
`data/_scratch/label-scale/`:

- `cross_gains.py` computes the step-2 gains. Outputs: `cross_gains_main.jsonl`, `cross_gains_other.jsonl`.
- `pupil3d.py` is the geometry: camera models, conic fit, circle normals, refraction. `pupil_edges.py` and
  `frame_fit.py` do the per-frame pupil fit. `session_fit.py` chooses the normal and fits the scale.
- `read_vrgaze.py` reads the frames into `vr/` (1.5 GB). `fit_vrgaze.py` fits them into `vrfit/`.
- `aria_calib_all.py` writes `aria_calib.json`. `fit_nymeria.py` fits Nymeria into `nymfit/`.
- `vr_sessions.py`, `nym_sessions.py`, `ratio.py` and `checks.py` write the summaries to `results/`.
- `test_geometry.py`, `test_session.py`, `test_focal.py`, `raytrace.py` and `raytrace_geometries.py` are the checks.
- `gains_table.py` builds the step-5 table. `figure.py` draws the figures. The `look_*.png` sheets are fit overlays.
- `prewritten_0855.md` holds the outcome section as written before any gain, with its SHA-256 below.

## How to run it

All commands run from the repo root on the CPU. `S=data/_scratch/label-scale`.

```
PYTHONPATH=. uv run --no-sync python $S/cross_gains.py runs/transfer_source runs/transfer_reverse_none runs/transfer_check_baseline > $S/cross_gains_main.jsonl
PYTHONPATH=. uv run --no-sync python $S/read_vrgaze.py
PYTHONPATH=$S uv run --no-sync python $S/fit_vrgaze.py 1.0          # also 0.8 0.9 1.1 1.2, and "1.0 half"
/data/near-gaze/venv-aria/bin/python -I $S/aria_calib_all.py data/nymeria/sequences $S/aria_calib.json
PYTHONPATH=.:$S uv run --no-sync python $S/fit_nymeria.py
PYTHONPATH=.:$S uv run --no-sync python $S/vr_sessions.py 1.0 1.12 angle      # args: focal scale, E (0 = none), angle|tangent, [_half]
PYTHONPATH=.:$S uv run --no-sync python $S/nym_sessions.py 1.12 15            # args: E, min label range, [combined]
PYTHONPATH=.:$S uv run --no-sync python $S/ratio.py
PYTHONPATH=.:$S uv run --no-sync python $S/checks.py
PYTHONPATH=.:$S uv run --no-sync python $S/raytrace.py --asphere -0.26
PYTHONPATH=.:$S uv run --no-sync python $S/raytrace_geometries.py
PYTHONPATH=.:$S uv run --no-sync python $S/gains_table.py 0.85 0.83
PYTHONPATH=.:$S uv run --no-sync python $S/figure.py
```

Wall clock on this machine: reading the VRGaze tarballs takes a few minutes with 8 processes. Each VRGaze fit takes
61 s with 10 processes. The Nymeria fit took about 5 minutes in total, over three runs (the first two stopped on
participants without per-eye labels; reruns skip finished participants). Each session summary takes under 40 s.

## What I verified

### Written before any gain was computed (2026-12-05 08:55 KST)

The text below is unchanged since 08:55, except that its headings moved down one level. A copy of the original is in
`data/_scratch/label-scale/prewritten_0855.md`, SHA-256
`3ff34f8e4072415df068be01efc4dffabdf212663d1e591e06059c0c740f7125`.

At this point I had read the five reports, the GazeShift paper and code, and the VRGaze label values of the 61
release-train subjects (to see their grid). I had not computed any gain from the Phase 5 predictions, and I had not
measured any eye rotation.

#### The model the tests rest on

Let θ be the eye's rotation. A labeled degree on device D stands for k_D degrees of rotation: L_D = θ / k_D. k = 1
means the labels are anatomical; k_V < 1 means a labeled VRGaze degree is larger than a degree of rotation. A model
trained on device S and applied to images of device T outputs a_ST · θ / k_S plus an offset, where a_ST is what the
image change does to the output per degree of rotation. In-domain, a is the model's own gain (0.94 to 0.96 for the
Phase 1 baseline). The gain that Phase 5 measures is the slope of prediction on label within subjects, so

- Nymeria model on VRGaze: g_NV = a_NV · k_V / k_N
- VRGaze model on Nymeria: g_VN = a_VN · k_N / k_V
- product P = g_NV · g_VN = a_NV · a_VN (the label scales cancel)
- ratio Q = g_NV / g_VN = (a_NV / a_VN) · (k_V / k_N)²

#### What each outcome would mean

1. **Only the label scales differ** (both a near their in-domain value): P is near the product of the two in-domain
   gains (about 0.9), and sqrt(Q) estimates k_V / k_N. With k_V / k_N = 0.8, g_NV would be about 0.76 and g_VN about
   1.19 on both axes.
2. **Only the images differ** (k_V = k_N): both gains fall below their in-domain values and P falls well below 0.9.
3. **Both**: P below 0.9, and Q away from 1 in the direction of the label ratio. The cross gains alone then cannot
   size the label ratio.
4. **A limit of the test that I see before running it.** If the two cameras show a degree of rotation over a
   different number of pixels (a magnification m), a model that reads pixel motion gets a_NV = m and a_VN = 1/m. P is
   still about 1, so P separates shrinkage (a model unsure of the new images pulling its output toward its mean) from
   rescaling. But Q = m² (k_V / k_N)², so a rescaling from the cameras looks exactly like a rescaling from the labels.
   A gain above its in-domain value is possible only through rescaling (labels or magnification). So the cross
   gains can show that the images compress the output; they cannot by themselves show that the labels differ.
5. Hence step 4 decides: a measure of rotation that reads no label, applied the same way to both datasets.
   - **VRGaze labels overstate the rotation** if the label-free rotation per labeled degree, k, is at most 0.90 on
     VRGaze on both axes and the VRGaze-to-Nymeria ratio k_V / k_N is at most 0.90, with its bootstrap 95% interval
     (over subjects) below 0.95 and staying below 0.95 under the systematic variations I list (camera focal length
     ±10%, the refraction correction).
   - **No label-scale difference** if k_V / k_N lies within 0.93 to 1.07 on both axes.
   - **Both datasets depart alike** (the method, not the labels) if k_V and k_N are both at most 0.90 and their
     ratio lies within 0.93 to 1.07.
   - Otherwise **not resolved**, and I report the numbers.

#### What I expect

- The cross gains: P well below 0.9 on both axes, because Phase 5 measured that the VRGaze model reads Nymeria at
  correlations of only 0.74 (yaw) and 0.38 (pitch). So outcome 2 or 3, with the image gap dominating. Q I cannot
  guess.
- The label-free rotation: about even odds between "VRGaze labels overstate" and "no label difference". For the
  first: `reports/phase2/eye-geometry.md` measured 0.74 to 0.85 against anatomy, and the Phase 2 label-free camera
  fit followed the labeled yaw at a gain of 0.86 to 0.92. For the second: a headset whose rendering angles were 20%
  off would show the world at the wrong angular size, and the anatomy priors behind both earlier numbers span the
  same 20% (centres of rotation 13 to 15.3 mm behind the apex).

### 1. The cross gains (step 2, measured)

Command: `PYTHONPATH=. uv run --no-sync python data/_scratch/label-scale/cross_gains.py <folders>`. For each run, it
rebuilds the rows that `near_gaze.transfer.score` scored, recomputes `metrics.offsets` from the saved
`pred_<device>_val.npy`, and asserts that the result equals the gain stored in `<device>_val.json` to 1e-6. Every run
passed. It also asserts that no test subject is among the scored rows. Validation sides only. VRGaze: the 6
validation subjects, `label_ok`, 48,302 pairs. Nymeria: the 20 validation participants, personalized rows, 18,020
pairs.

| seed | g_NV yaw, pitch | g_VN yaw, pitch | P yaw, pitch | Q yaw, pitch | g_NN yaw, pitch |
| --- | --- | --- | --- | --- | --- |
| 0 | 0.549, 0.360 | 0.376, 0.259 | 0.206, 0.093 | 1.46, 1.39 | 0.950, 0.964 |
| 1 | 0.513, 0.352 | 0.387, 0.337 | 0.198, 0.119 | 1.33, 1.04 | 0.959, 0.956 |
| 2 | 0.533, 0.452 | 0.364, 0.290 | 0.194, 0.131 | 1.46, 1.56 | 0.972, 1.006 |
| mean ± SD | 0.532 ± 0.018, 0.388 ± 0.056 | 0.376 ± 0.012, 0.295 ± 0.039 | 0.200 ± 0.006, 0.114 ± 0.019 | 1.42 ± 0.08, 1.33 ± 0.26 | 0.960, 0.975 |

g_NV comes from `runs/transfer_source` on VRGaze. g_VN comes from `runs/transfer_reverse_none`, the Phase 1
`vrgaze_supervised` model of the same seed on Nymeria. g_NN is the Nymeria model on its own validation participants.
The VRGaze model on VRGaze validation, `runs/transfer_check_baseline` (seed 0 only), gives 0.944 and 0.921. The
in-domain product is therefore 0.906 (yaw) and 0.898 (pitch). P is 0.22 and 0.13 of it.

- **Outcome 2 or 3 of the list above, as expected.** Both gains fall far below their in-domain values. The
  correlations are 0.945 and 0.876 forward but only 0.77 and 0.52 in reverse, so the image gap is not symmetric.
  Q therefore carries a_NV / a_VN as well as the label ratio, and it cannot be read as one. Taken alone, Q would put
  k_V / k_N at 1.19 (yaw) and 1.15 (pitch), the opposite direction of step 4 (inferred: an artefact of the
  asymmetric gap).
- **The bounds that a ≤ 1 would give are too wide to use:** 0.53 ≤ k_V / k_N ≤ 2.7 for yaw. Limit 4 of the list
  above also applies: the two cameras need not show a degree of rotation over the same number of pixels.
- **The Phase 5 report's 0.58 and 0.44 are test-side numbers.** The validation side gives 0.53 and 0.39.
- Other folders (`cross_gains_other.jsonl`). AdaBN keeps the forward gains at 0.55 and 0.40. Self-training moves them
  to 0.20 (yaw) and 0.55 (pitch). The flipped prior views read no yaw (−0.10 to 0.00). Reverse AdaBN gives 0.40 and
  0.26. Gains below 1 also arise within one device: scratch models trained on 1 VRGaze subject reach 0.24 to 0.56
  (yaw), and on 55 subjects 0.90 to 0.92. A gain below 1 alone says nothing about labels.

### 2. How VRGaze turns a target into an angle (step 3)

**What the sources say.** All quotes are from the copies fetched in Phase 0, under `data/_phase0/vrgaze/`.

- Paper, arXiv 2603.07832 v3, Section 3 (`paper.txt`): "Gaze labels correspond to the 2D Point of Regard (PoR) of the
  moving target on the VR display. These coordinates are computed from the known geometry of the headset."
- Supplement, Section C (`paper.txt`, CVF supplement): "the device provides a 90° horizontal field of view", and
  "strict temporal synchronization between the display rendering the visual stimulus and the camera's capture trigger
  ensures precise 2D Point of Regard ground truth labels across all 2.1 million recorded frames."
- Dataset card (`hf_README.md`), whole text: "# Dataset sample", "VRGaze dataset sample:", and an image. Nothing on
  units or geometry.
- GazeShift code (`repo/Datasets/VRGazeDataModuleUnsupervised.py`):
  - Lines 160 to 161 set `NUMBER_OF_GRID_CELLS_FROM_CENTER_TO_FOV_EDGE = 32` and `BINOCULAR_FOV = 90`.
  - `grid_to_angles` (lines 200 to 207) sets `dist_from_eye_to_grid = 32 / tan(radians(90/2))`, then `altitude =
    degrees(arctan2(length, dist_from_eye_to_grid))` with an azimuth around it. That is a polar angle from the
    "eye". `grid_to_vec` scales y by 49/27.
  - None of the three grid functions is called anywhere in the repo (grep, measured).
  - The released labels are read as `gaze_yaw_degrees` and `gaze_pitch_degrees` and turned into vectors by
    `yaw_pitch_to_xyz` (line 259: x = cos p sin y, y = sin p, z = cos p cos y). Its evaluation does the same
    (`models/GazeShift.py` `from_yaw_pitch_to_3D_np`, lines 797 to 803).

**What the labels say** (measured on the labels of the 61 release-train subjects, which are this project's 55
training and 6 validation subjects; inline Python in this slice's history, rerunnable from `train.npz`):

- The fixation targets, labels held for at least 200 pairs, take 18 distinct absolute values per axis. Their tangents
  are integer multiples of one unit, 0.0271739 = 1/36.8000, for k = 0 to 17. The largest deviation from atan(k /
  36.8) is 0.00005°. A grid linear in angle misses by up to 0.58°. The extreme label is atan(17 / 36.8) = 24.7949°,
  the release's ±24.7949° on both axes.
- The pitch of a grid row does not depend on yaw. Pitch 23.4986° occurs with yaw 0°, 1.557°, … 24.79°. So each axis
  is the arctangent of its own coordinate on a plane: a tangent pair. Spherical angles of the same planar point would
  give 22.75° of pitch at the corner, not 24.79°.

**Answers.**

| question | answer | basis |
| --- | --- | --- |
| unit | degrees | CSV column names; the code converts with π/180 |
| field of view | 90° horizontal for the device (supplement; also the code's unused constant). The targets span ±24.79°, a tangent of 0.462. | quotes, measured grid |
| reference point (eye or headset centre) | not stated anywhere. Both eyes share one label. For a virtual image at a fixed distance, a reference at either eye or at the centre changes a label by an offset, not a scale (inferred). | searched paper, supplement, card, code |
| angle or tangent | angles in degrees, each the arctangent of its own axis's planar coordinate: atan(k/36.8) per axis | measured grid |
| the constant | 36.8 grid steps to the plane. The code's unused grid (32 cells to a 45° edge) would give 32. Nothing public gives 36.8. | measured, code |

**The adapter against it.** `to_canonical(yaw, pitch) = gaze.from_yaw_pitch(-yaw, pitch)` reads the pair as
azimuth and elevation, like GazeShift's own `yaw_pitch_to_xyz`. The grid says it is a tangent pair, whose vector is
`gaze.from_tangents(-tan(yaw), tan(pitch))`.

- Over the 1,111,950 release-train pairs, the two readings differ by a median of 0.143°, p95 1.309°, and max 2.043°
  (measured; inline over `train.npz` with `gaze.angular_error_deg`).
- The eye's measured rotation (section 3) fits the tangent reading better. The residual is lower by 0.039 label
  degrees (SE 0.005, 603 eye-sessions, lower in 64% of them; measured from the two `vr_sessions_f1.00_E1.12_*.json`).
- The signs and the yaw axis are the same under both readings. The adapter passes the scale on faithfully; no reading
  of the labels removes it.

### 3. Eye rotation without a label (step 4)

**Method.** Labels enter only at the last step, the regression.

1. **Frames.**
   - VRGaze: the 55 training subjects. I used settled fixations: the label constant for at least 20 frames and at
     least 30 frames into the session. Two pairs per fixation, both eyes, full 400 px from the tarballs, 224 px crops
     around the release's pupil centre. That gives 15,869 pairs (`read_vrgaze.py`).
   - Nymeria: 176 of the 180 training participants of the Phase 5 split. Three have no personalized rows and one has
     the older CSV schema without per-eye yaw. Up to 200 personalized rows each, spread over the sequence, both eyes,
     240x320 from the cache (`fit_nymeria.py`).
2. **The pupil boundary.**
   - A dark region is grown from a seed: the release's pupil centre for VRGaze, and for Nymeria the first of six
     dark-blob candidates that gives an accepted ellipse.
   - 72 rays from its centre. On each, the sub-pixel position of the steepest dark-to-light rise is the edge.
   - Rays with a glint at the edge or a weak rise (lid, lashes) are dropped.
   - A robust direct conic fit is made on the edge points after unprojection to normalized coordinates (pinhole for
     VRGaze, each sequence's factory Kannala-Brandt model for Aria).
   - A frame is accepted with at least 30 points, no gap between kept rays over 75°, and an RMS residual of at most
     0.6 px (0.5 px for Nymeria).
   - Accepted: 25,261 of 31,738 VRGaze eye images (79.6%) and 28,402 of 70,400 Nymeria eye images (40.3%). Aria's
     camera sits close below the eye, so more frames lose the pupil to lids or to the frame edge. The overlays are in
     `label-scale-fits.jpg`.
3. **Normal.** The circle normal follows from the conic's cone under exact perspective (Safaee-Rad et al. 1992). It
   has two candidates. The one that points away from the eye centre is kept. The eye centre's image is where the
   candidates' image lines cross (Swirski and Dodgson 2013). The choice was clear in every session (median fraction
   1.00).
4. **Refraction.** The entrance pupil looks less tilted than the eye. Aguirre 2019 (Sci Rep 9:9360, copy in
   `data/_scratch/eye-geometry/src/`) quotes Mathur et al. 2013's fit over 30 subjects: "a cosine function that is
   both decentered by a few degrees and flatter by about 12% than the cosine of the viewing angle". The fitted
   parameters are D = 0.99, β = −5.30, E = 1.12; Aguirre's own model gives 1.14. `unrefract` turns the apparent tilt
   from the camera ray, φ, into E · arccos(cos φ / D).
5. **Scale.** Per eye-session, o_i = R · v(s_yaw · yaw_i, s_pitch · pitch_i), with R a free rotation (the mount,
   kappa, the offset) and v the project's `from_yaw_pitch`. The loss is a robust soft-L1 at 1.5°. The fit needs at
   least 20 frames and a label range of at least 20° (VRGaze) or 15° (Nymeria) on each axis.
   - Labels: VRGaze as released, made canonical and mirrored for the flipped right eye, as the adapter does.
   - Nymeria: each eye's own ray from `personalized_eye_gaze.csv` (row = camera-et frame index). The combined label
     rebuilt from them matched the cache's label in every row (max 2.3e-6°).
   - Subjects are averaged over their sessions, weighted by frames. The 95% intervals come from a 4,000-draw
     bootstrap over subjects.
6. **Cameras.**
   - VRGaze: the Phase 2 label-free camera fit (`data/_scratch/matched-render-pilot/out/camera_fit_L.json`,
     331.95 px at 400 px; `camera_fit_Rf.json` for the flipped eye), principal point at the image centre.
   - Nymeria: each sequence's factory calibration read from its `et.vrs` (`aria_calib.json`; focal 274.5 to
     278.6 px over 236 sequences).

**Checks of the method itself** (measured, synthetic):

- **Normal recovery.** 500 random circles, projected and fitted, give back their normal to within 1.2e-6°, worst case
  (`test_geometry.py`). The KB3 unprojection reproduces projectaria-tools' values for three pixels to 4 decimals.
  `unrefract` inverts Mathur's flattening exactly (40.0° back from 40°).
- **The whole chain.** Pupil circles on an eye rotating by a known scale were seen by the VRGaze camera, flattened as
  Mathur describes, and projected with 0.15 px noise (`test_session.py`). The fit returns 0.999 and 0.999 for a true
  1, and 0.800 and 0.800 for a true 0.8. Without `unrefract`, a true 0.8 reads 0.71.
- **Focal length.** A focal 10% short or long reads a true 0.8 as 0.750 or 0.842 (`test_focal.py`). The wrong focal
  also raises the residual, which gives a check on real data (below).

**Results** (measured; the commands are in How to run it). The other columns are VRGaze yaw, VRGaze pitch, Nymeria
yaw and Nymeria pitch, each a mean over subjects.

| variant | VRGaze yaw | VRGaze pitch | Nymeria yaw | Nymeria pitch |
| --- | ---: | ---: | ---: | ---: |
| **as described (E 1.12, focal ×1.00, adapter's angle reading)** | **0.822** | **0.797** | **0.884** | **0.925** |
| no refraction correction | 0.703 | 0.701 | 0.752 | 0.817 |
| E 1.08 / E 1.14 | 0.784 / 0.841 | 0.765 / 0.814 | | |
| VRGaze focal ×0.8 / ×0.9 / ×1.1 / ×1.2 | 0.749 / 0.790 / 0.848 / 0.869 | 0.745 / 0.775 / 0.816 / 0.831 | | |
| tangent reading of VRGaze labels | 0.822 | 0.821 | | |
| VRGaze at 200 px (cache resolution, Nymeria's edge settings) | 0.808 | 0.782 | | |
| plain least squares instead of the robust loss | 0.819 | 0.794 | 0.855 | 0.922 |
| Nymeria against the combined binocular label | | | 0.873 | 0.923 |
| Nymeria with a label range of at least 25° | | | 0.883 | 0.918 |
| left eye / right eye (median over sessions) | 0.814 / 0.838 | 0.799 / 0.809 | 0.886 / 0.886 | 0.915 / 0.917 |
| VRGaze jump protocol (id2xx, 22) / smooth protocol (33) | 0.806 / 0.833 | 0.793 / 0.800 | | |

- **Spread.** Per-subject SD is 0.063 and 0.062 on VRGaze and 0.103 and 0.107 on Nymeria. On VRGaze, p10 to p90 is
  0.745 to 0.896 (yaw) and 0.736 to 0.865 (pitch). One VRGaze subject of 55 reaches 0.95 on yaw (`id026`). On
  Nymeria, p10 to p90 is 0.79 to 0.97 (yaw) and 0.83 to 1.03 (pitch).
- **Fit residuals.** The median of session medians is 1.53° (VRGaze) and 1.80° (Nymeria).
- **The focal length, checked without the label scale.** The residual divided by the fitted scale measures how well
  the labels' pattern fits the normals, whatever the scale. Paired over the 603 VRGaze eye-sessions, against
  focal ×1.0: ×0.8 +0.075 (SE 0.012), ×0.9 +0.008 (0.006), ×1.1 +0.015 (0.005), ×1.2 +0.035 (0.008). A parabola puts
  the minimum at ×1.025. I take ×0.95 to ×1.10 as the plausible range: −2% to +3% on VRGaze's value.
- **Resolution.** Halving VRGaze's resolution lowers it by 1.7% (yaw) and 1.9% (pitch). Nymeria's pupils are not
  smaller in pixels than VRGaze's full-resolution ones: median semi-major axis 21.6 against 18.8 px. So the
  difference between the datasets is not a resolution effect.
- **The two recording protocols agree** (0.81 against 0.83 in yaw, 0.79 against 0.80 in pitch). The scale is a property
  of the conversion, not of one protocol (inferred).
- **What the method does not depend on.** The normal's rotation is independent of where the centre of rotation sits
  and of the iris size. These were the two anatomy priors behind `reports/phase2/eye-geometry.md`'s 0.74 to 0.85 and
  its alternative explanation, centres of rotation nearer the pupil. That alternative does not touch this measure
  (inferred from the geometry). The two measures agree.
- **A split by apparent tilt is not a valid test.** I fitted the low-tilt and high-tilt halves of each session apart
  (`checks.py`). VRGaze gave 0.81 for both halves in yaw. But tilt depends on the measured rotation, so the split
  selects on the outcome and biases each half's slope. Nymeria's halves read 0.82 against 0.885 for the whole. I do
  not use this check.

**The method's own bias, from a ray-traced eye** (inferred from a model; `raytrace.py`, `raytrace_geometries.py`).

- **The model eye.** Le Grand's schematic eye: anterior cornea 7.8 mm, either spherical or with asphericity Q −0.26;
  posterior 6.5 mm; indices 1.3771 and 1.3374; pupil 3.6 mm behind the apex and 10.5 mm in front of the centre of
  rotation. The pupil boundary is traced through both surfaces for each gaze and fitted by the same code.
- **Its flattening against measured eyes.** At Mathur's 100 mm, true tilt per apparent tilt is 1.180 (spherical) and
  1.172 (aspheric), against Mathur's 1.12 and Aguirre's 1.14. So this eye flattens about 4.5% more than measured eyes.
  At 25 mm it is 1.196 and 1.189, about 1.5% more than at 100 mm.
- **What the method reads for a true 1** (E 1.12):

  | camera geometry | median apparent tilt | reads, yaw | reads, pitch |
  | --- | ---: | ---: | ---: |
  | VRGaze-like (centre 30 to 36.6 mm away, camera 30 to 40° off forward) | 42 to 49° (data: 43°) | 0.943 to 0.961 | 0.935 to 0.954 |
  | Nymeria-like (centre 25 to 30 mm, 45 to 62° off forward) | 47 to 61° (data: 55°) | 0.917 to 0.939 | 0.923 to 0.946 |

- **The bound.** I take the low end from this eye and the high end from the same eye scaled to Mathur's flattening:
  VRGaze 0.95 to 0.99, Nymeria 0.925 to 0.97. The eye-centre choice gives the same readings as an oracle choice.

**Best estimates** (inferred from the measured values and the bounds above):

| | VRGaze yaw | VRGaze pitch | Nymeria yaw | Nymeria pitch |
| --- | --- | --- | --- | --- |
| measured, 95% CI over subjects | 0.822 [0.805, 0.838] | 0.797 [0.781, 0.813]; tangent reading 0.821 | 0.884 [0.868, 0.901] | 0.925 [0.909, 0.941] |
| divided by the method's bias | 0.83 to 0.865 | 0.805 to 0.84; tangent 0.83 to 0.865 | 0.91 to 0.96 | 0.95 to 0.99 |
| with the focal range (VRGaze only) and the statistics | **0.85 (0.80 to 0.90)** | **0.83 (0.78 to 0.89)** | **0.93 (0.89 to 0.97)** | **0.97 (0.93 to 1.01)** |

### 4. The verdict against the rule written at 08:55

- **VRGaze, pitch.** k_V is 0.797 (≤ 0.90). The ratio to Nymeria is 0.862 [0.839, 0.885], at most 0.90 with its
  interval below 0.95. It stays below 0.95 under focal ×0.8 to ×1.2 (0.81 to 0.90), E 1.08 to 1.14, and the tangent
  reading (0.888 [0.863, 0.910]). It also stays below 0.95 after the geometry-specific bias of the ray-traced eye
  (×0.98: 0.85). **Verdict: VRGaze labels overstate the rotation.**
- **VRGaze, yaw.** k_V is 0.822 (≤ 0.90), but the ratio to Nymeria is 0.930 [0.905, 0.954]. That is above the 0.90
  bar, and just inside the 0.93 edge of "no difference". "No difference" needs both axes, and pitch fails it.
  **Verdict by the rule: not resolved.** The ratio is held up by Nymeria's own low yaw (0.884). That value sits 0.04
  to 0.09 below the band the ray-traced eye allows for Nymeria's geometry (0.925 to 0.97). VRGaze's yaw (0.822) sits
  0.13 to 0.17 below its own band (0.95 to 0.99). I read yaw as overstated too, by about 1.18, with less certainty
  than pitch.

### 5. The main models' gains read against rotation (step 5, diagnostic, changes no reported error)

All values are on VRGaze's 6 validation subjects, `label_ok`, both eyes. "Against rotation" is the gain against
labels divided by k_V = 0.85 (yaw) and 0.83 (pitch). The ranges use 0.90 and 0.88 for the low end and 0.80 and 0.78
for the high end.

- Phase 2 rows come from the `evaluate breakdown` outputs those slices saved. No predictions were saved for those
  runs.
- Phase 3 and 4 rows come from each seed's `val.json`. One seed was recomputed from `pred_val.npy` and matched to 1e-6.
- The Nymeria row comes from step 2.
- Command: `gains_table.py 0.85 0.83`, `0.80 0.78` and `0.90 0.88`.

| model | seeds | yaw gain, labels | pitch gain, labels | yaw gain, rotation | pitch gain, rotation |
| --- | ---: | ---: | ---: | --- | --- |
| Phase 2 pilot: Swirski head, 3,200 renders (`swirski_pilot`) | 3 | 0.36 ± 0.02 | 0.23 ± 0.02 | 0.42 (0.40 to 0.45) | 0.28 (0.26 to 0.29) |
| MPFB 16 heads, 3,200 renders (`mpfb_heads20`) | 3 | 0.37 ± 0.04 | 0.08 ± 0.04 | 0.44 (0.41 to 0.46) | 0.10 (0.09 to 0.10) |
| MPFB 16 heads, 16,000 renders (`mpfb_heads20_frames1000`) | 3 | 0.37 ± 0.01 | 0.17 ± 0.01 | 0.44 (0.41 to 0.46) | 0.20 (0.19 to 0.22) |
| MPFB 64 heads, 3,200 renders (`mpfb_heads80`) | 3 | 0.39 ± 0.01 | 0.06 ± 0.04 | 0.46 (0.43 to 0.49) | 0.07 (0.07 to 0.08) |
| MPFB anatomical eye, 16,000 renders (`mpfb_geo_heads20_frames1000`) | 3 | 0.35 ± 0.02 | 0.15 ± 0.05 | 0.41 (0.39 to 0.44) | 0.18 (0.17 to 0.19) |
| RIT-Eyes S-General (`riteyes_synthetic`) | 3 | 0.20 ± 0.00 | 0.01 ± 0.07 | 0.24 (0.22 to 0.25) | 0.01 |
| ViT-S (a) linear probe (`teacher_s_probe_pilot`) | 1 | 0.30 | 0.10 | 0.35 (0.33 to 0.37) | 0.13 (0.12 to 0.13) |
| ViT-S (b) synthetic fine-tune (`teacher_s_synft_pilot`) | 3 | 0.40 ± 0.01 | 0.18 ± 0.03 | 0.47 (0.45 to 0.50) | 0.22 (0.21 to 0.23) |
| ViT-S (c) synthetic + unlabeled real (`teacher_s_distill_pilot`) | 3 | 0.29 ± 0.06 | 0.18 ± 0.04 | 0.34 (0.32 to 0.36) | 0.22 (0.21 to 0.24) |
| ViT-B (a) linear probe (`teacher_b_probe_pilot`) | 1 | 0.56 | 0.09 | 0.66 (0.63 to 0.70) | 0.11 (0.10 to 0.11) |
| ViT-B (b) synthetic fine-tune (`teacher_b_synft_pilot`) | 3 | 0.45 ± 0.03 | 0.23 ± 0.03 | 0.53 (0.50 to 0.56) | 0.28 (0.26 to 0.30) |
| ViT-B (c) synthetic + unlabeled real (`teacher_b_distill_pilot`) | 3 | 0.31 ± 0.08 | 0.21 ± 0.02 | 0.37 (0.35 to 0.39) | 0.26 (0.24 to 0.27) |
| Phase 4 student of ViT-B (c) (`student_b_distill`) | 3 | 0.30 ± 0.08 | 0.20 ± 0.02 | 0.35 (0.33 to 0.37) | 0.24 (0.23 to 0.26) |
| Phase 5 Nymeria model, no adaptation (`transfer_source`) | 3 | 0.53 ± 0.02 | 0.39 ± 0.06 | 0.63 (0.59 to 0.66) | 0.47 (0.44 to 0.50) |
| reference: ViT-S on real VRGaze labels (`teacher_s_supervised`) | 3 | 0.94 ± 0.00 | 0.93 ± 0.01 | 1.11 (1.05 to 1.18) | 1.12 (1.06 to 1.19) |

- **Renders and teachers.** These models learn rotation angles, because render labels are the rendered eye's pose. A
  perfect one would show 0.85 and 0.83 in the label columns and 1 in the rotation columns. The renders' yaw rises
  from 0.35-0.39 to 0.41-0.46. So about 0.15 of the gap to 1 is the label scale, and a factor of about 0.44 is left.
  That factor matches the 0.45 that `reports/phase2/eye-geometry.md` attributed to the image gap.
- **The Nymeria model** outputs Nymeria-label degrees. A perfect one would show 1/k_N, about 1.03 to 1.07, in the
  rotation columns. Its image factor is therefore about 0.6 (yaw) and 0.45 (pitch).
- **The last row** learns VRGaze's labels, so above 1 in the rotation columns is what it should show.
- These are validation-side gains. `report.md` quotes test-side ones for Phase 3 (for example 0.45 and 0.32 for ViT-B
  (b)).

### Tests

`uv run --no-sync pytest -q`: 141 passed in 242.54 s, exit 0 (measured, 2026-12-05 09:23 KST, log in
`data/_scratch/label-scale/pytest.log`). I changed no repo code, so the suite only confirms that the tree others
share still passes. Untracked configs `configs/mpfb_app_*` in the tree belong to the concurrent `appearance-gap`
slice.

## Decisions

- **The rotation measure is the pupil's circle normal, not the limbus.** The pupil is the sharpest, highest-contrast
  ellipse in both datasets. Its corneal flattening is measured in humans (Mathur et al. 2013). The limbus is low in
  contrast on VRGaze, cut by lids, and its visible edge is itself seen partly through the cornea. The existing limbus
  detector (`data/_scratch/eye-geometry/limbus.py`) fits a circle, not an ellipse, so it gives no tilt.
- **Exact perspective, not an orthographic ellipse ratio.** The camera is about 25 to 35 mm from the pupil. As the eye
  turns, the ray to the pupil turns by about a third as much. With the camera on the eye's axis, the tilt seen against
  the ray grows D / (D − ρ) ≈ 1.4 times as fast as the eye turns (ρ ≈ 11 mm, D ≈ 37 mm; inferred from the geometry).
  An axis ratio read orthographically would overstate the rotation by that much.
- **Settled fixations for VRGaze**, two frames per fixation. This keeps the eye on the target and keeps the 5-frame
  pursuit lag out of the regressor, where it would bias the slope down.
- **Each eye's own Nymeria ray.** Vergence is real eye rotation. The combined label gives the same result (0.873 and
  0.923), so the choice does not matter.
- **The robust loss is the primary.** Nymeria has heavy-tailed bad fits (blinks, lids). Plain least squares lowers its
  yaw to 0.855 and leaves VRGaze unchanged.
- **The bias bound uses a schematic eye that I calibrated against Mathur's measurement, not one I fitted to the
  data.** It is the only absolute reference I had without new data. I report both ends rather than pick one.
- **No GPU and no renders.** The renders' corneas are glass of index 1.336 with a 6.7 mm radius
  (`scripts/render_mpfb.py`). Their flattening is not a human's, so they cannot calibrate the method's absolute scale
  without a re-render.
- **Step 5 divides by the best estimates (0.85 and 0.83), not the raw readings (0.82 and 0.80).** The raw readings
  carry the method's bias, which the ray trace puts at 1 to 5% for VRGaze's geometry.

## Open questions

- **Why the VRGaze labels overstate.** Not resolved. A conversion that put the target plane at 36.8 grid steps when
  the optics put it at about 43 would give 0.85 (inferred arithmetic, no evidence for the number 43). Only the
  authors can say, and asking them is a message outside the run (the operator's call; GitHub issue #2 already asks
  about the convention).
- **Nymeria's yaw, 0.88.** It sits at the low edge of its bias band, and pitch sits at 0.93. Meta's labels slightly
  overstating yaw, or the method, could explain it. Not separated.
- **The near-camera flattening of real eyes.** A ray-traced model eye fitted to Mathur's data at 25 to 35 mm (Aguirre's
  gkaModelEye, MATLAB, not tried) would replace the schematic-eye bound. It needs no data and no GPU.
- **Whether to switch the adapter to the tangent reading.** It would change every VRGaze label by up to 2.04°, all
  caches built from it, and every reported VRGaze number slightly. It is a contract decision for the coordinator.
  Nothing here depends on it except VRGaze's pitch value (0.797 or 0.821).
- **Whether to rescale VRGaze labels.** I rescaled nothing. Rescaling would change no calibrated number, since a
  per-user affine absorbs a scale. It would change every uncalibrated number on VRGaze for models trained on true
  angles.

## Recommendation

- **Read VRGaze gains against a ceiling of about 0.85 (yaw) and 0.83 (pitch)** for any model trained on true rotation
  angles: renders, and Nymeria within about 5%. This is a better cap than the 0.74 to 0.85 that `eye-geometry.md`
  gave, because it does not depend on the centre of rotation. Change no reported error.
- **Keep the appearance gap as the main cause.** Read against rotation, the render-trained models still follow only
  0.41 to 0.46 of the yaw and 0.07 to 0.28 of the pitch (pilot and MPFB sets). The label scale is about a sixth of
  the yaw gap. Tell the
  `appearance-gap` worker that the cap is about 0.85 and 0.83.
- **Do not read Phase 5's transfer gains as a label-scale measurement.** Their product across directions is 0.20
  (yaw) and 0.11 (pitch) of 1. The image gap between the devices dominates them.
- **Decide on the tangent reading** in `near_gaze/datasets/vrgaze.py` (see Open questions). The data favour it, but it
  touches every VRGaze number by up to 2°.
- Commit this slice: the report and two figures under `reports/followup/`. Everything else is under `data/` and
  `runs/`, which git ignores.
