# Phase 0 slice: nvgaze (NVIDIA NVGaze, CHI 2019)

Checked on 2026-12-02. No form was submitted, no terms were accepted, and no dataset file was downloaded. Evidence copies are in `reports/phase0/evidence/nvgaze/`. Larger files (paper PDFs, raw HTML) are in `data/_phase0/nvgaze/`.

## Summary

| asset | obtainable now | size | subjects | gaze label type | commercial use | stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| NVGaze synthetic | after terms (click-through Google Form; we did not check that the folder behind it still answers) | host lists no size; about 2 TB inferred (40 archives of about 50 GB) | 10 head models (5 F, 5 M) | rendered ground truth (exact gaze, from the renderer) | no | STOP: terms, STOP: size |
| NVGaze real | after terms (same form) | host lists no size; about 770 GB uncompressed by arithmetic, probably over 100 GB | 35 per NVIDIA's page; 30 in the paper draft; 49 per the VRGaze paper | target-based (acuity task); pupil and blink labels come from NVIDIA's network | no | STOP: terms (size probably over 100 GB, not confirmed) |

Findings that change the plan:

- The terms forbid commercial use, any redistribution, and sharing inside the user's own organization. Both sets can serve only as research-only side data. Any result that depends on them must be marked as such (research.md section 2).
- The project page now redirects to Google sign-in. The only open access path left is the Google Form, which is reachable only through an archived copy of that page.
- NVIDIA said it would share the eye model and the rendering code. The only public link to that code now requires a login, and the same agreement covers "source code". The renderer was Blender with Cycles, and the head meshes were bought scans. Phase 2 should not count on an NVIDIA renderer.
- The real and synthetic gaze labels may use different angle conventions. Third-party code suggests a factor of 2 or a normalized-coordinate encoding (see the Gaze labels sections).

## NVGaze synthetic

### Access

- NVIDIA's publication page still answers. Its only external link is the project page [confirmed: https://research.nvidia.com/publication/2019-05_nvgaze-anatomically-informed-dataset-low-latency-near-eye-gaze-estimation]. The NVIDIA AMRI lab page also points there [confirmed: https://research.nvidia.com/labs/amri/publication/kim2019].
  > [reports/phase0/evidence/nvgaze/research_nvidia_publication.md] [NVGaze Project page](https://sites.google.com/nvidia.com/nvgaze)
- The project page https://sites.google.com/nvidia.com/nvgaze now returns HTTP 302 to a Google sign-in page. The same happens to the "Repository folder" Drive link for the code. The paper, supplement, and bibtex Drive files return HTTP 401 [confirmed: https://sites.google.com/nvidia.com/nvgaze; log in `evidence/nvgaze/access_checks_2026-12-02.txt`]. The Wayback Machine shows the page answering 200 up to the 2023-12-07 capture. The 2025-11-21 capture is already a 302 to sign-in [confirmed: https://web.archive.org/cdx/search/cdx?url=sites.google.com/nvidia.com/nvgaze*&output=json&limit=200&fl=timestamp,original,statuscode].
- The archived page (2023-12-07) links the dataset to a Google Form and the code to a Google Drive folder [confirmed: https://web.archive.org/web/20231207204110/https://sites.google.com/nvidia.com/nvgaze].
  > [reports/phase0/evidence/nvgaze/wayback_20231207_project_page.txt] Dataset: download form
  > [reports/phase0/evidence/nvgaze/wayback_20231207_project_page.txt] Code: Repository folder
- The form still answers HTTP 200 without sign-in [confirmed: https://docs.google.com/forms/d/e/1FAIpQLSfQc7CvZ75UWs2AywKao4XFhgfiDhB0VDEL2VmuFlo24P30QQ/viewform]. Its title is "Participant Agreement for NVIDIA NVGaze Dataset" and its owner is "NVIDIA Corporation". Steps, from the form's page source:
  1. Read the participant agreement in the form header (quoted under License).
  2. Fill in four required fields: "Printed Name of User", "Job Title", "Institution", "Contact Email" (checked for email format).
  3. Tick the required box "I agree to the terms of this Participation Agreement." and submit.
  4. The confirmation message shows a Google Drive folder link right away ("Please find the NvGaze content using the following link:"). The approval is automatic, with no manual review [inferred: the link is in the form's static confirmation text].
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] I agree to the terms of this Participation Agreement.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] Please find the NvGaze content using the following link:
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The NVIDIA NvGaze Dataset will be made available to User via an Internet site revealed upon acceptance of this Participant agreement by the User. There will be no charge for data made available and downloaded via the Internet.
- The Drive folder ID appears in the public page source. We did not open it, because the agreement says the site is revealed on acceptance. We therefore do not know if it still answers. NVIDIA closed the project page and the code folder between 2023-12 and 2025-11, so the dataset folder may be closed too [inferred].
- One form and one agreement cover the whole "NVIDIA NvGaze Dataset". The confirmation gives one folder, so the synthetic and real sets come through the same path [inferred: no separate form found on the archived page].
- Who may apply: the terms are not limited to academic institutions. They address "researchers in the field of eye tracking", they ask for an institution and a job title, and clause 3 mentions groups "within User’s organization or company", so company staff are expected. Each user must sign personally, because clause 3 forbids sharing even within the user's own organization [inferred from the quoted clauses under License].
- No mirror found [searched, not found: https://huggingface.co/api/datasets?search=nvgaze returns an empty list; `gh search repos nvgaze` returns only `czero69/acomoeye-NN`, a training repo that does not host the data]. No sample is offered without the agreement [searched, not found: archived project page, form, NVIDIA pages].
- **Rendering pipeline and eye model (question 6).** The paper promises the code:
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We share dataset, our eye model, and rendering and animation code with the community to allow researchers to easily render synthetic data specific to their hardware setup.
  The only public pointer was the "Repository folder" Drive link. It was added to the page between the 2021-08-02 and 2023-12-07 captures and now redirects to sign-in [confirmed: https://drive.google.com/drive/folders/1GuDI_BINOaXzk5KIDTpVFXLAnGLDxp-4]. The Wayback Machine has no capture of that folder [searched, not found: Wayback CDX for the folder ID]. The GTC 2019 talk says "Dataset and model available" at the project page [confirmed: https://developer.download.nvidia.com/video/gputechconf/gtc/2019/presentation/s9571-nvgaze-anatomy-aware-augmentation-for-low-latency-near-eye-gaze-estimation.pdf, slide 79]. The agreement covers "images, model data and source code", so any code obtained through the form falls under the same research-only, no-redistribution terms. The renderer is Blender with Cycles (see Contents). The eye model came privately from Erroll Wood (SynthesEyes). The public SynthesEyes page offers only the 11,382 rendered images, not the Blender models [confirmed: https://www.cl.cam.ac.uk/research/rainbow/projects/syntheseyes/]. The ten head meshes were bought scans (paper Sec. 3, footnote 2: "Purchased from" 3D Scan Store) [confirmed: https://users.aalto.fi/~laines9/publications/kim2019sigchi_paper.pdf]. Third-party asset terms therefore probably stop NVIDIA from passing on the full head models, even under the agreement [inferred].
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We thank Erroll Wood for providing the Blender eye model from the SynthesEyes dataset [60].
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] Purchased from

### Contents

Sources: the NVIDIA publication page; the paper draft hosted by co-author Samuli Laine at https://users.aalto.fi/~laines9/publications/kim2019sigchi_paper.pdf (marked DRAFT; NVGaze has no arXiv version [searched, not found: web search; the arXiv API returned 403]); and the final ACM text at https://www.doi.org/10.1145/3290605.3300780. The final text is closed access and answers 403 to scripts [confirmed: https://api.semanticscholar.org/graph/v1/paper/DOI:10.1145/3290605.3300780?fields=title,isOpenAccess,openAccessPdf,externalIds reports `"status": "CLOSED"`]. Section numbers below refer to the draft.

- Frames and resolution: 2M images at 1280x960 [confirmed: NVIDIA publication page; draft Sec. 3].
  > [reports/phase0/evidence/nvgaze/research_nvidia_publication.md] a synthetic dataset using anatomically-informed eye and face models with variations in face shape, gaze direction, pupil and iris, skin tone, and external conditions (two million images at 1280x960)
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We rendered 2M infrared images of eyes at 1280 × 960 resolution under active illumination (with 4 simulated IR LEDs) from the view of a virtual, axis-aligned, near-eye gaze tracking camera.
  The GTC slides give a larger rendered count. The public set is the 2M figure [confirmed: GTC slide 27].
  > [reports/phase0/evidence/nvgaze/gtc2019_s9571.txt] 4M Synthetic HD eye images for animated eye (400K images per subject) are generated using Blender on Multi-GPU cluster.
- Renderer: Blender with the Cycles path tracer, about 30 s per image per GPU [confirmed: GTC slide 27; draft Sec. 3].
  > [reports/phase0/evidence/nvgaze/gtc2019_s9571.txt] Render engine used is Cycles as physically accurate path tracer.
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] each image took about 30 seconds to ray trace on a single GPU with shadows, subsurface scattering, reflection, refraction, and anti-aliasing.
- Synthetic subjects: 10 head models, 5 female and 5 male, from 3D scans retouched by Wood et al., with eyeballs rescaled to 24 mm [confirmed: draft Sec. 3]. RIT-Eyes Table 3 lists NVGaze as "10 (5)" subjects, 2M images, 1280 x 960, 4 emitters [confirmed: https://arxiv.org/pdf/2006.03642, Table 3].
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We begin with ten geometric models of real human faces (5 females and 5 males of various ages and ethnic groups)
- Camera: one virtual, axis-aligned (on-axis) near-eye camera, 4 simulated IR LEDs, skin and iris textures adapted for 950 nm IR [confirmed: draft Sec. 3, quoted above]. RIT-Eyes describes it the same way.
  > [reports/phase0/evidence/nvgaze/riteyes_2006.03642.txt] The NVGaze dataset contains 2M synthetic eye images generated using an on-axis camera configuration.
- Variation [confirmed: draft Sec. 3]: the gaze target is a random point on a fixed screen 1 m from the head. Camera slippage is modeled as a "small, random offset" of the head. The pupil ranges from 2 to 8 mm, with a nasal-superior shift of the pupil centre. The eyelid ranges from open to about two-thirds closed. The iris texture is randomly rotated, and the line of sight is offset about 5° from the pupillary axis. The paper gives neither the angular range of gaze nor the size of the slippage offsets [searched, not found: draft Sec. 3, GTC slides, archived project page]. RIT-Eyes imitated NVGaze slippage with ±5 mm camera shifts. That is their estimate, not NVIDIA's [confirmed: https://arxiv.org/pdf/2006.03642, Sec. 4.2].
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] For each sample in our synthetic dataset, we displaced the head including the eye by a small, random offset to model the slippage of a head-mounted camera during use.
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We selected the pupil size from the useful range of 2 mm to 8 mm
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We randomly selected eyelid positions ranging from fully open to roughly two-thirds closed
  > [reports/phase0/evidence/nvgaze/riteyes_2006.03642.txt] Eye camera position was varied ±5 mm along
- Label types [confirmed: draft Sec. 3]: 2D gaze (horizontal and vertical angle), 3D eye location or head position, eyelid state, pupil size, 2D pupil centre, 2D iris centre, and two region maps per frame. The first map labels skin, pupil, iris, sclera, and corneal glints. The second labels pupil, iris, and sclera with the face geometry removed, so occluded regions stay labeled.
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] Each image is labeled with the exact 2D gaze vector, 3D eye location, 2D pupil location, and a segmentation of pupil, iris, and sclera, skin and glints (corneal reflections) allowing novel training strategies.
- Packaging, as seen in third-party loaders [confirmed: https://raw.githubusercontent.com/czero69/acomoeye-NN/master/tools/unzip_images_and_rescale.sh, https://raw.githubusercontent.com/RSKothari/EllSeg/master/dataset_generation/ExtractNVGaze.py, https://raw.githubusercontent.com/czero69/acomoeye-NN/master/tools/nvgaze-syntetic-to-dataset.py]:
  - 40 parts named `nvgaze_{female|male}_{01..05}_public_50K_{1..4}`, each holding `footage_image_data.zip` and `footage_description.csv`.
  - The zip holds `type_img_frame_N.png`, `type_maskWithSkin_frame_N.png`, and `type_maskWithoutSkin_frame_N.png`.
  - 40 x 50K = 2M matches the official count [inferred].
  > [reports/phase0/evidence/nvgaze/acomoeye-NN__tools_unzip_images_and_rescale.sh] 'nvgaze_male_05_public_50K_4'
  > [reports/phase0/evidence/nvgaze/EllSeg__ExtractNVGaze.py] ZipObj = zipfile.ZipFile(os.path.join(PATH_DIR, fName, 'footage_image_data.zip'))
  > [reports/phase0/evidence/nvgaze/EllSeg__ExtractNVGaze.py] str_imName_Mask_woSkin = 'type_maskWithoutSkin_frame_{}.png'.format(imNum_str)
  > [reports/phase0/evidence/nvgaze/acomoeye-NN__tools_nvgaze-syntetic-to-dataset.py] csvNameToRead = "footage_description.csv"
- Download size: neither the host, the form, the paper, nor the slides gives one [searched, not found]. A third-party script handles the data one zip at a time and calls each zip 50 GB. Part sizes are therefore probably about 50 GB, or about 2 TB for all 40 parts [inferred: third-party comment, not checked against the host]. **Over 100 GB.** A single part (50K frames of one head) would be about 50 GB [inferred].
  > [reports/phase0/evidence/nvgaze/acomoeye-NN__tools_unzip_images_and_rescale.sh] # it takes one 50GB zip at a time, copy it form external HDD to local drive,
  > [reports/phase0/evidence/nvgaze/acomoeye-NN__tools_unzip_images_and_rescale.sh] # (this is relatively smaller subset than full zip archive, like 60GB/350GB).
- Subject and session IDs: the head-model ID is in each part's folder name. One public loader parses it as `subject_id` [confirmed: https://raw.githubusercontent.com/dimitris-christodoulou57/Model-aware_3D_Eye_Gaze/main/dataset_generation/ExtractNVGaze.py]. The four parts of one head share an identity, so a split must be by head, not by part [inferred]. Session IDs do not apply to rendered data. The CSV has an eye column (L/R) in field 4 [inferred from the acomoeye converter].
  > [reports/phase0/evidence/nvgaze/ModelAware3DEyeGaze__ExtractNVGaze.py] subject_id = fName.split('_')[2]

### Gaze labels

- Source: rendered ground truth, exact by construction [confirmed: draft Sec. 3, "exact 2D gaze vector" quoted above].
- Frame: the label is a point of regard on a screen 1 m from the virtual head, given as horizontal and vertical angles from a fixed reference eye position. The line of sight passes through the eye's geometric centre, and the pupillary axis is rotated about 5° temporally [confirmed: draft Sec. 3].
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We then chose a randomly selected point of regard on a fixed screen at 1 m from the virtual head. This defined the line of sight, which passes through the geometrical center of the eye.
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We provide the 2D gaze vector (point of regard on a screen, described as horizontal and vertical gaze angle from a constant reference eye position), head position, eye lid states, and pupil size used to generate each image and the 2D iris center and pupil center (for comparison to older work) in the image.
- Sign convention for yaw and pitch: not documented [searched, not found: draft paper, GTC slides, archived project page, form]. A third-party converter reads fields 9 and 10 of `footage_description.csv` as gaze angles in degrees. That is inferred from its `math.radians` call; the column header names were not seen. Another third party notes that NVGaze uses a different notation from a yaw-then-pitch extrinsic rotation [confirmed: https://raw.githubusercontent.com/czero69/acomoeye-NN/master/README.md].
  > [reports/phase0/evidence/nvgaze/acomoeye-NN__tools_nvgaze-syntetic-to-dataset.py] gazeX_deg = math.radians(float(csvAllLines[i].split(',')[9]))
  > [reports/phase0/evidence/nvgaze/acomoeye-NN__README.md] Rotations are applied in order yaw, pitch as extrinsic rotation. Note that it is different notation compared to NVGaze datasets.

### License

- Name: "Participant Agreement for NVIDIA NVGaze Dataset". These are custom NVIDIA terms, not an open license. Original text is in the form header at https://docs.google.com/forms/d/e/1FAIpQLSfQc7CvZ75UWs2AywKao4XFhgfiDhB0VDEL2VmuFlo24P30QQ/viewform [confirmed]. The ACM copyright notice on the paper covers the paper, not the data.
- Quotes:
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] NVIDIA makes the database publicly available solely for the purposes of research subject to the following restrictions.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] User agrees to the following restrictions on use of images, model data and source code from the NVIDIA NvGaze Dataset:
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The NVIDIA NvGaze Dataset is intended for research purposes only and may not be used for any commercial purposes.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The NVIDIA NvGaze Dataset is to be used only for research (development and testing) on algorithms for automated eye tracking.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The NVIDIA NvGaze Dataset is distributed on a not-for-profit basis and the User agrees to make no for-profit use or commercialization of the database without the written permission of legal counsel from NVIDIA.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The User is granted access to the database only for the purpose of their own internal research work. The User will not duplicate, share, publish, modify or copy the NVIDIA NvGaze Dataset in any way, even with other research or development groups within User’s organization or company.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The User will not publish digital copies of any part of the NVIDIA Dynamic Hand Gesture Dataset on any digital recording medium, on any Internet web site or ftp site, or by email, without consent from NVIDIA.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] Any such publication must be sent in electronic format to NVIDIA at: mstengel@nvidia.com and sckim@nvidia.com upon public release or publication.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] User agrees to indemnify, defend, and hold harmless NVIDIA and its Board of Directors, officers, employees and agents, individually and collectively, from any and all losses, expenses, damages, demands and/or claims based upon any such injury or damage (real or alleged)
- Commercial use: **no**. Clauses 1 and 2 above; only written permission from NVIDIA legal counsel would change this.
- Redistribution: **no**. Clause 3 forbids sharing, publishing, modifying, or copying, even inside the user's organization.
- Distributing a model trained on the asset: **unclear**. The agreement never mentions trained models. A commercial model is ruled out by clause 2 ("no for-profit use"). Publishing research weights is neither allowed nor forbidden in the text [inferred]. Written consent from NVIDIA would settle it.
- Other duties: publications that use the data must cite NVGaze and Wood et al. (ICCV 2015) and be emailed to NVIDIA (clause 4). The user also indemnifies NVIDIA (clause 5).
- Defect: the agreement was copied from NVIDIA's hand-gesture dataset agreement. It names "hand gesture (depth, color, and infra-red stereo pair videos ...)" data and, in clause 3, the "NVIDIA Dynamic Hand Gesture Dataset". A lawyer should decide whether that defect weakens clause 3 for NVGaze. We assume it does not.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] NVIDIA retains complete copyright ownership of the hand gesture (depth, color, and infra-red stereo pair videos and ground truth labels) data.

### Unverified items from the brief

- research.md 3.3 "license [미확인, assumed research-only]": **confirmed, and stricter than assumed.** The terms are research-only and non-commercial. They forbid redistribution, forbid sharing inside the user's organization, and require publications to be reported to NVIDIA (quotes above).
- research.md 3.3 "access procedure": **settled.** Access is a click-through Google Form (name, job title, institution, email, consent box) that shows a Drive link on submit. The project page that linked the form is now behind Google sign-in. We did not check whether the Drive link still answers.
- research.md 3.3 size note "2M images (1280x960, on-axis)" (tagged [논문]): **confirmed** [confirmed: NVIDIA publication page; draft Sec. 3; https://arxiv.org/pdf/2006.03642 Table 3].

### Stop conditions

- `STOP: terms`: access needs acceptance of the participant agreement plus a name, job title, institution, and email.
- `STOP: size`: about 2 TB inferred (40 parts of about 50 GB). Even one head (4 parts) would be about 200 GB [inferred].

## NVGaze real

### Access

- The access path, form, steps, and applicant terms are the same as for the synthetic set (see above). One agreement covers the whole "NVIDIA NvGaze Dataset" [confirmed: https://docs.google.com/forms/d/e/1FAIpQLSfQc7CvZ75UWs2AywKao4XFhgfiDhB0VDEL2VmuFlo24P30QQ/viewform].
- Other route: TEyeD names NVGaze ("NNGaze" in its text) among the datasets it absorbs [confirmed: https://arxiv.org/pdf/2102.02115, Sec. 3]. A public loader reads TEyeD files named `NVIDIAAR_{person}_{id}.mp4` [confirmed: https://raw.githubusercontent.com/zhaoyuhsin/Edge-Guided-Near-Eye-Image-Analysis-for-Head-Mounted-Displays/main/dataset_generation/Extract_TEyeD_NvGaze_AR_histo.py]. So the AR part of the real set seems to be inside TEyeD [inferred]. The NVGaze agreement bars redistribution without NVIDIA's consent, and we do not know if TEyeD had it. The TEyeD slice should check this before anyone uses NVGaze frames through TEyeD.
  > [reports/phase0/evidence/nvgaze/teyed_2102.02115.txt] NNGaze, LPW, GIW, ElSe, ExCuSe, and PNET.
  > [reports/phase0/evidence/nvgaze/EdgeGuided__Extract_TEyeD_NvGaze_AR_histo.py] path_pupil_param = os.path.join(PATH_LABEL, "NVIDIAAR_{}_{}.mp4pupil_eli.txt".format(person, id))

### Contents

- Official figure: 35 subjects, 2.5M images at 640x480, IR [confirmed: NVIDIA publication page].
  > [reports/phase0/evidence/nvgaze/research_nvidia_publication.md] a real-world dataset collected with 35 subjects (2.5 million images at 640x480)
- The draft paper (Sec. 4) gives smaller numbers: 1M labeled frames from 30 subjects (10 in a VR headset setup, 20 in an AR-like setup). It describes binocular capture with two 120 Hz on-axis near-eye IR cameras at 640x480 per eye, so one camera per eye [confirmed: draft Sec. 4]. The final text probably updated the counts, but we could not read it because it is closed access.
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We captured a novel binocular dataset consisting of 1M labelled frames from two high-speed (120 Hz) on-axis near-eye infrared cameras of the eyes of real humans at 640 × 480 resolution per eye (Fig. 4).
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We captured images from 30 subjects with variation in gender, ethnicity, age, eye shape, and face shape.
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] The first setup emulates the use case of virtual reality headsets with a constant infrared illumination, where we gathered data from 10 subjects.
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] The second setup emulates a more general use case such as augmented reality with changing infrared illumination to cover uncalibrated lighting conditions, where we gathered data from 20 subjects.
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] wearing a VR headset with integrated infrared cameras or looking at a computer monitor (27” inches at 53cm distance) with a face stabilizer and mounted cameras.
- Hardware: setup 1 was a VR headset with built-in IR cameras and constant IR light. Setup 2 was a 27-inch monitor at 53 cm, with a face rest, mounted cameras, and IR LEDs modulated by a 1 Hz sine [confirmed: draft Sec. 4]. The GTC slides show an on-axis prototype (a modified GearVR with dichroic mirrors) and an off-axis VR prototype [confirmed: GTC slides 13-17].
- Camera position, a conflict:
  - The draft says the paper uses on-axis cameras only.
  - The VRGaze paper says about 260K of the 2.5M frames, from 14 subjects, are off-axis. Its Table 1 counts 49 NVGaze participants [confirmed: https://arxiv.org/pdf/2603.07832, Sec. 3 and Table 1].
  - OpenEDS describes the set as 30 participants recorded at 30 Hz [confirmed: https://arxiv.org/pdf/1905.03702, Sec. 1].
  - The subject count (30, 35, or 49) and the share of off-axis frames are open until the data can be inspected.
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] We exclusively use on-axis camera configurations in this paper because they are known to provide higher quality data.
  > [reports/phase0/evidence/nvgaze/vrgaze_2603.07832.txt] NVGaze [15] offers a larger corpus of 2.5 million frames, yet the majority are also on-axis. Only a small subset of approximately 260K frames from 14 subjects contains off-axis views, and these lack diversity in gaze directions.
  > [reports/phase0/evidence/nvgaze/openeds_1905.03702.txt] consisting of 2.5 million infrared images recorded from 30 participants using an HMD (640x480 at 30 Hz).
- Subsets: a third-party repo trains on separate "NVGaze-AR" and "NVGaze-VR" sets. It reports subject splits of 2 test / 40 train for AR and lists 9 subjects for VR [confirmed: https://raw.githubusercontent.com/czero69/acomoeye-NN/master/README.md, Tables 2 and 3]. The release therefore seems split into AR and VR parts [inferred].
- Subject and session IDs: public loaders read one CSV per subject, named by a two-digit subject number, with `#` comment headers and the columns `imagefile`, `eye`, `gaze_x`, `gaze_y` [confirmed: https://raw.githubusercontent.com/NhanBuiDuc/VR_EyeGaze/main/eval_nvgaze.py]. Subject IDs therefore come with the data [inferred]. Session IDs were not seen [searched, not found: the third-party loaders above, the draft paper]. The draft paper describes 2-second recordings per target trial, but a trial ID in the files is not confirmed.
  > [reports/phase0/evidence/nvgaze/VR_EyeGaze__eval_nvgaze.py] path_to_gt = os.path.join(dataset_path,  str(subject_number).zfill(2) + ".csv")
- Download size: none listed [searched, not found: archived project page, form, paper, slides]. 2.5M frames x 640 x 480 x 1 byte is about 770 GB uncompressed. Lossless PNG would probably stay in the hundreds of GB, so the set is likely over 100 GB [inferred: arithmetic; storage format not confirmed].

### Gaze labels

- Source: **target-based.** For each trial, subjects saw a 5-arcmin letter "E" at a random screen position and had to report its orientation by button press. Wrong answers were discarded and repeated. After a correct answer, 2 s of video were recorded while screen brightness ramped to change pupil size [confirmed: draft Sec. 4].
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] The subject attempted to identify the orientation, which requires looking directly at the target, and then (without looking) selected an appropriate button. When the subject gave an incorrect response, we rejected the image and ran an additional randomized trial.
- Pupil position and blink labels come from NVIDIA's own pupil network, so they are model outputs [confirmed: draft Sec. 4].
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] Gaze direction was labeled as defined in Sec. 3. For the benefit of future work, we also computed the pupil position and blink labels using the pupil estimator described in Sec. 5 and provide those as additional labels.
- Frame: the paper says "as defined in Sec. 3", meaning horizontal and vertical angles of a point of regard. The units and signs of `gaze_x` and `gaze_y` are **not documented** [searched, not found: draft paper, slides, project page]. Third parties disagree. One suggests dividing the real angles by 2 to match the synthetic convention. Another treats them as normalized coordinates and maps them to pixels. Real and synthetic labels may follow different conventions, and Phase 1 must check this with unit tests on real files [inferred].
  > [reports/phase0/evidence/nvgaze/acomoeye-NN__tools_merge-csv-dataset.py] # in case of nvgaze real dataset you may want to divide angels by 2, so it matches 'standard projection definition' used in nvgaze synthetic.
  > [reports/phase0/evidence/nvgaze/VR_EyeGaze__eval_nvgaze.py] label_gaze_x, label_gaze_y = denormalize_gaze_coordinates(label_gaze_x, label_gaze_y, video_shape)
- Reading the paper's numbers: the "generalization error" behind the 2.06° headline applies a per-subject affine calibration (draft Sec. 5). Compare it only with our calibrated condition, not the calibration-free one (research.md section 5).
  > [reports/phase0/evidence/nvgaze/kim2019sigchi_paper.txt] we defined generalization error as the absolute error between the test labels and inferred values transformed according to a per-subject affine calibration transform, computed between the set of inferred values and the set of test labels.

### License

- Same agreement as the synthetic set: "Participant Agreement for NVIDIA NVGaze Dataset", https://docs.google.com/forms/d/e/1FAIpQLSfQc7CvZ75UWs2AywKao4XFhgfiDhB0VDEL2VmuFlo24P30QQ/viewform [confirmed].
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The NVIDIA NvGaze Dataset is a resource for researchers in the field of eye tracking.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The NVIDIA NvGaze Dataset is intended for research purposes only and may not be used for any commercial purposes.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The User is granted access to the database only for the purpose of their own internal research work. The User will not duplicate, share, publish, modify or copy the NVIDIA NvGaze Dataset in any way, even with other research or development groups within User’s organization or company.
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The NVIDIA NvGaze Dataset is distributed on a not-for-profit basis and the User agrees to make no for-profit use or commercialization of the database without the written permission of legal counsel from NVIDIA.
- Commercial use: **no** (clauses 1 and 2).
- Redistribution: **no** (clause 3).
- Distributing a model trained on the asset: **unclear**. A commercial model is barred by clause 2, and non-commercial weights are not addressed [inferred].
- Real subjects appear in the images, so the dignity clause in clause 1 applies as well [confirmed: form].
  > [reports/phase0/evidence/nvgaze/form_participant_agreement.txt] The images in the database must not be used in any way that could compromise the dignity of the human subject depicted in the image.

### Unverified items from the brief

- research.md 3.3 "license [미확인, assumed research-only]": **confirmed, and stricter** (see the synthetic section).
- research.md 3.3 "access procedure": **settled.** It is the same click-through form. We did not check whether the folder behind it still answers.
- research.md 3.3 "2.5M real images (640x480, 35 subjects), IR" (tagged [논문]): **partly confirmed.** NVIDIA's page states 35 subjects and 2.5M images at 640x480. The draft says 30 subjects and 1M frames, and third parties say 30 or 49. The "on-axis" description in research.md (given for the synthetic set) does not fully hold for the real set: VRGaze reports about 260K off-axis frames from 14 subjects.

### Stop conditions

- `STOP: terms`: the same participant agreement and personal details are required.
- Size: no figure published. The set is probably over 100 GB (about 770 GB uncompressed by arithmetic) [inferred]. Treat it as `STOP: size` until the file listing is seen.

## Open questions

- **Does the Drive folder behind the form still answer?** The project page and code folder went private between 2023-12 and 2025-11. Settle it by having someone the operator authorizes accept the agreement, or by emailing the authors. Both steps are outside this worker's fences.
- **Download sizes and part list.** Our figures are third-party estimates (about 50 GB per synthetic part) and arithmetic. Settle with the folder listing after acceptance.
- **Real-set subject count and camera mix** (30, 35, or 49 subjects; about 260K off-axis frames per VRGaze). Settle by reading the final ACM text (closed access) or the released CSVs.
- **Gaze-label units and signs** for both sets, and whether real labels are half-angles or normalized coordinates. Settle by reading the `footage_description.csv` header and the `#` header lines of the real CSVs, then checking against images.
- **May non-commercial trained weights be published?** The agreement is silent. Settle with written consent from NVIDIA (clause 2 names its legal counsel).
- **Does the hand-gesture copy-paste error weaken clause 3?** That is a legal question for counsel. We assumed the clause binds.
- **Is the rendering and animation code, or the eye model, in the post-agreement folder?** The paper promises it, but the public "Repository folder" is behind sign-in. Even if it is there, it falls under the same non-commercial terms. The bought head scans (3D Scan Store) and Wood's eye model would carry their own terms.
- **Did TEyeD get NVIDIA's consent to include NVGaze-AR?** If yes, TEyeD may be a second route to real NVGaze frames. Hand this to the TEyeD slice.
