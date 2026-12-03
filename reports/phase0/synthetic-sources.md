# Phase 0 slice: synthetic-sources (public synthetic near-eye images with gaze labels)

Checked on 2026-12-02. No form was submitted, no email was sent, no terms were accepted, nothing was bought, and no dataset was downloaded. From the RIT-Eyes zips we read only the zip directories and 52 sample files (about 35 MB) with HTTP range requests. Evidence copies are in `reports/phase0/evidence/synthetic-sources/`. Repository clones, zip listings, samples and raw pages are in `data/_phase0/synthetic-sources/` (568 MB).

## Summary

| asset | obtainable now | size | subjects | gaze label type | commercial use | stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| OpenSFEDS (Meta / U. Barcelona, ETRA 2023) | by application (email the authors) | not stated; about 70-140 GB inferred for 2.25M JPEG pairs | 60 synthetic identities (48 train / 12 test) | rendered ground truth (Static: uniform grid; Temporal: replayed real GazeBase traces) | yes on the stated GPL-3.0; the UnityEyes upstream has no published terms | STOP: terms |
| RIT-Eyes pre-rendered sets (S-NVGaze, S-OpenEDS, S-General, S-Natural) | yes (plain HTTP, no agreement) | 77.6 GB as 4 zips (13.1-32.8 GB each); 604 GB unpacked | 24 synthetic heads (folders 1-24) | rendered ground truth (eye rotation az/el) | unclear: no license published, so research use only | none |
| RIT-Eyes rendering pipeline (code, Blender scenes, heads) | no: no official code; two unlicensed partial copies; scene files and heads not public | n/a | 24 heads, bought from 3D Scan Store | renderer | no, as released | STOP: terms (head purchase, plus permission for the code) |
| Swirski eyemodel (EyeRender, ETRA 2014) | yes (GitHub) | 8 MB repository | 1 head (CC0), 2 iris textures | renderer; exact gaze from the eye target point | yes (MIT code, CC0 head) | none |
| UnityEyes (Cambridge, ETRA 2016) | yes (direct zip, 229 MB) | tool | procedural (20 skin and 5 iris textures, per the OpenSFEDS thesis) | renderer; camera-space optical axis | unclear: no license published | none |
| Temporal RIT-Eyes (sGiW, sOpenEDS2; TVCG 2022) | no (no download found) | unknown | unknown | segmentation maps; gaze not checked | unclear | none (not found) |
| NVGaze synthetic | after terms (see `reports/phase0/nvgaze.md`) | about 2 TB inferred | 10 heads | rendered ground truth | no | STOP: terms, STOP: size |
| DistillGaze, GazePrior, Lin et al. 2025 synthetic sets | no (not released) | n/a | n/a | n/a | n/a | none |

Findings that change the plan:

- **Phase 2 can start today, but only research-only.** The RIT-Eyes sets are the only labeled synthetic near-eye images that download with no gate. They give 24 heads, 640x480 grey IR-like renders, a per-frame gaze label (azimuth and elevation within ±30°), and segmentation masks. The four zips total 77.6 GB, which fits the 517 GB free on `/data`. Unpacked they need 604 GB, so the loader should read them straight from the zips. No license is published anywhere, so any result that depends on them must carry a research-only mark (`research.md` section 2).
- **No RIT-Eyes set matches the Aria eye-camera layout.** S-NVGaze is frontal (on-axis). S-OpenEDS is a VR-headset view. S-General spreads the camera over the Pupil Labs Core range, from -20° to 60° azimuth and from -20° to 40° elevation. That makes S-General the closest proxy for an off-axis glasses camera.
- **The RIT-Eyes renderer cannot be used to render Aria-layout data as released.** There is no official code, and no copy carries a license. The per-head Blender scenes are not public. The 24 heads must be bought from 3D Scan Store. The code targets Blender 2.82 to 2.93, and the RTX 5080 needs Blender 4.4 or later for GPU rendering. The 3D Scan Store terms also forbid "freely distributing AI training data sets" rendered from its heads.
- **The Swirski eyemodel is the only renderer found that is commercially clean (MIT code, CC0 head).** It runs on Blender 4.x and lets a script place the camera and the IR LEDs freely, so it can reproduce an Aria-like layout. It has only one head, so subject variation needs new head and iris assets.
- **OpenSFEDS is a weak fit and is behind an email request.** It is rendered in visible light (RGB, passive illumination), with an on-axis camera, left eye only, using the UnityEyes eye model (angle kappa = 0). The stated license is GPL-3.0, but whether a trained model counts as a "work based on" the data is unclear.
- **The RIT-Eyes gaze signs were measured, not taken from the code.** In S-NVGaze, positive `gaze_angle_az` moves the pupil to the image right and positive `gaze_angle_el` moves it up. A help comment in a later version of the code says that positive elevation means down. Phase 2 must use the measured signs and add a unit test for them.

## OpenSFEDS

### Access

- The repository https://github.com/facebookresearch/OpenSFEDS (archived, 284 KB) holds only `README.md`, `LICENSE` (GPL-3.0 text), `dataset description.pdf`, `CODE_OF_CONDUCT.md` and `CONTRIBUTING.md`. It holds no data and no code [confirmed: https://github.com/facebookresearch/OpenSFEDS; file list in `evidence/synthetic-sources/opensfeds_repo_metadata.json` and the clone in `data/_phase0/synthetic-sources/repos/OpenSFEDS`].
- Where the images are: on request only. The README asks for an email to one of two authors (a Meta address and a personal address):
  > [reports/phase0/evidence/synthetic-sources/opensfeds_README.md] Data can be downloaded upon request. Please request access by sending an email to
- The README versions of 2023-07-06 linked two Dropbox folders in turn, and both already said that access needed an email request. The commit of 2024-04-18 replaced the last link with the email text [confirmed: README history in `evidence/synthetic-sources/opensfeds_README_history.txt`].
  > [reports/phase0/evidence/synthetic-sources/opensfeds_README_history.txt] Access to data set requires request by email.
- Whether the host still answers: the first link, https://www.dropbox.com/scl/fo/296vq1p80gazokbooqye0/h?rlkey=je0q2imcuxzs2qju78qerwo4o&dl=0, serves a Dropbox login page. The last link, https://www.dropbox.com/sh/nmmrfllu54era5b/AAD49Ktl2P53clBtinsK5NDNa?dl=0, serves a Dropbox error page. We read only the status and the page title and did not log in [confirmed: both URLs].
  > [reports/phase0/evidence/synthetic-sources/access_checks_2026-12-02.txt] page title: <title>Dropbox - Error - Simplify your life</title>
  > [reports/phase0/evidence/synthetic-sources/access_checks_2026-12-02.txt] page title: <title>Log in to Dropbox</title>
  So the data still sits in a Dropbox folder that needs an account with access rights, and the email request is the only way in [inferred]. We did not send an email, because a message to someone outside the run is a stop condition.
- Steps for the operator: (1) email one of the two README addresses and ask for access; (2) expect a Dropbox share to the requester's account; (3) read any terms that come with the share before downloading. Whether the authors add terms beyond GPL-3.0 is unknown [not searched: needs the email].
- Who may get it: the README names no restriction on who may ask [confirmed: README].
- A second repository, https://github.com/crisie/opensfeds (first author's account, no license, one README), only points back to the Meta repository [confirmed: https://github.com/crisie/opensfeds].
  > [reports/phase0/evidence/synthetic-sources/crisie_opensfeds_repo_metadata.json] **Proxy website for OpenSFEDS (Open Sensor Fusion Eye Dataset)**
- No mirror was found [searched, not found: Hugging Face dataset search for "opensfeds"; GitHub repository search].

### Contents

Sources: the README, `dataset description.pdf`, and chapter 5.3 of the first author's PhD thesis (https://diposit.ub.edu/dspace/handle/2445/217179). The thesis chapter is the ETRA 2023 paper "Multi-Rate Sensor Fusion for Unconstrained Near-Eye Gaze Estimation" (https://dl.acm.org/doi/abs/10.1145/3588015.3588407), which has no arXiv version and answers 403 to scripts [searched, not found: arXiv API, Semantic Scholar lists no arXiv id; `evidence/synthetic-sources/opensfeds_paper_semanticscholar.json`]. Section numbers below are thesis sections.

- Paper and authors: Palmero, Komogortsev, Escalera, Talathi, ETRA 2023 [confirmed: https://api.semanticscholar.org/graph/v1/paper/DOI:10.1145/3588015.3588407?fields=title,authors,year,venue,isOpenAccess,externalIds,abstract].
  > [reports/phase0/evidence/synthetic-sources/opensfeds_paper_semanticscholar.json] we introduce OpenSFEDS, a near-eye gaze estimation dataset containing approximately 2M synthetic camera-photosensor image pairs sampled at 500 Hz under varied appearance and camera position.
- Renderer: UnityEyes, with a Unity scene that the UnityEyes authors provided privately and the OpenSFEDS authors modified [confirmed: thesis sec. 5.3.1].
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] The dataset has been created using UnityEyes
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] provided by the authors, to control the following parameters
- Frames: 2.25M pairs in total. OpenSFEDS-Static has 450K independent pairs. OpenSFEDS-Temporal has 30 two-second sequences per identity at 500 Hz, which is 1,800 sequences and 1.8M frames [confirmed: thesis sec. 5.3.2; README].
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] It consists of 30, 2-s image-pair sequences per identity sampled at 500 Hz, which sums up to 1800 sequences and 1.8M images.
- Synthetic identities: 60, split by subject into 48 for training and 12 for testing. The same identities appear in both subsets [confirmed: thesis sec. 5.3.2].
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] resulting in 48 subjects for training and 12 for test.
- **What a "camera-photosensor image pair" is.** One sample has two parts. The first is one 640x480 RGB frame from a simulated "HD camera" in the centre of a 4x4 sensor grid. The second is the 16 intensity values of the simulated photodiodes around it, rendered at the same instant. Each photodiode is rendered as a small 512x512 RGB image, then turned into one intensity value with a vendor transfer function. The dataset ships the 16 values (`amp_0` to `amp_15`) in `metadata.csv`, not as images [confirmed: thesis sec. 5.3.1; description PDF].
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] The HD camera captures an RGB image of the eye of 480 px x 640 px.
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] transformed into intensity values using a transfer function
  > [reports/phase0/evidence/synthetic-sources/opensfeds_dataset_description.txt] In prac�ce, photosensor intensity values are provided within the metadata ﬁles instead of providing them as images.
  (`�` marks a ligature that the PDF text layer drops. The quote is verbatim.)
- **Camera setup.** One camera, left eye only. It is on-axis, in the centre of a grid that sits in the plane of a glasses lens, at a default eye relief of 11 mm. Its field of view is 70°. It works in visible light (passive illumination), so it uses no IR LEDs and produces no glints. The grid gets a fixed 6-DoF offset per identity and a second 6-DoF "sensor shift" per sample to model slippage [confirmed: thesis secs. 5.3.1 and 5.3.3].
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] The sensors are located on a sensor grid, simulated to be placed on-axis
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] Its origin is vertically aligned with the optical axis and aligned in Z with the corneal plane at 11mm physical eye relief
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] The field of view of the HD camera is 70◦ , while the field of view of the photodiode cameras is 40.475◦ .
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] under visible light (i.e., passive illumination)
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] The dataset is not tied to any particular existing device configuration, thus based on a generic setup.
- Subject and session IDs: yes. `metadata.csv` has an `identity` column, and images sit under `HDCam/<identity>/<unique_id>.jpg`. Static rows carry `run_id` (one full gaze grid), and Temporal rows carry `subsequence_id`. `gazebase_mapping.csv` links each Temporal sequence to its source GazeBase file. The PDF also lists the 12 validation identities used in the paper [confirmed: description PDF, tables 1-4].
  > [reports/phase0/evidence/synthetic-sources/opensfeds_dataset_description.txt] identity Subject identifier
  > [reports/phase0/evidence/synthetic-sources/opensfeds_dataset_description.txt] - <unique_id>.jpg
  > [reports/phase0/evidence/synthetic-sources/opensfeds_dataset_description.txt] The dataset is provided with subject-independent train-test splits following a 4:1
- Within a Temporal sequence there is no slippage, and illumination and pupil size stay fixed [confirmed: thesis sec. 5.3.2].
- Download size: not stated [searched, not found: README, description PDF, thesis ch. 5, paper abstract]. At 30 to 60 KB per 640x480 JPEG, 2.25M images come to about 70 to 140 GB. The Static subset alone would be 14 to 27 GB [inferred: arithmetic, JPEG size assumed, not measured]. The full set may pass 100 GB, so ask for the size before downloading.
- **Do the camera images alone suit a standard image model?** Yes, in form. They are ordinary 640x480 RGB JPEGs with one gaze label each, and the photosensor values can be ignored [inferred: from the format above]. As a proxy for Aria they are weak: visible light rather than IR, no glints, on-axis rather than off-axis at the temple, left eye only, and an eye model with kappa = 0. Converting them to grey would not make them look like IR [inferred].

### Gaze labels

- Source: the renderer, so the labels are exact for the synthetic eye. Static uses a target grid of ±25° in 0.5° steps, subsampled. Temporal replays real EyeLink 1000 traces from GazeBase (Balura game task), downsampled from 1000 to 500 Hz [confirmed: thesis sec. 5.3.2].
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] with gaze targets uniformly distributed at 0.5◦ on horizontal and vertical axes
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] Gaze trajectories used in this subset are extracted from the GazeBase dataset
- Frame: eye-in-head spherical coordinates, with the origin at the eyeball centre. `g_x` is the rotation about X (vertical movement), positive downward. `g_y` is the rotation about Y (horizontal movement), positive towards the nose. Both are in degrees [confirmed: description PDF; thesis sec. 5.3.2].
  > [reports/phase0/evidence/synthetic-sources/opensfeds_dataset_description.txt] (g_x and g_y) is given in degrees in the eye-in-head coordinate system (x – eye
  > [reports/phase0/evidence/synthetic-sources/opensfeds_dataset_description.txt] rota�on about the X axis/ver�cal movement, posi�ve downward; y – eye rota�on about the Y axis/horizontal movement, posi�ve towards nose).
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] Each image pair is associated with a ground-truth 2D gaze angle (i.e., horizontal and vertical eye rotation) given in the eye-in-head spherical coordinate system (i.e., HCS), with the eyeball center as the origin of gaze direction.
- Camera frame: convert with the per-sample grid translation (cm) and rotation (degrees) in the metadata. The grid frame is left-handed: +x toward the nose, +y up, +z forward. The exact conversion is in the paper's supplementary material, which we could not fetch (ACM answers 403) [confirmed: thesis sec. 5.3.1; supplement not searched].
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] The sensor grid coordinate system is left-handed, i.e., positive x-axis toward the nose, positive y-axis upward, and positive z-axis toward the forward direction.
- Optical axis equals visual axis (kappa = 0) [confirmed: thesis sec. 5.3.3].
  > [reports/phase0/evidence/synthetic-sources/palmero_thesis_ch5_opensfeds_excerpt.txt] it assumes that the visual and optical axes are equivalent, that is, the angle kappa is zero

### License

- Name: GNU GPL v3.0. Original text: https://github.com/facebookresearch/OpenSFEDS/blob/main/LICENSE.
- **What the GPL-3.0 field covers.** The repository contains no code, and the README applies GPL-3.0 to the dataset itself. So the license covers the data (images and metadata) and the repository's documents [confirmed: README; file list].
  > [reports/phase0/evidence/synthetic-sources/opensfeds_README.md] The dataset is licensed under the <a href="LICENSE">GNU General Public License v3.0</a> license.
- Supporting clauses from the GPL text:
  > [reports/phase0/evidence/synthetic-sources/opensfeds_LICENSE.txt] "The Program" refers to any copyrightable work licensed under this License.
  > [reports/phase0/evidence/synthetic-sources/opensfeds_LICENSE.txt] You may make, run and propagate covered works that you do not convey, without conditions so long as your license otherwise remains in force.
  > [reports/phase0/evidence/synthetic-sources/opensfeds_LICENSE.txt] You may convey verbatim copies of the Program's source code as you receive it, in any medium,
  > [reports/phase0/evidence/synthetic-sources/opensfeds_LICENSE.txt] You may charge any price or no price for each copy that you convey,
  > [reports/phase0/evidence/synthetic-sources/opensfeds_LICENSE.txt] To "modify" a work means to copy from or adapt all or part of the work in a fashion requiring copyright permission, other than the making of an exact copy.
- Upstream works: the images are renders of UnityEyes assets, and UnityEyes publishes no license (see the UnityEyes section). The Temporal gaze traces come from GazeBase, which is CC BY 4.0 [confirmed: https://api.figshare.com/v2/articles/12912257].
  > [reports/phase0/evidence/synthetic-sources/gazebase_figshare_api.json] "name": "CC BY 4.0",
- GPL-3.0 was written for software. For JPEG data the "source code" (the "preferred form for making modifications") could be read as the Unity scene, which was not released. Whoever redistributes the data inherits that ambiguity [inferred].
- Commercial use: **yes**, on the stated license, since GPL-3.0 has no field-of-use limit and internal use is "without conditions". Caveat: UnityEyes publishes no terms, so the chain of title is unverified [inferred from the quotes].
- Redistribution: **yes**, under GPL-3.0 terms (verbatim copies with the license text; changed copies only under GPL-3.0) [confirmed: GPL §4-5 quoted above].
- Distribution of a model trained on it: **unclear**. Whether trained weights are a "work based on" the images under the "modify" definition above is legally unsettled. If they are, the weights would have to ship under GPL-3.0. If not, no condition applies [inferred].

### Unverified items from the brief

- `research.md` section 3.3 does not list OpenSFEDS, so there are no `[미확인]` items. The other workers' leads (aria-et-model.md open question 7, backbones.md item 8, openeds.md) are answered here: the license is GPL-3.0 on the data, the camera is on-axis and visible-light, and access is by email request.

### Stop conditions

- **STOP: terms.** Access needs an email request to the authors and a Dropbox login. The run may not send the email. Any terms attached to the share are unknown.
- Size: not stated. It may exceed 100 GB (about 70 to 140 GB inferred). Ask the authors for the size with the access request.

## RIT-Eyes

Paper: Nair et al., "RIT-Eyes: Rendering of near-eye images for eye-tracking applications", ACM SAP 2020, https://arxiv.org/abs/2006.03642. Project page: https://cs.rit.edu/~cgaplab/RIT-Eyes/. Below, "pre-rendered sets" means the four public image sets, and "pipeline" means the renderer.

### Access

**Pre-rendered sets.**
- The project page links four zips with no login, form, or terms [confirmed: https://cs.rit.edu/~cgaplab/RIT-Eyes/].
  > [reports/phase0/evidence/synthetic-sources/riteyes_host_index.txt] [https://cs.rit.edu/~cgaplab/RIT-Eyes/official_release/s-nvgaze.zip] S-NVGaze
- Direct URLs, with sizes from HEAD `Content-Length` (dated 2021-01/02) [confirmed: https://cs.rit.edu/~cgaplab/RIT-Eyes/official_release/; HEAD log in `evidence/synthetic-sources/access_checks_2026-12-02.txt`]:
  - https://cs.rit.edu/~cgaplab/RIT-Eyes/official_release/s-nvgaze.zip: 17.03 GB
  - https://cs.rit.edu/~cgaplab/RIT-Eyes/official_release/s-openeds.zip: 13.12 GB
  - https://cs.rit.edu/~cgaplab/RIT-Eyes/official_release/s-general.zip: 14.57 GB
  - https://cs.rit.edu/~cgaplab/RIT-Eyes/official_release/s-natural.zip: 32.83 GB. A `s-natural.rar` in the same folder answers 403.
  > [reports/phase0/evidence/synthetic-sources/riteyes_official_release_index.txt] [s-natural.zip] s-natural.zip 2021-02-08 21:37 31G
- The server accepts byte ranges, so single files can be read from the zips without a full download. We used this to read the four zip directories and 52 sample files [confirmed: `Accept-Ranges: bytes`; `evidence/synthetic-sources/riteyes_zip_inventory.txt`].
- Who may get them: anyone. No mirror was found [searched, not found: Hugging Face dataset search for "riteyes" and "rit-eyes"].

**Pipeline (code, Blender scenes, head and eye models).**
- The authors released no code. The project page lists only the paper and the four zips. The paper promises images and trained models, not code. The RIT lab organisation PerForm-Lab-RIT on GitHub, which we take to be the PI G. J. Diaz's lab [inferred], has no RIT-Eyes repository [searched, not found: project page; `gh api orgs/PerForm-Lab-RIT/repos`; `gh search repos`; web search; log in `evidence/synthetic-sources/github_search_riteyes.txt`]. Guessed `code/` and `Temporal-RIT-Eyes/` folders on the same host answer 404 [confirmed: `evidence/synthetic-sources/access_checks_2026-12-02.txt`].
  > [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] Images rendered from our dataset and converged models are made publicly available
- Two unofficial copies are public, both without a license:
  - https://github.com/dhrushit-RIT/RITeyes_pipeline_python3: Python driver scripts for Blender (`RIT-Eyes.py`, sequential, binocular and OpenEDS variants), 2021-08 to 2021-12. Its merge commits name an upstream `JacksonShuminski/RITeyes_pipeline`, which the GitHub API no longer finds (deleted or private). The script header claims RIT copyright [confirmed: clone; `gh api`].
    > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] Copyright (c) 2021 RIT
    > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__files.txt] "license": null
    > [reports/phase0/evidence/synthetic-sources/github_search_riteyes.txt] {"message":"Not Found","status":"404"}
  - https://github.com/cxm3593/RITEye_AutoProcessing: scripts that turn a raw head scan into a pipeline-ready head, plus `.blend` files including `Eye.blend` (15 MB) and a `Head.OBJ` (1.3 MB) [confirmed: `gh api`].
    > [reports/phase0/evidence/synthetic-sources/RITEye_AutoProcessing__repo.txt] This is a project that automatically process unprocessed head model to get a refined model ready for RITEyes rendering pipeline.
    > [reports/phase0/evidence/synthetic-sources/RITEye_AutoProcessing__repo.txt] file 1311333 Head.OBJ
- Assets needed to render, and where they stand:
  - Per-head Blender scenes `static_model/<id>/<id>_v9-pupil.blend` with textures: not public [searched, not found: both repositories, including git history of the first one].
    > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] Note: (1) head model should have pupil_blend and texture files
  - The 24 head models: **must be bought** from 3D Scan Store (a 24-head bundle; the bundle page named in the code now answers 404). The code says RIT may share the processed heads only after a sponsor licenses them [confirmed: code comment; paper sec. 2; access log].
    > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] #We can share the head models used in our pipeline only after the sponsor licenses the head models, as described in the SOW.
    > [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] Head models were purchased from an online repository1 .
  - Custom eye model: described in the paper. An `Eye.blend` is in the unlicensed AutoProcessing repository. Whether it is the full eye model was not checked [not searched: we did not open the .blend].
  - Sclera texture: bought from CGTrader. IR iris textures: 7 from John Daugman ("courtesy"), 2 from Świrski. RGB iris textures: from Erroll Wood (UnityEyes/SynthesEyes). HDR environment maps: from HDRI Haven [confirmed: paper sec. 3-4 and acknowledgements]. HDRI Haven (now Poly Haven) maps are CC0 [inferred: from memory, not fetched].
    > [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] The texture for the sclera was purchased from an online repository 3 .
- Blender version: the paper says Blender 2.8. The scripts hard-code `blender-2.82a-linux64`. The Windows guide uses Blender 2.90, and the binocular variant uses 2.93.4 [confirmed: paper sec. 3; scripts].
  > [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] Modeling and rendering were accomplished using Blender-2.8.
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] sys.path.append('./blender-2.82a-linux64/2.82/scripts/startup')
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__files.txt] C:\Program Files\Blender Foundation\Blender 2.90\blender.exe
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__files.txt] "BLENDER_PATH" : "D:/blender-2.93.4-windows-x64/blender-2.93.4-windows-x64/blender.exe",
- GPU: yes. It renders with Cycles path tracing on CUDA GPUs [confirmed: scripts; paper sec. 4].
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] s.cycles.device = 'GPU'
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] device_type = "CUDA"
  Blender added RTX 50-series (Blackwell) support in 4.4 [confirmed: https://developer.blender.org/docs/release_notes/4.4/cycles/]. The 2.8x/2.9x scripts would therefore need a port to Blender 4.4 or later to use our RTX 5080 (sm_120). The scripts use 2.8x-era context overrides such as `snap_cursor_to_selected(override)` [inferred: not installed or run].
  > [reports/phase0/evidence/synthetic-sources/blender_4.4_cycles_release_notes.txt] Support GeForce RTX 50x0 series (Blackwell).

### Contents

**Pre-rendered sets** [confirmed: zip directories, `evidence/synthetic-sources/riteyes_zip_inventory.txt`; paper sec. 4, Table 3]:

| set | frames in zip | heads | resolution | camera | lights |
| --- | --- | --- | --- | --- | --- |
| S-NVGaze | 51,600 (2,000 or 2,200 per head) | 24 | 640x480 | on-axis, in front of the eye, 3.5-4.5 cm, ±5 mm shift | 1 point light near the camera |
| S-OpenEDS | 51,600 | 24 | 400x640 (Table 3; file sizes agree) | off-axis HMD view, -10° elevation, 3.5-4.5 cm, ±5 mm shift | 16 point lights in a ring |
| S-General | 48,000 (paper says 51,600) | 24 | 640x480 | Pupil Labs Core range: -20°..60° azimuth, -20°..40° elevation, 2.5-4.5 cm, ±1 mm jitter | 1 |
| S-Natural | 48,000 | 24 | 640x480 | same per-frame metadata as S-General (folder 1 pickle is byte-identical) | not in the paper |

> [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] For S-NVGaze, we rendered images at a resolution of 640 x 480 pixels with 200 rays per pixel.
> [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] The camera position is uniformly shifted ±5 mm in the horizontal axis and vertical axis
> [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] The camera was rotated -10◦ along the elevation
> [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] 16 point-sources were arranged near the virtual eye camera in a circular pattern.
> [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] This dataset approximates the conditions imposed by the Pupil Labs Core mobile eye tracker.
> [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] -20◦ to 60◦ along the azimuth and -20◦ to 40 ◦ in elevation
> [reports/phase0/evidence/synthetic-sources/riteyes_metadata_pickle_summary.txt] byte-identical to s-general/1/1-general.p

- Each zip holds `<set>/<head 1-24>/synthetic/NNNN.tif`, `mask-withskin/`, `mask-withoutskin/`, a `mask-withoutskin-noglasses/` folder in S-General and S-Natural, and one metadata pickle per head. No README or license file is inside [confirmed: zip directories].
  > [reports/phase0/evidence/synthetic-sources/riteyes_zip_inventory.txt] license/readme files in the zip: 0
- Image type: simulated IR (grey). The paper renders IR from the red channel of the skin texture. Our sample is stored as 8-bit RGB TIFF with three near-equal channels [confirmed: sample `s-nvgaze/1/synthetic/0000.tif`].
  > [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] the red channel from the original diffuse texture map is incorporated for rendering purposes
- Loader hazards: every set mixes RGB and RGBA TIFFs (for example 35,788 RGBA renders in S-NVGaze), and some masks are compressed TIFFs. A few hundred files are under 1 KB and hold little more than a header: 220 masks in S-NVGaze, 193 masks in S-OpenEDS, and 11 each in S-General and S-Natural. S-OpenEDS also has 113 renders under 100 KB. Treat these as empty or damaged [confirmed: sizes in the zip directories, `evidence/synthetic-sources/riteyes_zip_inventory.txt`; "damaged" inferred from size].
- Uncompressed sizes: 144.6 GB (S-NVGaze), 115.5 GB (S-OpenEDS), 171.3 GB (S-General), 173.0 GB (S-Natural) [confirmed: zip directories].
  > [reports/phase0/evidence/synthetic-sources/riteyes_zip_inventory.txt] total uncompressed bytes: 144580251726
- Subjects: 24 synthetic heads, 12 of them female. Head ID = folder number 1-24, which gives a subject split for free. The paper used 18 heads (9 M, 9 F) for training and 6 for testing, but the data does not say which folders those were. There are no session IDs, because every frame is independent [confirmed: paper sec. 2 and Table 3; folder IDs from the zip directories; test-head list searched, not found: zips, pickles, paper].
  > [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] Eighteen models were selected to capture diversity (9 male, 9 female) in generating a training set, while the remaining 6 models (3 male and 3 female) were used to generate a testing set.
- The four sets reuse the same 24 heads and, per head, the same gaze sequence: folder 1 starts with identical gaze labels in S-NVGaze, S-OpenEDS and S-General. All four sets together therefore hold 24 identities, not 96 [confirmed: paper Table 3 (24 subjects each) and `evidence/synthetic-sources/riteyes_zip_inventory.txt`; "same sequence" inferred from identical first values].
- Also varied: eyeglasses in half the frames, eyelid closure, pupil size, environment reflections, and iris and sclera texture rotation [confirmed: paper sec. 3-4; pickle keys `glasses`, `eye_lid`, `pupil`].

**Pipeline controls (question 4)** [confirmed: `RIT-Eyes.py` and `RIT-Eyes_sequential_render.py` in the unofficial copy]:
- Camera position: yes. The script takes ranges for distance from the eye tip, azimuth and elevation. The sequential version adds roll, focal length and sensor size, and the binocular version reads camera lens, sensor width and angle from JSON.
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] parser.add_argument('--camera_distance', type=str,help='Range of camera distance of the eye from the tip of the eye [from,to]',default='4,5')
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] parser.add_argument('--camera_azimuthal', type=str,help='Range of camera horizontal movement in degrees [from ,to] ',default='-55,-65')
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__files.txt] parser.add_argument('--camera_roll', type=str,help='Range of camera rotation (in z axis) in degrees [from ,to] (+ve means down and -ve means up)',default='-0.5,0.5')
- IR light positions: yes, for two area lights (`Lamp`, `Lamp.001`), placed relative to the camera with set energies. A later commit makes the lights children of the camera, so they move with it. More LEDs, as in S-OpenEDS's 16, need edits to the scene [confirmed: script; the 16-light setup is in the paper, and "more LEDs need scene edits" is inferred].
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] parser.add_argument('--light_1_loc', type=str,help='Location of the light source1 from camera',default='-0.5,0.5,0.5')
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] l1.data.type = 'AREA'
- Camera slip: yes. Each frame re-samples the camera position, and the camera aim point jitters by ±0.5 scene units, which is ±5 mm in cm units. The jitter range is hard-coded.
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] empty.location[0] = random.uniform(-0.5,0.5)
- Matching the Aria layout: the parameters can reach an off-axis temple camera with a moving LED set. That still needs the missing scenes and heads, a port to Blender 4.4 or later, and edits for more than two LEDs [inferred].

### Gaze labels

- Source: the renderer (exact eye rotation). Eye pose is uniform within ±30° in azimuth and elevation (paper sec. 4). The pickles confirm ranges of about -29.9° to +29.8° [confirmed: paper; pickles].
  > [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] Eye pose was uniformly distributed within ± 30◦ in both azimuth
  > [reports/phase0/evidence/synthetic-sources/riteyes_metadata_pickle_summary.txt] gaze_angle_el: shape=(2200,) min=-29.899995709476897 max=29.789997334126674
- Released label keys (per frame): `gaze_angle_az`, `gaze_angle_el` (degrees), `camera_3d_center`, `camera_distance`, `cam_az`, `cam_el`, `ortho_scale`, `eye_loc` (always 0,0,0), `iris_loc`, `iris_rot`, `sclera`, `pupil`, `eye_lid`, `glasses`, `left_corner`, `right_corner`, plus the masks. The paper also promises 2D feature centres and the camera intrinsic matrix, but the released pickles hold neither, and they hold no focal length [confirmed: pickles; paper sec. 4].
  > [reports/phase0/evidence/synthetic-sources/riteyes_2006.03642.txt] We record additional metadata, including the 2D and 3D center of various eye features relative to the camera, as well as eye pose in degrees and the eye camera intrinsic matrix.
- Frame: the angles are the eye object's Euler rotation in the Blender scene (eye-in-head, eye centre at the origin), not camera-frame gaze. The camera pose comes separately. In S-NVGaze and S-OpenEDS the camera direction is fixed and only shifted. In S-General it varies widely, so camera-frame gaze must be computed from `camera_3d_center`/`cam_az`/`cam_el` [confirmed: code lines below; pickle ranges].
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] gt['gaze_angle_az'].append(math.degrees(eye.rotation_euler[2]))
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] gt['gaze_angle_el'].append(math.degrees(eye.rotation_euler[0])-90)
  > [reports/phase0/evidence/synthetic-sources/riteyes_metadata_pickle_summary.txt] cam_az: shape=(2000,) min=158.61049884170205 max=240.8892375521496
- **Sign convention (measured).** We fitted the pupil centre in 40 S-NVGaze masks against the labels. Positive az moves the pupil to the image right, at about 2.9 px per degree, and positive el moves it up. The fit has r = 0.98 [confirmed: `evidence/synthetic-sources/riteyes_snvgaze_sign_check.txt`].
  > [reports/phase0/evidence/synthetic-sources/riteyes_snvgaze_sign_check.txt] Reading: positive gaze_angle_az moves the pupil to the image right (about 2.9 px per degree).
  > [reports/phase0/evidence/synthetic-sources/riteyes_snvgaze_sign_check.txt] Reading: positive gaze_angle_el moves the pupil up in the image (y falls about 2.6 px per degree).
  The later code's help text says the opposite for elevation, so do not trust it.
  > [reports/phase0/evidence/synthetic-sources/RITeyes_pipeline_python3__RIT-Eyes_excerpt.py] The range of eye vertical rotation in degrees(-ve means up and + means down )
  Which eye is rendered, and so whether +az is nasal or temporal, was not settled [not searched beyond the sign fit].
- Gaze is the eye's optical axis; no kappa offset is modeled [inferred: the label is the eye object's rotation].

### License

- **Pre-rendered sets: no license.** None is stated on the project page, in the directory, inside the zips, or in the paper [searched, not found: those four places]. Without a grant, default copyright applies, owned by RIT or the authors [inferred].
- **Pipeline: no license.** Both unofficial copies have no license file, and the script header claims RIT copyright (quoted under Access).
- **Upstream head scans (3D Scan Store).** Original text: https://www.3dscanstore.com/terms-and-conditions-licensing. The terms bind the buyer (RIT, or us if we buy). They forbid giving away AI training sets rendered from the scans, and the oldest archived copy (2022-02-21) already has that clause. The RIT zips are dated 2021-01/02, so the clause may postdate them [confirmed: current terms and https://web.archive.org/web/20220221064153/https://www.3dscanstore.com/terms-and-conditions-licensing; no earlier capture exists].
  > [reports/phase0/evidence/synthetic-sources/3dscanstore_terms_2026-12-02.txt] -Resell or freely distributing AI training data sets derived either from the 3D models on this site or as pack of images or renders created using 3D scan store asserts.
  > [reports/phase0/evidence/synthetic-sources/3dscanstore_terms_wayback_20220221.txt] -Resell or freely distributing AI training data sets derived either from the 3D models on this site or as pack of images or renders created using 3D scan store asserts.
  > [reports/phase0/evidence/synthetic-sources/3dscanstore_terms_2026-12-02.txt] - Release the 3D models or scans or derivative products under Open Source Licences
  > [reports/phase0/evidence/synthetic-sources/3dscanstore_terms_2026-12-02.txt] - Using the scan data or any derivative of the data within a commercial product or project
  > [reports/phase0/evidence/synthetic-sources/3dscanstore_terms_2026-12-02.txt] - Use of the scan or model for research and development of a commercial project within the confines of the company or studio
  > [reports/phase0/evidence/synthetic-sources/3dscanstore_terms_2026-12-02.txt] - Sell or freely distribute character generators or digital humans created using AI training data derived from 3d scan store models, scans or texture maps.
  So if we bought the heads under a business licence, we could render our own images and train on them in-house. We could not publish the rendered set. Shipping a gaze model is not named in the forbidden list ("character generators or digital humans") [inferred].
- Pre-rendered sets:
  - Commercial use: **unclear**, with no grant. Treat it as **no** until RIT gives written permission [inferred].
  - Redistribution: **no** (no grant, and the upstream clause above) [inferred].
  - Distribution of a model trained on them: **unclear** [inferred].
- Pipeline:
  - Commercial use: **no** as released (no code license, and the heads must be bought) [inferred].
  - Redistribution: **no** [inferred].
  - Distribution of a model trained on our own renders: **unclear**. It would need written permission from RIT for the code and a 3D Scan Store licence for the heads [inferred].

### Unverified items from the brief

- `research.md` section 3.3 has no RIT-Eyes row and no `[미확인]` item for it.
- Section 3.2 says RIT-Eyes is Blender-based, matches camera direction and lighting to a given device, and moves the camera ±5 mm to simulate slippage. **Confirmed** by paper secs. 3, 4.1 and 4.2 (quotes above).
- Section 4 Phase 2 asks for the "availability and license" of the pipeline. The pre-rendered sets are available with no license. The pipeline is not available in a usable, licensed form (see Access and License).

### Stop conditions

- Pre-rendered sets: **none**. No terms; 77.6 GB in total, under 100 GB per set and overall. They unpack to 604 GB, so keep them zipped or repack them.
- Pipeline: **STOP: terms**. Rendering needs 3D Scan Store heads (a purchase under their licence) and permission to use RIT's unlicensed code, or a rebuild.

## Swirski eyemodel (EyeRender)

### Access

- https://github.com/LeszekSwirski/eyemodel holds a Python API, a Blender scene (`Swirski-EyeModel.blend`, 7.9 MB), IR-style head and iris textures, and an example. It is linked from https://www.cl.cam.ac.uk/research/rainbow/projects/eyerender/. A 2024-07 pull request ported it to Blender 4.x. It renders with Cycles, using CUDA when available. For our GPU that means Blender 4.4 or later (see RIT-Eyes) [confirmed: clone; inferred for the 4.4 need].
  > [reports/phase0/evidence/synthetic-sources/eyemodel_repo.txt] 4c84e08 2024-07-23 Kaiyuan(Jeremy) Lou | fit Blender 4.x and python 3.9+
  > [reports/phase0/evidence/synthetic-sources/eyemodel_repo.txt] print(f"Blender version {version} detected. Please upgrade to Blender 4.x.")
  > [reports/phase0/evidence/synthetic-sources/eyemodel_repo.txt] bpy.context.preferences.addons['cycles'].preferences.compute_device_type = 'CUDA'
- Controls: eye position and target (the gaze label), eyelid closure, pupil size, iris texture, cornea index, camera position, orientation and focal length, image size, and any number of directional LED lights [confirmed: paper sec. 3.2, https://www.cl.cam.ac.uk/research/rainbow/projects/eyerender/files/Swirski,%20Dodgson%20-%202014%20-%20Rendering%20synthetic%20ground%20truth%20images%20for%20eye%20tracker%20evaluation.pdf].
  > [reports/phase0/evidence/synthetic-sources/swirski2014_eyerender.txt] This library allows the user to set: eye radius, position and orientation (3 DoF); how closed the eye is; iris texture; cornea refractive index; pupil dilation; camera position and orientation; camera focal length; camera F-number (for depth of field); image size; and lights (position, orientation, viewing angle, size and intensity).

### License

- Code and scene: MIT (repository `LICENSE`) [confirmed: https://github.com/LeszekSwirski/eyemodel].
  > [reports/phase0/evidence/synthetic-sources/eyemodel_repo.txt] to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
- Head: built from Holmberg's "Advance head rig", which the paper calls public domain. Blend Swap lists it as CC0 [confirmed: paper sec. 3.1; https://blendswap.com/blend/5877].
  > [reports/phase0/evidence/synthetic-sources/swirski2014_eyerender.txt] We start with an existing public domain head model [Holmberg 2012].
  > [reports/phase0/evidence/synthetic-sources/blendswap_5877_advance_head_rig.txt] "license":"https://creativecommons.org/publicdomain/zero/1.0/"
- Commercial use: **yes**. Redistribution: **yes**, with the MIT notice. Distribution of a model trained on our renders: **yes**. The IR textures are Swirski's own work under the same MIT file [inferred: the paper says he retextured the head and iris].
  > [reports/phase0/evidence/synthetic-sources/swirski2014_eyerender.txt] we retextured the head and iris to have the appearance of being under near-infrared illumination

### Fit

It is the only commercially clean near-eye renderer found, and the camera and LEDs can be placed freely for an Aria layout. But it has one head and two iris textures, so subject variation, the main thing the synthetic set needs, would have to come from new CC0 or licensed head and iris assets [inferred]. Stop condition: **none**.

## UnityEyes

### Access

- Free download, no form: https://www.cl.cam.ac.uk/research/rainbow/projects/unityeyes/. Windows and Linux zips of about 230 MB each, dated 2016 [confirmed: page and HEAD log]. It renders the left eye region (thesis sec. 5.3.1) with RGB visible-light shading. Camera and eyeball angle ranges are set in the UI. Labels are 2D landmarks plus `look_vec`, the optical-axis gaze in camera space [confirmed: https://www.cl.cam.ac.uk/research/rainbow/projects/unityeyes/tutorial.html].
  > [reports/phase0/evidence/synthetic-sources/unityeyes_tutorial_page.txt] eye_details.look_vec encodes the optical axis gaze direction in camera space

### License

- None found [searched, not found: project page, tutorial page, and the Linux zip file list].
  > [reports/phase0/evidence/synthetic-sources/unityeyes_linux_zip_listing.txt] # files whose name matches licen|readme|eula|terms|copying: none
  > [reports/phase0/evidence/synthetic-sources/unityeyes_project_page.txt] We are making our UnityEyes synthesis framework available online for the benefit of the research community.
- Commercial use: **unclear**. Redistribution of renders: **unclear**. Distribution of a trained model: **unclear**. Treat it as research-only [inferred: no grant].

### Fit

Low. It is built for a remote-style view of the eye region, in visible light, and its eye-region model comes from face scans. It matters here mainly as the unlicensed upstream of OpenSFEDS. Stop condition: **none**.

## Temporal RIT-Eyes (sGiW, sOpenEDS2)

### Access

- The TVCG 2022 abstract says two open-source synthetic datasets exist. No download location was found. The paper is closed access [searched, not found: RIT-Eyes host (`Temporal-RIT-Eyes/` answers 404), GitHub search, web search, Hugging Face; confirmed closed access: https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/TVCG.2022.3203100?fields=title,year,venue,isOpenAccess,openAccessPdf,externalIds,abstract].
  > [reports/phase0/evidence/synthetic-sources/temporal_riteyes_semanticscholar.json] We present two open-source datasets of synthetic eye imagery
  > [reports/phase0/evidence/synthetic-sources/temporal_riteyes_semanticscholar.json] "status": "CLOSED"

### License

- Not found. Commercial use, redistribution and model distribution are all **unclear**. It would use the same 3D Scan Store heads, so the same upstream clause applies [inferred].

### Fit

Unknown until the authors say where the data is. The abstract stresses segmentation maps; whether frames carry gaze labels was not checked. Stop condition: **none** (nothing to obtain).

## NVGaze synthetic

Covered in `reports/phase0/nvgaze.md`. It needs a click-through agreement that forbids commercial use and redistribution, its size is about 2 TB (inferred there), and the NVIDIA renderer is not public. **STOP: terms, STOP: size.** It was not re-checked here.

## Unreleased Meta synthetic sets

- DistillGaze (https://arxiv.org/abs/2604.02509): its Blender synthetic set of 165K frames and 998 subjects was not released, per the kickoff [not re-checked].
- GazePrior (https://arxiv.org/abs/2605.22359): retargets real Aria captures to new camera layouts with a learned 3D prior. The project page links only the paper, with no code or data [searched, not found: https://corentindumery.github.io/projects/gazeprior.html and the arXiv HTML].
  > [reports/phase0/evidence/synthetic-sources/gazeprior_project_page.txt] We retarget annotated data from legacy devices onto any new camera layout
- Lin et al., "Digitally Prototype Your Eye Tracker" (https://arxiv.org/abs/2503.16742): the arXiv HTML has no code or data link [searched, not found: arXiv HTML links].
- Fit: none of the three can be obtained. Stop condition: **none**.

## Skipped: face-based or not near-eye

These were found but not checked further, because `research.md` section 9 rules out face-based (remote camera) sets, or because they have no gaze label: SynthesEyes (Cambridge, eye-region crops from a remote-style render), U2Eyes (binocular, UnityEyes-based, remote view; its project page answered 503), GazeGene (CVPR 2025, full face), MetaHuman screen-gaze sets on Hugging Face (`goatman/*`), and DeepMetricEye (VR periocular, depth labels only) [not searched beyond search-result snippets]. A Hugging Face search for "riteyes", "unityeyes", "opensfeds", "nvgaze", "near-eye" and "synthetic eye" found no relevant near-eye set [searched, not found: https://huggingface.co/api/datasets?search=near-eye].

## Open questions

1. **OpenSFEDS terms and size.** Does the email reply add terms beyond GPL-3.0, and how large is the full set? The operator would have to email the authors (STOP: terms).
2. **Permission for the RIT-Eyes sets.** Commercial use of S-NVGaze, S-OpenEDS, S-General and S-Natural needs written permission from RIT (the Diaz, Bailey and Pelz labs). The operator would have to ask them. Until then, use them research-only and mark the dependent results.
3. **Which RIT heads are test heads?** The data does not list the paper's 6 test heads. Ask the authors, or pick our own subject split (any split over folders 1-24 is subject-disjoint).
4. **Which eye RIT-Eyes renders**, and so whether +az is nasal or temporal. Settle it by checking eye-corner geometry on a few renders. The sign relative to the image is already measured.
5. **The RIT-Eyes camera orientation per frame** is not stored, only its position and `cam_az`/`cam_el`. Settle it by checking `cam_el` and `cam_az` against the image in S-General before converting labels to the camera frame.
6. **Does Swirski's eyemodel render on the RTX 5080 under Blender 4.4 or later, and how fast?** One test render settles it, which is Phase 2 work and outside Phase 0.
7. **Where do more CC0 or commercial-friendly head and iris assets come from** to give the Swirski model subject variation? Not searched.
8. **Is the `Eye.blend` in `cxm3593/RITEye_AutoProcessing` the RIT custom eye, and is its `Head.OBJ` a 3D Scan Store head?** If it is, the public copy may breach the store's terms, and the project should not use it. Opening the files would settle it.
9. **The OpenSFEDS camera-frame conversion** is in the paper's ACM supplement, which answers 403 to scripts. Fetch it in a browser.
