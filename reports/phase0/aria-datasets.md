# Phase 0 slice: aria-datasets

Public Project Aria datasets that ship eye-camera (ET) images together with gaze. Checked on 2026-12-02. No terms were accepted, no email was entered, and no dataset was downloaded. The only data fetched were the small sample files that Meta and the HOT3D authors commit to public GitHub repositories; `reports/phase0/evidence/aria-datasets/local_vrs_inspection.txt` records what they contain.

## Summary

| asset | obtainable now | size | subjects | gaze label type | commercial use | stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| Aria Everyday Activities (AEA) | after terms (email + license click) | about 353 GB in total; ET images only inside the full per-sequence VRS | number of wearers not stated; no wearer ID in the data | MPS general (uncalibrated) gaze from the pre-March-2024 model; no depth | no | STOP: terms, STOP: size |
| Aria Gen 2 Pilot Dataset (A2PD) | after terms (email + CC BY-NC) | not published | 4 participants | on-device Gen 2 eye-tracking model output (30 Hz); no MPS gaze | no | STOP: terms |
| Nymeria | after terms (email + CC BY-NC) | about 70 TB (NymeriaPlus about 80 TB); ET in its own `et.vrs` | 264 participants plus observers; pseudonym and session ID in every sequence name | MPS general and personalized gaze, with depth | no | STOP: terms, STOP: size |
| Aria Digital Twin (ADT) | after terms (email + license click) | about 3.5 TB without MPS | not stated; no wearer ID | MPS general gaze (old model), with depth from the ground-truth scene | no | STOP: terms, STOP: size |
| Reading in the Wild, Seattle subset | after terms (email + CC BY-NC) | not published; 80 h of full VRS with 60 Hz ET | 80; no participant ID found; train/val/test column given | MPS general and personalized gaze | no | STOP: terms, STOP: size (inferred) |
| Ego-Exo4D (Aria part) | by application (signed agreement, about 48 h approval) | `take_vrs` 12,301 GB; `take_eye_gaze` 3.3 GB | 800+; `participant_uid` given | MPS gaze, personalized when the wearer calibrated | unclear | STOP: terms, STOP: size |
| HOT3D | after terms | no ET images | 19 | MPS general and personalized gaze | yes for sequence data (CC BY-SA), but gaze-only | STOP: terms; no eye images |
| Reading in the Wild, Columbus subset | after terms (Hugging Face gated) | no ET images | 31 | MPS general and personalized gaze | no (sources disagree) | STOP: terms; no eye images |
| projectaria_tools MPS sample recording | yes | 75 MB, 123 ET frames | 1 | MPS general gaze (old model) | unclear | none |
| ASE, AEO, DTC | not checked further | no ET images | n/a | none | n/a | no eye images |

Facts that matter for the plan:

- Every Aria dataset that ships ET images is non-commercial, except Ego-Exo4D, whose agreement needs a signed application and whose ET images sit in a 12 TB part. [inferred: from the License sections below]
- No Aria dataset has target-based gaze labels. All labels are outputs of a Meta gaze model (MPS, or the Gen 2 on-device tracker). [inferred: from the Gaze labels sections below]
- Nymeria is the best fit for this project: 264 participants with pseudonyms and session IDs, a personalized gaze file, and ET images in a separate `et.vrs` that can be downloaded without the RGB `data.vrs`. It is CC BY-NC and about 70 TB in total. [inferred: from the Nymeria section]
- AEA cannot be split by subject, because its metadata names no wearer. [inferred: from the AEA section]

## Aria Everyday Activities (AEA)

### Access

- Landing page: https://www.projectaria.com/datasets/aea/ . Documentation: https://facebookresearch.github.io/projectaria_tools/docs/open_datasets/aria_everyday_activities_dataset/aea_download_dataset . Paper: https://arxiv.org/abs/2402.13349 . [confirmed: https://www.projectaria.com/datasets/aea/]
- Steps, none performed:
  1. On the landing page, enter an email address and press "Access the Datasets". Submitting the email also accepts the AEA Dataset License Agreement and agrees to dataset emails. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_datasets/aria_everyday_activities_dataset/aea_download_dataset.mdx]
  2. Download the file `aria_everyday_activities_dataset_download_urls.json`. Its signed links expire after 14 days. [confirmed: same URL]
  3. Run `aria_dataset_downloader` from the `projectaria-tools` PyPI package. `-l <sequence>` fetches one sequence and `-d 0` fetches VRS only. [confirmed: same URL]
- Who may get it: anyone who submits an email. The license limits use to non-commercial research in listed fields (see License). [confirmed: https://www.projectaria.com/datasets/aea/license/]

> [reports/phase0/evidence/aria-datasets/projectaria_aea_page.txt] By submitting your email and accessing the Aria Everyday Activities dataset, you agree to abide by the
> [reports/phase0/evidence/aria-datasets/gen1_aea_download.mdx.txt] Scroll down to the bottom of the page. Enter your email and select **Access the Datasets**.
> [reports/phase0/evidence/aria-datasets/gen1_aea_download.mdx.txt] :::warning The download-links file will expire in 14 days

### Contents

- Size: about 353 GB for 143 sequences. That is over 100 GB. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_datasets/aria_everyday_activities_dataset/aea_download_dataset.mdx]
- Smallest subset with eye images plus gaze: one sequence (`recording.vrs` plus `mps/eye_gaze/`). The ET images are only inside `recording.vrs`, together with the 20 fps 1408×1408 RGB stream, so they cannot be fetched alone. The average is about 2.5 GB per sequence. [inferred: 353 GB / 143 sequences, and the data format lists no separate ET file]
- 143 recordings, 7.3 h, 5 indoor locations, 1–2 wearers per recording (arXiv 2402.13349, Table 1). [confirmed: https://arxiv.org/abs/2402.13349]
- ET frames: about 263k frames per eye. [inferred: 7.3 h × 3600 s × 10 fps]
- Camera setup: two monochrome global-shutter ET cameras with IR illumination, 80° diagonal FOV, recorded at 10 fps and 320×240 per eye (arXiv 2402.13349, Section 3 and Appendix A; recording Profile 9). [confirmed: https://arxiv.org/abs/2402.13349]
- Layout: the VRS has one ET stream (`211-1`, `camera-et`). Each record is one 640×240 image with the left and right eyes side by side. The calibration describes two separate 320×240 cameras, `camera-et-left` and `camera-et-right`. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/data_formats/aria_vrs/aria_vrs_format.mdx] I also checked the AEA test VRS that Meta commits to GitHub and found the same layout. [confirmed: https://github.com/facebookresearch/projectaria_tools/blob/gen1_legacy/data/aria_everyday_activities_test_data/recording.vrs]
- On-axis or off-axis: off-axis. In a sample frame, each eye is seen from below at a steep angle, with two IR glints per eye. [inferred: visual check of one frame from the AEA test VRS, see `local_vrs_inspection.txt`] No Meta page states the camera angle. [searched, not found: Gen 1 hardware spec, Gen 1 device paper arXiv 2308.13561 Section 2.1]
- Hardware ceiling: the Gen 1 ET cameras can capture 640×480 at up to 90 fps. Recordings normally downsample to 320×240. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/tech_spec/hardware_spec.mdx]
- Subject and session IDs: `metadata.json` holds only `location`, `script`, `sequence`, `recording` and `concurrent_recordings`, with no wearer ID. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/data/aria_everyday_activities_test_data/metadata.json] The number of distinct wearers is not given. [searched, not found: arXiv 2402.13349 Table 1 and Appendix C, AEA docs pages] A subject-level split is therefore not possible. The closest substitute is a split by location, which may still leak wearers across splits. [inferred: from the metadata fields]
- The MPS gaze file has a `session_uid` column. It marks calibration sessions inside a VRS file, not people. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/data_formats/mps/mps_eye_gaze.mdx]

> [reports/phase0/evidence/aria-datasets/gen1_aea_download.mdx.txt] The AEA dataset contains 143 sequences and the total size of the dataset is about 353GB.
> [reports/phase0/evidence/aria-datasets/arxiv_2402.13349_aea.txt] tracking purposes. They recorded at 10 fps with a resolution
> [reports/phase0/evidence/aria-datasets/arxiv_2402.13349_aea.txt] of 320x240 pixels and 80◦ diagonal field of view (DFoV).
> [reports/phase0/evidence/aria-datasets/projectaria_aea_page.txt] 2 x 80 degree FOV Global Shutter mono cameras for eye-tracking with IR illumination
> [reports/phase0/evidence/aria-datasets/gen1_aria_vrs_format.mdx.txt] ET cameras pair share a single image frame by concatenating horizontally.
> [reports/phase0/evidence/aria-datasets/local_vrs_inspection.txt] 211-1 camera-et n=4 640x240 fmt=0 fps=10.0
> [reports/phase0/evidence/aria-datasets/sample_aea_test_metadata.json.txt] "location": 1,

### Gaze labels

- Source: a model, not a target. MPS, Meta's cloud service, estimates gaze from the ET images. The AEA landing page calls the result "an uncalibrated estimate". [confirmed: https://www.projectaria.com/datasets/aea/]
- `research.md` suspected that the labels are pseudo ground truth from MPS. This is confirmed by the quotes below.
- AEA ships only `general_eye_gaze.csv`, with no `personalized_eye_gaze.csv`. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_datasets/aria_everyday_activities_dataset/aea_data_format.mdx] The test sequence's `summary.json` lists only `GazeInference`, with no calibration stages. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/data/aria_everyday_activities_test_data/mps/eye_gaze/summary.json]
- Conflict: the AEA paper (arXiv 2402.13349, Section 1) says "more precise calibrated eyegaze". The landing page and the docs say uncalibrated or generalized. The files follow the docs. [inferred: from the file list and `summary.json`]
- Model version: the pre-March-2024 model, with one yaw and one pitch per frame. The test CSV has the columns `yaw_rads_cpf`, `pitch_rads_cpf`, the confidence bounds, an empty `depth_m` and `session_uid`. The rate is 10 Hz. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/data/aria_everyday_activities_test_data/mps/eye_gaze/general_eye_gaze.csv]
- Coordinate frame: Central Pupil Frame (CPF), with its origin midway between the two eye boxes, X to the wearer's left, Y up and Z forward. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/data_formats/coordinate_convention/3d_coordinate_frame_convention.mdx]
- Sign convention: direction ∝ (tan(yaw), tan(pitch), 1) in CPF. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/core/mps/EyeGaze.h] So positive yaw points to the wearer's left and positive pitch points up. [inferred: from the formula and the CPF axes]
- The `T_device_cpf` transform comes from CAD values, not from per-device calibration. Meta warns that CPF poses mix CAD and calibration spaces. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/website/docs-technical-specs/coordinate/cpf-coor.mdx]
- Depth or vergence: none. `depth_m` is empty and there are no per-eye yaws. [confirmed: test CSV above]
- Accuracy: Meta reports a median gaze-ray error of 1.5° after personalized calibration for "the current model" (arXiv 2308.13561, Section 4.4). No figure is published for uncalibrated gaze. [confirmed: https://arxiv.org/abs/2308.13561]

> [reports/phase0/evidence/aria-datasets/projectaria_aea_page.txt] Using data from Project Aria’s eye-tracking cameras, the Aria Everyday Activities dataset includes an uncalibrated estimate of the wearer’s eye-gaze.
> [reports/phase0/evidence/aria-datasets/gen1_mps_eye_gaze.mdx.txt] uses Aria's Eye Tracking (ET) camera images to estimate the direction the user is looking.
> [reports/phase0/evidence/aria-datasets/gen1_mps_eye_gaze.mdx.txt] *Eye gaze*, on the other hand, is extrapolated information about where the user's visual attention is focused based on the eye recordings.
> [reports/phase0/evidence/aria-datasets/gen1_mps_eye_gaze.mdx.txt] At this time, all Open Dataset Eye Gaze data was computed using the older model.
> [reports/phase0/evidence/aria-datasets/gen1_aea_overview.mdx.txt] * Generalized [Eye Gaze data](/data_formats/mps/mps_eye_gaze.mdx)
> [reports/phase0/evidence/aria-datasets/sample_aea_test_eye_gaze_summary.json.txt] "GazeInference": {
> [reports/phase0/evidence/aria-datasets/arxiv_2402.13349_aea.txt] the raw Aria recordings with most recent Machine Per-
> [reports/phase0/evidence/aria-datasets/gen1_3d_coordinate_frame_convention.mdx.txt] CPF's X-axis points left, Y-axis points up and the Z-axis points forward, from the person's perspective.
> [reports/phase0/evidence/aria-datasets/gen1_mps_eye_gaze.mdx.txt] The yaw angle is the angle between the projection of the eye gaze vector (originating at CPF) on XZ plane and the Z axis in the CPF frame.
> [reports/phase0/evidence/aria-datasets/src_EyeGaze.h.txt] float x = std::tan(yawRads) * z;
> [reports/phase0/evidence/aria-datasets/src_EyeGaze.h.txt] float y = std::tan(pitchRads) * z;
> [reports/phase0/evidence/aria-datasets/arxiv_2308.13561_aria_gen1.txt] current model, we observe a median gaze ray error of 1.5°

### License

- Name: Aria Everyday Activities Dataset License Agreement, a custom Meta license. Original text: https://www.projectaria.com/datasets/aea/license/ . [confirmed: https://www.projectaria.com/datasets/aea/license/]
- The license allows only non-commercial research, and only in eight listed fields. Gaze estimation is not one of them. "Human understanding" is the closest. [confirmed: same URL]

> [reports/phase0/evidence/aria-datasets/projectaria_aea_license.txt] You may only use the Dataset for you or your organization’s personal use to conduct non-commercial research in the fields of action recognition, scene understanding, human-object interaction, human understanding, audio-visual diarization, action forecasting, scene reconstruction, & camera localization & mapping
> [reports/phase0/evidence/aria-datasets/projectaria_aea_license.txt] For example, you may not use the Dataset to develop any product that is currently (or that you intend to make or that becomes) available for any commercial use.
> [reports/phase0/evidence/aria-datasets/projectaria_aea_license.txt] (i) distribute any of the Dataset or materials or works derived from the Dataset
> [reports/phase0/evidence/aria-datasets/projectaria_aea_license.txt] Upon termination of your right to use the Dataset under Section 1, you must delete any copy of the Dataset and any works based on or created using the Dataset in your possession or control.

- Commercial use: no.
- Redistribution: no.
- Distribution of a trained model: no without written permission from Meta. A trained model is a "work derived from the Dataset" [inferred], and works created with the data must be deleted when the license ends.
- Use for gaze research at all: unclear, because of the field-of-use list.

### Unverified items from the brief

- "Gaze labels are MPS model output (pseudo-GT), not target-based" [미확인]: confirmed. They are uncalibrated MPS output from the older model. [confirmed: quotes above]
- "License and terms" [미확인]: settled. The custom Meta license allows non-commercial research only, in listed fields, with no redistribution of derived works. [confirmed: https://www.projectaria.com/datasets/aea/license/]
- "Two IR-illuminated mono eye cameras, per-frame 3D gaze" [논문]: confirmed. The gaze is a per-frame ray in CPF with no depth. [confirmed: https://arxiv.org/abs/2402.13349]

### Stop conditions

- STOP: terms. Access requires submitting an email, which also accepts the license.
- STOP: size. The full dataset is about 353 GB. A single sequence of about 2.5 GB is the smallest unit.

## Aria Gen 2 Pilot Dataset (A2PD)

### Access

- Landing page: https://www.projectaria.com/datasets/gen2pilot/ . Explorer: https://explorer.projectaria.com/gen2pilot . Paper: https://arxiv.org/abs/2510.16134 . Tools: https://github.com/facebookresearch/projectaria_gen2_pilot_dataset . [confirmed: https://www.projectaria.com/datasets/gen2pilot/]
- Steps, none performed:
  1. Submit an email on the landing page, or use the Dataset Explorer. Either one accepts CC BY-NC 4.0 and the dataset emails.
  2. Download the JSON file of links from the Explorer.
  3. Run the downloader from the `projectaria-gen2-pilot-dataset` package.

  [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/website/docs-research-tools/dataset/pilot/download.mdx]
- More data is promised "in upcoming batches". Only the first release (12 sequences) is described. [confirmed: https://www.projectaria.com/datasets/gen2pilot/]

> [reports/phase0/evidence/aria-datasets/projectaria_gen2pilot_page.txt] By submitting your email and accessing the Aria Gen 2 Pilot dataset, you agree to abide by the license and to receive emails in relation to the dataset.
> [reports/phase0/evidence/aria-datasets/gen2_pilot_download.mdx.txt] 4. Accept the license agreement and terms of use

### Contents

- Size: not published. The download docs say only "ensure you have sufficient storage". [searched, not found: download docs, landing page, arXiv 2510.16134] The first release holds about 1 h of recording, so it is probably well under 100 GB. [inferred: 12 sequences of about 5 min; this is not a measured size]
- Smallest subset with eye images plus gaze: one sequence's `video.vrs`. Both the ET images and the on-device gaze live in that VRS. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/website/docs-research-tools/dataset/pilot/format.mdx]
- Participants and sequences: 4 participants (a primary wearer and three friends), 5 scenarios, 12 sequences of about 5 min each (arXiv 2510.16134, Section 2). [confirmed: https://arxiv.org/abs/2510.16134]
- Camera hardware: one IR camera and 8 IR LEDs per eye, with a native resolution of 400×400. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/website/docs-technical-specs/device/hardware.mdx]
- As recorded (Profile 8): 200×200 per eye at 5 Hz, encoded as H.265 video (CQP QP=22, lossy). Gaze runs at 30 Hz. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/website/docs-technical-specs/device/profile.mdx]
- ET frames: about 3,600 per eye per wearer-hour. [inferred: 5 fps × 3600 s]
- Layout: one stream per eye, `211-1` `camera-et-left` and `211-2` `camera-et-right`. This differs from Gen 1's combined image. On-device gaze is stream `373-1`. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/website/docs-technical-specs/vrs/streamid-label-mapper.mdx]
- On-axis or off-axis: not stated. [searched, not found: Gen 2 hardware doc, Gen 2 device paper]
- Subject and session IDs: each glasses recording is its own sequence. How sequence names map to the 4 wearers is not documented. [searched, not found: format doc, paper, tools README] With 4 people, a subject split is possible only as a leave-one-out test. [inferred]

> [reports/phase0/evidence/aria-datasets/arxiv_2510.16134_gen2pilot.txt] ing four participants (a primary wearer, Dia’ane, and three
> [reports/phase0/evidence/aria-datasets/arxiv_2510.16134_gen2pilot.txt] and twelve sequences, each approximately five minutes in
> [reports/phase0/evidence/aria-datasets/arxiv_2510.16134_gen2pilot.txt] – Binocular eye-tracking imagery at 5 fps, with 200×200
> [reports/phase0/evidence/aria-datasets/gen2_hardware.mdx.txt] The eye tracking system for each eye consists of a 400x400 pixel resolution infrared (IR) camera and 8 IR LEDs.
> [reports/phase0/evidence/aria-datasets/gen2_profile.mdx.txt] **ET Resolution** | 200x200
> [reports/phase0/evidence/aria-datasets/gen2_profile.mdx.txt] **ET Encoding** | H265 (CQP QP=22)
> [reports/phase0/evidence/aria-datasets/gen2_streamid_label_mapper.mdx.txt] <tr><td>ET camera right </td><td>211-2 </td><td>EyeCameraRecordableClass </td><td>camera-et-right </td></tr>
> [reports/phase0/evidence/aria-datasets/gen2_pilot_format.mdx.txt] The dataset contains 12 sequences in total.

### Gaze labels

- Source: a model. The gaze comes from the Gen 2 glasses' on-device eye-tracking model. MPS was run only for SLAM and hand tracking, and the sequence folder has no `mps/eye_gaze`. [confirmed: https://www.projectaria.com/datasets/gen2pilot/] [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/website/docs-research-tools/dataset/pilot/format.mdx]
- General or personalized: the on-device model is "a general model that works for any wearer". [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/website/docs-ark/companion-app/start.mdx] Whether the A2PD wearers ran Eye Tracking Calibration is not stated. [searched, not found: paper, landing page, pilot docs]
- Output per eye: origin, direction, pupil position, pupil diameter and blink state. Combined output: gaze ray, vergence depth and IPD. [confirmed: https://arxiv.org/abs/2510.16134]
- Coordinate frame: CPF, the same as Gen 1. The tools load the gaze into the MPS `EyeGaze` structure, which adds per-eye pitch for Gen 2. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/website/docs-technical-specs/mps/data_formats/eye_gaze/eye_gaze_outputs.mdx]
- Sign convention: same yaw and pitch convention as Gen 1. [inferred: same `EyeGaze` structure and `getUnitVectorFromYawPitch`]
- Depth or vergence: yes. The device outputs vergence depth.
- Alignment: images at 5 Hz and gaze at 30 Hz are separate streams, so each ET frame needs a nearest-timestamp gaze match. [inferred: from Profile 8]

> [reports/phase0/evidence/aria-datasets/projectaria_gen2pilot_page.txt] All recordings are processed offline by our popular Machine Perception Services (MPS) for SLAM and Hand Tracking.
> [reports/phase0/evidence/aria-datasets/projectaria_gen2pilot_page.txt] All sequences are captured with on-device machine perception, including Eye Tracking, Hand Tracking and SLAM.
> [reports/phase0/evidence/aria-datasets/gen2_companion_app_start.mdx.txt] Aria Gen 2 estimates gaze on-device using a general model that works for any wearer.
> [reports/phase0/evidence/aria-datasets/gen2_profile.mdx.txt] **ET (Hz)** | 30

### License

- Name: CC BY-NC 4.0. Original text: https://creativecommons.org/licenses/by-nc/4.0/legalcode.txt . [confirmed: https://www.projectaria.com/datasets/gen2pilot/]

> [reports/phase0/evidence/aria-datasets/projectaria_gen2pilot_page.txt] Aria Gen 2 Pilot dataset and tools are released by Meta under the
> [reports/phase0/evidence/aria-datasets/cc_by-nc-4.0_legalcode.txt] i. NonCommercial means not primarily intended for or directed towards commercial advantage or monetary compensation.
> [reports/phase0/evidence/aria-datasets/cc_by-nc-4.0_legalcode.txt] a. reproduce and Share the Licensed Material, in whole or in part, for NonCommercial purposes only; and
> [reports/phase0/evidence/aria-datasets/cc_by-nc-4.0_legalcode.txt] b. produce, reproduce, and Share Adapted Material for NonCommercial purposes only.

- Commercial use: no.
- Redistribution: yes, for non-commercial purposes and with attribution.
- Distribution of a trained model: unclear. It is allowed for non-commercial purposes if the model counts as Adapted Material, and never for commercial use. [inferred: CC BY-NC does not address model weights]

### Unverified items from the brief

- "Gaze labels are MPS model output (pseudo-GT)": refuted in its detail, confirmed in substance. The labels come from the on-device model, not MPS, but they are still model output and not target-based. [confirmed: quotes above]
- "License and terms": settled. CC BY-NC 4.0, with an email gate.

### Stop conditions

- STOP: terms. Access requires an email and acceptance of the license.
- Size: unknown, probably under 100 GB. [inferred]

## Nymeria

### Access

- Landing page: https://www.projectaria.com/datasets/nymeria/ . Explorer: https://explorer.projectaria.com/nymeria . Code: https://github.com/facebookresearch/nymeria_dataset (`nymeria_dataset_legacy` branch for Nymeria; `main` for NymeriaPlus). Paper: https://arxiv.org/abs/2406.09905 . [confirmed: https://www.projectaria.com/datasets/nymeria/]
- Steps, none performed:
  1. Submit an email on the landing page, or build a filtered JSON of links in the Dataset Explorer. Either way you accept CC BY-NC 4.0. The links last 14 days.
  2. Run `download.py -i <json> -o <dir> [-k <substring>]`. The `-k` option can select one participant pseudonym. [confirmed: https://raw.githubusercontent.com/facebookresearch/nymeria_dataset/nymeria_dataset_legacy/README.md]
- NymeriaPlus is an upgraded re-release with its own Explorer page. Its non-audio data is CC BY-NC 4.0, and its audio is under a Meta Non-Commercial Research License. [confirmed: https://raw.githubusercontent.com/facebookresearch/nymeria_dataset/main/README.md] [confirmed: https://www.projectaria.com/datasets/nymeria/]

> [reports/phase0/evidence/aria-datasets/projectaria_nymeria_page.txt] By submitting your email and accessing the Nymeria dataset, you agree to abide by the license and to receive emails in relation to the dataset.
> [reports/phase0/evidence/aria-datasets/nymeria_README_legacy.md.txt] # E.g., get all sequences from participant with fake_name, 'james_johnson'

### Contents

- Size: about 70 TB for Nymeria [confirmed: https://raw.githubusercontent.com/facebookresearch/nymeria_dataset/nymeria_dataset_legacy/README.md] and about 80 TB for NymeriaPlus. [confirmed: https://raw.githubusercontent.com/facebookresearch/nymeria_dataset/main/README.md] Both are over 100 GB.
- Smallest subset with eye images plus gaze, Nymeria legacy: the per-sequence `recording_head` group. It holds `et.vrs`, `motion.vrs`, the SLAM CSVs, `general_eye_gaze.csv` and `personalized_eye_gaze.csv`. The large RGB `data.vrs` is a separate group. [confirmed: https://raw.githubusercontent.com/facebookresearch/nymeria_dataset/nymeria_dataset_legacy/nymeria/definitions.py]
- Smallest subset, NymeriaPlus: the `eye_tracking` group, which holds the ET VRS and `mps/eye_gaze/` for the head and observer recordings. [confirmed: https://raw.githubusercontent.com/facebookresearch/nymeria_dataset/main/nymeriaplus/layout.py]
- Size of these groups: not published; the Explorer API needs a login key. [searched, not found: READMEs, landing page, Explorer bundle] Upper bound for one 15-min head recording: about 1.4 GB uncompressed (9,000 frames × 640×240 bytes). JPEG makes it smaller. ET for all 300 h of head recordings is about 1.66 TB uncompressed, so it is likely well over 100 GB even compressed. [inferred: from the 10 fps, 640×240 ET stream; not measured]
- Scale: 1,200 sequences, 300 h, 264 participants, 50 locations, 10.8M gaze samples (arXiv 2406.09905, Table 1). The landing page also says 264 participants. [confirmed: https://arxiv.org/abs/2406.09905] An observer wearing Aria also records every session, and the observer's ET and gaze are released too. [confirmed: https://raw.githubusercontent.com/facebookresearch/nymeria_dataset/main/nymeriaplus/layout.py]
- Camera setup: Aria Gen 1 ET cameras at 10 fps and 320×240 (arXiv 2406.09905, Appendix A), so the stream is the same 640×240 combined image as AEA. IR and off-axis are the same as AEA. [confirmed: https://arxiv.org/abs/2406.09905] [inferred: same Gen 1 hardware as AEA]
- ET frames: about 10.8M frame pairs for the head wearers. [inferred: 300 h × 3600 × 10 fps ≈ the paper's 10.8M gazes]
- Subject and session IDs: yes. Sequence names follow `<date>_<session_id>_<fake_name>_<act_id>_<uid>`. Each sequence also carries attributes: `fake_name`, `session_id`, `head_personalized_gaze` (true or false), gender, age group, ethnicity, height, weight and BMI. Each participant has 4–8 recordings. A subject split is possible. [confirmed: https://raw.githubusercontent.com/facebookresearch/nymeria_dataset/nymeria_dataset_legacy/nymeria/sequence_attributes.py] [confirmed: https://arxiv.org/abs/2406.09905]

> [reports/phase0/evidence/aria-datasets/nymeria_README_legacy.md.txt] is approximately 70TB. To easy access, the dataset is chunked into sequences and
> [reports/phase0/evidence/aria-datasets/nymeria_README_main.md.txt] ~80 TB per dataset. For convenience, we group files by groups, as defined in
> [reports/phase0/evidence/aria-datasets/nymeria_definitions_legacy.py.txt] et: str = f"{Subpaths.vrs}/et.vrs"
> [reports/phase0/evidence/aria-datasets/nymeria_definitions_legacy.py.txt] personalized_gaze: str = f"{Subpaths.mps_gaze}/personalized_eye_gaze.csv"
> [reports/phase0/evidence/aria-datasets/nymeria_layout.py.txt] ``eye_tracking`` ET VRS + ``mps/eye_gaze/`` for head + observer.
> [reports/phase0/evidence/aria-datasets/nymeria_README_legacy.md.txt] `<date>_<session_id>_<fake_name>_<act_id>_<uid>`. Here are some examples for how
> [reports/phase0/evidence/aria-datasets/nymeria_sequence_attributes_legacy.py.txt] head_personalized_gaze: bool = False
> [reports/phase0/evidence/aria-datasets/arxiv_2406.09905_nymeria.txt] 10fps eye tracking videos at 320×240 pixel resolution, 1KHz IMU measurements
> [reports/phase0/evidence/aria-datasets/projectaria_nymeria_page.txt] 264 participants

### Gaze labels

- Source: MPS model output, with depth. A personalized file exists where the in-session calibration succeeded. Every recording starts with a gaze calibration (arXiv 2406.09905, Section 3.1). [confirmed: https://www.projectaria.com/datasets/nymeria/] [confirmed: https://arxiv.org/abs/2406.09905]
- How personalized gaze works: Meta's tracker shows a target pattern on the phone, and the wearer looks at it. MPS uses those frames to fit a per-user affine correction of yaw and pitch, plus a diopter offset for depth, and applies it to the model output for the whole session. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/data_formats/mps/mps_eye_gaze.mdx]
- So even the personalized labels are corrected model output, not per-frame target measurements. Only the short calibration segment involves a target. [inferred: from the calibration description]
- Model version: not stated for Nymeria. "Gaze estimation with depth" on the landing page implies the March-2024 vergence model, which writes per-eye yaws and `depth_m`. [inferred: the older model has no depth]
- Coordinate frame and signs: CPF, same as AEA.
- Depth or vergence: yes. [confirmed: https://www.projectaria.com/datasets/nymeria/]

> [reports/phase0/evidence/aria-datasets/projectaria_nymeria_page.txt] to obtain accurate 6 DoF device trajectory, semi-dense point clouds, and eye gaze estimation with depth.
> [reports/phase0/evidence/aria-datasets/arxiv_2406.09905_nymeria.txt] calibration, then gaze calibration, and finally 15-20min activity. We collect 4-8
> [reports/phase0/evidence/aria-datasets/gen1_mps_eye_gaze.mdx.txt] The in-session calibration is used to compute user specific calibration (gaze correction parameters). The yaw and pitch values will be adjusted based on this calibration.
> [reports/phase0/evidence/aria-datasets/gen1_mps_eye_gaze.mdx.txt] * corrected_left_yaw = s_ly * left_yaw + o_ly

### License

- Name: CC BY-NC 4.0, which the repository ships as `NYMERIA_DATASET_LICENSE`. Original text: https://creativecommons.org/licenses/by-nc/4.0/legalcode.txt . [confirmed: https://raw.githubusercontent.com/facebookresearch/nymeria_dataset/main/NYMERIA_DATASET_LICENSE]

> [reports/phase0/evidence/aria-datasets/projectaria_nymeria_page.txt] Nymeria dataset and tools are released by Meta under the
> [reports/phase0/evidence/aria-datasets/nymeria_NYMERIA_DATASET_LICENSE.txt] Creative Commons Attribution-NonCommercial 4.0 International Public License
> [reports/phase0/evidence/aria-datasets/cc_by-nc-4.0_legalcode.txt] a. reproduce and Share the Licensed Material, in whole or in part, for NonCommercial purposes only; and

- Commercial use: no.
- Redistribution: yes, for non-commercial purposes and with attribution.
- Distribution of a trained model: unclear. It is allowed for non-commercial purposes if the model counts as Adapted Material.

### Unverified items from the brief

- `research.md` does not list Nymeria. Under the Aria-family row: "gaze labels are MPS output (pseudo-GT)" is confirmed, and personalized gaze exists. [confirmed: quotes above]

### Stop conditions

- STOP: terms. Access requires an email and acceptance of CC BY-NC.
- STOP: size. The dataset is about 70 TB. Its ET-only subset is probably over 100 GB [inferred]. One sequence's `recording_head` group is probably under 2 GB [inferred].

## Aria Digital Twin (ADT)

### Access

- Landing page: https://www.projectaria.com/datasets/adt/ . License: https://www.projectaria.com/datasets/adt/license/ . Paper: https://arxiv.org/abs/2306.06362 . [confirmed: https://www.projectaria.com/datasets/adt/]
- Steps, none performed: the same email gate and `aria_dataset_downloader` flow as AEA. A sample sequence of about 500 MB is reached the same way. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_datasets/aria_digital_twin_dataset/dataset_download.mdx]

> [reports/phase0/evidence/aria-datasets/projectaria_adt_page.txt] By submitting your email and accessing the Aria Digital Twin Dataset, you agree to abide by the

### Contents

- Size: about 3.5 TB without MPS, which is over 100 GB. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_datasets/aria_digital_twin_dataset/dataset_download.mdx]
- Smallest subset with eye images plus gaze: one sequence's `video.vrs` plus `eyegaze.csv`. [inferred: from the data format]
- Sequences: 236 (the paper's first release had 200). Recorded in one apartment and one office. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_datasets/aria_digital_twin_dataset/aria_digital_twin_dataset.mdx]
- Camera setup: the ET stream is the Gen 1 combined 640×240 image (2 × 320×240) at 30 fps. I read this from Meta's ADT test VRS on GitHub. [confirmed: https://github.com/facebookresearch/projectaria_tools/blob/gen1_legacy/data/aria_digital_twin_test_data/video.vrs] The ADT paper also states 30 Hz ET (arXiv 2306.06362, Section 3.4). IR and off-axis are the same as AEA. [inferred]
- Subject and session IDs: `metadata.json` holds the device serial, the scene and a concurrent-sequence link. Bodysuit sequences add `skeleton_aria_association.json` with a skeleton ID and name per device. No wearer ID or wearer count was found. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/data/aria_digital_twin_test_data/metadata.json] [searched, not found: ADT docs, arXiv 2306.06362]

> [reports/phase0/evidence/aria-datasets/gen1_adt_download.mdx.txt] ADT data without MPS is approximately 3.5TB.
> [reports/phase0/evidence/aria-datasets/local_vrs_inspection.txt] 211-1 camera-et n=3 640x240 fmt=1 fps=30.0
> [reports/phase0/evidence/aria-datasets/arxiv_2306.06362_adt.txt] eye tracking camera images collected at a rate of 30Hz.

### Gaze labels

- Gaze direction: from Meta's proprietary eye-tracking model, which is MPS. It is pseudo ground truth. [confirmed: https://arxiv.org/abs/2306.06362]
- Depth: computed by intersecting the gaze ray with the ground-truth 3D scene. [confirmed: https://arxiv.org/abs/2306.06362]
- ADT ships two files. `eyegaze.csv` has yaw and pitch plus scene-derived depth, in the old schema. `mps/eye_gaze/general_eye_gaze.csv` is plain MPS output. There is no personalized file. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_datasets/aria_digital_twin_dataset/data_format.mdx]
- Coordinate frame and signs: CPF, same as AEA.
- Depth or vergence: per-frame depth from the scene geometry, not from vergence.

> [reports/phase0/evidence/aria-datasets/arxiv_2306.06362_adt.txt] prietary eye tracking software to produce a per frame gaze
> [reports/phase0/evidence/aria-datasets/arxiv_2306.06362_adt.txt] direction vector. We then compute the ray depth by finding
> [reports/phase0/evidence/aria-datasets/gen1_adt_data_format.mdx.txt] Unlike MPS outputs, the ground truth eyegaze.csv contains depth mapping estimated by the ADT ground truth system.

### License

- Name: Aria Digital Twin Dataset License Agreement. It has the same terms as AEA: non-commercial research in the listed fields only, and no distribution of derived works. [confirmed: https://www.projectaria.com/datasets/adt/license/]

> [reports/phase0/evidence/aria-datasets/projectaria_adt_license.txt] (i) distribute any of the Dataset or materials or works derived from the Dataset

- Commercial use: no.
- Redistribution: no.
- Distribution of a trained model: no without written permission from Meta.

### Unverified items from the brief

- "Gaze labels are MPS output (pseudo-GT)": confirmed for direction. Depth comes from ground truth. [confirmed: quotes above]

### Stop conditions

- STOP: terms. Access requires an email, which also accepts the license.
- STOP: size. The dataset is about 3.5 TB.

## Reading in the Wild, Seattle subset (RitW)

### Access

- Landing page: https://www.projectaria.com/datasets/reading-in-the-wild/ . Explorer: https://explorer.projectaria.com/ritw . Code: https://github.com/facebookresearch/reading_in_the_wild . Paper: https://arxiv.org/abs/2505.24848 . [confirmed: https://www.projectaria.com/datasets/reading-in-the-wild/]
- Steps, none performed:
  1. Submit an email on the landing page, or use the Explorer, to get a JSON of links that last 14 days.
  2. Run `aria_dataset_downloader`. Group 6 is `recording_vrs`, with all sensor streams. Group 7 is metadata. Group 8 is MPS, including eye gaze.

  [confirmed: https://raw.githubusercontent.com/facebookresearch/reading_in_the_wild/main/reading_in_the_wild_seattle/README.md]

> [reports/phase0/evidence/aria-datasets/projectaria_ritw_page.txt] By submitting your email and accessing the Reading Recognition in the Wild dataset, you agree to abide by the
> [reports/phase0/evidence/aria-datasets/ritw_seattle_README.md.txt] 6: recording_vrs # This includes all sensor streams from the Project Aria glasses

### Contents

- Scale: 80 h from 80 participants. The full RitW dataset is 100 h, 111 participants and 1,716 sequences, including the Columbus subset. [confirmed: https://www.projectaria.com/datasets/reading-in-the-wild/] [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_datasets/ritw.mdx] [confirmed: https://raw.githubusercontent.com/facebookresearch/reading_in_the_wild/main/README.md]
- Camera setup: Gen 1 ET at 60 Hz with Profile 28, which is 320×240 per eye in the combined 640×240 image. This is the highest ET rate in any Aria dataset found. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_datasets/ritw.mdx] [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/tech_spec/recording_profiles.mdx]
- ET frames: about 17M per eye. [inferred: 80 h × 3600 × 60]
- Size: not published. [searched, not found: README, docs, landing page] It is probably several hundred GB or more. AEA's 7.3 h already take 353 GB at a lower RGB rate. [inferred]
- Smallest subset with eye images plus gaze: one sequence's group 6 plus group 8. [inferred: from the README groups]
- Subject and session IDs: the public annotations file `ritw_annotations.csv` (987 rows) has a sequence `id`, `age`, `device`, calibration fields and a `split` column with train, val or test, but no participant ID. Whether the given split is by participant is not stated. [confirmed: https://raw.githubusercontent.com/facebookresearch/reading_in_the_wild/main/reading_in_the_wild_seattle/ritw_annotations.csv] [searched, not found: README]

> [reports/phase0/evidence/aria-datasets/gen1_ritw.mdx.txt] * Video captures from Aria headsets that include data from 2 SLAM cameras, 1 RGB camera, 2 IMUs, 2 eye-tracking cameras (60 Hz), 1 magnetometer, 1 barometer, and audio, captured with Profile 28.
> [reports/phase0/evidence/aria-datasets/projectaria_ritw_page.txt] The Seattle subset emphasizes diversity, comprising 80 hours of data from 80 participants
> [reports/phase0/evidence/aria-datasets/ritw_seattle_ritw_annotations.csv.txt] task,date,start_time,end_time,id,duration,notes,tags,calibration_success,calibration_time,calibration_params,whisper_start,whisper_end,calib_time,reading,medium,material,mode,age,split,device

### Gaze labels

- Source: MPS general gaze and, where calibration succeeded, personalized gaze. The annotations give `calibration_success`, `calibration_time` and six `calibration_params` per sequence. The six parameters match the new model's [s_ly, s_ry, s_p, o_ly, o_ry, o_p]. [confirmed: https://raw.githubusercontent.com/facebookresearch/reading_in_the_wild/main/reading_in_the_wild_seattle/ritw_annotations.csv] [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/data_formats/mps/mps_eye_gaze.mdx]
- Meta's own processing code reads `personalized_eye_gaze.csv` and falls back to `general_eye_gaze.csv`. [confirmed: https://raw.githubusercontent.com/facebookresearch/reading_in_the_wild/main/reading_in_the_wild_seattle/data_processing.py]

> [reports/phase0/evidence/aria-datasets/ritw_seattle_data_processing.py.txt] if not os.path.exists(gaze_path): #if calibration fails we use general gaze instead.
- Coordinate frame and signs: CPF, same as AEA.
- Depth or vergence: yes. A six-parameter calibration implies the vergence model. [inferred]

### License

- Name: CC BY-NC 4.0. [confirmed: https://raw.githubusercontent.com/facebookresearch/reading_in_the_wild/main/reading_in_the_wild_seattle/README.md]

> [reports/phase0/evidence/aria-datasets/ritw_seattle_README.md.txt] Data and code may not be used for commercial purposes.
> [reports/phase0/evidence/aria-datasets/gen1_ritw.mdx.txt] This dataset is owned and distributed by Meta with a CC-by-NC4 license.

- Commercial use: no.
- Redistribution: yes, for non-commercial purposes and with attribution.
- Distribution of a trained model: unclear, and allowed only for non-commercial purposes.

### Unverified items from the brief

- Not listed in `research.md`. "Pseudo-GT": confirmed, the labels are MPS output.

### Stop conditions

- STOP: terms. Access requires an email.
- STOP: size (inferred). The full subset is probably over 100 GB.

## Ego-Exo4D (Aria egocentric part)

### Access

- Website: https://ego-exo4d-data.org/ . Docs: https://docs.ego-exo4d-data.org/getting-started/ . Agreement form: https://ego4ddataset.com/egoexo-license/ (access has moved to https://lab22.ai). [confirmed: https://docs.ego-exo4d-data.org/getting-started/]
- Steps, none performed:
  1. Fill in a form as an individual or an organization. Organizations need a director-level signatory.
  2. Sign the agreement through HelloSign.
  3. Wait about 48 hours for approval.
  4. Receive AWS credentials by email. They expire after 14 days.
  5. Download with the `ego4d` CLI and `--parts`.

  [confirmed: https://docs.ego-exo4d-data.org/getting-started/] [confirmed: https://ego4ddataset.com/egoexo-license/]

> [reports/phase0/evidence/aria-datasets/egoexo4d_docs_getting_started.txt] Once your agreement is approved, which typically takes around 48 hours, you will be emailed a set of AWS access credentials.
> [reports/phase0/evidence/aria-datasets/egoexo4d_license_page.txt] You will receive an email from HelloSign which will step you through the process

### Contents

- Size: the ET images are only in `take_vrs`, which is 12,301 GB. `take_vrs_noimagestream` (996 GB) drops the image streams. Gaze alone, `take_eye_gaze`, is 3.3 GB. The ET-image part is over 100 GB. [confirmed: https://docs.ego-exo4d-data.org/download/]
- Scale: 800+ participants and 1,422 h of video in total, egocentric plus exocentric. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_datasets/ego-exo4d/ego-exo4d.mdx]
- Camera setup: Aria Gen 1 ET at 10 fps and 320×240 (arXiv 2311.18259, Section 3.1.1). The stream is the combined Gen 1 image, with IR and off-axis as in AEA. [confirmed: https://arxiv.org/abs/2311.18259] [inferred: same hardware]
- Subject and session IDs: yes. Each take has a `participant_uid`, and a `participants.json` file lists them. [confirmed: https://docs.ego-exo4d-data.org/data/metadata/]

> [reports/phase0/evidence/aria-datasets/egoexo4d_docs_download.txt] take_vrs 12301.458 VRS files for each take
> [reports/phase0/evidence/aria-datasets/egoexo4d_docs_download.txt] take_eye_gaze 3.265
> [reports/phase0/evidence/aria-datasets/arxiv_2311.18259_egoexo4d.txt] recording at 10 fps and 320 × 240 resolution.
> [reports/phase0/evidence/aria-datasets/egoexo4d_docs_metadata.txt] "participant_uid": 2, // a unique identifier for the participant

### Gaze labels

- Source: MPS output, a single ray in CPF. The gaze is personalized when the wearer ran the optional phone-screen calibration (arXiv 2311.18259, Section 3.1.2). [confirmed: https://arxiv.org/abs/2311.18259]
- Coordinate frame and signs: CPF, same as AEA.
- Model version: not checked. [not searched]

> [reports/phase0/evidence/aria-datasets/arxiv_2311.18259_egoexo4d.txt] an optional eye gaze calibration procedure,

### License

- Name: Ego-Exo4D license agreement with Carnegie Mellon University as licensor. It is signed per licensee. The linked PDF is stamped as a draft for review. Original: https://ego4d-data.org/pdfs/Ego-Exo4D-Model-License.pdf . [confirmed: https://ego4d-data.org/pdfs/Ego-Exo4D-Model-License.pdf]

> [reports/phase0/evidence/aria-datasets/egoexo4d_docs_getting_started.txt] This agreement covers the use of the dataset for research purposes and commercial use, along with restrictions on redistribution and other activities.
> [reports/phase0/evidence/aria-datasets/egoexo4d_license_pdf.txt] technology designed to: (a) detect, classify, recognize, retrieve, or understand at least one object, event, place, or
> [reports/phase0/evidence/aria-datasets/egoexo4d_license_pdf.txt] may be used for academic research, commercial or noncommercial product development, or commercial or noncommercial design
> [reports/phase0/evidence/aria-datasets/egoexo4d_license_pdf.txt] techniques, and technologies may be used for academic, commercial, or noncommercial purposes.
> [reports/phase0/evidence/aria-datasets/egoexo4d_license_pdf.txt] transfer, provide, or provide access to the Database, in whole or in part, to any third party.

- Commercial use: unclear. Commercial product development is allowed, but only for the listed purposes: (a) detect or understand objects, events, places or activities, (b) 3D reconstruction, and (c) improving VR or AR applications. Whether gaze estimation fits depends on reading (c). The PDF is also a draft.
- Redistribution: no.
- Distribution of a trained model: yes per the IP clause. The licensee keeps its models "for academic, commercial, or noncommercial purposes".

### Unverified items from the brief

- Not listed in `research.md`. "Pseudo-GT": confirmed, the labels are MPS output.

### Stop conditions

- STOP: terms. Access requires a signed agreement and approval.
- STOP: size. The ET images are in the 12.3 TB `take_vrs` part.

## HOT3D (gaze only, no eye images)

### Access

- Landing page: https://www.projectaria.com/datasets/hot3D/ . License: https://www.projectaria.com/datasets/hot3D/license/ . Code: https://github.com/facebookresearch/hot3d . Paper: https://arxiv.org/abs/2411.19167 . [confirmed: https://www.projectaria.com/datasets/hot3D/]
- Steps, none performed: submit an email on the landing page, get JSON link files that last 14 days, and run the HOT3D downloader. HOT3D-Clips are on Hugging Face (`bop-benchmark/hot3d`). [confirmed: https://raw.githubusercontent.com/facebookresearch/hot3d/main/README.md]

### Contents

- No ET images. The HOT3D Aria sample VRS in the public repo has only RGB, two SLAM cameras and IMUs, with no `211-1` stream. The paper and the Clips README list the same three image streams. [confirmed: https://github.com/facebookresearch/hot3d/blob/main/hot3d/data_loaders/tests/data_sample/Aria/P0003_c701bd11/recording.vrs] [confirmed: https://arxiv.org/abs/2411.19167]
- Scale: 19 subjects. The sample `metadata.json` has a `participant_id` field. [confirmed: https://raw.githubusercontent.com/facebookresearch/hot3d/main/hot3d/data_loaders/tests/data_sample/Aria/P0003_c701bd11/metadata.json]
- Size: not checked. [not searched]

> [reports/phase0/evidence/aria-datasets/arxiv_2411.19167_hot3d.txt] Figure 2. Sample images from Aria (top) and Quest 3 (bottom). Aria recordings include one RGB and two monochrome image streams, while Quest 3
> [reports/phase0/evidence/aria-datasets/sample_hot3d_metadata.json.txt] "participant_id": "P0003",

### Gaze labels

- Source: MPS general and personalized gaze, from the new vergence model (MPS eye gaze version 3.0). The personalized file uses a `PreCalibration` stage that is not described elsewhere. [confirmed: https://raw.githubusercontent.com/facebookresearch/hot3d/main/hot3d/data_loaders/tests/data_sample/Aria/P0003_c701bd11/mps/eye_gaze/summary.json]
- This contradicts the docs' claim that all open datasets use the older model. [inferred]

> [reports/phase0/evidence/aria-datasets/sample_hot3d_eye_gaze_summary.json.txt] "PreCalibration"

### License

- Sequence data, which includes the gaze CSVs, is CC BY-SA 4.0. Hand annotations are CC BY-NC-SA 4.0. Object models are CC BY-SA with a no-sale rider. [confirmed: https://www.projectaria.com/datasets/hot3D/license/]

> [reports/phase0/evidence/aria-datasets/projectaria_hot3d_license.txt] Sequence captured by Project Aria and Quest devices, and annotations (excluding hand annotations) (“Sequence data”) is licensed under
> [reports/phase0/evidence/aria-datasets/cc_by-sa-4.0_legalcode.txt] b. produce, reproduce, and Share Adapted Material.

- Commercial use: yes, for sequence data.
- Redistribution: yes, under ShareAlike.
- Distribution of a trained model: unclear. ShareAlike may apply if the model counts as Adapted Material.
- Without eye images this asset cannot train an eye-image model.

### Unverified items from the brief

- None listed.

### Stop conditions

- STOP: terms. Access requires an email.
- No eye images.

## Reading in the Wild, Columbus subset (gaze only, no eye images)

### Access

- Hugging Face: https://huggingface.co/datasets/OSU-AIoT-MLSys-Lab/Reading-in-the-Wild-Columbus . The API reports `gated: auto`, which needs a login and a click-through. [confirmed: https://huggingface.co/api/datasets/OSU-AIoT-MLSys-Lab/Reading-in-the-Wild-Columbus]

> [reports/phase0/evidence/aria-datasets/hf_api_ritw_columbus.json.txt] "gated":"auto"

### Contents

- Scale: 20 h from 31 subjects. [confirmed: https://raw.githubusercontent.com/AIoT-MLSys-Lab/Reading-in-the-Wild-Columbus/main/README.md]
- File list: `mp4/`, `calib/*.pkl`, `mps/.../eye_gaze/general_eye_gaze.csv` (654 files), `personalized_eye_gaze.csv` (578 files), SLAM CSVs and `metadata.csv`. There is no VRS. [confirmed: https://huggingface.co/api/datasets/OSU-AIoT-MLSys-Lab/Reading-in-the-Wild-Columbus] The loader treats the MP4 as RGB video, so no ET images are shipped. [inferred: from the file list and `ritw/data_handler.py`]

> [reports/phase0/evidence/aria-datasets/ritw_columbus_README.md.txt] The Columbus subset contains around 20 hours of data from 31 subjects containing reading and non-reading activities in indoor scenarios.

### Gaze labels

- Source: MPS general and personalized gaze.

### License

- The sources conflict. Meta's docs say Apache 2.0. The OSU repository LICENSE and the Hugging Face card say CC BY-NC 4.0. Treat it as CC BY-NC.

> [reports/phase0/evidence/aria-datasets/gen1_ritw.mdx.txt] This dataset is owned and distributed by The Ohio State University (OSU) with an Apache2 license.
> [reports/phase0/evidence/aria-datasets/ritw_columbus_LICENSE.txt] Creative Commons Attribution-NonCommercial 4.0 International (CC-BY-NC4.0)
> [reports/phase0/evidence/aria-datasets/hf_api_ritw_columbus.json.txt] "license":"cc-by-nc-4.0"

- Commercial use: no.
- Redistribution: yes, for non-commercial purposes.
- Distribution of a trained model: unclear.

### Unverified items from the brief

- None listed.

### Stop conditions

- STOP: terms. Access requires a Hugging Face login and acceptance.
- No eye images.

## projectaria_tools MPS sample recording (no gate)

### Access

- The file is `data/mps_sample/sample.vrs`, 75 MB, in the public projectaria_tools repository. MPS gaze CSVs sit next to it: https://github.com/facebookresearch/projectaria_tools/blob/gen1_legacy/data/mps_sample/sample.vrs . No email or terms step. [confirmed: https://github.com/facebookresearch/projectaria_tools/blob/gen1_legacy/data/mps_sample/sample.vrs]
- A larger 342 MB sample and its eye-gaze zip are linked from the docs page `download_mps_sample_data.mdx`. That page also shows no terms. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/data_utilities/installation/download_mps_sample_data.mdx] I did not download it. A HEAD request reported 342,354,849 bytes.

### Contents

- One wearer, 123 ET frames at 10 fps (about 12 s), as combined 640×240 images. [confirmed: https://github.com/facebookresearch/projectaria_tools/blob/gen1_legacy/data/mps_sample/sample.vrs, read locally with projectaria-tools; see `local_vrs_inspection.txt`]
- Useful only for smoke-testing the Phase 1 pipeline: VRS reading, CPF math and nearest-timestamp matching. [inferred]

> [reports/phase0/evidence/aria-datasets/local_vrs_inspection.txt] 211-1 camera-et n=123 640x240 fmt=0 fps=10.0

### Gaze labels

- Source: MPS general gaze, in both the old schema and the vergence schema (`eye_gaze/generalized_eye_gaze.csv`, `eye_gaze_vergence/generalized_gaze.csv`). There is no personalized file. [confirmed: https://github.com/facebookresearch/projectaria_tools/blob/gen1_legacy/data/mps_sample/sample.vrs]

### License

- The repository is Apache 2.0. Whether that covers the recorded data is not stated. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/main/LICENSE] [searched, not found: data-specific license in the repo or on the sample docs page]
- Commercial use: unclear.
- Redistribution: unclear.
- Distribution of a trained model: unclear.

> [reports/phase0/evidence/aria-datasets/projectaria_tools_LICENSE.txt] Apache License

### Unverified items from the brief

- None listed.

### Stop conditions

- none

## Aria datasets without eye images (ASE, AEO, DTC)

### Access

- Listed at https://www.projectaria.com/resources/ . [confirmed: https://www.projectaria.com/resources/]

### Contents

- Aria Synthetic Environments is synthetic. Aria Everyday Objects is a 3D-box benchmark. Digital Twin Catalog holds object models. None of their landing pages mentions eye images or gaze. [searched, not found: the three landing pages]

> [reports/phase0/evidence/aria-datasets/projectaria_ase_page.txt] Aria Synthetic Environments is a synthetic dataset, created from procedurally-generated interior layouts filled with 3D objects, simulated with the sensor characteristics of Aria glasses.

### Gaze labels

- None found.

### License

- ASE and AEO use the same custom Meta research license as AEA. Not relevant here. [confirmed: https://www.projectaria.com/datasets/ase/license/]

### Unverified items from the brief

- None listed.

### Stop conditions

- Not applicable. These datasets have no eye data.

## Open questions

1. Is any target-based ground truth hidden in the released recordings? The in-session calibration in Nymeria, RitW Seattle and Ego-Exo4D has the wearer fixate a target on a phone screen. RitW gives `calibration_time` per sequence. If the calibration frames are inside the released VRS, they could supply a few seconds of target-based labels per subject. [inferred] To settle: open one sequence after terms are accepted, or ask projectaria@meta.com.
2. Does AEA's license cover gaze-model training? The field-of-use list in Section 1a omits gaze estimation. To settle: ask projectaria@meta.com in writing. The same wording appears in the ADT, ASE and AEO licenses.
3. Group sizes: how big are Nymeria's `recording_head` and `eye_tracking` groups, and how big are the A2PD and RitW Seattle downloads? To settle: read the Dataset Explorer after login, or the JSON of links that the email gate returns.
4. Which gaze model version did each dataset use? The docs say every open dataset uses the older model, but the HOT3D sample shows version 3.0 with per-eye yaws. To settle: read `summary.json` and the CSV headers per dataset after access.
5. Did the A2PD wearers run Eye Tracking Calibration, so that the on-device gaze is personalized? To settle: check the VRS metadata after access, or the dataset authors.
6. Is the RitW Seattle `split` column split by participant? To settle: arXiv 2505.24848, which I did not read, or the `metadata_json` group.
7. Is the Ego-Exo4D agreement linked from ego4ddataset.com (stamped as a draft for review) the version licensees actually sign now that access goes through lab22.ai? To settle: read the agreement on lab22.ai before signing.
8. Notes for the other worker, which owns the gaze model and the 2,100-subject training set:
   - The Gen 1 docs describe the public model as trained on "~1200 individuals and ~2M frames". Its output uses the pre-March-2024 data structure. The repository is `facebookresearch/projectaria_eyetracking`. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_models/eye_tracking.mdx]
   - No dataset on the projectaria.com dataset list has anything near 2,100 subjects with ET images. The largest is Nymeria at 264 participants. [searched, not found: https://www.projectaria.com/resources/]

> [reports/phase0/evidence/aria-datasets/gen1_open_models_eye_tracking.mdx.txt] This Pytorch model, trained on data from over ~1200 individuals and ~2M frames, produces outputs that use the
