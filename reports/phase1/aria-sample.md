# Phase 1 slice: aria-sample

The goal is to find out, before the operator decides whether to accept an Aria dataset's terms, whether the gaze labels in public Aria data are the output of the public Aria gaze model. If they are, training on them only copies a model the project already has under Apache-2.0.

All work ran on 2026-12-02 on the CPU. Each claim carries a label: measured (with its command), inferred, or not checked. "The check" means one run of the command in [How to run it](#how-to-run-it). The check is deterministic: two runs wrote byte-identical JSON.

The answer, measured, is yes for the general gaze of the older MPS model. The public checkpoint reproduces the MPS yaw, pitch and both bound columns to the 6 decimals that the CSV prints, on all 130 eye frames of three public recordings. It does so only when the input is scaled as `x / 255 - 0.5`. With the repository's own per-eye min-max normalization, the same weights miss the CSV by 0.21° median and 5.7° max. The newer MPS model's general gaze in the same sample is 2.6° median away from the public model, so labels from the newer model are not a copy of the public one. Personalized gaze cannot be tested with the public samples.

## What exists

- `scripts/aria_sample_check.py`, one command. It does the following.
  - It re-implements the network from the Phase 0 scratch copy and loads `weights.pth` with `torch.load(..., weights_only=True)` and `strict=True`. No code from the downloaded repository runs.
  - It reads every `camera-et` frame of three recordings with projectaria-tools and pairs each frame with the CSV row that has the same microsecond timestamp.
  - It runs the model three ways: the repository's preprocessing, the same with the two halves swapped, and a fixed `x / 255 - 0.5` scale.
  - On the MPS sample, it settles which half of the combined frame shows which eye, measures the gap to the newer MPS model, and checks the yaw and pitch conversion against projectaria-tools.
  - It prints a summary and writes `runs/aria-sample/check.json` with the summary and 123 per-frame rows. It writes a `.tmp` file and renames it into place.
- `/data/near-gaze/venv-aria`, a separate environment: Python 3.11.14, torch 2.14.1+cpu, numpy 2.4.6, projectaria-tools 2.4.0. The project environment is unchanged.
- Scratch scripts from the investigation sit in `data/_scratch/aria-sample/`. They are not part of the deliverable.

The three recordings come from the Phase 0 clone of `projectaria_tools` (`gen1_legacy`) at `data/_phase0/aria-datasets/repos/projectaria_tools_gen1/data/`. Nothing new was downloaded.

| name | VRS | MPS gaze CSV (pre-March-2024 schema) | ET frames | CSV rows | frames matched |
| --- | --- | --- | --- | --- | --- |
| `mps_sample` | `mps_sample/sample.vrs` | `mps_sample/eye_gaze/generalized_eye_gaze.csv` | 123 | 123 | 123 |
| `aea_test` | `aria_everyday_activities_test_data/recording.vrs` | `aria_everyday_activities_test_data/mps/eye_gaze/general_eye_gaze.csv` | 4 | 4 | 4 |
| `adt_test` | `aria_digital_twin_test_data/video.vrs` | `aria_digital_twin_test_data/mps/eye_gaze/general_eye_gaze.csv` | 3 | 6 | 3 |

The ADT excerpt's VRS holds 3 ET frames and its CSV holds 6 rows, so 3 rows have no frame.

## How to run it

Create the environment once. Each line is safe to rerun.

```
uv venv --python 3.11 /data/near-gaze/venv-aria
uv pip install --python /data/near-gaze/venv-aria/bin/python --index-url https://download.pytorch.org/whl/cpu torch==2.14.1
uv pip install --python /data/near-gaze/venv-aria/bin/python numpy==2.4.6 projectaria-tools==2.4.0
```

Run the check from the repo root:

```
/data/near-gaze/venv-aria/bin/python -I scripts/aria_sample_check.py
```

projectaria-tools also writes its own log lines to stdout. One run took 25.6 s wall time at a load average of 9.3 from other workers. I did not profile it.

## What I verified

### 1. The MPS labels are this model's output

Measured with the check. Errors are angles between unit vectors in degrees. The 95th percentile uses NumPy's linear interpolation.

MPS sample, 123 frames:

| model input | median | 95th percentile | max |
| --- | --- | --- | --- |
| repository preprocessing: per-eye min-max to [-0.5, 0.5], left half unflipped as channel 0, right half mirrored as channel 1 | 0.205° | 0.618° | 5.66° |
| repository preprocessing with the two halves swapped | 14.6° | 49.1° | 62.3° |
| fixed scale `x / 255 - 0.5`, halves as in the repository | 2.3e-5° | 3.7e-5° | 5.1e-5° |

The two excerpts from real open datasets give the same picture:

| recording | frames | repository preprocessing, median / max | fixed scale, median / max |
| --- | --- | --- | --- |
| `aea_test` | 4 | 0.358° / 0.538° | 2.5e-5° / 3.4e-5° |
| `adt_test` | 3 | 0.212° / 0.373° | 2.0e-5° / 2.2e-5° |

With the fixed scale, all three output heads match, not only the main one. Over the 130 frames, the largest absolute difference from the CSV is 8.2e-7 rad for the main yaw and pitch, 9.4e-7 rad for the lower bound, and 1.17e-6 rad for the upper bound. After rounding the model output to 6 decimals, 90.2%, 95.8% and 94.4% of the CSV values in the three recordings are equal.

Why this is identity and not closeness:

- The CSV prints 6 decimals, so rounding alone leaves up to 5e-7 rad per value. The remaining difference, up to 1.2e-6 rad, fits float32 arithmetic on a different build. That second part is inferred.
- An independent model lands degrees away. The newer MPS model is 2.6° median away on the same frames (section 3).
- Every frame was compared. All 130 frames found a CSV row with the same microsecond timestamp. A one-frame shift gives 1.5° median, so a matching error would show. Measured with `data/_scratch/aria-sample/explore.py`.

The repository's preprocessing misses because of its normalization. Switching only the normalization takes the error from 0.205° to 2.3e-5°. Measured with the check. The worst frame, 5.66° at index 3, has halves whose brightest pixels are 152 and 193, so min-max stretches them by up to 1.7 times. I also tried a min-max over the whole 640x240 frame (0.180° median), no mirroring (7.2°), and a [0, 1] range (4.3°). Only the fixed `/ 255` scale reaches the floor. Measured with `/data/near-gaze/venv-aria/bin/python data/_scratch/aria-sample/explore.py`.

### 2. The left half is the wearer's left eye

Measured with the check, from the factory calibration in `sample.vrs`.

- `camera-et-left` sits at (+54.1, -18.4, +6.6) mm in CPF and `camera-et-right` at (-54.0, -19.5, +5.8) mm. CPF +x points to the wearer's left. So `camera-et-left` is on the wearer's left, about 23 mm outside the nominal eye position of x = 31.5 mm. Each camera looks at its eye from below and from the temple side.
- A pupil whose gaze points more than 90° away from its camera faces away from it and cannot be seen. On 7 frames (indices 0 to 3 and 6 to 8, gaze yaw 0.54 to 0.89 rad toward the wearer's left), the right eye's gaze is 98° to 118° away from `camera-et-right`. The left eye's gaze never points more than 90° away from `camera-et-left` in this sample.
- On those 7 frames, the right half of the frame has a median of 0 near-black pixels (value below 10, rows 60 to 200, columns 30 to 290 of the half). It has 831 on the other 116 frames. The left half has 1,389 on those frames and 1,073 on the others. The pupil disappears from the right half exactly when the right eye turns away from its camera.
- So columns 0 to 319 show the left eye from `camera-et-left`, and columns 320 to 639 show the right eye from `camera-et-right`. MPS and the repository feed the left eye unflipped as channel 0 and the right eye mirrored as channel 1.
- A visual check agrees, inferred. In frames 0 and 7, the left half shows the iris and pupil, and the right half shows only the lid and the white of the eye. I viewed `data/_scratch/aria-sample/frames_0_4_7_100.png`.

One test does not work. It compares the found pupil centre with the calibrated projection of a nominal pupil. The two cameras are mirror images, so a change of gaze moves both pupils the same way in their images. With the eye position left free within 10 mm, both pairings fit to under 10 px median. That number comes from an ad hoc scratch run that I did not keep, so treat it as inferred. Only the occlusion test above separates the two pairings.

### 3. What this covers and what it does not

The check covers the general gaze of the older MPS model in three public recordings with 130 frames. Measured. They are the MPS sample, a 4-frame excerpt of AEA and a 3-frame excerpt of ADT. They come from three different devices, because the check prints a different `camera-et-left` serial number for each. The number of distinct wearers is not checked. Phase 0 quoted the MPS docs, which say all open-dataset gaze came from the older model. This check confirms that for the AEA and ADT excerpts. For the rest of AEA and ADT, it is inferred from the same schema and the docs.

Not covered:

- The newer, vergence MPS model. The sample also ships `eye_gaze_vergence/generalized_gaze.csv` from that model. Its combined gaze, as `projectaria_tools` `mps.read_eyegaze` computes it, is 2.64° median, 5.23° at the 95th percentile and 6.70° max away from the public model on the same 123 frames. Measured with the check. The public checkpoint is not that model. Which model produced Nymeria's general gaze is not checked. Phase 0 inferred the newer one from "gaze with depth" on its landing page.
- Personalized gaze, which Nymeria, Reading in the Wild Seattle, HOT3D and Ego-Exo4D ship. Per the MPS docs that Phase 0 quoted, MPS fits a per-wearer affine correction of yaw and pitch on a target-calibration segment and applies it to the model output. No public sample here has a personalized CSV together with ET frames, so this is not checked. Inferred: a personalized label is still model output per frame, moved by a per-wearer map that was fitted on target data.
- Gen 2 on-device gaze (Aria Gen 2 Pilot). It is a different model on a different camera. Not checked.

What this means for the terms decision, inferred from the above. For older-model general gaze, as in AEA and ADT, the labels are the public model's output with `/ 255` inputs. Training on them copies a model the project already has. The project can produce the same labels for any Gen 1 ET frame with this script's model. Accepting such a dataset's terms gains its ET images, not its labels. Nymeria differs in two ways. Its personalized file is not the public model's output, and its general file is not either if it came from the newer model. This check cannot say how close either one is to true gaze.

### 4. Converting the Aria columns to the canonical vector

The rule for a future adapter: `gaze.from_tangents(np.tan(yaw_rads_cpf), np.tan(pitch_rads_cpf))`, with no axis flip.

- Aria defines yaw = atan(x/z) and pitch = atan(y/z) in CPF, with +x to the wearer's left, +y up and +z forward. Phase 0 confirmed this from `EyeGaze.h` and the IEEE Access paper. These are the axes of the head frame in `near_gaze/gaze.py`, and `from_tangents` takes exactly x/z and y/z.
- Proof on the 123 sample rows, measured with the check:
  - Against projectaria-tools' own conversion, `mps.get_eyegaze_point_at_depth(yaw, pitch, 1.0)`, the largest angle is 2.7e-6°. The library computes in float32.
  - Recovering yaw as atan2(x, z) and pitch as atan2(y, z) returns the input within 1.1e-16 rad.
  - The sign of x matches the sign of yaw on every row, and the sign of y matches the sign of pitch.
  - Reading the same columns with `gaze.from_yaw_pitch`, which treats them as spherical angles, would be wrong by up to 1.60° on these rows. An adapter must not use it.
- For the newer schema, `mps.read_eyegaze` returns a combined `yaw` and `pitch` with the same tangent definition. The check used them for the gap in section 3. Not checked further.
- A future cache of these labels should set `label_kind="model"`.

## Decisions

- I ran the repository's preprocessing first, as the kickoff asked. It left a 0.2° gap, so I tested four other input normalizations in scratch and added the one that reaches the floor, `x / 255 - 0.5`, to the check. The repository's demo output therefore differs from MPS. Any code in this project that runs this model to reproduce MPS should use the fixed scale.
- I added the AEA and ADT excerpts. Phase 0 had already downloaded them from the same public repository with no terms step, and they are real open-dataset data, so they test the claim beyond the MPS sample.
- I added the comparison with the newer MPS model, because the sample ships its output too and Nymeria probably uses it.
- The kickoff names `general_eye_gaze.csv`. The sample's file is `eye_gaze/generalized_eye_gaze.csv`. A second file, `eye_gaze/eyegaze.csv`, holds the same values in the older column order. I used `generalized_eye_gaze.csv`.
- I loaded the weights only through the re-implementation with `weights_only=True`, as the kickoff asked. The repository's own `load_checkpoint` at commit `0064a4d` also calls `torch.load(..., weights_only=True)` and allows only `easydict.EasyDict`, so the kickoff's reason for avoiding it looks out of date.
- I run the script with `-I` even though it imports `near_gaze`. The script puts the repo root on `sys.path` itself, so `-I` costs nothing and keeps the user site and `PYTHON*` variables out.
- Phase 0 open question 3 is settled. torchvision 0.29.1 returns a 240x320 half unchanged for `Resize((240, 320))`, and raises `ValueError` for `Resize((320, 240))` on the same 2D tensor. Measured with `uv run --no-sync python -c "import torch; from torchvision import transforms; x = torch.rand(240, 320); print(transforms.Resize((240, 320))(x).data_ptr() == x.data_ptr())"`, which prints `True`. MPS values reproduce with no resize at all. So the inference config's `[240, 320]` is (H, W), and the training config's `[320, 240]` is most likely (W, H). That last part is inferred.

## Open questions

1. Which MPS model produced Nymeria's general gaze, and how far is it from the public model on Nymeria frames? To settle it after the terms, read one sequence's `summary.json` and CSV header, then run this script's model on its `et.vrs`.
2. How far is personalized gaze from general gaze for each wearer? Does the correction carry target information that the public model lacks? Settling it needs a recording with `personalized_eye_gaze.csv` and ET frames, such as Nymeria or Reading in the Wild Seattle, after the terms.
3. Did Meta train the checkpoint with the fixed `/ 255` scale? MPS uses it at inference, so this is likely (inferred). Only Meta could confirm it. Reporting the repository's min-max mismatch upstream would be a message outside this run, so I did not send one.
