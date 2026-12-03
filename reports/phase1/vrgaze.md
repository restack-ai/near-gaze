# Phase 1 slice: vrgaze

Goal: turn the VRGaze download into the one cache that every later experiment reads, with a label convention, a subject split, and label masks that later phases can trust.

The full cache is built and checked. It is `data/cache/vrgaze/r200s2`, holds 626,357 left/right pairs at 200x200, takes 50.1 GB (46.7 GiB), and took 1 min 51 s to build. VRGaze yaw is positive toward the subject's right and pitch is positive up. This agrees with the Phase 0 inference, and it now rests on 68 subjects and both eyes instead of one frame. The `label_ok` mask keeps the session-start (0, 0) labels after the first 20 frames, because the pupil shows that the subject is looking at the centre target then. This differs from the kickoff's example. See Decisions.

## What exists

- `near_gaze/datasets/vrgaze.py`
  - `to_canonical(yaw_deg, pitch_deg)` returns `gaze.from_yaw_pitch(-yaw, pitch)` in radians, which is the head-frame unit vector.
  - `label_ok(labels)` takes one session's labels and returns a bool mask. A frame is ok once 20 frames have passed since the session start and since the label last moved more than 1.0° in one frame.
  - `read_index(src)` parses `metadata_{train,val}.csv` and the static CSVs. It stops with an error when a subject is in both CSVs, when a right path does not match its left path, or when a session lists a frame twice.
  - `prepare(...)` streams each tarball with `tarfile` mode `r|gz` in a worker pool. It decodes only the selected frames, with libjpeg 1/2 DCT scaling, straight into the `CacheWriter` memmap. It stops with an error if a selected image is missing from its tarball.
  - `check(path)` opens a finished cache and fails if a session spans two subjects or a test subject has rows on the train side. It prints the split sizes. `prepare` calls it at the end.
- `tests/test_vrgaze.py` has 6 tests.
  - The convention test uses 2,400 real rows of 20 subjects (`tests/fixtures/vrgaze/pupil_shape.csv`, 119 KB). The test fails when the yaw sign or the pitch sign is flipped. I checked both flips.
  - The other tests cover the `label_ok` rule, the pair, label, and mask layout of a cache written from a synthetic release, rerun safety, a subject in both splits, and a missing image.
- The cache is `data/cache/vrgaze/r200s2`. Its `meta.json` holds the conversion, the mask rules, the source revision `40cedd15a698bbdcd56c0b1ed44a6119ad2192af`, and the no-license note.

Cache contents (measured, from `check` at the end of the full run):

| side | pairs | subjects | sessions | `static` | `label_ok` | `static & label_ok` |
| --- | --- | --- | --- | --- | --- | --- |
| train | 559,753 | 61 | 370 | 7,540 | 513,490 | 7,370 |
| test | 66,604 | 7 | 46 | 1,006 | 58,295 | 987 |

`test_subjects` is id006, id012, id018, id103, id225, id226, and id229, which are the seven `val/` subjects of the release and of paper Table 2. `mirrored` is `(False, True)`, and `label_kind` is `target`.

## How to run it

Build the cache. A rerun on a finished cache prints `already complete` and exits in 3 s. A rerun into a folder that holds a different cache stops with an error.

```
uv run --no-sync python -m near_gaze.datasets.vrgaze prepare --src data/vrgaze --out data/cache/vrgaze/r200s2
```

Optional flags are `--stride N` (default 2), `--workers N` (default 8), and `--subjects id001,id002` for trial runs.

For training, use `label_ok` as the default filter. For the paper's fixation evaluation, use `static & label_ok`. Pass slot 1 predictions through `gaze.mirror`, as the contract says.

## What I verified

Scripts and their outputs are in `data/_scratch/vrgaze/analysis/`. Figures are in `data/_scratch/vrgaze/figs/`.

### Sign convention

The pupil-centre annotations (`metadata_*_features.csv`) fix the direction in which each label moves the pupil in the image. The eye anatomy and the camera placement fix which image direction is up and which side is temporal. Together they give the sign.

1. **The label moves the pupil the same way in every subject (measured, 68 subjects, both eyes).** I fitted pupil position against the label on settled frames, per subject and eye (`pupil_axes.py`, output `pupil_axes.out`). In `_L` images, +yaw moves the pupil toward 120° to 151° in the image, and +pitch moves it toward 29° to 45°. Angles count counter-clockwise from image +x, with image up at 90°. In `_R_flipped` images, +yaw moves the pupil toward -51° to -33°, and +pitch toward 26° to 49°. No subject has the opposite orientation, so no subject has flipped labels. The pupil moves 1.6 px per degree of yaw and 1.4 px per degree of pitch at 400 px, averaged over the 68 subjects.
2. **Pitch+ is up (measured).** In 64 tiles from 16 subjects, both eyes, the upper lid and its lashes lie on the upper right, the side toward which +pitch moves the pupil (`figs/anat_a.png` to `figs/anat_d.png`). Pupil roundness gives a second check. Each camera is below its eye, so the pupil looks roundest when the eye looks down. Pooled over 20 subjects with a per-subject offset, the roundness slope against pitch is -0.0035 ± 0.0002 per degree for `_L` and -0.0028 ± 0.0002 for `_R_flipped` (±2 SE) (`shape_fit.py`). Per subject-eye, 36 of 40 slopes agree. The 4 exceptions are right eyes, where the lid can cover the pupil when the subject looks down.
3. **Yaw+ is the subject's right (measured, with one assumption).**
   - Supplement Fig. 9 shows each camera at the lower outer (temporal) corner of its lens (`figs/supp_fig9-6.png`).
   - A pupil looks roundest when the eye points at its camera. I segmented the pupil in 11,052 full-resolution images, left and right, of 20 subjects (`pupil_shape.py`). For `_L` the roundness falls with +yaw in 20 of 20 subjects, and for `_R_flipped` it rises with +yaw in 20 of 20, each beyond 2 SE (`shape_fit_train20.out`). The 16 subjects of the anatomy sheets show the same thing by eye. So the `_L` camera sits on the -yaw side of its eye and the `_R` camera on the +yaw side.
   - With temporal cameras, +yaw therefore turns the `_L` eye nasally and the `_R` eye temporally. If `_L` is the subject's left eye, +yaw points to the subject's right.
   - The assumption is that `_L` is the left eye. The other reading needs two faults at once, a swapped eye name and a mirrored camera image. The images fit an unmirrored left eye in `_L` and an unmirrored right eye flipped by the release in `_R_flipped`. I call the sign settled under that assumption.
4. **The sign holds on subjects outside the evidence (measured on the cache).** I did the roundness fit on the 200 px cache images of the 48 subjects outside the test fixture, 250 `label_ok` pairs each (`verify_cache.py`, output `verify_cache.out`). They include all 7 test subjects. The x slope has the expected sign in 93 of 96 subject-eyes. On the 42 subjects that I had never looked at before this check, the count is 82 of 84. The 3 exceptions are the right eyes of id035, id225, and id228. Their left eyes agree, and at full resolution their right-eye slopes are -0.0018 ± 0.0010, -0.0005 ± 0.0006, and -0.0014 ± 0.0010. So the right-eye roundness gives no clear signal for those three. Inferred cause: headset fit puts those right eyes closer to straight above the camera.
5. **The pupil moves as the convention says in decoded pairs (measured, visual).** `figs/cache_pairs.png` shows cache pairs of id103, id225, id205, and id501 at the most left, right, up, and down canonical gaze. At +x (left) the left eye faces its camera and the right eye turns away. At -x the reverse holds. At +y the pupils move toward the brow.

### Label defects

Counts come from the released CSVs, with each session keyed by `idNNN/session/take` (`csv_audit.out`, `csv_audit2.out`, `defects.out`). Residual means the distance between the label and the gaze implied by the pupils. I computed the implied gaze per session from a quadratic fit of label against both pupil centres on settled frames (`label_vs_pupil.py`). It is in degrees of yaw and pitch, and it is not ground truth.

| defect | train | val | what the cache does |
| --- | --- | --- | --- |
| (0, 0) labels at session start | 29,514 pairs, all 370 sessions | 3,593, all 46 | first 20 frames not `label_ok`. After that the residual matches other ok frames (median 1.31° train). |
| (0, 0) labels at session end | 3,055 pairs, 44 sessions | 302, 4 | ok 20 frames after the move to (0, 0) |
| label jumps over 5° in one frame | 4,119 | 579 | 20 frames not `label_ok` after each |
| target glides at 1° to 5° per frame | 148 steps | 1,549 steps, 1,548 of them in id012 sessions 1 to 5 | 20 frames not `label_ok` after each step |
| eye lags the label after a jump: residual median above 25° for 8 frames, back to steady state at about 20 | | | covered by the rule above |
| eye lags a moving target by about 5 frames: median residual is lowest when the image at frame i meets the label at frame i-5 (1.12° against 1.41° unshifted, train) | | | not changed. See Open questions. |
| `label_ok` false in total | 92,355 (8.3%) | 16,601 (12.6%) | residual median 11.98° (train) and 8.41° (val), against 1.31° and 1.05° for ok frames |

Static CSV defects:

- Every right-eye path is misspelled `_R_fliped.jpg`. `read_static` fixes it.
- 444 train static rows name frames that are not in `metadata_train.csv`. Subjects id010 (114), id011 (126), and id034 (89) are not in the release. 60 rows of id001 and 55 of id013 name frames that the release lacks.
- id013/1/1/66770 is listed twice with pitch +13.74° and -13.74°. It is left out of `static`.
- The static label differs from the main label of the same frame in 6,542 of 7,542 train rows and 870 of 1,006 val rows. The difference has a median of 0.19°, a p95 of 1.5°, and a maximum of 48°. The main label agrees better with the pupils, with a median residual of 0.69° against 0.86° (train) and 0.58° against 0.73° (val). So the cache stores the main label for every row.
- 375 train and 46 val static rows carry the label (0, 0). The 349 train rows of these that name a released frame sit at median position 46 in their session, inside the session-start (0, 0) run. 170 train and 19 val static frames fail `label_ok`.
- id104, id228, id501, and id513 have no static rows.

Other quirks:

- Session id220/6/1 (207 pairs) is in the tarball and in `metadata_train_features.csv`, but `metadata_train.csv` does not list it. It has no labels, so the cache leaves it out. id025's tarball also holds a `Thumbs.db`.
- The 68 tarballs hold 2,488,615 files. The prepare run matched 2,488,200 of them to the metadata, which is every pair the metadata lists, so no labelled image is missing. This answers the Phase 0 question about missing files. The paper's 2.1M count is still unexplained.
- Three sessions have two takes, id001/1, id501/1, and id513/1. A session key that leaves out the take merges two recordings and creates false time steps.
- File-name timestamps advance by 23, 24, 46, or 47 ms in 99% of steps, with a mean of 33 ms. A frame index is therefore not a uniform 33 ms clock. 699 train and 170 val gaps exceed 100 ms, and the longest is 1,547 ms.
- The release mixes two recording protocols, split by subject ID. The 27 id2xx subjects jump the target between fixation points, 4,684 jumps over 5° in total, and 33.3% of each subject's frames fail `label_ok`. The 41 id0xx, id1xx, and id5xx subjects move the target smoothly, with 14 jumps over 5° in total. Their median `label_ok` failure is 0.5%, which is only the session starts. The exceptions are the glide subjects id012 (32.8%), id501, and id513 (6% to 8%). The test set has three smooth subjects (id006, id018, id103), the glide subject id012, and three jump subjects (id225, id226, id229).

### Prepare run and rerun

- The full run took 1 min 51 s wall clock in 1 run (`/usr/bin/time -v`, log `data/_scratch/vrgaze/prepare_full.log`). It decoded 1,252,714 images in 106 s, which is 11,775 images/s with 8 workers. Load average was 6.9 at the start. Inferred limiter: worker CPU, since the job used 615% CPU and 601 s of user time. It read 80.9 GB from disk, a mean of 0.73 GB/s. I did not measure the disk's peak rate, so disk reads are not ruled out as a second limit.
- In 1 process on id004, with load average 38 (`bench_decode.py`), the tar.gz stream ran at 367 MB/s from page cache. A full 400 px decode took 0.48 ms per image. The 1/2 DCT-scaled decode took 0.25 ms. The 1/2 decode differs from a full decode plus a 2x2 box reduce by 0.15 gray levels on average, with a maximum of 6, over 500 images.
- A rerun on the finished cache printed `already complete` in 2.9 s. The tests also cover a rerun with another stride, which stops with an error, and a missing image, which leaves no cache.
- `uv run --no-sync pytest -q`: 43 passed.

## Decisions

- **200x200, stride 2, plus every static frame.** These come to 626,357 pairs and 50.1 GB. The table counts pairs with the static frames added.

  | size | stride | pairs | GB |
  | --- | --- | --- | --- |
  | 200 | 1 | 1,244,100 | 99.5 |
  | 200 | 2 | 626,357 | 50.1 |
  | 200 | 3 | 420,458 | 33.6 |
  | 160 | 1 | 1,244,100 | 63.7 |
  | 224 | 2 | about 626,000 | 62.9 |

  - 200 is half of 400, so libjpeg decodes straight to it at 0.25 ms per image, and it matches DistillGaze halving its captures. The pupil then moves about 0.8 px per degree of yaw and 0.7 px per degree of pitch. Inferred: a CNN can resolve that, because the label noise floor is about 1° (residual median 1.05° to 1.31° on ok frames).
  - Stride 2 keeps 15 fps. Between kept neighbours the pupil moves a median of 0.51 px at 400 px, which is about 0.3°. The mean image difference between kept neighbours is 4.1 gray levels, against 19.2 between random frames of the same session. Stride 3 would save 17 GB but drop a third of the pursuit frames.
  - Static frames are always kept, because they are the paper's evaluation set and many sit at odd frame indices.
- **`label_ok` keeps the session-start (0, 0) frames after 20 frames.** The kickoff named these labels as untrustworthy. The pupils say otherwise. Over frames 0 to 9 of a session the residual median is 7.5°, and over frames 20 to 59 it is 1.3° to 1.5° (train), the same as other ok frames. 27,594 of the 36,464 released (0, 0) pairs stay `label_ok`, and 14,109 of the 18,550 (0, 0) rows in the cache. To drop them anyway, AND the mask with `~np.all(cache.gaze == (0, 0, 1), axis=1)`.
- **The rule uses only the label sequence, not the pupil fit.** A pupil-based filter would favour frames that a pupil regression already gets right, which would bias any evaluation.
- **Main CSV labels everywhere, including static rows.** They agree better with the pupils, as shown above.
- **A rerun into an existing folder compares the cache with what the arguments would build.** It skips the work when they match and stops with an error when they differ.

## Open questions

- **Pursuit lag.** On moving-target frames the eye trails the label by about 5 frames (165 ms). The train-eval slice could test training with the label at frame i-5. I did not change the labels because the lag mixes physiology with a possible display-to-camera offset that the data cannot separate.
- **The `_L` means left-eye assumption.** Only the authors can confirm it, for example on GitHub issue #2. Contacting them is the operator's call.
- **Two protocols.** Smooth-pursuit subjects have the 5-frame lag on most frames, and jump subjects have it on few. Per-subject errors on the test set may split along this line, so the train-eval slice could report the two groups apart.
- **Not checked.** Blinks and closed-eye frames keep `label_ok` true, because their label is fine but the image shows no pupil. I did not count them.
