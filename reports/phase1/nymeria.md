# Phase 1 slice: nymeria

Goal: make Project Aria the project's second measured device by turning Nymeria (CC BY-NC 4.0, accepted by the operator on 2026-12-02) into a cache that the trainers read, with as many participants as possible under 95 GB of downloads and 40 GB of cache.

Result: all 236 participants fit. One sequence each is 53.01 GB over the network and 55.86 GB on disk. I fetched three of them and built and checked a trial cache from them. The coordinator now runs the long fetch, then `prepare`. The full cache is expected to be 220,634 left/right pairs at full resolution, 33.9 GB.

All work ran on 2026-12-02 on the CPU. Each claim is labelled measured (with its command), inferred, or not checked. "Run from the repo root" holds for every command. Scratch scripts in `data/_scratch/nymeria/` are evidence only, not part of the deliverable.

## What exists

- `near_gaze/datasets/nymeria.py`, three commands, each safe to rerun.
  - `plan` downloads every sequence's `metadata.json` (1,100 files, SHA-1 checked against the link file) into `data/nymeria/metadata/`. It reads the central directory of every `recording_head` zip with `remote_zip.list_members` into `data/nymeria/head_zips.json`. It writes `data/nymeria/plan.json`. A rerun downloads only what is missing, so it works offline once both are complete.
  - `fetch` downloads `et.vrs`, `general_eye_gaze.csv` and, where it exists, `personalized_eye_gaze.csv` of each planned sequence with `remote_zip.fetch` into `data/nymeria/sequences/<sequence>/recording_head/...`. It runs 8 sequences at a time. It skips a sequence whose files already have the planned sizes, without a request, so a rerun after the links expire still works for finished sequences.
  - `prepare` writes the cache with `CacheWriter`. It needs projectaria-tools, so it runs under `/data/near-gaze/venv-aria` for now. `projectaria_tools` is imported only inside the functions that read the VRS.
- `tests/test_nymeria.py`, 13 tests in the current checkout.
  - Six use synthetic inputs: the selection rule, the timestamp pairing, the label choice, and the eye split.
  - One runs `plan` and `fetch` against a local range server whose URLs carry a fake signature. It checks that only the three eye files arrive, that a second `fetch` downloads nothing, and that the signature reaches no output and no written file.
  - Real-row tests read the gaze CSVs of the first three sequence folders under `data/nymeria/sequences/` (5 cases now). A cache test runs on every cache under `data/cache/nymeria/` (1 case now). Both skip when the data is absent. No Nymeria-derived file is in the repo.
- The `nymeria)` branch of `scripts/download_data.sh`, which runs `plan` then `fetch`.
- Data on `/data`, 0.656 GB under `data/nymeria/` in all. Measured with `du -sb data/nymeria`. It holds the link file (12 MB), metadata (1.5 MB), `head_zips.json`, `plan.json`, and three fetched participants (`angela_gomez`, `jacob_webb`, `walter_park`, 0.642 GB on disk).
- A trial cache at `data/cache/nymeria/trial-3-participants`: 2,729 pairs, 0.419 GB. It is evidence for this report. Delete it once the full cache exists if trainers glob that folder.

## How to run it

```
uv run --no-sync python -m near_gaze.datasets.nymeria plan
uv run --no-sync python -m near_gaze.datasets.nymeria fetch
/data/near-gaze/venv-aria/bin/python -m near_gaze.datasets.nymeria prepare --out data/cache/nymeria/240x320s12
uv run --no-sync pytest -q tests/test_nymeria.py
```

`scripts/download_data.sh nymeria` runs the first two lines.

**The long fetch, for the coordinator's tracked job.** Command: `uv run --no-sync python -m near_gaze.datasets.nymeria fetch`.
- What it fetches: 233 sequences, 52.40 GB over the network and 55.22 GB added on disk, bringing `data/nymeria/` to about 55.9 GB. These are measured plan totals minus the three fetched sequences.
- Expected run time: 33 minutes, if 8 jobs reach at least the 26.8 MB/s that 2 jobs measured. It would take 77 minutes at the 11.4 MB/s that 1 job measured. That is inferred from the throughput table below; I did not measure 8 jobs.
- The URLs expire on 2026-12-16.
- Logging: stderr gets one line per finished sequence with the running GB and MB/s. remote_zip adds its own lines.
- On failure: it exits 1 with the number of failed sequences. A rerun resumes, and partial members resume byte-exactly.
- `/data` had 342 GB free at 16:27. Measured with `df -h /data`.

**prepare after the fetch.** Expected: 220,634 pairs and 33.9 GB. That is inferred: it sums `ceil(head_duration_sec * 10 / 12)` over the plan, and on the three fetched sequences the frame count equals duration × 10 to within 2 frames.
- Run time is a few minutes, inferred. The trial ran 3 sequences, 2,729 pairs, in 2.1 s wall with 3 workers. Reading a frame took 0.16 ms (measured with `data/_scratch/nymeria/vrs_probe.py`). Writing 34 GB to disk likely dominates.
- A rerun with the same plan and stride prints "already complete" and does nothing.

## What I verified

### The plan

Measured with `plan`. The first run took 64 s wall at a load average of 6.7. A rerun takes 1 s and writes a byte-identical `plan.json`, MD5 `7989db0dcc108b23330de623ed8afbdb` both times.

- 1,100 sequences and 236 participants. Every sequence's zip has `et.vrs` and the general gaze CSV. 969 have the personalized CSV.
- The metadata flag `head_personalized_gaze` agrees with the zip contents on all 1,100. The plan logs any disagreement, and it logged none.
- The plan: 236 participants, 232 of them with personalized gaze, 53.01 GB over the network, 55.86 GB on disk, and 73.5 h of head recording.
- The budget never binds. `et.vrs` has a median of 216.7 MB and ranges from 107 to 763 MB. The eye files of all 1,100 sequences total 257.1 GB. One sequence per participant costs 51.7 GB if the smallest is taken, 55.9 GB with my pick, and 60.6 GB if the largest is taken. Measured with `python3 -I data/_scratch/nymeria/sizes.py`.

What the pick changes, measured with `python3 -I data/_scratch/nymeria/plan_bias.py`:

| | all 1,100 sequences | 236 planned |
| --- | --- | --- |
| head duration, median (quartiles) | 18.2 min (17.6 to 19.1) | 18.3 min (17.6 to 19.2) |
| `et.vrs` KB per frame, median | 19.7 | 19.7 |
| personalized gaze | 88.1% | 98.3% |
| two people in the scene | 19.7% | 14.8% |
| scripts, locations covered | 20, 46 | 20, 46 |

The planned participants are 120 male and 116 female, aged 18 to 50.

### The fetch and the files

Measured with `fetch --participants ...`. Each row is one run, with `uptime` taken just before it.

| time | load (1 min) | jobs | received | wall | aggregate |
| --- | --- | --- | --- | --- | --- |
| 16:12:45 | 5.3 | 1 | 191.7 MB | 17 s | 11.4 MB/s |
| 16:13:06 | 4.7 | 2 | 419.0 MB | 16 s | 26.8 MB/s. The two sequences ran at 26 MB/s and 14 MB/s. |

- Each rate covers the whole step: the central-directory request, the transfer, and remote_zip's inflate and CRC check.
- The limit is not identified. Two jobs more than doubled the one-job rate, so one connection did not saturate the link. That is inferred. The spread is unknown, with one run each.
- remote_zip checked every member's CRC-32 against the central directory. On-disk sizes equal the plan.
- Each `et.vrs` opens in projectaria-tools 2.4.0 with one stream, `camera-et` (211-1). Frames are 240x640 uint8 at a nominal 10 Hz, and frame times step by 99.984 ms. Measured with `/data/near-gaze/venv-aria/bin/python -I data/_scratch/nymeria/vrs_probe.py data/nymeria/sequences`.
- Each CSV has the vergence schema. It carries `left_yaw_rads_cpf`, `right_yaw_rads_cpf`, `pitch_rads_cpf`, `depth_m`, the bounds, the eye positions (`tx_left_eye_cpf` = +0.0315, `tx_right_eye_cpf` = -0.0315, the other coordinates 0), and `session_uid`.

### Timestamp matching

The rule: a CSV row belongs to an eye frame when `tracking_timestamp_us == capture_timestamp_ns // 1000`, which truncates. Measured with `/data/near-gaze/venv-aria/bin/python -I data/_scratch/nymeria/ts_rule.py data/nymeria/sequences`.

- Truncation pairs every frame with exactly one row in all three sequences. The frame counts are 11,380, 10,646 and 10,697, and each CSV has the same number of rows.
- Rounding pairs none. Each sequence has a constant sub-microsecond part of 650 to 962 ns, so rounding always lands on the next microsecond.
- `get_timestamps_ns(DEVICE_TIME)` equals each record's `capture_timestamp_ns` on every 97th frame. `prepare` also checks this for every frame it decodes and stops on a mismatch.
- The pairing is with the right frame, not just the right clock. I ran the public Aria model on the stored cache images and compared it with the general gaze of the row k frames away. The error is smallest at k = 0 in every sequence. Measured with `/data/near-gaze/venv-aria/bin/python -I data/_scratch/nymeria/verify.py`, median degrees over 949, 888 and 892 frames:

| sequence | k = -2 | -1 | 0 | +1 | +2 |
| --- | --- | --- | --- | --- | --- |
| jacob_webb | 6.43 | 4.47 | 2.86 | 4.57 | 6.67 |
| angela_gomez | 5.72 | 3.54 | 1.77 | 3.63 | 5.80 |
| walter_park | 4.40 | 3.69 | 2.58 | 3.88 | 4.88 |

### Label conversion

The rule: `to_canonical(l, r, p) = gaze.from_tangents((tan l + tan r) / 2, tan p)`. projectaria-tools combines the two eye rays at their crossing point (`computeDepthAndCombinedGazeDirection` in `EyeGazeReader.h`). With the eyes at ±x, that point's x/z is the mean of the two tangents.

- **projectaria-tools agrees on every row.** I read each CSV with `mps.read_eyegaze` and converted each row with `mps.get_eyegaze_point_at_depth`. That gives the same timestamps and the same empty rows as my reader. Over all 54,362 non-empty rows of the five CSVs, the largest angle to my vector is 1.08e-5°, which fits the library's float32. Measured with `verify.py`.
- **The geometry holds on real rows.** Measured with `uv run --no-sync pytest -q tests/test_nymeria.py`. The test intersects the two eye rays from the CSV's own eye positions with a closest-point solve, with no tangent mean anywhere.
  - On rows where the rays cross in front, the label points at the crossing point to within 1e-6°.
  - `depth_m` equals `min(crossing distance, 4 m)` to a relative 1e-9.
  - The sign of x is what the test settles. Mirroring x leaves the distance unchanged but puts the crossing behind the head.
  - Rows that cross in front: 97.5%, 96.7% and 70.0% of the general rows, and 100% of the personalized rows. The 70.0% is walter_park, who has no personalized gaze. Measured with an inline script over the five CSVs. Its logic is the `tr > tl` count in `data/_scratch/nymeria/vrs_probe.py`.
- **The left half of the frame is the left eye on Nymeria too.** The public model is 1.77° to 2.86° median from the general gaze with the halves as stored, and 13.6° to 18.1° with them swapped. Measured with `verify.py`.
- **The tests catch broken behavior.** Each of five deliberate breaks fails at least one test: x flipped, spherical angles instead of tangents, the left eye's yaw alone, rounded microseconds, and an unmirrored right eye. Measured with `uv run --no-sync python -I data/_scratch/nymeria/mutants.py`.

### The cache

Measured with `verify.py` and the cache test, on `trial-3-participants`.

- In each sequence, 40 random rows of 40 have slot 0 equal to frame columns 0-319 and slot 1 equal to columns 320-639 mirrored.
- `gaze` and `extra_general` equal the CSV values at each frame's time to 3e-8, which is the float32 rounding. `mask_personalized` is True exactly where the personalized row has a value.
- Row counts: jacob_webb 949, 948 personalized. angela_gomez 888, 856 personalized. walter_park 892, none personalized. Each count is ceil(frames / 12). The step between frames is 12 throughout. No frame lacked a general row.
- Personalized minus general is 1.51° median for jacob_webb and 6.70° for angela_gomez. Measured with an inline script over the trial cache.

### Suite and URL hygiene

- `uv run --no-sync pytest -q` passed: 62 tests in 76.85 s at a load average of about 8.
- I scanned 1,483 files I wrote for the link file's host and for the start of its query string. Every file under `near_gaze/`, `tests/`, `scripts/`, `reports/`, `data/nymeria/` (link file and VRS excepted), `data/_scratch/nymeria/` and `data/cache/nymeria/` came back clean, and so did the background log of `verify.py`. Measured with an inline script that printed only counts.

## Decisions

1. **A fixed pseudo-random pick, not the smallest sequence.** The kickoff expected the budget to bind and asked for a statement of the length bias. It does not bind, so picking the smallest file would add a bias for nothing. The bias would also be subtler than length: bytes per frame vary from 16.4 to 22.8 KB (10th to 90th percentile), so the smallest file tends to be the most compressible eye video. The rule:
   - Each participant offers the sequence with the lowest SHA-1 of its name, among their sequences with personalized gaze, or among all of them when none has it.
   - Offers are then taken cheapest first while they fit, so the participant count stays at its maximum if a future budget binds.
   - The only bias added is toward sequences whose gaze calibration succeeded. 98.3% of planned sequences have personalized gaze against 88.1% of all. The success rate is 83% to 89% for every act index, so the pick shows no preference by act order. Two-person scenes fell from 19.7% to 14.8%, and I did not test whether that is chance.
2. **Budget accounting.** Each member counts at the larger of its network and disk bytes. The budget for sequence files is 94.9 GB, leaving 100 MB under 95 GB for the link file, metadata and plan files. The plan uses 55.86 GB, so the spare is about 39 GB.
3. **Full resolution, 240x320 per eye.**
   - MPS and the public Aria model take each eye at 240x320 with `x / 255 - 0.5` and no resize. The cache's slot 0 and mirrored slot 1 are exactly that model's two input channels, as section "Label conversion" measured. So the experiment that compares the general gaze with the public model can run on the cache as it is. A downscaled cache would rule that out, and a trainer can still downscale on load.
   - Against `data/cache/vrgaze/r200s2`: both have `eyes=2`, `mirrored=(False, True)` and uint8 grey. VRGaze is 200x200, a 1:1 image at half its 400x400 release. Nymeria is H 240 by W 320. A pair is 153.6 KB against 80 KB.
   - A model with global pooling reads both shapes but not in one batch. For mixed batches, scale Nymeria by 0.625 to 150x200, which keeps the aspect and matches VRGaze's width, then pad 25 rows above and below to 200x200.
   - Not measured: how large the eye appears in each dataset's pixels. That decides whether a further scale factor is needed.
4. **Stride 12, one frame per 1.2 s.**
   - Stride 10 would make the full-resolution cache 40.7 GB, over the cap. Stride 12 makes it 33.9 GB, stride 11 makes it 37.0 GB, and 150x200 at stride 4 would be 39.7 GB. All are inferred from the plan's durations.
   - Frames 12 apart differ by 7.0° to 13.1° median. That is 54% to 71% of the 12.9° to 19.4° between random frames of the same sequence. Stride 10 would bring neighbours only slightly closer, at 6.6° to 12.6°. Adjacent frames differ by 1.3° to 2.7°. Measured with `uv run --no-sync python -I data/_scratch/nymeria/label_dynamics.py` on the general gaze of the three sequences.
   - The result is 935 pairs per participant on average.
5. **The personalized label falls back to general row by row**, as the kickoff asked, with `mask_personalized` marking the personalized rows.
   - Personalized CSVs leave some rows empty: 6 of 11,380 for jacob_webb and 381 of 10,646 for angela_gomez.
   - In angela_gomez's file, the general depth at those rows has a median of 1.01 m, against 0.40 m elsewhere. All filled personalized rows cross in front. Inferred: MPS empties a personalized row when the corrected rays do not cross in front.
   - Because the two sources differ by up to 6.7° median for one wearer, a trainer that wants one label source per subject should keep `mask_personalized` rows only.
6. **Subject is the participant pseudonym and session is the sequence**, so each subject has one session. `test_subjects` is empty. I found no held-out split in the Phase 0 copy of the paper text (`reports/phase0/evidence/aria-datasets/arxiv_2406.09905_nymeria.txt`). I did not search the NymeriaPlus repository.
7. **Frames without a general gaze row are dropped.** There were none in the three sequences.
8. I edited only the `nymeria)` branch of `scripts/download_data.sh`, as instructed. Its usage line and its error message still list only `vrgaze | rit-eyes`.

## Open questions

1. **What the project environment needs**, if `prepare` should run there: `projectaria-tools==2.4.0`. It has a cp311 manylinux2014 x86_64 wheel. Per its METADATA it brings jupyter, matplotlib, moviepy>=2.0, numpy, pandas, pillow, plotly, requests, rerun-sdk[notebook]==0.33.0, scipy and tqdm. Only `prepare` uses it. `plan`, `fetch`, the tests and every cache reader do not. My recommendation is to run `prepare` once under `/data/near-gaze/venv-aria` and leave the project environment as it is.
2. **remote_zip** sends each member over one connection, so `fetch` runs in parallel across sequences instead. If 8 jobs run well below 8 × 11 MB/s, splitting one member across connections in remote_zip is the fix. Nothing else was missing.
3. **The 39 GB of spare budget** could give about 160 participants a second sequence. That would allow within-subject, cross-session tests such as the per-user calibration condition in `research.md` section 5. Say whether you want it. It needs no new sign-off.
4. **Observer recordings.** `recording_observer` holds an `et.vrs`, and the metadata reports observer gaze for all 1,100 sequences, 1,014 of them personalized. The metadata names no observer, so a subject split of that data is not possible, and I did not use it.
5. **No frame filter.** Blinks and low-confidence frames are kept, because MPS writes a gaze on every frame. The CSVs' `*_low_*` and `*_high_*` bounds could make a confidence mask. Not done.
6. **The 4 participants without personalized gaze may have noisier labels.** One of them, walter_park, has 30% of general rows whose rays diverge, against 2.5% to 3.3% for the others checked. Not checked for the other three.
7. **Which model produced Nymeria's general gaze** (Open question 1 of `aria-sample.md`). It is not the public checkpoint. The checkpoint is 1.77° to 2.86° median away on Nymeria frames, close to the 2.64° that `aria-sample.md` measured for the newer vergence model on the MPS sample. The schema is that newer model's schema. Inferred: Nymeria used the newer model.
