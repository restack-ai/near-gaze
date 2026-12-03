# Phase 1 slice: rit-eyes

Goal: Phase 2 trains on labeled synthetic near-eye images, and the RIT-Eyes pre-rendered sets are the only ones that download with no terms step. This slice gives Phase 2 a way to fetch them from a slow host and a cache it can train on next to VRGaze. The RIT-Eyes sets have no license, so every result that uses this cache is research-only (`report.md`, 결정 기록).

All work ran on 2026-12-02 on the CPU. Each claim carries a label: measured (with its command), inferred, or not checked.

## What exists

- `near_gaze/remote_zip.py` is the new shared module that the coordinator asked for. It has two public functions.
  - `list_members(url, size=None)` reads the central directory of a remote zip with HTTP range requests. It returns a dict from member name to `Member` (offset, end, compression, sizes, CRC). Pass `size` when you know the file size. A zip whose directory fits in the last 128 KiB costs one request.
  - `fetch(url, members, dst)` writes each chosen member to `dst/<member name>` with at most 8 connections. It joins adjacent members into one request of up to 8 MiB. Each member streams into `<name>.part`, is inflated and checked against the CRC and size in the central directory, and is then renamed into place. A rerun skips finished files and resumes a `.part` at its current length. It retries a stalled member 5 times with backoff, stops at once on a 4xx answer, finishes the other members, and then raises. No log line or error message contains the URL.
- `near_gaze/datasets/rit_eyes.py` is the adapter. It imports `remote_zip`.
  - `fetch` downloads the 24 metadata pickles and the first `--per-head` renders of every head. It works in passes of 250 frames per head, so a stopped fetch leaves every head with about the same number of frames.
  - `read_metadata` reads a pickle with an unpickler that allows only the three NumPy globals the release uses. It returns float64 arrays with one row per frame.
  - `gaze_from_angles(az, el)` converts the label to the head-frame unit vector of `near_gaze/gaze.py`. It is `gaze.from_yaw_pitch(radians(az), radians(el))`.
  - `prepare` writes one cache per set from whatever has been fetched. The last folder of `--out` names the set.
- The cache in `data/cache/rit-eyes/s-general` holds the 480 sample frames now. It has `eyes=1`, `mirrored=(False,)`, 200x200 images, `label_kind="rendered"`, subjects `"1"` to `"24"`, one session per head, and no test subjects. It adds `mask_glasses` (eyeglasses rendered) and `mask_camera_below` (camera centre below the eye centre).
- The `rit-eyes)` branch of `scripts/download_data.sh` now runs the fetch for all 2,000 frames per head of S-General.
- Tests: `tests/test_remote_zip.py` (7 tests against a local range server) and `tests/test_rit_eyes.py` (4 tests). Fixtures in `tests/fixtures/rit_eyes/` are 17,752 bytes. They hold rows 0 to 9 of the head 1 and head 2 pickles in the release's own pickle format, and the pupil class of those 20 frames from `mask-withoutskin` as 1-bit PNGs.
- I deleted the 162 MB partial `data/rit-eyes/s-general.zip`, as the kickoff allowed. The fetch stores members as files, so it could not use that prefix.

## How to run it

Start the long fetch as the tracked background job. Either line does the same thing.

```
uv run --no-sync python -m near_gaze.datasets.rit_eyes fetch --set s-general --per-head 2000 --dst data/rit-eyes
scripts/download_data.sh rit-eyes
```

- It fetches 48,000 renders and 24 pickles. That is 13.17 GB over the network and 49.5 GB of TIFF files under `data/rit-eyes/s-general/` (measured from the zip directory: 274 KB compressed and 1.03 MB stored per render on average).
- Expected time is 45 minutes at the median measured rate of 5.1 MB/s. The measured rates span 0.46 to 16.7 MB/s, so the run can take from 13 minutes to 8 hours. One pass of 250 frames per head is 1.65 GB, or about 5 minutes at the median rate.
- It logs progress to stderr every 30 s. It exits 1 with `N runs of members failed; rerun to resume` when any member fails. Rerun the same command to resume. A finished rerun lists the directory and downloads nothing.

Build the cache at any time, during the fetch or after it. It uses every finished render and rebuilds the whole cache on each run.

```
uv run --no-sync python -m near_gaze.datasets.rit_eyes prepare --src data/rit-eyes --out data/cache/rit-eyes/s-general
```

The 480-frame cache took 2.1 s (one run, load average 11.5), so 48,000 frames should take about 4 minutes (inferred) and fill 1.9 GB.

## What I verified

**Throughput (measured).** Every number is the aggregate of 8 parallel range requests to the S-General zip.

| time | load avg | bytes | rate | command |
| --- | --- | --- | --- | --- |
| 15:30 | 3.0 | 8 x 1 MB | 2.3 MB/s | `curl -r` |
| 15:31 | 2.8 | 8 x 4 MB | 0.46 MB/s | `curl -r` |
| 15:33 | 3.1 | 8 x 4 MB | 1.08 MB/s | `curl -r` |
| 15:34 | 1.8 | 8 x 4 MB | 5.1 MB/s | `curl -r` |
| 15:43 | 7.3 | 131.8 MB of sample renders | 7.3 MB/s | `rit_eyes fetch --per-head 20` |
| 15:52 | 11.6 | 8 x 8 MB | 15.9 MB/s | `remote_zip._get`, `data/_scratch/rit-eyes/scripts/throughput.py` |
| 15:54 | 12.6 | 8 x 8 MB | 16.7 MB/s | same |
| 15:56 | 17.6 | 8 x 8 MB | 4.8 MB/s | same |
| 15:58 | 8.3 | 8 x 8 MB | 15.1 MB/s | same |

- The median of these 9 runs is 5.1 MB/s.
- One connection gave 19 to 454 KB/s in five runs. Time to first byte was 0.7 to 2.4 s, so the fetch joins adjacent members into 8 MiB requests.
- The limiter is the remote host or the network path (inferred). The same 8-connection pattern ran 36 times faster at 15:54 than at 15:31. The fetch used 5.1 s of CPU for 131.8 MB, so the local side was idle.
- The rate changes within minutes, so the run-time estimate is a range, not a forecast.

**Fetch correctness (measured).**
- `list_members` read all 192,144 entries of the 14.57 GB ZIP64 archive in 8.2 s.
- The 20-per-head sample fetched 480 renders. Every member passed its CRC check, and no `.part` or `.tmp` file was left. A rerun reported `0 of 504 members to download`.
- `tests/test_remote_zip.py` covers the rest against a local server: a cut connection resumes at the cut byte, a `.part` from a killed run resumes at its length, corrupt bytes never become a member file, a signed URL appears in no log line or error, and member names that leave the folder are refused.

**Labels, frame, eye, and signs.** The label is the eye's rotation in the head. +az turns the eye toward the subject's left, and +el turns it up.
- The metadata agrees with itself exactly (measured over all 48,000 rows). `iris_loc` equals `r * (cos el sin az, -cos el cos az, sin el)` with r = 1.000 or 1.003, and the largest gap is 0.000 deg. The scene has the eye centre at the origin, the face toward -y, and +z up. So +el moves the iris up in the scene.
- The images agree with the labels (measured, `data/_scratch/rit-eyes/scripts/project.py` on 480 frames from all 24 heads). I took the head-frame label, put it at radius 1 in the scene, and projected it through each frame's recorded camera. The camera is orthographic, sits at `camera_3d_center`, looks along `cam_az` and `cam_el` with +z up, and spans `ortho_scale` scene units across 640 px. That model put the label on the rendered pupil (`mask-withoutskin`, 475 frames with a visible pupil) with a median miss of 6.4 px, p95 24 px. Negating az misses by a median of 68 px, negating el by 75 px, and negating both by 119 px. A free fit of pupil radius and camera scale leaves a median of 1.3 px horizontally and 0.9 px vertically. That fit gives a radius of 1.05 to 1.07 and a scale of 0.98 to 0.99, so the orthographic camera model with the recorded scale is right.
- The camera moves from frame to frame, and the same model fits every camera pose. So the angles are in the head frame, not in the camera frame (measured by the fit above).
- One frame of 475 misses by 138 px (head 2, frame 0). Its eyeball centre sits 215 px from where the recorded camera puts it, so that frame's camera fields disagree with its render (measured). The label itself looks right in that image (inferred by eye).
- Every render shows the subject's left eye (inferred from the images and the scene axes). In frontal views (S-NVGaze frame 0000, S-General head 7 frame 0, head 2 frame 13) the caruncle and the medial canthus are on the image left. The scene's +z is up and its face looks toward -y, so +x is the subject's left. Cameras up to 61 deg toward +x see the eye with no nose in the way, so +x is the temporal side. That matches the Pupil Labs Core camera that S-General simulates, which sits on the temporal side (inferred). I first tried to test the eye with the `left_corner` and `right_corner` fields. Head 20 breaks the rule that the inner corner sits further forward, so I dropped that test.
- `tests/test_rit_eyes.py::test_label_lands_on_the_rendered_pupil` pins this on real rows. The 20 fixture frames give a median miss of 6.2 px with the module's conversion and 58 px or 65 px with either sign flipped. The test fails above 12 px.
- The renderer's help text says that +el means down. The images say up, so the code comment that Phase 0 found is wrong for the released data.
- Head 3 is rendered with az from -19.5 to +39.8 deg and el from -40.0 to +19.6 deg. The other 23 heads use plus or minus 30 deg (measured). Head 3's labels still land on its pupils with a median miss of 3.9 px, so only its gaze range differs.

**Metadata reader (measured).** All 24 S-General pickles use only `numpy.core.multiarray._reconstruct`, `numpy.ndarray`, and `numpy.dtype` (listed with `pickletools.genops`). `read_metadata` reads all 24. A pickle that calls `os.system` raises `UnpicklingError` and runs nothing (test).

**Cache (measured).** `open_cache` on `data/cache/rit-eyes/s-general` gives 480 rows, 20 per head, unit gaze vectors (largest norm error 6e-8), `mask_glasses` on 51.5% of rows, and `mask_camera_below` on 66.2%. I looked at 12 cache images. Each is the centre crop of the render with the eye inside it.

**Tests.** `uv run --no-sync pytest -q` passed 48 tests in 81 s, all workers' tests included. The evidence scripts for the numbers above are in `data/_scratch/rit-eyes/scripts/`.

## Decisions

- **Fetch members to files, not a sparse copy of the zip.** I first built a sparse local copy of the zip. The coordinator then asked for a shared module that fetches members to a folder, so I switched. Files cost 3.8 times the disk of the compressed members (49.5 GB against 13.2 GB) because the TIFFs inside the zip are uncompressed. `/data` had 454 GB free.
- **Fetch all of S-General.** The kickoff expected days for 77.6 GB. The measured rates put S-General's 13.2 GB of renders between 13 minutes and 8 hours. The passes keep the heads balanced if the job stops early. The first frames of each head are a fair sample, because the renderer draws gaze, camera, glasses, lid, and pupil anew for every frame. Glasses appear on 50.5% of frames 0 to 499 and 49.9% of all frames (measured).
- **No masks in the long fetch.** Training needs only the renders and the pickles. The `mask-withoutskin` files for the 480 sample frames, which the evidence scripts read, are in `data/_scratch/rit-eyes/zip/`.
- **`mirrored=(False,)`.** RIT-Eyes renders the left eye, and VRGaze stores its left eye unmirrored. Both caches therefore show left eyes in the same orientation, with the medial canthus on the image left.
- **200x200, centre 480x480 crop, box filter.** `near_gaze/datasets/vrgaze.py` sets `SIZE = 200` from its 400x400 frames. The centre crop keeps the renderer's aim jitter of plus or minus 0.5 scene units. If the VRGaze size changes, change `SIZE` and rerun `prepare`.
- **Grey from Pillow's `convert("L")`.** The renders are 8-bit RGB or RGBA with channels within 12 levels of each other and opaque alpha (measured on 2 files).
- **Camera pose as two boolean masks.** The cache format has no column for a per-frame number, so `mask_camera_below` is the stand-in. See Open questions.

## Differences from VRGaze that Phase 2 must handle

The VRGaze side comes from the Phase 0 files in `data/_phase0/vrgaze/`. I measured image statistics on 216 left-eye frames of id219, read as a stream from the Phase 0 tarball (`data/_scratch/rit-eyes/scripts/stats.py`). Both sides were scaled to 200x200.

1. **Camera pose varies per frame.** The S-General camera spans -22 to +61 deg in azimuth (75% on the temporal side) and -22 to +42 deg below the eye. It is below the eye centre in 66% of frames, at least 20 deg below in 32%, and at least 30 deg below in 15% (measured). VRGaze has one fixed camera "at a steep oblique angle below the eye". Its view looks steeper than any S-General frame (inferred from images). The head-frame label is right for every pose, but the model must work out the pose from the image.
2. **Eyeglasses on half the frames.** They are thick black frames with lens reflections that often cover the pupil. VRGaze has none. `mask_glasses` marks them.
3. **Label axis.** RIT-Eyes labels the optical axis with no kappa (inferred: the label is the eye object's rotation). VRGaze labels the target, which follows the visual axis. Expect a constant offset of a few degrees per subject that no RIT label can teach (inferred).
4. **Label range.** RIT-Eyes is uniform within plus or minus 30 deg, and head 3 is shifted by +10 deg az and -10 deg el. VRGaze spans plus or minus 24.8 deg.
5. **Illumination and glints.** S-General has one point light, so each frame shows one glint or none. VRGaze has a ring of 10 near-infrared LEDs, so it shows a ring of glints, and its image corners fall to black.
6. **Image statistics (measured, medians per image).** Mean 93 against 139 for VRGaze. Standard deviation 46 against 84. 1st percentile 6 against 1. 99th percentile 194 against 254. Share of pixels below 10 is 0.06 against 0.18. Median absolute Laplacian 6 against 8, from sensor noise in VRGaze (inferred). The renders are darker, flatter, and noise-free, with no saturated highlights.
7. **Eye scale.** The RIT iris is 76 px wide at 200x200 (median, 5th to 95th percentile 36 to 112 px, 468 frames, measured on the masks). The VRGaze iris is about 61 px wide on the one frame I measured by eye.
8. **Pupil and lids.** S-General draws the pupil from 1 to 4 mm and keeps the lids mostly open (`eye_lid` 0 to 0.70). It has no blinks. VRGaze pupils look small under a bright VR display, and its blinks carry target labels (inferred from images and the Phase 0 report).
9. **Identity.** RIT-Eyes has 24 heads with 2,000 frames each. VRGaze has 68 people.
10. **Render faults.** Head 4 frame 4 shows the eyeball over the lower lid. Head 2 frame 0 has camera fields that disagree with its render. I found these 2 in 480 frames (measured by eye and by the fit). I did not search the rest.

## Open questions

1. **Contract.** A per-frame camera pose cannot go in the cache, because `cache.py` allows only boolean masks besides the fixed columns. Phase 2 may want to keep only frames near the VRGaze camera pose, or to feed the pose in. The change I need is an optional float column, for example `camera.npy` float32 [N, 3] for the camera direction in the head frame. Until then, `mask_camera_below` is the only pose signal.
2. **Held-out heads.** The paper trained on 18 heads and tested on 6, but the data does not say which 6. The cache sets no test subjects, as the kickoff asked. Phase 2 must choose its own validation heads.
3. **VRGaze sign check.** Phase 0 inferred that VRGaze's +yaw means the subject's right, the opposite of the contract. If the VRGaze adapter gets that sign wrong, a model trained on RIT-Eyes will show mirrored yaw errors on VRGaze. A positive correlation between predicted and labeled yaw on VRGaze would rule this out (not checked).
4. **S-Natural.** It has the same metadata as S-General, but its renders are 654 KB compressed against 274 KB. The paper does not describe it (not checked). It may have more realistic lighting.
5. **Disk.** The stored TIFFs take 49.5 GB. After `prepare`, they are only needed to rebuild the cache at another size. They can be deleted, and a later rerun of the fetch would download them again.
