# Phase 0 slice: vrgaze (VRGaze dataset, GazeShift code and weights)

Paper: "GazeShift: Unsupervised Gaze Estimation and Dataset for VR", Shapira et al. (Samsung Semiconductor Israel R&D Center, Samsung Electronics, Bar-Ilan University), arXiv 2603.07832 v3 (24 Mar 2026), accepted to CVPR 2026 [confirmed: https://arxiv.org/abs/2603.07832]. The CVF Open Access version uses the same table numbers [confirmed: https://openaccess.thecvf.com/content/CVPR2026/html/Shapira_GazeShift_Unsupervised_Gaze_Estimation_and_Dataset_for_VR_CVPR_2026_paper.html]. All checks below were made on 2026-12-02.

## Summary

| asset | obtainable now | size | subjects | gaze label type | commercial use | stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| VRGaze dataset | yes. Public, ungated Hugging Face dataset. No account, form, or agreement. | 83.15 GB: 68 per-subject `.tar.gz` (82.46 GB) plus CSVs (0.69 GB) | 68 (61 train, 7 val) | Target-based. A 2D point of regard on the VR display, converted to yaw/pitch in degrees. One label for each left/right pair. | unclear. There is no license, and Samsung says it owns all rights. Treat it as not granted. | none. No gate, and the size is under 100 GB. The missing license still blocks any commercial claim. |
| GazeShift code and checkpoint | yes. Public GitHub repo, plus a public Google Drive link to the checkpoint. | repo 65 KB; checkpoint 355 MB (372,419,709 B) | n/a (trained on the 61 VRGaze train subjects) | Outputs a gaze embedding that needs per-person calibration to give yaw/pitch | unclear. No repo license. Two files carry an NVIDIA MIT header. | none |

What changes the plan:

- VRGaze can be downloaded today without any gate, and the paper and supplement give its hardware, protocol, and labels. **No license is stated anywhere**: not on the Hugging Face card, not in the GitHub repo, and not in the paper. The only rights text is the participant consent form, which says the company keeps all rights. Results that depend on VRGaze must be marked "no license; research evaluation only".
- The release lists 2,488,200 images (1,244,100 L/R pairs). The paper says 2.1M. Subject IDs and session IDs are in every path, so a split by subject and by session works directly.
- The yaw/pitch sign convention is not documented. A GitHub issue that asks about it has had no answer since 2026-04-10. My check on the data suggests that yaw+ means the subject's right and pitch+ means up. This is inferred and must be verified before any cross-device comparison.
- The Phase 5 reference is GazeShift at 1.84° mean error with per-person calibration (Table 3). It is not a calibration-free number.

## VRGaze dataset

### Access

- **Paper's link.** Both the paper and the supplement point to the GitHub repo for code and data:
  > [reports/phase0/evidence/vrgaze/cvf_cvpr2026_supplemental.txt] Our GazeShift code and VRGaze dataset are available here: https://github.com/gazeshift3/gazeshift
  [confirmed: https://openaccess.thecvf.com/content/CVPR2026/supplemental/Shapira_GazeShift_Unsupervised_Gaze_CVPR_2026_supplemental.pdf]
- **The repo README points to Hugging Face.**
  > [reports/phase0/evidence/vrgaze/github_gazeshift_README.md] The dataset is here: https://huggingface.co/datasets/gazeshift/VRGaze
  [confirmed: https://github.com/gazeshift3/gazeshift]
- **Hugging Face dataset `gazeshift/VRGaze`.** The API answers `"gated": false` and `"private": false`. The repo was created 2025-05-20 and last modified 2025-05-22. It holds 79 files [confirmed: https://huggingface.co/api/datasets/gazeshift/VRGaze]. The uploader is a user account named "Gaze Shift", with 0 models and 1 dataset [confirmed: https://huggingface.co/api/users/gazeshift/overview].
- **Download path.** Each subject is one file: `train/idNNN.tar.gz` (61 files) or `val/idNNN.tar.gz` (7 files) in the HF repo, fetched through the `resolve/main/` path [confirmed: https://huggingface.co/api/datasets/gazeshift/VRGaze/tree/main/train]. The root holds the metadata CSVs and one sample PNG. I fetched `train/id219.tar.gz` (313 MB), all four label CSVs, `metadata_features_gt_val.csv`, and the sample PNG with an anonymous HTTP GET. No token, cookie, or form was involved (`reports/phase0/evidence/vrgaze/metadata_and_sample_stats.txt`).
- **Steps.** None beyond the HTTP download: no form, no email, no signed agreement, no account [confirmed: `"gated": false` at https://huggingface.co/api/datasets/gazeshift/VRGaze]. Anyone with network access can get the data.
- **Other hosts and a project page.** I found no project page and no other host (Zenodo, Kaggle, a university page) [searched, not found: arXiv abstract page links, the CVF Open Access page (its only links are the paper PDF and the supplement), the GitHub README, two web searches for "VRGaze" with "dataset", "download", "license", and "project page"]. The HF dataset has two open discussions: a parquet-conversion bot, and a dataset-card PR by HF staff. That PR is not merged, and its description does not mention a license (`reports/phase0/evidence/vrgaze/hf_discussions.txt`) [confirmed: https://huggingface.co/datasets/gazeshift/VRGaze/discussions/2].

### Contents

- **Size.** The 68 tarballs total 82,464,443,114 B. All files together total 83.15 GB (`reports/phase0/evidence/vrgaze/hf_tree_sizes.tsv`) [confirmed: https://huggingface.co/api/datasets/gazeshift/VRGaze/tree/main/train]. The HF `usedStorage` field says 93.1 GB, which probably includes earlier revisions [inferred: it exceeds the sum of the current files]. The JPEGs do not compress: id219 is 313 MB as `.tar.gz` and 319 MB unpacked. So budget about 84 GB unpacked, or about 166 GB if the tarballs are kept next to the unpacked files [inferred: ratio from one subject].
- **Subjects.** 68, split into 61 train and 7 val by HF directory. This matches paper Table 2 [confirmed: https://arxiv.org/abs/2603.07832, Table 2]. The val subjects are id006, id012, id018, id103, id225, id226, and id229. Table 2 also gives aggregate demographics (14 F / 54 M; 29 Asian / 39 Caucasian; ages 22 / 30 / 13 / 3 across the bins 18–30, 31–40, 41–50, and 51+). Per-subject demographics are not in the release [searched, not found: HF file list, CSV headers].
- **Image count.** The paper states 2.1M images:
  > [reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt] comprising 2.1 million near-eye infrared images collected from 68 participants.
  The released metadata lists 1,111,950 train pairs and 132,150 val pairs. That is 1,244,100 pairs, or **2,488,200 images**. For id219, the tarball holds exactly the 10,800 files that the metadata lists (`reports/phase0/evidence/vrgaze/metadata_and_sample_stats.txt`). I have not explained the gap between 2.1M and 2.49M. See Open questions.
- **Resolution and frame rate.**
  > [reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt] Data were recorded at 30 fps with an image resolution of 400 × 400 pixels
  [confirmed: https://arxiv.org/abs/2603.07832, Section 3]. The sample frames are 400×400 baseline JPEGs saved as 3-channel files with gray (IR) content. The frame file names behave as millisecond timestamps: the mean step is 33.0, or 30.3 frames per 1000 units. So the release keeps the full 30 fps stream [inferred: id219, 1,800 frames over 59,388 units in each session].
- **Camera and illumination.** The headset is a custom VR prototype with an off-axis camera below each eye and 10 NIR LEDs per eye at 850 nm. The field of view is 90° horizontal.
  > [reports/phase0/evidence/vrgaze/cvf_cvpr2026_supplemental.txt] The camera operates at 30 frames per second with a spatial resolution of 400x400 pixels, and the device provides a 90° horizontal field of view. Active illumination is supplied by an array of 10 near-infrared LEDs per eye.
  > [reports/phase0/evidence/vrgaze/cvf_cvpr2026_supplemental.txt] The camera sensor is mounted at a steep oblique angle below the eye
  > [reports/phase0/evidence/vrgaze/cvf_cvpr2026_supplemental.txt] The ring of 850 nm near-infrared LEDs (visible as purple lights) provides active illumination for robust corneal glint formation
  [confirmed: https://openaccess.thecvf.com/content/CVPR2026/supplemental/Shapira_GazeShift_Unsupervised_Gaze_CVPR_2026_supplemental.pdf, Section C and Figure 9]. There is one camera per eye [inferred: every frame is exactly one `_L.jpg` and one `_R_flipped.jpg`, and Figure 9 labels one "Off-Axis Eye Camera"]. No numeric off-axis angle, camera intrinsics, or LED geometry is published [searched, not found: arXiv v3 text, CVF supplement, HF file list, repo]. On-device inference ran on an Exynos 2200 (Xclipse 920 GPU) [confirmed: same supplement, Section C]. The repo's hard-coded data path contains `ThundersoftVRSet` (`reports/phase0/evidence/vrgaze/github_code_excerpts.txt`). This hints at the headset's origin but does not identify it [inferred: folder name only].
- **Right-eye images are pre-flipped.** Every right-eye file is named `*_R_flipped.jpg`, and the unflipped right-eye image is not in the release [confirmed: id219 tar listing in `reports/phase0/evidence/vrgaze/metadata_and_sample_stats.txt`]. The supplement says the right eye is flipped horizontally to reduce asymmetry (Section A.1.2).
- **Subject IDs and session IDs: yes, both.** Paths have the form `idNNN/<session>/1/<timestamp>_L.jpg`. The data has 413 sessions, with 3 to 10 per subject (6.0 on average for train). Each session holds 1,800 to 5,400 pairs, or about 60 to 140 s [confirmed: CSV analysis in `reports/phase0/evidence/vrgaze/metadata_and_sample_stats.txt` of files from https://huggingface.co/datasets/gazeshift/VRGaze]. The paper states the protocol:
  > [reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt] Each participant began with a deterministic target trajectory designed to simulate calibration, followed by sessions featuring randomized target movements to emulate naturalistic viewing behavior.
- **Extra annotations.** Pupil-center and glint coordinates (10 glints, each with a visibility flag) come for every image. 32k images were annotated by hand, and a model annotated the rest:
  > [reports/phase0/evidence/vrgaze/cvf_cvpr2026_supplemental.txt] we also release coordinates of pupil center and glints for each image in VRGaze. To obtain the pupil and glints coordinates for the entire dataset, we manually annotated 32k images which were used to train a feature detection model to annotate the rest.
  `metadata_features_gt_{train,val}.csv` hold the hand annotations (4,104 rows in val). `metadata_{train,val}_features.csv` (531 MB and 63 MB) presumably hold the model output [inferred: from file names and sizes; I did not open the train files].
- **Data quirks I found.**
  - In both `*_static_points.csv` files (the fixation subsets), every right-eye path is spelled `_R_fliped.jpg`. For id219, 0 of 87 of those paths resolve as written, and 87 of 87 resolve after the spelling is fixed.
  - The train static-points file has rows for id010, id011, and id034. None of these subjects is in the release. It has no rows for the released subjects id104, id228, id501, and id513.
  - The first frames of all 413 sessions have the label (0, 0) (33,107 pairs). 36,464 pairs have that label in total.

  Source for all three: `reports/phase0/evidence/vrgaze/metadata_and_sample_stats.txt`.

### Gaze labels

- **Type: target-based.** Subjects followed a moving target on the VR display. The label is the target's 2D point of regard, converted with the headset geometry:
  > [reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt] Data were collected as participants followed a moving target on a VR display, alternating between pursuit and fixation segments.
  > [reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt] Gaze labels correspond to the 2D Point of Regard (PoR) of the moving target on the VR display. These coordinates are computed from the known geometry of the headset. For validation, we consider only fixation intervals, where gaze remains stable and PoR annotations are the most reliable.
  [confirmed: https://arxiv.org/abs/2603.07832, Section 3]
- **Why accurate labels are hard: the paper's words.** `research.md` 3.1 says the paper calls exact labels expensive because a subject may not look at the target. The paper's words are "difficult" and "time-consuming and error-prone", not "expensive":
  > [reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt] Gaze annotation is difficult since fixation on intended targets cannot be guaranteed.
  > [reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt] Labels derived from predefined targets are often unreliable due to fixation uncertainty and involuntary saccades, making annotation time-consuming and error-prone [35].
  [confirmed: https://arxiv.org/abs/2603.07832, Abstract and Section 1]
- **What the paper says about label accuracy.** It gives no number for label error [searched, not found: arXiv v3 text, CVF supplement]. It claims that display–camera synchronization makes the PoR labels precise, and it trains its supervised baseline only on 3-second stationary intervals:
  > [reports/phase0/evidence/vrgaze/cvf_cvpr2026_supplemental.txt] strict temporal synchronization between the display rendering the visual stimulus and the camera’s capture trigger ensures precise 2D Point of Regard ground truth labels across all 2.1 million recorded frames.
  > [reports/phase0/evidence/vrgaze/cvf_cvpr2026_supplemental.txt] Training samples are selected from intervals where the gaze target remains stationary for three seconds, ensuring higher label reliability compared to periods of target motion.
  - **Inferred.** Labels on pursuit frames and saccade frames carry the target position, not the true gaze. For clean evaluation, use the `*_static_points.csv` fixation subsets: 7,986 train pairs and 1,006 val pairs, 562 distinct val targets.
- **Format.** CSV columns are `image_l, image_r, gaze_yaw_degrees, gaze_pitch_degrees`. There is one label for each synchronized L/R pair: one display point, not a per-eye direction. The range is −24.79° to +24.79° on both axes [confirmed: CSV analysis, `reports/phase0/evidence/vrgaze/metadata_and_sample_stats.txt`].
- **Coordinate frame.** The labels are in a headset/display frame. They are not in an eye-camera frame and are not per-eye, because both eyes share one label derived from a display PoR [inferred: paper Section 3 and the CSV format]. The release code converts angles to a unit vector as x = cos(pitch)·sin(yaw), y = sin(pitch), z = cos(pitch)·cos(yaw), and measures error as the arccos of the dot product (`reports/phase0/evidence/vrgaze/github_code_excerpts.txt`) [confirmed: https://github.com/gazeshift3/gazeshift]. Yaw = pitch = 0 is the +z axis, so yaw is a rotation about y and pitch tilts toward +y.
- **Sign convention: not documented** [searched, not found: paper, supplement, GitHub README, HF card]. A user asked on GitHub, and the issue is still open with no reply:
  > [reports/phase0/evidence/vrgaze/github_issues.txt] I'm looking to use the tracking system for something i'm working on but am having trouble understanding how to interpret the pitch/yaw!
  [confirmed: https://github.com/gazeshift3/gazeshift/issues/2]
  - **Data check.** I regressed the hand-annotated pupil centers on the val labels. In left-eye images, +pitch moves the pupil toward the top of the image (the brow side), and +yaw moves it toward the upper left. In the flipped right-eye images, the yaw term changes sign and the pitch term keeps its sign (`reports/phase0/evidence/vrgaze/metadata_and_sample_stats.txt`). So yaw is the horizontal axis shared by both eyes, and pitch is the vertical axis.
  - **Inferred convention.** In frame id219/1/1/0_L.jpg the medial canthus is on the image's left, so +yaw moves the left pupil nasally. That gives **yaw+ = subject's right, pitch+ = up**, which makes +x right, +y up, +z forward, a left-handed frame. Confidence is moderate. This reading depends on `_L` meaning the subject's left eye, on the camera image not being mirrored, and on my reading of one frame's anatomy. Verify it on several subjects before you write the unified conversion that `research.md` section 5 requires.

### License

- **License name: none stated.** No license text was found for VRGaze [searched, not found: HF card (`README.md` with no YAML and no license field), HF API `cardData`, HF file list (no LICENSE file), GitHub README, GitHub license API, paper, supplement, the CVF page].
  > [reports/phase0/evidence/vrgaze/hf_api_dataset.json.txt] "cardData": null,
  > [reports/phase0/evidence/vrgaze/hf_dataset_README.md] VRGaze dataset sample:
  - The full HF card is the three lines `# Dataset sample`, `VRGaze dataset sample:`, and an image link [confirmed: https://huggingface.co/datasets/gazeshift/VRGaze]. The README's phrase "released under" points to a URL, not to a license:
  > [reports/phase0/evidence/vrgaze/github_gazeshift_README.md] VRGaze and GazeShift are released under \url{
- **Rights text that does exist: the participant consent form.** It is supplement Figure 8, an image that I transcribed. It gives consent to public release and says the company keeps all rights. It grants nothing to third parties:
  > [reports/phase0/evidence/vrgaze/cvf_supp_fig8_consent_form_transcription.txt] such Materials will be made publicly available and accessible by the public, including by way of publications in academic papers, journals, business conventions, etc., without any other identifiable details.
  > [reports/phase0/evidence/vrgaze/cvf_supp_fig8_consent_form_transcription.txt] The Company is and will always remain the sole owner all rights in the Materials.
  > [reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt] and all individuals provided informed consent for public release of their eye imagery.
  [confirmed: https://openaccess.thecvf.com/content/CVPR2026/supplemental/Shapira_GazeShift_Unsupervised_Gaze_CVPR_2026_supplemental.pdf, page 5, Figure 8]
- **Link to the original text:** none exists. The closest documents are the consent form (above) and the HF page https://huggingface.co/datasets/gazeshift/VRGaze.
- **Commercial use: unclear.** No grant exists, and "the Company" (Samsung, by the paper's affiliations) states it owns all rights. Treat this as not permitted until the authors publish a license [inferred: no license under default copyright].
- **Redistribution: no.** No license grants copying to third parties, and the owner keeps all rights. Do not re-host or share the data [inferred: same].
- **Distributing a model trained on the asset: unclear.** Nothing addresses it. Any model trained on VRGaze should be marked as depending on unlicensed data, following the rule in `research.md` section 2 for restricted assets [inferred].

### Unverified items from the brief

- `research.md` 3.3, VRGaze, "다운로드 가능 여부 [미확인]" (whether it can be downloaded). **Resolved: yes.** It is a public, ungated HF dataset of 83.15 GB, fetched without an account [confirmed: https://huggingface.co/api/datasets/gazeshift/VRGaze].
- `research.md` 3.3, VRGaze, "라이선스 [미확인]" (license). **Resolved: there is no license.** The only rights text is the consent form, which says the company owns all rights. Commercial use is unclear, redistribution is no, and distribution of trained models is unclear. See License.
- `research.md` 3.3, "210만 장, 68명, off-axis, gaze 라벨" (2.1M images, 68 subjects, off-axis, gaze labels), tagged [논문] (from the paper).
  - 68 subjects, off-axis, and target-based gaze labels match the release [confirmed: metadata CSVs].
  - The image count in the release is 2,488,200, not 2.1M [confirmed: metadata CSVs].
- `research.md` 3.1, "정확한 GT 라벨 수집이 비싸다 … [논문: VRGaze]" (collecting accurate GT labels is expensive). **Partly confirmed.** The paper says annotation is "difficult" and "time-consuming and error-prone" because fixation cannot be guaranteed. It does not say "expensive". See the quotes under Gaze labels.

### Stop conditions

none. Access needs no terms, form, or signature, and the full download is 83.15 GB, under the 100 GB line. The missing license is not a stop condition under `research.md` section 7, but it decides how results can be used. The operator should decide whether to accept a "research evaluation only, no redistribution" use before anyone downloads the full set.

## GazeShift code and weights

### Access

- **Code.** The repo https://github.com/gazeshift3/gazeshift is public, with 14 commits by one Samsung author. The last push was 2026-09-15 [confirmed: `reports/phase0/evidence/vrgaze/github_repo_metadata.txt`]. A shallow clone is at `data/_phase0/vrgaze/repo`.
- **Weights.** There is one checkpoint, linked from the README:
  > [reports/phase0/evidence/vrgaze/github_gazeshift_README.md] Download checkpoint (1.84 [deg] accuracy on VRGaze) from https://drive.google.com/file/d/1U-txJpQUm7YTXd13n2lYXAQ8zkz3iieC/view?usp=drive_link
  - The file is `epoch=10-step=400650.ckpt`. It is public on Google Drive and needs no sign-in. The only interstitial is Drive's virus-scan notice for large files, which is not a terms page:
  > [reports/phase0/evidence/vrgaze/gdrive_checkpoint_page.txt] epoch=10-step=400650.ckpt (355M) is too large for Google to scan for viruses.
  [confirmed: https://drive.google.com/file/d/1U-txJpQUm7YTXd13n2lYXAQ8zkz3iieC/view?usp=drive_link]
  - It was added after a user asked in issue #3 [confirmed: https://github.com/gazeshift3/gazeshift/issues/3]. I downloaded it to `data/_phase0/vrgaze/ckpt/gazeshift_epoch10_step400650.ckpt` (372,419,709 B).
- **Other hosts.** There is no HF model release. HF staff asked for one in issue #1, which is open and unanswered [confirmed: https://huggingface.co/api/models?author=gazeshift returns `[]`]. No checkpoint trained on Columbia or MPIIGaze is released, per issue #4, which is open [confirmed: `reports/phase0/evidence/vrgaze/github_issues.txt`].
- **Who may get them:** anyone.

### Contents

- **Code.** The repo holds PyTorch Lightning training and validation code (`gaze_shift.py`, `models/GazeShift.py`, `models/CrossEncoder.py`, `models/VAE.py`, VRGaze data modules) plus `Train.sh` and `val.sh`. The README says to `pip install -r requirements.txt`, but the repo has no `requirements.txt` [confirmed: root listing in `reports/phase0/evidence/vrgaze/github_repo_metadata.txt`]. `read_ts_labels_df` hard-codes the internal path `/stage/algo-datasets/.../VRGaze/` and ignores `--dataset_path`, so the code needs a patch before it runs [confirmed: `reports/phase0/evidence/vrgaze/github_code_excerpts.txt`].
- **Model.**
  - The gaze encoder has 342K parameters and needs 55 MFLOPs. It takes 1×400×400 input and is built from 6 stride-2 MobileNetV2 blocks with width multiplier 2 [confirmed: https://arxiv.org/abs/2603.07832, Section 5.1 and supplement A.1].
  - Training ran 20 epochs, batch size 30, with AdamW (lr 1e-4, weight decay 0.05), on one RTX A5000 [confirmed: same, A.1]. A 16 GB GPU should be enough to train it [inferred: the A5000 has 24 GB, the model is small, and batch size is 30 at 400×400].
- **Checkpoint.** It is a full Lightning 1.9.5 checkpoint, inspected only through pickle opcodes and never unpickled. Its pickle globals are only torch, collections, and argparse. It contains:
  - `state_dict` with `gaze_encoder`, `eyeid_encoder` (the appearance encoder), `att`, `decoder`, `decoder_2d`, and `vae` modules
  - optimizer states
  - `hyper_parameters`: `input_width` 400, `width_multiplier` 2.0, `gaze_dim` 5

  Source: `reports/phase0/evidence/vrgaze/metadata_and_sample_stats.txt`. `val.sh` passes `--gaze_dim 30`, and supplement Figure 6 shows 12-D embeddings. Which one reproduces 1.84° is untested.

### Gaze labels

- The model outputs an unsupervised gaze embedding, not angles. Getting yaw/pitch needs a regressor fitted on labeled fixation frames, per person (K = 17 to 60 points) or pooled (K = 100 or 200):
  > [reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt] A small set of labeled fixation points is used to fit a linear regressor mapping embeddings to 2D gaze angles.
  [confirmed: https://arxiv.org/abs/2603.07832, Section 4.4]
- The code fits kernel ridge regression (linear kernel) on polynomial features of the embeddings, then evaluates the 3D angular error in the VRGaze label frame (`reports/phase0/evidence/vrgaze/github_code_excerpts.txt`). The sign convention is the dataset's, which is undocumented. See VRGaze → Gaze labels.

### License

- **License name: none for the repo.** GitHub reports no license, and the repo has no LICENSE file:
  > [reports/phase0/evidence/vrgaze/github_repo_metadata.txt] "license":null
  [confirmed: https://github.com/gazeshift3/gazeshift]
- **Two files carry an NVIDIA MIT header:** `gaze_shift.py` (the main training entry point) and `cross_encoder.py`. The other nine source files have no header (`reports/phase0/evidence/vrgaze/github_code_headers.txt`):
  > [reports/phase0/evidence/vrgaze/github_code_headers.txt] # SPDX-FileCopyrightText: Copyright (c) 2022 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
  > [reports/phase0/evidence/vrgaze/github_code_headers.txt] # SPDX-License-Identifier: MIT
  [confirmed: https://github.com/gazeshift3/gazeshift/blob/main/gaze_shift.py]
- **Weights.** No license is attached on Drive, in the README, or in the checkpoint metadata [searched, not found: Drive page, README, checkpoint keys].
- **Link to the original text:** none for the repo or the weights. The MIT text is in the file headers named above.
- **Commercial use: unclear.** The two MIT-headed files allow it under MIT terms. The rest of the code and the checkpoint have no grant [inferred: default copyright].
- **Redistribution: no**, except the two MIT-headed files, which may be redistributed under MIT [inferred: same].
- **Distributing a model trained on the asset: unclear.** The checkpoint was trained on VRGaze, which is itself unlicensed. Fine-tuning from it or using the code adds a second unlicensed dependency [inferred].

### Unverified items from the brief

- `research.md` 3.2 lists GazeShift / VRGaze as a 2026-03 "near-eye off-axis용 비지도 학습 프레임워크와 데이터셋" (an unsupervised learning framework and dataset for off-axis near-eye images). **Confirmed:** submitted 8 Mar 2026, and the method is unsupervised pretraining plus few-shot calibration [confirmed: https://arxiv.org/abs/2603.07832].
- `research.md` 3.3 has no [미확인] item for the GazeShift code or weights. The code's availability and license were checked anyway, as covered above.

### Stop conditions

none. Code and checkpoint are public, 355 MB in total, with no gate. The missing license has the same consequence as for the dataset.

## Phase 5 reference numbers (VRGaze, arXiv 2603.07832 v3)

The metric is mean angular error in degrees on the 7 val subjects, on fixation intervals only. The paper reports no percentiles. "Per-person" means:

> [reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt] (1) Per-person: for each subject in the validation set, K ∈ {17, 30, 40, 50, 60} fixation points are randomly sampled for calibration, and the remaining fixation points are used exclusively for evaluation. Results are averaged over 10 random splits across K values and subjects.

| Source | Setting | Mean error (°) |
| --- | --- | --- |
| Table 3 | Supervised appearance-based (binocular Siamese), per-person | 1.54 |
| Table 3 | Supervised feature-based (pupil + glints), per-person | 3.2 |
| Table 3 | Unsupervised VAE, per-person | 5.30 |
| Table 3 | Cross-Encoder, per-person | 2.15 |
| Table 3 | **GazeShift, per-person** | **1.84** |
| Table 3 | Cross-Encoder / GazeShift, person-agnostic K=100 | 2.83 / 2.73 |
| Table 3 | Cross-Encoder / GazeShift, person-agnostic K=200 | 2.26 / 2.13 |
| Table 5 | Ablation rows 1–4 (shared encoder, then separate encoders, then plus attention, then plus gaze-focused loss) | 2.15 / 2.10 / 2.07 / 1.84 |
| Table 6 | γ = 0.5 / 1.0 / 2.0 / 4.0 | 2.03 / 1.84 / 2.19 / 2.41 |
| Section 5.1 text | GazeShift trained on on-axis OpenEDS2020, tested on VRGaze val, per-person | 5.2 |
| Supplement A.1.2 | Supervised appearance model, without / with calibration-aware loss | 1.64 / 1.54 |

[confirmed: https://arxiv.org/abs/2603.07832, Tables 3, 5, and 6, Section 5.1, supplement A.1.2; the numbers can be checked in `reports/phase0/evidence/vrgaze/arxiv_2603.07832v3.txt`]

Every number here uses per-subject or pooled calibration with labeled VRGaze points. The paper reports no calibration-free VRGaze number. `research.md` section 5 keeps calibrated results separate, so these numbers belong only next to our calibrated condition. For percentile metrics, run the released checkpoint through our harness.

## Open questions

- **License for VRGaze, the code, and the checkpoint.** It cannot be settled from public material. Only a statement from the authors settles it: a license file or a reply to an issue. Asking is a message to someone outside the run, so the operator decides whether to do it. The corresponding author's address is in the paper.
- **Yaw/pitch sign convention.** My inference (yaw+ right, pitch+ up) rests on one frame's anatomy, on `_L` meaning the left eye, and on the camera image not being mirrored. Plot pupil position against labels per subject for several subjects and check eye anatomy in frames at ±20° yaw. An answer to GitHub issue #2 would also settle it.
- **2.1M (paper) against 2,488,200 (release) images.** A full listing of all 68 tarballs would show whether every metadata row has a file. That means about 83 GB of reads, so it was not done. Otherwise the authors would have to explain the paper's count.
- **The (0, 0) labels at the start of every session** (33,107 pairs). They may be a pre-trial placeholder or a real center target. Settle this by looking at whether the pupil moves during those frames.
- **Static-points CSVs.** They use the `_fliped` spelling, and the train file lists 3 subjects that are not released while missing 4 that are. Whether the authors' own evaluation used these files as-is is unknown.
- **Off-axis angle, camera intrinsics, and LED layout** are not published. They would matter if Phase 2 tried to render VRGaze-like synthetic images. Only the authors could supply them.
- **Which `gaze_dim` setting reproduces 1.84° with the released checkpoint:** 5 in the checkpoint, 30 in `val.sh`, 12 in Figure 6. Running `val.sh` once on the val split would settle it. That needs the 7 val tarballs (8.9 GB) and is only worth doing after the license decision.
