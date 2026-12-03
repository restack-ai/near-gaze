# Phase 0 slice: aria-et-model

Slice owner: aria-et-model worker. Date: 2026-12-02.
Large files: `data/_phase0/aria-et-model/` (repository clone, paper PDFs, helper scripts). Evidence: `reports/phase0/evidence/aria-et-model/`.
Scope: the public Project Aria eye-tracking (ET) model, and the ET training data that Meta papers describe. The Aria open datasets (AEA, ADT, Gen 2 Pilot, and others) belong to another slice and are only named here.

## Erratum (coordinator, 2026-12-02)

This report says in three places that the "1,200+ individuals, about 2M frames" figure has no Meta source: the Summary row, the bullet under "Unverified items from the brief", and Open question 4. That statement is wrong. The Gen 1 `projectaria_tools` docs state the figure. The `aria-datasets` worker found the page, and the coordinator read the line at the live URL. [confirmed: https://raw.githubusercontent.com/facebookresearch/projectaria_tools/gen1_legacy/website/docs/open_models/eye_tracking.mdx]

> [reports/phase0/evidence/aria-datasets/gen1_open_models_eye_tracking.mdx.txt] This Pytorch model, trained on data from over ~1200 individuals and ~2M frames, produces outputs that use the

Two Meta sources now disagree. The docs say about 1,200 individuals and 2M frames. The Mansour et al. paper says 1,500 participants. Neither figure changes a decision, because the training data is not public.

## Summary

| asset | obtainable now | size | subjects | gaze label type | commercial use | stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| Public Aria gaze model `facebookresearch/projectaria_eyetracking`, checkpoint `social_eyes_uncertainty_v1` | yes (public GitHub, no gate) | 11,333,579-byte `weights.pth` (1,402,182 parameters); whole repo about 11 MB | trained on Meta-internal data from 1,500 participants (Meta paper); the "1,200+ / 2M frames" figure has no Meta source | output: one combined (cyclopean) yaw and pitch in radians in CPF, plus 3rd and 97th percentile bounds; trained on target-based labels | yes (Apache-2.0 covers code and weights) | none |
| Aria ET training data (the ">2,100 identities, 6.11M frames" set) | no | not public; papers give 6.11M frames | 1,500 (2025 paper) up to 2,222 (2026 paper) | target-based: phone fiducial target tracked by the glasses' RGB camera during a VOR head-motion protocol | no (no license, no access) | none (nothing public to download, so no terms or size gate applies) |

Facts that change the project plan:

1. The training data is Meta-internal. No paper gives a citation or URL for it, and none of the places searched holds it. Phase 1 cannot build a "real target label" upper bound from it.
2. The public model is not a standard ResNet-18. It is a slim bottleneck ResNet with 1.40M parameters (a standard ResNet-18 has 11.7M), and it reads both eyes from one Aria Gen 1 `camera-et` frame. It does not fit Gen 2 recordings as written.
3. The repository has inference code only. It has no training code, no loss, and no data loader for training. The checkpoint stores its own training config, so the recipe can be read from it.
4. Aria's MPS docs say the gaze in the open datasets came from "the older model". The public checkpoint has the same output fields as that older model. If they are the same network, the open-dataset gaze values are this model's outputs, and training on them distills this model. Phase 1 can test this cheaply.

## Public Aria gaze model (facebookresearch/projectaria_eyetracking)

### Access

- The guess in `research.md` is right. The repository is https://github.com/facebookresearch/projectaria_eyetracking. Its description is "Project Aria Social Eye Tracking Model". It was created on 2024-05-01 and last pushed on 2026-11-06 at commit `0064a4d21cb51dc853d4392868ef5b5d4660b985`. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]
- The Meta paper that describes the model links this repository. [confirmed: https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11052289]

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] We have now open sourced this model to advance eye tracking algorithmic development and research

- The weight file sits in the repository at `projectaria_eyetracking/inference/model/pretrained_weights/social_eyes_uncertainty_v1/weights.pth`. It is 11,333,579 bytes, a plain git blob (no Git LFS), with sha256 `0b6d280aad6adc42a873b58e0a9af78bf56bce64cbad324ec41d0214a66e9beb`. It has not changed since the initial commit on 2024-05-01. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking/tree/0064a4d21cb51dc853d4392868ef5b5d4660b985]

> [reports/phase0/evidence/aria-et-model/repo_history_and_weights.txt] weights.pth 11333579 c716801f6947f478a8d2adf76c472d9b498105a9

- Direct download, no account or terms step: https://github.com/facebookresearch/projectaria_eyetracking/raw/main/projectaria_eyetracking/inference/model/pretrained_weights/social_eyes_uncertainty_v1/weights.pth [confirmed: same URL, answered 200]. The repo is not on PyPI (`projectaria_eyetracking` returns 404) and not on the `projectaria` Hugging Face org. [confirmed: https://huggingface.co/api/models?author=projectaria]
- Local copy: `data/_phase0/aria-et-model/repo/` (shallow clone).
- About half of the file is SGD momentum buffers. The checkpoint holds the keys `opt`, `model`, `optimizer`, `epoch`, `train_len`, `val_len`. The fp32 weights alone are about 5.6 MB. [inferred: 1,402,182 parameters x 4 bytes; key list in evidence `checkpoint_training_config.txt`]
- Who may get it: anyone. The code needs Python 3.10 or newer, torch 2.6 or newer, `projectaria_tools`, and `rerun-sdk` (from `setup.py`). [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]

### Contents

Architecture and size:

- The config calls the network `resnet-18`, but it is a custom stack of bottleneck blocks. The stem is a 7x7, stride-2 conv with 64 channels plus a max-pool. The four stages have 1, 2, 1, and 2 bottleneck blocks (expansion 4) with widths 32, 64, 128, and 128. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]

> [reports/phase0/evidence/aria-et-model/repo_model_archs.py.txt] "stages": [[32, 1, 1], [64, 2, 2], [128, 1, 2], [128, 2, 2]],

- Parameter count: 1,402,182 learnable parameters (backbone 1,396,032, head 6,150). I rebuilt the network from the repo code without importing it and loaded the weights with `strict=True`. Every key matched. For comparison, torchvision ResNet-18 has 11,689,512. Compute is 1.244 GMAC per frame pair at 240x320. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking/raw/main/projectaria_eyetracking/inference/model/pretrained_weights/social_eyes_uncertainty_v1/weights.pth, loaded locally; script in `data/_phase0/aria-et-model/scripts/reimpl_forward.py`]

> [reports/phase0/evidence/aria-et-model/model_reimpl_forward_check.txt] learnable params: 1402182

- Correction to `research.md` and to arXiv 2502.05554: "ResNet-18" is the config label, not a standard ResNet-18. The Meta paper describes "a CNN with residual blocks". [confirmed: https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11052289]

Input:

- Input is one Aria Gen 1 `camera-et` frame (VRS stream `211-1`), which holds both eyes side by side. The demo reads stream `211-1`. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]

> [reports/phase0/evidence/aria-et-model/repo_model_inference_demo.py.txt] eye_stream_id = StreamId("211-1")

> [reports/phase0/evidence/aria-et-model/projectaria_tools_StreamIdLabelMapper.cpp.txt] {vrs::StreamId::fromNumericName("211-1"), "camera-et"},

- Split and flip: the code cuts the frame into a left and a right half of width w/2. The left half becomes channel 0 unflipped. The right half becomes channel 1, flipped horizontally, so both eyes share one orientation. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]

> [reports/phase0/evidence/aria-et-model/repo_data.py.txt] pred_image[0, 0, :, :] = resize_and_normalize(et_image[:, : w // 2], size, False)

> [reports/phase0/evidence/aria-et-model/repo_data.py.txt] pred_image[0, 1, :, :] = resize_and_normalize(et_image[:, w // 2 :], size, True)

> [reports/phase0/evidence/aria-et-model/repo_data.py.txt] normalized_image = torch.fliplr(normalized_image)

- Normalization: per-eye min-max to the range [-0.5, 0.5]. There is no mean or std normalization and no crop. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]

> [reports/phase0/evidence/aria-et-model/repo_data.py.txt] normalized_image = (image - torch.min(image)) / ( torch.max(image) - torch.min(image) ) - 0.5

- Resolution: each half is resized to (H, W) = (240, 320). At the default Gen 1 ET setting of 320x240 per eye, the resize does nothing. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking; per-eye size confirmed: https://facebookresearch.github.io/projectaria_tools/docs/tech_spec/hardware_spec]

> [reports/phase0/evidence/aria-et-model/repo_config.yaml.txt] RESIZED_IMAGE_SHAPE: [240, 320]

> [reports/phase0/evidence/aria-et-model/aria_docs_hardware_spec.txt] ET (x2)64480.2640x480320x2409010global

- The training config in the checkpoint says `[320, 240]`, the reverse order of the inference config. This is most likely a (W, H) versus (H, W) convention, since both describe a 320-wide, 240-high eye image. [inferred: both orders fit a 320x240 eye image; not tested on real frames]

> [reports/phase0/evidence/aria-et-model/checkpoint_training_config.txt] RESIZED_IMAGE_SHAPE: [320, 240]

- How the two eyes combine: the backbone stacks the two eye channels into the batch (N x 2 x H x W becomes 2N x 1 x H x W), so both eyes run through the same weights. Each eye ends as a 512 x 8 x 10 feature map. The head average-pools each eye to 512 values, joins the two eyes along channels (1,024), and feeds three linear layers of size 1024 to 2. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]

> [reports/phase0/evidence/aria-et-model/repo_backbone.py.txt] self.split_concat = SplitAndConcat(split_dim=1, concat_dim=0, chunk=2)

> [reports/phase0/evidence/aria-et-model/repo_head.py.txt] # dimension: 2N x C x H x W -> N x 2C x H x W

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] Our model accepts pairs of left and right eye images as input.

- Which half of the `camera-et` frame shows the wearer's left eye is still open. [searched, not found: repo code and README, projectaria_tools `StreamIdLabelMapper.cpp`, `DeviceCalibration.cpp`, `AriaCalibRescaleAndCrop.cpp`, Aria hardware-spec page, one web search]
- Gen 1 only. On Gen 2, stream `211-1` is `camera-et-left` alone, and the Gen 2 ET cameras are 400x400 (downsampled to 200x200). The demo would feed one eye's image and cut it in half. [inferred from the two confirmed facts below]

> [reports/phase0/evidence/aria-et-model/projectaria_tools_StreamIdLabelMapper.cpp.txt] {vrs::StreamId::fromNumericName("211-1"), "camera-et-left"},

> [reports/phase0/evidence/aria-et-model/projectaria_tools_AriaCalibRescaleAndCrop.cpp.txt] .originalResolution = Eigen::Vector2i{400, 400},

- Camera setup the model expects: Aria Gen 1 has two global-shutter mono ET cameras, one per eye, with diffused IR illumination, 80° DFOV, and an off-axis temple position. [confirmed: https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11052289; off-axis: https://arxiv.org/abs/2503.16742 sec. 4.3]

> [reports/phase0/evidence/aria-et-model/arxiv_2503.16742.txt] The Aria camera is positioned well off-axis, to the side

- Subject IDs and session IDs: not applicable to the model. The training data is internal (see the next section).

Output:

- Output is one combined gaze direction, `main` = (yaw, pitch), plus `lower` and `upper` (yaw, pitch) bounds. It is not per eye. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]

> [reports/phase0/evidence/aria-et-model/repo_infer.py.txt] head_out_channel = 2

> [reports/phase0/evidence/aria-et-model/repo_head.py.txt] return {"main": x_main, "lower": x_lower, "upper": x_upper}

- Units: radians, in CPF. The `STATS` post-process is the identity (mA = 0, sA = 1). [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]

> [reports/phase0/evidence/aria-et-model/repo_model_inference_demo.py.txt] "yaw_rads_cpf",

- Uncertainty: the bounds are quantile heads trained with pinball loss at the 3rd and 97th percentiles. [confirmed: https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11052289; percentiles from the checkpoint config]

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] These outputs represent the upper and lower prediction interval bounds for each yaw and pitch.

> [reports/phase0/evidence/aria-et-model/checkpoint_training_config.txt] low_percentile: 0.03

> [reports/phase0/evidence/aria-et-model/checkpoint_training_config.txt] up_percentile: 0.97

- arXiv 2503.16742 sec. 3.4 says the model "outputs an estimated 3D gaze vector". The code outputs yaw and pitch, and the config has `xyz_output: false`. [confirmed: https://arxiv.org/abs/2503.16742 and the checkpoint config]

> [reports/phase0/evidence/aria-et-model/checkpoint_training_config.txt] SOCIAL_EYE: {"coord_conv": false, "normalize": true, "use_visual_axis": true, "xyz_output": false}

Training recipe stored in the checkpoint. The repo has no training code, so this config is the only public record of the recipe. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking/raw/main/projectaria_eyetracking/inference/model/pretrained_weights/social_eyes_uncertainty_v1/weights.pth]

- Loss `SmoothL1OutlierRejectionLoss` (β = 0.1, θ = 0.1, k = 0.1). Loss weights: main 2, lower 0.5, upper 0.5.
- SGD, lr 0.05, momentum 0.95, weight decay 5e-5, 100 epochs, batch 128.
- Augmentation: rotation 10, gain [0.8, 2.0], gamma [0.8, 1.2], no random crop. Eye-closed frames filtered out.
- Training set named `skymobile`, stored in Meta-internal storage.

> [reports/phase0/evidence/aria-et-model/checkpoint_training_config.txt] OPTIM: {"TYPE": "sgd", "LR": 0.05, "LR_MIN_MUL": 0.01, "WEIGHT_DECAY": 5e-05, "MOMENTUM": 0.95, "PRECISION": 32}

> [reports/phase0/evidence/aria-et-model/checkpoint_training_config.txt] TRAIN_DATASETS: {"skymobile": {"filter_eye_closed": true, "slim_dataset": true, "type": "SocialEye"}}

- arXiv 2503.16742 sec. 3.4 trains the same network from scratch with "default hyperparameters provided by Project Aria: 50 epochs, batch size = 64", using Adam at lr 5e-4. That does not match the shipped checkpoint, and those authors must have had code that is not public. [inferred: the repo has no training code; see `repo_history_and_weights.txt`]

> [reports/phase0/evidence/aria-et-model/arxiv_2503.16742.txt] We use the default hyperparameters provided by Project Aria: 50 epochs, batch size = 64

### Gaze labels

The model emits predictions, not labels. Its training labels were target-based (see the training-data section). This section covers the output frame.

- Frame: the Central Pupil Frame (CPF), the midpoint between the two eye boxes. X points left, Y points up, and Z points forward, from the wearer's view. [confirmed: https://facebookresearch.github.io/projectaria_tools/docs/data_formats/coordinate_convention/3d_coordinate_frame_convention]

> [reports/phase0/evidence/aria-et-model/aria_docs_3d_coordinate_frame_convention.txt] CPF's X-axis points left, Y-axis points up and the Z-axis points forward, from the person's perspective.

- Angle definitions are yaw = arctan(x/z) and pitch = arctan(y/z). [confirmed: https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11052289 sec. VI]

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] yaw = arctan(x/z) pitch = arctan(y/z)

- Signs: positive yaw means gaze toward the wearer's left, and positive pitch means gaze up. Both are 0 when looking straight ahead along +Z. [inferred: from the two definitions above]
- Visual axis: the training config sets `use_visual_axis: true`, so targets are rays from CPF toward the fixated point, not optical axes. [confirmed: checkpoint config, quoted above]
- Conversion to a 3D vector in CPF: d_cpf = normalize(tan(yaw), tan(pitch), 1). The point at depth D is D * d_cpf. [confirmed: https://github.com/facebookresearch/projectaria_tools/blob/8844a860abf07965edb878a007b7745282485f3a/core/mps/EyeGaze.h]

> [reports/phase0/evidence/aria-et-model/projectaria_tools_EyeGaze.h.txt] float x = std::tan(yawRads) * z;

> [reports/phase0/evidence/aria-et-model/projectaria_tools_EyeGaze.h.txt] float y = std::tan(pitchRads) * z;

- Conversion to the device frame: the demo takes `T_device_CPF` from the device calibration, puts the gaze point at 1 m in CPF, and applies the transform. The device frame is the left SLAM camera frame (X down, Y left, Z forward, as the demo comment says). [confirmed: https://github.com/facebookresearch/projectaria_eyetracking; device frame: https://facebookresearch.github.io/projectaria_tools/docs/data_formats/coordinate_convention/3d_coordinate_frame_convention]

> [reports/phase0/evidence/aria-et-model/repo_model_inference_demo.py.txt] T_device_CPF = device_calibration.get_transform_device_cpf()

> [reports/phase0/evidence/aria-et-model/repo_model_inference_demo.py.txt] vectors=[T_device_CPF @ gaze_vector_in_cpf],

> [reports/phase0/evidence/aria-et-model/repo_model_inference_demo.py.txt] # Aria coordinate system sets X down, Z in front, Y Left

> [reports/phase0/evidence/aria-et-model/aria_docs_3d_coordinate_frame_convention.txt] The device frame is by-default the local frame of the left Mono Scene (SLAM) camera.

- Caveat for our code: the demo applies the full SE(3) (rotation and translation) to a point, then draws it as a vector from the CPF origin. The drawn arrow therefore carries an extra offset. A direction should be rotated only: d_device = R_device_CPF · d_cpf. Our unit-tested conversion should do that. [inferred: from the demo code above]
- Relation to MPS: the output fields (`yaw_rads_cpf`, `pitch_rads_cpf`, low and high bounds) match the "Pre March 2024 Model" columns of MPS `general_eye_gaze.csv`. The docs say all open-dataset gaze came from the older model. [confirmed: https://facebookresearch.github.io/projectaria_tools/docs/data_formats/mps/mps_eye_gaze] Whether the older MPS model and this checkpoint are the same network is [inferred: likely, same schema and uncertainty outputs; not tested].

> [reports/phase0/evidence/aria-et-model/aria_docs_mps_eye_gaze.txt] At this time, all Open Dataset Eye Gaze data was computed using the older model.

### License

- License name: Apache License 2.0, for both code and weights. Original text: https://github.com/facebookresearch/projectaria_eyetracking/blob/main/LICENSE (standard text at https://www.apache.org/licenses/LICENSE-2.0). [confirmed: both URLs]
- Weights: the README names the model under Apache-2.0. `setup.py` declares `Apache-2.0` and ships the `.pth` as package data. There is no separate model license, model card, or use policy. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]

> [reports/phase0/evidence/aria-et-model/repo_README.md.txt] The model is licensed under the [Apache 2.0 license](LICENSE).

> [reports/phase0/evidence/aria-et-model/repo_setup.py.txt] license="Apache-2.0",

> [reports/phase0/evidence/aria-et-model/repo_setup.py.txt] "inference/model/pretrained_weights/social_eyes_uncertainty_v1/*.pth",

- Code: every source file carries the Apache-2.0 header. [confirmed: https://github.com/facebookresearch/projectaria_eyetracking]

> [reports/phase0/evidence/aria-et-model/repo_data.py.txt] # Licensed under the Apache License, Version 2.0 (the "License");

- License clauses that decide the three answers:

> [reports/phase0/evidence/aria-et-model/repo_LICENSE.txt] each Contributor hereby grants to You a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce, prepare Derivative Works of, publicly display, publicly perform, sublicense, and distribute the Work and such Derivative Works in Source or Object form.

> [reports/phase0/evidence/aria-et-model/repo_LICENSE.txt] You may reproduce and distribute copies of the Work or Derivative Works thereof in any medium, with or without modifications, and in Source or Object form, provided that You meet the following conditions:

> [reports/phase0/evidence/aria-et-model/repo_LICENSE.txt] This License does not grant permission to use the trade names, trademarks, service marks, or product names of the Licensor

- Commercial use: yes. Apache-2.0 has no field-of-use limit.
- Redistribution: yes. Keep the license text, mark changed files, and keep any notices. The repo has no NOTICE file. Do not use Meta or Project Aria marks.
- Distributing a model trained on or derived from it: yes. Fine-tuned or distilled weights are Derivative Works under the same conditions.
- Dependencies: `projectaria_tools` is also Apache-2.0. [confirmed: https://github.com/facebookresearch/projectaria_tools] `rerun-sdk` is needed only for the demo viewer [not searched for its license].
- The recordings we would run the model on carry their own dataset licenses. That belongs to the Aria-datasets slice.

### Unverified items from the brief

- "저장소 위치 [미확인, `facebookresearch/projectaria_eyetracking`으로 추정]": confirmed. It is the public Meta repository linked from the Meta paper (sec. III.A of the IEEE Access paper).
- "입력 전처리와 좌표계" (marked as something to check): settled above. Input is a Gen 1 `camera-et` frame split into two 240x320 halves, right half flipped, per-eye min-max to [-0.5, 0.5]. Output is combined CPF yaw and pitch in radians with 3% and 97% bounds. Positive yaw is to the wearer's left and positive pitch is up.
- "ResNet-18" (row text): corrected. The label is nominal. The network is a 1.40M-parameter bottleneck ResNet, not the 11.7M standard ResNet-18.
- "Apache 2.0": confirmed for code and weights.
- "1,200명 이상·약 200만 프레임으로 학습": not supported by any Meta source found. The figure comes from arXiv 2502.05554 sec. III.A, a non-Meta paper that gives no source for it. Meta's own paper says the model came from a 1,500-participant calibration study, with a 500-participant, 1-million-image validation set (details in the next section). [searched, not found: repo README at both README versions, IEEE Access paper, Aria MPS eye-gaze docs, web search]

> [reports/phase0/evidence/aria-et-model/arxiv_2502.05554.txt] Trained on a substantial dataset comprising over 1,200 individuals and approximately 2 million frames, this model delivers accurate gaze estimations.

### Stop conditions

none. The weights and code are public on GitHub with no agreement step, the file is 11 MB, and I downloaded them inside the 2 GB budget.

## Aria eye-tracking training data (internal Meta crowd-sourced calibration set)

### Access

- No public download exists. This is the most important result of the slice. [searched, not found: see the list below and evidence `search_log_training_data.txt`]
- Places I looked:
  - arXiv 2503.16742 sec. 4.1.2, the source of "open-source dataset ... over 2100 identities ... 6.11 million frames". The sentence carries no citation and no link in either the PDF or the arXiv HTML. [confirmed: https://arxiv.org/html/2503.16742v1]
  - The Aria references near it in that paper: [7], the Aria device paper (arXiv 2308.13561), announces no ET dataset; its sec. 4.4 only describes MPS gaze output. [confirmed: https://arxiv.org/abs/2308.13561] [36] is "Project aria tools".
  - DistillGaze (arXiv 2604.02509) sec. 4.1 cites only [29], Mansour et al., IEEE Access 2025 (DOI 10.1109/ACCESS.2025.3583623). That paper open-sources the model, not the data, and says the work took place with employees. [confirmed: https://arxiv.org/abs/2604.02509 and https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11052289]
  - GazePrior (arXiv 2605.22359) app. A.2.1 uses "a dataset of annotated Aria data" with no link. [confirmed: https://arxiv.org/abs/2605.22359]
  - The Project Aria open-dataset list: Gen 2 Pilot, HOT3D, Nymeria, ADT, ASE, AEA, AEO, DTC, Reading Recognition in the Wild. None is an ET calibration or ET training set. [confirmed: https://www.projectaria.com/resources/]
  - Hugging Face `projectaria` org (6 datasets, none of them ET) and full-text dataset search for five ET-related queries (0 hits). [confirmed: https://huggingface.co/api/datasets?author=projectaria]
  - GitHub `facebookresearch` repositories matching eye, gaze, aria, and eyetracking: no ET training data repository.
  - Five web searches (listed in the evidence log).
- The public checkpoint's own config points at Meta-internal storage (`manifold://frl_eyetracking/...`) and an internal dataset name `skymobile`. [confirmed: checkpoint config in evidence `checkpoint_training_config.txt`]
- Reading of "open-source" in 2503.16742: the authors are Meta staff (except the first author, from Toronto), and the data they used is the internal set that the IEEE Access paper and DistillGaze describe. "Open-source" most likely refers to the open-source Project Aria platform and model, not a data release. [inferred: no release exists, and every other Meta paper treats the set as internal]
- What is public instead: the Aria open datasets that ship raw ET camera streams with MPS gaze. That gaze is model output, not target labels. Those datasets belong to the other slice. Separately, Meta publishes `facebookresearch/OpenSFEDS`, a synthetic near-eye gaze set of about 2M images. It is not Aria, and I did not check it (see Open questions). [confirmed: https://github.com/facebookresearch/OpenSFEDS exists; contents not searched]
- Who may get the data: Meta-internal only.

### Contents

None of this is downloadable. These are the papers' own numbers.

| source | subjects | frames or recordings | where in the paper |
| --- | --- | --- | --- |
| Mansour et al., IEEE Access 13 (2025), DOI 10.1109/ACCESS.2025.3583623, https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11052289 | 1,500 participants, some recorded more than once; validation 500 participants; training-size study up to 1,000 users | validation about 1M images; about 1,200 frames per 60 s calibration | Abstract; sec. III.B; sec. V; sec. VI; sec. VIII |
| Lin et al., https://arxiv.org/abs/2503.16742 | "over 2100 identities"; Table 1: Big Aria 1,550, Small Aria 155, Aria Test 388 (2,093 in total) | 6.11M frames; Table 1: 4.11M + 0.46M + 1.11M = 5.68M | sec. 4.1.2, Table 1 |
| Jiang et al. (DistillGaze), https://arxiv.org/abs/2604.02509 | 2,222 participants (train 1,825, val 397) | 6,299 recordings, about 60 s each at 20 fps | sec. 4.1 |
| Dumery et al. (GazePrior), https://arxiv.org/abs/2605.22359 | "several hundred identities" (eval subset) | over 100,000 samples | app. A.2.1 |
| Wu et al. (not Meta), https://arxiv.org/abs/2502.05554 | "over 1,200 individuals" | "approximately 2 million frames" | sec. III.A, no source given |

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] The eye tracking model that we describe and open source here was created with a large study of 1500 participants performing eye tracking calibration.

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] To date, we have collected and processed data from 1500 participants, some of whom have gone through the collection process multiple times.

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] The validation set is composed of 500 study participants, for a collective 1 million eye tracking images.

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] The calibration typically lasts around 60 seconds, resulting in about 1200 frames per collection.

> [reports/phase0/evidence/aria-et-model/arxiv_2503.16742.txt] We leverage the open-source dataset from Project Aria, which includes ET camera images from over 2100 identities with 6.11 million frames.

> [reports/phase0/evidence/aria-et-model/arxiv_2503.16742.txt] Big Aria 1550 4.11

> [reports/phase0/evidence/aria-et-model/arxiv_2604.02509.txt] our real dataset comprises 6,299 recordings from 2,222 crowdsourced participants, partitioned into training and validation splits of 1,825 and 397 participants, respectively.

> [reports/phase0/evidence/aria-et-model/arxiv_2605.22359.txt] For evaluation, we use a dataset of annotated Aria data with over 100,000 samples spanning several hundred identities.

- Check of the `research.md` numbers: "2,100+ subjects, 6.11M frames, 3D gaze labels" is quoted correctly from arXiv 2503.16742 sec. 4.1.2. Its own Table 1 adds up to 2,093 identities and 5.68M frames. The 2,222-participant figure (DistillGaze) is a later count of what is probably the same growing collection. [inferred: same protocol, same 20 fps and about 60 s recordings, overlapping authors]
- Resolution: ET cameras capture 640x480, and the papers downsample to 320x240. [confirmed: https://arxiv.org/abs/2604.02509 sec. 4.1]

> [reports/phase0/evidence/aria-et-model/arxiv_2604.02509.txt] Each eye camera captures at 640×480 resolution, which we downsample to 320×240 following [29].

- Camera setup: Aria Gen 1, two global-shutter mono cameras (one per eye), diffused IR illumination, off-axis temple position. [confirmed: https://arxiv.org/abs/2604.02509 sec. 4.1]

> [reports/phase0/evidence/aria-et-model/arxiv_2604.02509.txt] Input images are captured by two global-shutter monochrome cameras under diffused infrared illumination.

- Subject and session IDs: they exist internally, because the papers split by participant. Nothing is released. [confirmed: https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11052289 sec. VI]

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] For ML model training and evaluation we split the training and test sets across participants, such that each participant only appears in one set

### Gaze labels

- Target-based, not model output. A phone companion app shows a fiducial marker. The glasses' RGB camera tracks it, which gives a 3D gaze point in the device frame. The wearer keeps looking at the marker while making guided slow head rotations (a vestibulo-ocular reflex, or VOR, protocol). [confirmed: https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11052289 sec. IV to VI]

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] We process the RGB frames to estimate the 3D pose of the fiducial marker relative to the glasses. By doing so, we now have an estimate of the participant’s 3D gaze point in the device’s coordinate system.

- Frame and signs: the 3D target becomes a CPF ray, yaw = arctan(x/z) and pitch = arctan(y/z), with CPF X left, Y up, Z forward (quotes in the model section). DistillGaze instead builds per-eye rays from the same 3D targets, using eye origins at a nominal 63.5 mm IPD. [confirmed: https://arxiv.org/abs/2604.02509 sec. 4.1]

> [reports/phase0/evidence/aria-et-model/arxiv_2604.02509.txt] The dataset provides aligned 3D gaze targets. We compute gaze rays using a fixed origin derived from a nominal interpupillary distance of 63.5 mm.

- Label noise: the collection was unsupervised and crowd-sourced. The paper names blinks and protocol non-compliance as outlier sources. [confirmed: https://ieeexplore.ieee.org/stamp/stamp.jsp?arnumber=11052289 sec. VII]

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] non-compliance with the protocol

### License

- License name: none published. There is no license text, no terms page, and no request form. [searched, not found: the places listed under Access]
- The clauses that support "no" are the source's own statements that this is internal data:

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] As this work to enable eye tracking took place with employees, all provided consent for research participation through taking part in mandatory training for device use.

> [reports/phase0/evidence/aria-et-model/ieee_access_2025_mansour.txt] We are unable to share demographic information due to company policy.

- Commercial use: no. There is no access and no license.
- Redistribution: no.
- Distributing a model trained on it: no for us, since we cannot train on it. Meta's own model trained on it is the public model above, released under Apache-2.0.

### Unverified items from the brief

- "이 전체가 외부에서 실제로 받을 수 있는지 [미확인]": no. The full set is not public, and no smaller target-labeled subset is public either. The only public Aria ET images with gaze are the open datasets' raw ET streams with MPS gaze, which is model output. That is covered by the Aria-datasets slice.
- "오픈소스, 2,100명 이상, 611만 프레임, 3D gaze 라벨": the paper does say this (arXiv 2503.16742 sec. 4.1.2). The "open-source" part is not borne out by any release, and Table 1 in the same paper adds up to 2,093 identities and 5.68M frames.

### Stop conditions

none. There is nothing to download, so neither a terms gate nor a size gate applies. Note for the lead: `research.md` section 7, third bullet ("Aria data cannot be obtained, or its gaze labels are unusable"), may still trigger. That depends on the Aria-datasets slice confirming that public Aria gaze is MPS model output only.

## Open questions

1. Which half of the Gen 1 `camera-et` frame is the wearer's left eye? To settle it, load the public Gen 1 sample (https://github.com/facebookresearch/projectaria_tools/raw/main/data/gen1/mps_sample/sample.vrs, used by the repo's CI) with `projectaria_tools`. Then project a 3D point through `camera-et-left` calibration, or look at where the nose side falls in each half. Needs `projectaria_tools` in a separate environment.
2. Is the public checkpoint the "older model" behind open-dataset MPS gaze? To settle it, run the public model on one AEA or sample recording and compare frame by frame with the shipped `general_eye_gaze.csv`. If they match to float precision, open-dataset gaze is this model's output.
3. Inference config `[240, 320]` versus training config `[320, 240]`: the same comparison as question 2 would show whether either orientation is wrong.
4. Where does "1,200+ individuals, about 2M frames" (arXiv 2502.05554) come from? I found no Meta source. Only the authors of 2502.05554 or Meta could settle it. It does not change any decision.
5. Would Meta share the internal calibration set under a research agreement? Only a request to the Project Aria team would settle this, and that is a message outside this run, so I did not send it.
6. Do any open Aria datasets include in-session calibration segments with target ground truth? The MPS `personalized_eye_gaze.csv` only exists for such recordings. If any do, those segments are the only public target-labeled Aria ET data. Hand to the Aria-datasets slice.
7. Is `facebookresearch/OpenSFEDS` (Meta, synthetic near-eye gaze, about 2M images) useful? Its license and camera setup are unchecked. It is a possible Phase 2 synthetic source that `research.md` does not list. [not searched]
