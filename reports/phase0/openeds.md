# Phase 0 slice: openeds (OpenEDS 2019, OpenEDS2020)

Checked on 2026-12-02. Every evidence file named below sits in `reports/phase0/evidence/openeds/`. Larger raw copies (PDFs, API JSON, archived HTML) sit in `data/_phase0/openeds/`. No dataset file was downloaded from any official or unofficial host. No form, email, account, or agreement step was taken.

## Summary

| asset | obtainable now | size | subjects | gaze label type | commercial use | stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| OpenEDS 2019 | no. The challenge page is gone and no live request route was found | not published. Unofficial mirrors are 8.6 to 46.9 GB | 152 | none | no | STOP: terms |
| OpenEDS2020 gaze prediction track | by application, unverified. A 2021 paper names an email address, but the official page said in 2021 that requests had stopped | not published | 80 (32 train / 8 val / 40 test) | model output: a calibrated glint plus segmentation eye tracker, offset-corrected against known targets | no | STOP: terms |
| OpenEDS2020 sparse temporal semantic segmentation track | by application, unverified (same route as the gaze track) | not published | 74 | none (segmentation masks only) | no | STOP: terms |

What changes the plan:

- The only terms found for any OpenEDS release are the challenge Official Rules. They restrict use to the contest and forbid sharing the data. That is stricter than the "research use only" guess in `research.md`.
- OpenEDS2020 is described by its own authors, and by the 2026 VRGaze paper, as on-axis, not off-axis.
- OpenEDS2020 gaze labels are the output of an eye tracker model, not raw target positions. The test labels were never public, and the evaluation server closed in 2020.

## OpenEDS 2019

### Access

- Paper: https://arxiv.org/abs/1905.03702 (arXiv v2). The paper sends readers to a Facebook Research challenge page for a download request [confirmed: https://arxiv.org/abs/1905.03702].
- Old official page: https://research.fb.com/programs/openeds-challenge. It now gives 301 and 302 redirects to the Meta Research home page, so the page is gone [confirmed: https://research.fb.com/programs/openeds-challenge; redirect chain saved in `redirects_challenge_pages.txt`].
  > [reports/phase0/evidence/openeds/redirects_challenge_pages.txt] location: https://research.facebook.com/
- The Meta Research publication slug for the 2019 paper returns only the generic publications list, and its title is "Publications - Meta Research" [confirmed: https://research.facebook.com/publications/openeds-open-eye-dataset/ ; raw HTML in `data/_phase0/openeds/html/`]. A May 2019 Meta blog post still exists, but it only announces the challenge and links back to the dead page [confirmed: https://research.facebook.com/blog/2019/5/facebook-reality-labs-launches-the-open-eye-dataset-challenge/].
- The last good archived copy of the challenge page is from 2021-10-20 [confirmed: https://web.archive.org/web/20211020002338/https://research.fb.com/programs/openeds-challenge]. It gave these access steps:
  1. Read the Official Rules for the chosen challenge (semantic segmentation or synthetic eye generation).
  2. Email name, job title, institution, contact email, and team members to the challenge address. The page says `openedschallenge@fb.com`. The rules say `openedschallenge2019@fb.com`.
  3. Create an EvalAI account and submit results to challenge 353 or 354.

  > [reports/phase0/evidence/openeds/wayback_openeds_challenge_2019_page_20211020.txt] Step 2: Submit the following information to the email address openedschallenge@fb.com to request access to the challenge data (“OpenEDS”):

  > [reports/phase0/evidence/openeds/rules_2019_semantic_segmentation.txt] 1) Submit the following information to the email address openedschallenge2019@fb.com to request access to the Data Set: Name, Job Title, Institution, Contact email, and (if applicable) members of your Team.

  > [reports/phase0/evidence/openeds/rules_2019_semantic_segmentation.txt] (Entrants need to use Dropbox to retrieve the Data Set).
- EvalAI challenge 353 (semantic segmentation) says "Access to data set requires request by email." Its only phase ended on 2019-09-16 [confirmed: https://eval.ai/api/challenges/challenge/353/].
  > [reports/phase0/evidence/openeds/evalai_challenge_353.txt] Access to data set requires request by email.

  > [reports/phase0/evidence/openeds/evalai_challenge_353.txt] phase 740: Semantic Segmentation Challenge-- Test Phase | start_date 2019-05-03T07:00:00Z | end_date 2019-09-16T06:59:59Z | is_active False
- Who could get it: individuals aged 18 or over, or teams of 2 to 10 people that are not a legal entity, from countries outside the listed exclusions. Employees of the sponsor were excluded [confirmed: https://research.fb.com/wp-content/uploads/2019/04/FB-Eye-Tracking-Competition-Rules-1-FINAL.pdf].
  > [reports/phase0/evidence/openeds/rules_2019_semantic_segmentation.txt] an association of not more than ten (10) individuals that does not constitute a legally recognized entity
- Current route: none found. I did not test whether either email address still works, because the fences forbid sending email [searched, not found: research.facebook.com (program, publication, and blog pages), eval.ai challenges 353 and 354, openeyes-workshop.github.io, GitHub `facebookresearch` organization repositories, web search].
- Unofficial mirrors. None of these grants a license. The Official Rules forbid sharing the data, so these uploads are at best of unknown standing and may break the terms. Nothing was downloaded from them.
  - Hugging Face `chitradrishti/OpenEds` (https://huggingface.co/datasets/chitradrishti/OpenEds). One file, `Openedsdata2019.zip`, 46.90 GB. Not gated. No license field. Created 2023-12-15 [confirmed: https://huggingface.co/api/datasets/chitradrishti/OpenEds?blobs=true].
  - Kaggle `soumicksarker/openeds-dataset` (https://www.kaggle.com/datasets/soumicksarker/openeds-dataset). Its description copies the 2019 abstract. The uploader labelled it "GNU Affero General Public License 3.0". The API reports 8,606,347,163 bytes in the list call and 31,680,166,446 bytes in the view call [confirmed: https://www.kaggle.com/api/v1/datasets/list?search=openeds].
  - Kaggle `yakeworld126/openeds` (https://www.kaggle.com/datasets/yakeworld126/openeds). Derived iris labels ("make openEDS iris label based on 3D eyeball model"), labelled CC BY-NC-SA 3.0 IGO, 28 MB [confirmed: https://www.kaggle.com/api/v1/datasets/view/yakeworld126/openeds].
  - Kaggle `nguynphancminh/openeds` (https://www.kaggle.com/datasets/nguynphancminh/openeds) and `rahulvimalkanth/openeds-label-mapping` (https://www.kaggle.com/datasets/rahulvimalkanth/openeds-label-mapping). Small (about 22 MB, and 2 to 7 MB depending on the API call), license "Unknown", contents not described [confirmed: https://www.kaggle.com/api/v1/datasets/list?search=openeds].
  - Kaggle `sabarinathan/vr-eye-region-segmentation` (https://www.kaggle.com/datasets/sabarinathan/vr-eye-region-segmentation). 4.1 to 4.5 GB, labelled CC BY-NC-ND 4.0, no description [confirmed: https://www.kaggle.com/api/v1/datasets/view/sabarinathan/vr-eye-region-segmentation]. It may derive from OpenEDS, which I did not confirm [inferred: the name matches a 2019 third-place team member listed on the archived challenge page].

### Contents

- Subsets and sizes [confirmed: https://arxiv.org/abs/1905.03702, Table 2 and abstract]:

  | subset | train | val | test | total | labels |
  | --- | --- | --- | --- | --- | --- |
  | semantic segmentation (SeSeg) | 8,916 | 2,403 | 1,440 | 12,759 | pixel masks for pupil, iris, sclera, background |
  | unlabelled images (IS) | 193,882 | 57,337 | 1,471 | 252,690 | none |
  | 1.5 s sequences (Seq) | 57,000 | 16,800 | 17,400 | 91,200 | none |
  | corneal topography point clouds (CT) | 178 | 52 | 56 | 286 (143 left/right pairs) | point clouds |
  | identities | 95 | 28 | 29 | 152 | age, sex, glasses metadata |

  > [reports/phase0/evidence/openeds/arxiv_1905.03702_openeds2019.txt] This dataset is compiled from video capture of the eye-region collected from 152 individual participants and is divided into four subsets: (i) 12,759 images with pixel-level annotations for key eye-regions: iris, pupil and sclera (ii) 252,690 unlabelled eye-images, (iii) 91,200 frames from randomly selected video sequence of 1.5 seconds in duration and (iv) 143 pairs of left and right point cloud data compiled from corneal topography of eye regions collected from a subset, 143 out of 152, participants in the study.

  > [reports/phase0/evidence/openeds/arxiv_1905.03702_openeds2019.txt] The latter image and image sequence sets are not accompanied by semantic segmentation annotations.
- The Seq subset is one 300-frame sequence per eye per participant: 600 frames × 95 / 28 / 29 identities = 57,000 / 16,800 / 17,400 [inferred: Table 2 counts divided by identities, with 1.5 s at 200 Hz = 300 frames].
- Total images: 356,649 (arXiv 1905.03702 Table 1).
- Resolution: 400×640. The archived challenge page gives 400×600 for the generative (unlabelled) set, which is probably a typo [confirmed: https://arxiv.org/abs/1905.03702 Sections 2 and 6; https://web.archive.org/web/20211020002338/https://research.fb.com/programs/openeds-challenge].
  > [reports/phase0/evidence/openeds/arxiv_1905.03702_openeds2019.txt] in a large data set of images in high resolution of 400×640.

  > [reports/phase0/evidence/openeds/wayback_openeds_challenge_2019_page_20211020.txt] Generative data set collected with 152 participants of 252,690 images at a resolution 400×600.
- Frame rate: 200 Hz.
- Camera: a custom VR headset with two synchronized eye cameras and infrared illumination [confirmed: https://arxiv.org/abs/1905.03702 Sections 1 and 3]. One camera per eye [inferred: two synchronized cameras, and Table 1 marks "Sync. Left/Right: Yes"].
  > [reports/phase0/evidence/openeds/arxiv_1905.03702_openeds2019.txt] We opt to capture eye-images using a custom-built VR HMD with two synchronized cameras operating at 200Hz under controlled illumination.

  > [reports/phase0/evidence/openeds/arxiv_1905.03702_openeds2019.txt] To ensure eye-safety during our data-collection process, which is important because OpenEDS exposes users’ eyes to infrared light
- On-axis or off-axis, the camera angle, and the IR wavelength are not stated [searched, not found: arXiv 1905.03702 full text, archived 2019 challenge page, both 2019 Official Rules PDFs].
- Download size: no official figure [searched, not found: same places plus EvalAI 353 and 354]. The unofficial mirrors (8.6 to 46.9 GB) suggest it is well under 100 GB [inferred: mirror file sizes; content unverified].
- Subject IDs: yes. Splits are by identity, and the data ship with JSON maps from image to subject for train, val, and test [confirmed: https://web.archive.org/web/20211020002338/https://research.fb.com/programs/openeds-challenge]. The unlabelled IS and Seq sets may mix users across splits [confirmed: https://arxiv.org/abs/1905.03702 Section 6.1]. Session IDs are not described [searched, not found: https://arxiv.org/abs/1905.03702 full text].
  > [reports/phase0/evidence/openeds/arxiv_1905.03702_openeds2019.txt] As outlined above, we choose to split OpenEDS by identity of the study participants

  > [reports/phase0/evidence/openeds/wayback_openeds_challenge_2019_page_20211020.txt] We have provided three JSON files to map the eye images to different subjects in the Train, Val, and Test datasets.

  > [reports/phase0/evidence/openeds/arxiv_1905.03702_openeds2019.txt] can contain images from users contained in sstrain , sstest and ssval .

### Gaze labels

- None. The release has segmentation masks, unlabelled images, sequences, and corneal topography only. The organisers designed the challenge around the lack of gaze labels [confirmed: https://web.archive.org/web/20211020002338/https://research.fb.com/programs/openeds-challenge; https://research.facebook.com/blog/2019/5/facebook-reality-labs-launches-the-open-eye-dataset-challenge/].
  > [reports/phase0/evidence/openeds/wayback_openeds_challenge_2019_page_20211020.txt] In the absence of accurate gaze labels, we propose to advance the state of the art by carefully designing two challenges that combine human annotation of eye features with unlabeled data.

  > [reports/phase0/evidence/openeds/meta_research_blog_2019_openeds_challenge.txt] In the absence of accurate gaze labels, Facebook Reality Labs would like to help advance the state of the art
- Subjects did look at targets during capture ("focusing on specific points"), but no target or gaze values were released [confirmed: https://arxiv.org/abs/1905.03702 Section 3 and Table 2].
- Coordinate frame and yaw/pitch sign: not applicable.
- Segmentation test masks were hidden during the challenge, and the EvalAI phase has been closed since 2019 [confirmed: https://research.fb.com/wp-content/uploads/2019/04/FB-Eye-Tracking-Competition-Rules-1-FINAL.pdf; https://eval.ai/api/challenges/challenge/353/].
  > [reports/phase0/evidence/openeds/rules_2019_semantic_segmentation.txt] The ground truth test data will remain hidden from the Entrants and will be used to score Model performance through the Website per the Criteria.

### License

- Name: no dataset license was found. Use was governed by the challenge Official Rules, which call themselves a binding contract that governs use of OpenEDS:
  - Semantic segmentation rules: https://research.fb.com/wp-content/uploads/2019/04/FB-Eye-Tracking-Competition-Rules-1-FINAL.pdf (still live; redirects to an fbcdn.net PDF).
  - Synthetic eye generation rules: https://research.fb.com/wp-content/uploads/2019/04/FB-Eye-Tracking-Competition-Rules-2-FINAL.pdf.

  You agreed to the rules by sending the access email.

  > [reports/phase0/evidence/openeds/wayback_openeds_challenge_2019_page_20211020.txt] By submitting your request to access OpenEDS, you agree to the Official Rules for the challenge that you are participating in. The Official Rules are a binding contract and govern your use of OpenEDS, and are linked below:

  > [reports/phase0/evidence/openeds/rules_2019_semantic_segmentation.txt] Beginning on May 03, 2019 Entrants can request access to a dataset of images and other information (such as the corneal topography, available for 143 participants) for 152 participants recorded with a head-mounted display under infrared illumination at 200 Hz (the “Data Set”).

  > [reports/phase0/evidence/openeds/rules_2019_semantic_segmentation.txt] Entrants may use the Data Set for this Contest only, and not for any other purpose, and may not share the Data Set with anyone, other than members of their Team, if any.

  > [reports/phase0/evidence/openeds/rules_2019_synthetic_eye_generation.txt] Entrants may use the Data Set for this Contest only, and not for any other purpose, and may not share the Data Set with anyone, other than members of their Team, if any.

  > [reports/phase0/evidence/openeds/rules_2019_semantic_segmentation.txt] Public Distribution: The Entrant may make the Model available to the public via a website or online store, but is not required to do so.

  > [reports/phase0/evidence/openeds/rules_2019_semantic_segmentation.txt] each Entrant grants to the Released Parties (and their agents, successors, and assigns) the irrevocable, transferable, sublicensable, absolute right and permission to use, edit, modify, copy, reproduce, and distribute the Model
- Subject consent covered releasing the images. That is consent, not a license to third parties.
  > [reports/phase0/evidence/openeds/arxiv_1905.03702_openeds2019.txt] These participants have provided written informed consent for releasing their eye images before taking part in the study.
- Commercial use: **no**. The rules allow use for the contest only, and the contest ended on 2019-09-15.
- Redistribution: **no**. The data may not be shared beyond the team.
- Distribution of a model trained on the asset: **unclear**. An entrant could publish its contest Model, and any entry granted Facebook a broad license to that Model. No terms cover a model trained outside the contest after it ended.
- Institutional signature: not required by the published process. The process asked for name, job title, institution, and email, and agreement happened when the request was sent. Entrants had to be individuals or teams that are not a legal entity, so a company could not be the entrant [inferred: eligibility clause quoted in Access].

### Unverified items from the brief

- "라이선스 [미확인, 연구용 한정으로 추정]" (license unverified, guessed research use only). **Corrected.** The terms found are stricter than research use only. They are contest-only, no sharing, for a contest that closed in 2019. No research-use license was found [confirmed: https://research.fb.com/wp-content/uploads/2019/04/FB-Eye-Tracking-Competition-Rules-1-FINAL.pdf].
- "HMD 내 IR 카메라" (IR cameras inside an HMD). **Confirmed**: a custom VR headset with infrared illumination [confirmed: https://arxiv.org/abs/1905.03702 Sections 1 and 3].
- "off-axis". **Not confirmed** for 2019. The paper does not state the camera geometry [searched, not found: https://arxiv.org/abs/1905.03702 full text]. The 2020 authors call their own headset data on-axis; see the OpenEDS2020 sections.
- "12,759장(segmentation subset)" (12,759 images in the segmentation subset). **Confirmed** [confirmed: https://arxiv.org/abs/1905.03702 abstract and Table 2].

### Stop conditions

`STOP: terms`. Access needed an email request, and sending it formed agreement to the Official Rules. Those rules allow contest-only use with no sharing, and no current request route exists. Size is not a stop: no official figure was found, and the mirror sizes are under 100 GB.

## OpenEDS2020 gaze prediction track

### Access

- Papers:
  - arXiv: https://arxiv.org/abs/2005.03876.
  - Journal version: Sensors 2021, 21(14), 4769, at https://www.mdpi.com/1424-8220/21/14/4769.
  - Meta Research copy: https://research.facebook.com/file/3064191233855064/OpenEDS2020-Challenge-on-Gaze-Tracking-for-VR-Dataset-and-Results.pdf, linked from https://research.facebook.com/publications/openeds2020-challenge-on-gaze-tracking-for-vr-dataset-and-results/. That page links only to the paper, not to data [confirmed: https://research.facebook.com/publications/openeds2020-challenge-on-gaze-tracking-for-vr-dataset-and-results/].
- Old official page: https://research.fb.com/programs/openeds-2020-challenge/. It now redirects (301, 302, 302) to the Meta Research home page [confirmed: https://research.fb.com/programs/openeds-2020-challenge/; `redirects_challenge_pages.txt`].
- The last good archived copy, from 2021-09-28, says requests had stopped [confirmed: https://web.archive.org/web/20210928080108/https://research.fb.com/programs/openeds-2020-challenge/].
  > [reports/phase0/evidence/openeds/wayback_openeds_2020_challenge_page_20210928.txt] The OpenEDS Challenge is over and we are no longer soliciting requests for data download
- The journal paper, published in July 2021, still names an email route [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Data Availability Statement].
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] The OpenEDS2020 Dataset, described in this paper, can be accessed upon request by sending an e-mail to openeds2020@fb.com.
- Steps during the challenge. These come from the archived page and the rules at https://research.fb.com/wp-content/uploads/2020/04/Final_Rules_Gaze_Prediction.pdf, which are still live:
  1. Read the Official Rules.
  2. Email name, job title, institution, contact email, and team members to `openeds2020@fb.com`. Sending the email meant agreeing to the rules.
  3. Receive the data through Dropbox.
  4. Register on EvalAI (challenge 605) and upload predictions.

  > [reports/phase0/evidence/openeds/rules_2020_gaze_prediction.txt] 1) Submit the following information to the email address openeds2020@fb.com to request access to the Data Set: Name, Job Title, Institution, Contact email, and (if applicable) members of your Team.

  > [reports/phase0/evidence/openeds/wayback_openeds_2020_challenge_page_20210928.txt] By submitting your request to access OpenEDS, you agree to the Official Rules for the challenge that you are participating in.

  > [reports/phase0/evidence/openeds/rules_2020_gaze_prediction.txt] (Entrants need to use Dropbox to retrieve the Data Set.)
- EvalAI challenge 605 restates that the rules govern use of OpenEDS. Its only phase ended on 2020-07-31 [confirmed: https://eval.ai/api/challenges/challenge/605/ and https://eval.ai/api/challenges/challenge/605/challenge_phase].
  > [reports/phase0/evidence/openeds/evalai_challenge_605.txt] The Official Rules are a binding contract that govern your use of OpenEDS and are linked below

  > [reports/phase0/evidence/openeds/evalai_challenge_605.txt] phase 1282: Test Phase | start_date 2020-04-11T00:00:00Z | end_date 2020-07-31T23:59:59Z | is_active False
- Who could get it: the same eligibility as 2019, meaning individuals or teams that are not a legal entity.
  > [reports/phase0/evidence/openeds/rules_2020_gaze_prediction.txt] an association of not more than ten (10) individuals that does not constitute a legally recognized entity
- Current state: no live official page. The email route is untested because the fences forbid email, and the official page said in 2021 that requests had stopped [searched, not found: research.facebook.com program and publication pages, eval.ai, openeyes-workshop.github.io (it links only to the dead program page), GitHub `facebookresearch`, web search].
- Unofficial mirrors. None grants a license, and the rules forbid sharing. Nothing was downloaded.
  - Hugging Face `phorosyne/OpenEDS_2020_Shards` (https://huggingface.co/datasets/phorosyne/OpenEDS_2020_Shards). MosaicML MDS shards, train 66 files (3.10 GB) and val 18 files (0.77 GB). Not gated. No license or card [confirmed: https://huggingface.co/api/datasets/phorosyne/OpenEDS_2020_Shards?blobs=true].
  - Hugging Face `Conner/openeds-precomputed` (https://huggingface.co/datasets/Conner/openeds-precomputed). Parquet, train 55 files (37.77 GB) and validation 6 files (3.79 GB). Not gated. No card, so its version and content are not identified [confirmed: https://huggingface.co/api/datasets/Conner/openeds-precomputed?blobs=true].
  - No OpenEDS2020 mirror on Kaggle [searched, not found: Kaggle API search for "openeds2020" and "openeds 2020"].

### Contents

- Images and sequences [confirmed: https://arxiv.org/abs/2005.03876 Table I; https://www.mdpi.com/1424-8220/21/14/4769 Table 2]:

  | split | subjects | sequences | images |
  | --- | --- | --- | --- |
  | train | 32 | 1,280 of 100 frames (58,880 sliding 55-frame windows) | 128,000 |
  | val | 8 | 1,280 of 55 frames | 70,400 |
  | test | 40 | 6,400 of 55 frames | 352,000 |
  | total | 80 | 8,960 (66,560 counting windows) | 550,400 |

  > [reports/phase0/evidence/openeds/arxiv_2005.03876_openeds2020.txt] Gaze Prediction Dataset, with up to 66,560 sequences containing 550,400 eye-images and respective gaze vectors

  > [reports/phase0/evidence/openeds/wayback_openeds_2020_challenge_page_20210928.txt] 8,960 video sequences gathered from 80 participants, with 55-100 frames/sequence, for a total of 550,400 frames.

  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] We devised three different subject-independent partitions of our dataset, with 32 subjects for training, 8 for validation and 40 for test.
- Labelled data we could use: train plus val, 198,400 images from 40 subjects [inferred: the test labels are hidden; see Gaze labels].
- Resolution and frame rate: 640×400 (W×H) at 100 Hz [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Section 1].
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] high-resolution eye images (640 × 400 pixels) sampled at 100 Hz with semantic segmentation and gaze direction annotations
- Camera: a VR headset with two synchronized eye-facing IR cameras, one per eye [inferred: two cameras, and each eye was processed individually]. Subjects looked at dot targets on a blank screen.
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] Subjects were asked to wear a VR-HMD, mounted with two synchronized eye-facing IR cameras at a frame rate of 100 Hz, and were recorded while gazing at specific dot patterns displayed on a blank screen with different target movements.
- The authors' own comparison table lists the camera viewpoint as on-axis, and the 2026 VRGaze/GazeShift paper also calls it on-axis [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Table 1; https://arxiv.org/abs/2603.07832 Section 3].
  > [reports/phase0/evidence/openeds/mdpi_sensors_2021_21_4769.txt] 2020) On-axis (1 eye) 1 (VR) 100 640 × 400 87 N

  > [reports/phase0/evidence/openeds/arxiv_2603.07832_gazeshift.txt] OpenEDS2020 [23] provides 550,400 gaze-labeled images from 80 participants; however, all images are captured with on-axis cameras
- Off-axis angle and IR wavelength: not stated [searched, not found: arXiv 2005.03876, Sensors 2021 full text, gaze prediction rules, archived 2020 page].
- Right-eye images were mirrored, so all eyes share one orientation [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Section 3.2.1].
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] Each eye was processed individually, and right eye (from the camera point of view) and respective ground-truth vectors were flipped horizontally to seamlessly augment the data.
- File layout: PNG images per sequence, and one text label file per sequence with lines of `image_id,x,y,z` [inferred: from the first-place team's loader at https://github.com/errorfunc/openeds, excerpt in `github_errorfunc_openeds_excerpt.txt`; not an official description].
- Download size: no official figure [searched, not found: both papers, rules, archived page, EvalAI 605]. The raw 8-bit pixel volume is 550,400 × 640 × 400 ≈ 141 GB before PNG compression, so the compressed download could be near or under 100 GB [inferred: arithmetic, single-channel IR assumed; not verified].
- Subject IDs: the journal paper says the release includes an anonymized subject ID, a sequence ID, the pattern type, 3D target coordinates, 3D point of gaze, and 3D cornea centre. It is not clear whether the challenge-time package (April 2020) had them, since the rules and the archived page do not list them [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Section 3.2.2; searched, not found: rules PDF, archived 2020 page].
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] Besides the eye-image sequences and associated gaze vectors provided for the challenge, we are including additional metadata, namely: type of pattern used (saccade-based or smooth pursuit-based), 3D target coordinates, target status (i.e., if the target is static, moving, or just finished moving to allow for eye catch-up/readjustment), 3D point of gaze, 3D cornea center coordinates, internal (anonymized) subject ID, and sequence ID.

### Gaze labels

- Source: **a model, anchored to targets.** The labels came from these steps:
  1. A hybrid model (a deep segmentation network plus a classical user-calibrated glint model) estimated the gaze vectors.
  2. A 5-frame median filter smoothed them.
  3. Each subject and pattern got an offset correction toward the cornea-to-target vectors.

  The labels are therefore eye-tracker pseudo ground truth, not raw target directions [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Section 3.2.2]. The 3D target coordinates and target status that the journal paper lists would let us rebuild target-based labels for static fixations [inferred: from the metadata list, if the shipped files contain it].
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] Gaze vectors and cornea centers of each eye were obtained using a hybrid model, which combines a deep eye-segmentation model (see Section 4.2) with a classical user-calibrated glint-based model [16], similarly to commercial eye trackers.

  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] An offset correction was further applied to them per subject and pattern, by subtracting the average difference between cornea-to-target vectors and gaze vectors.
- Coordinate frame: a 3D unit vector of the visual axis in headset coordinates. The origin is midway between the two eye boxes. X points left, Y points up, and Z points forward, from the wearer's view [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Section 3.2.2].
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] Each eye image was provided along with its respective ground-truth 3D gaze vector, corresponding to the visual axis, in the headset coordinate system (origin of coordinates located at the midpoint between the eye boxes of left and right eye, and oriented such that X-axis points left, Y-axis points up, and Z-axis points forward, from the person’s perspective).
- Sign convention for yaw and pitch: the data ship 3D vectors, not angles. The baseline converts them to yaw and pitch, but the paper does not give the formula or the signs [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Section 4.1; searched, not found: formula in both papers and rules].
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] First, we convert the ground-truth 3D gaze vectors to 2D spherical coordinates, representing yaw (horizontal component of gaze) and pitch (vertical component of gaze) angles.
- Derived signs: looking left gives +x, up gives +y, and straight ahead gives +z. For right-eye samples, x is mirrored [inferred: from the axis definition and the horizontal flip].
- Two inconsistencies to settle against the real label files:
  - The rules call the labels "pitch and yaw values".
  - The example submission vectors in the rules and on the page have z ≈ −0.98, which contradicts "Z forward" unless they are placeholders.

  > [reports/phase0/evidence/openeds/rules_2020_gaze_prediction.txt] corresponding gaze-direction coordinates, (pitch and yaw values) for eighty (80) participants

  > [reports/phase0/evidence/openeds/rules_2020_gaze_prediction.txt] "t_1": [0.3, 0.2, -0.98],
- Test labels: **not public.** They were hidden during the challenge, along with the last five images of each test sequence. The EvalAI phase closed on 2020-07-31, and no later release of test labels was found [confirmed: https://web.archive.org/web/20210928080108/https://research.fb.com/programs/openeds-2020-challenge/; https://eval.ai/api/challenges/challenge/605/challenge_phase; searched, not found: Sensors 2021 Data Availability and Section 3].
  > [reports/phase0/evidence/openeds/wayback_openeds_2020_challenge_page_20210928.txt] Thus, all ground truth gaze vectors and the last five eye images of each test sequence are hidden from the participants.

  > [reports/phase0/evidence/openeds/rules_2020_gaze_prediction.txt] The ground truth test gaze vectors will remain hidden from the Entrants and will be used to score Model performance through the Website per the Criteria.

### License

- Name: no dataset license was found. Use was governed by the "Facebook OpenEDS Gaze Prediction Challenge Official Rules", https://research.fb.com/wp-content/uploads/2020/04/Final_Rules_Gaze_Prediction.pdf. You agreed to them by sending the access email.
  > [reports/phase0/evidence/openeds/wayback_openeds_2020_challenge_page_20210928.txt] Read the Official Rules for the Sparse Semantic Segmentation Challenge or the Gaze Prediction Challenge. The Official Rules are a binding contract that govern your use of OpenEDS and are linked below:

  > [reports/phase0/evidence/openeds/rules_2020_gaze_prediction.txt] Entrants may use the Data Set for this Contest only, and not for any other purpose, and may not share the Data Set with anyone, other than members of their Team, if any.

  > [reports/phase0/evidence/openeds/rules_2020_gaze_prediction.txt] Participation in this Contest constitutes Entrant’s full and unconditional agreement to and acceptance of these Terms

  > [reports/phase0/evidence/openeds/rules_2020_gaze_prediction.txt] Public Distribution: The Entrant may make the Model available to the public via a website or online store, but is not required to do so.

  > [reports/phase0/evidence/openeds/rules_2020_gaze_prediction.txt] each Entrant grants to the Released Parties (and their agents, successors, and assigns) the irrevocable, transferable, sublicensable, absolute right and permission to use, edit, modify, copy, reproduce, and distribute the Model
- The journal paper calls the dataset "publicly available for the research community", but it publishes no post-challenge terms. Subject consent covered research and commercial purposes, which is not a license to third parties.
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] The dataset, which we make publicly available for the research community, consists of 87 subjects performing several gaze-elicited tasks

  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] These subjects were all recruited internally, and provided written informed consent for using their eye images for research and commercial purposes before taking part in the data collection stage.
- Commercial use: **no**. The rules allow contest-only use, and the contest period ended on 2020-08-01.
- Redistribution: **no**. The data may not be shared beyond the team.
- Distribution of a model trained on the asset: **unclear**. A contest entrant could publish its Model, and any entry granted Facebook a broad license to it. No terms cover use after the contest, and the terms of the email route in the journal paper are unpublished.
- Institutional signature: not required by the published process. The process asked for name, job title, institution, and email, and agreement happened when the request was sent. A company could not be the entrant. The post-challenge email route may come with other terms that I could not see [searched, not found: journal paper, Meta Research pages].

### Unverified items from the brief

- "라이선스 [미확인, 연구용 한정으로 추정]" (license unverified, guessed research use only). **Corrected.** The terms are contest-only and forbid sharing. No research-use license was found. A 2021 paper claims availability "for the research community" but publishes no terms.
- "gaze 라벨이 있는 2020 버전 접근 가능 여부" (whether the 2020 version with gaze labels is obtainable). **Not obtainable through any live official page.** The official page said in September 2021 that requests had stopped, and the old URLs now redirect to the Meta Research home page. The only lead is the `openeds2020@fb.com` address in the 2021 paper, which is untested and would mean agreeing to terms. Ungated unofficial copies exist on Hugging Face but grant no rights.
- "off-axis" (as applied to OpenEDS). **Contradicted for 2020.** The authors list the viewpoint as on-axis [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Table 1].

### Stop conditions

`STOP: terms`. Access needs an email request, and sending it means accepting the Official Rules. Those rules allow contest-only use with no sharing, and the official page stopped taking requests in 2021. Size is not established. The raw pixel arithmetic of about 141 GB is uncompressed, so `STOP: size` is not claimed.

## OpenEDS2020 sparse temporal semantic segmentation track

### Access

- Access is the same as the gaze track: the same dead program page, the same `openeds2020@fb.com` address, Dropbox delivery, and EvalAI challenge 603. The rules are at https://research.fb.com/wp-content/uploads/2020/04/Final_Sparse_Semantic_Segmentation.pdf and are still live. EvalAI phase 1280 ended on 2020-07-31 [confirmed: https://eval.ai/api/challenges/challenge/603/].
  > [reports/phase0/evidence/openeds/rules_2020_sparse_segmentation.txt] 1) Submit the following information to the email address openeds2020@fb.com to request access to the Data Set: Name, Job Title, Institution, Contact email, and (if applicable) members of your Team.

  > [reports/phase0/evidence/openeds/evalai_challenge_603.txt] phase 1280: Test Phase | start_date 2020-04-11T00:00:00Z | end_date 2020-07-31T23:59:59Z | is_active False
- Current route: none live. The archived page's "no longer soliciting requests" applies to both tracks [confirmed: https://web.archive.org/web/20210928080108/https://research.fb.com/programs/openeds-2020-challenge/].
- Unofficial mirrors: none clearly of this track [searched, not found: Hugging Face dataset search for "openeds" and "openeds2020", Kaggle API search]. The Hugging Face shards above may contain any subset.

### Contents

- 200 sequences subsampled to 5 Hz from the 100 Hz recordings, about 150 frames each, 29,476 frames in all, from 74 subjects [confirmed: https://web.archive.org/web/20210928080108/https://research.fb.com/programs/openeds-2020-challenge/; https://arxiv.org/abs/2005.03876 Section IV].
  > [reports/phase0/evidence/openeds/wayback_openeds_2020_challenge_page_20210928.txt] 200 video sequences sampled @5Hz from the original data with ~150 frames/sequence for a total of 29,476 frames.

  > [reports/phase0/evidence/openeds/wayback_openeds_2020_challenge_page_20210928.txt] The sequences are gathered from 74 participants.

  > [reports/phase0/evidence/openeds/arxiv_2005.03876_openeds2020.txt] 2) Eye Segmentation Dataset, consisting of 200 sequences sampled at 5 Hz, with up to 29,500 images, of which 5% contain a semantic segmentation label
- Labelled frames: 2,605 masks in all. 1,605 were given for training, and 5 per sequence (1,000) were hidden for the test [confirmed: https://arxiv.org/abs/2005.03876 Section IV.A; inferred: 2,605 − 1,605 = 1,000 = 200 × 5].
  > [reports/phase0/evidence/openeds/wayback_openeds_2020_challenge_page_20210928.txt] Around five percent of each sequence’s frames contain the semantic segmentation label, for a total of 1,605 semantic segmentation masks.

  > [reports/phase0/evidence/openeds/arxiv_2005.03876_openeds2020.txt] Out of the total 2,605 annotations, we randomly hide 5 samples per sequence as the test samples
- Resolution 640×400. The headset and camera are the same as the gaze track: two synchronized IR cameras, described as on-axis, wavelength not stated [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Sections 1 and 3.1].
- Download size: not published [searched, not found: both papers, rules, archived page].
- Subject IDs: the journal paper says the release adds an internal subject ID per sequence. As with the gaze track, it is unclear whether the challenge-time package had them [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Section 3.3.2].
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] Besides the eye images and associated segmentation masks provided for the challenge, we are also releasing the internal subject ID associated with each sequence, so that sequences corresponding to the same subject can be linked.

### Gaze labels

- None. The track gives pixel masks only. The paper names the mask labels eye region, iris, and pupil; the challenge page numbers them as background 0, sclera 1, iris 2, pupil 3 [confirmed: https://www.mdpi.com/1424-8220/21/14/4769 Section 3.3.2; https://web.archive.org/web/20210928080108/https://research.fb.com/programs/openeds-2020-challenge/].
  > [reports/phase0/evidence/openeds/openeds2020_challenge_results_paper.txt] Human annotations are provided in the form of pixel-level segmentation masks with the following labels: (1) eye region, (2) iris, and (3) pupil.
- The 5 Hz frames come from the same recordings as the gaze track, but no gaze vectors ship with this subset [searched, not found: rules, archived page, both papers].
- Coordinate frame and yaw/pitch sign: not applicable.
- Test masks: hidden during the challenge and not released afterwards.
  > [reports/phase0/evidence/openeds/rules_2020_sparse_segmentation.txt] The ground truth semantic mask for the test Data Set will remain hidden from the Entrants

### License

- Name: no dataset license was found. Use was governed by the "Facebook OpenEDS Sparse Semantic Segmentation Challenge Official Rules", https://research.fb.com/wp-content/uploads/2020/04/Final_Sparse_Semantic_Segmentation.pdf.
  > [reports/phase0/evidence/openeds/rules_2020_sparse_segmentation.txt] Entrants may use the Data Set for this Contest only, and not for any other purpose, and may not share the Data Set with anyone, other than members of their Team, if any.

  > [reports/phase0/evidence/openeds/rules_2020_sparse_segmentation.txt] Entrants may not manually create additional semantic segmentation masks other than what is already given in the Data Set to train the Model.

  > [reports/phase0/evidence/openeds/rules_2020_sparse_segmentation.txt] Public Distribution: The Entrant may make the Model available to the public via a website or online store, but is not required to do so.
- Commercial use: **no**. The rules allow contest-only use.
- Redistribution: **no**. The data may not be shared beyond the team.
- Distribution of a model trained on the asset: **unclear**, for the same reason as the gaze track.
- Institutional signature: not required by the published process, for the same reason as the gaze track.

### Unverified items from the brief

- "라이선스 [미확인, 연구용 한정으로 추정]" (license unverified, guessed research use only). **Corrected** to contest-only use with no sharing (quoted above).
- This track has no gaze labels, so it does not answer the brief's question about a gaze-labelled 2020 version.

### Stop conditions

`STOP: terms`, for the same reasons as the gaze track. Size is not established and is likely small (about 29.5k frames), so `STOP: size` does not apply [inferred: frame count].

## Open questions

- **Does `openeds2020@fb.com` (or `openedschallenge2019@fb.com` / `openedschallenge@fb.com`) still answer, and under what post-challenge terms?** The 2021 journal paper says the data can be had by email, but the official page said in 2021 that requests had stopped. Settling this needs a person to email Meta, which is outside the fences and is an operator decision. Ask for a written data-use agreement covering research use, commercial use, and trained-model release.
- **What exact label files and metadata did the delivered 2020 package contain?** We need to know whether it has subject IDs, target coordinates, the vector sign (the docs say Z forward, but the examples show z ≈ −0.98), and whether labels are 3D vectors or pitch/yaw. Settling this needs the official package, or the dataset README from a person who holds a licensed copy.
- **Is the 2019 camera on-axis or off-axis, what is the IR wavelength, and is the HMD the same as in 2020?** No source states these. Settling them needs an FRL statement or a later paper that describes the headset.
- **Official download sizes for each release.** The figures above come only from mirror metadata (2019) and pixel arithmetic (2020). The official package listing would settle them.
- **What is in the Hugging Face mirrors `Conner/openeds-precomputed` and `phorosyne/OpenEDS_2020_Shards`?** They have no cards. This does not matter for licensing, because mirrors grant no rights either way.
- **Related assets outside this slice, not assessed:**
  - The OpenEDS 2021 challenge used different data: OpenNEEDS gaze/head/hand signals and 3D eye point clouds, under similar "binding contract" rules with `openeds2021@fb.com`.
  - `facebookresearch/OpenSFEDS` (https://github.com/facebookresearch/OpenSFEDS) describes itself as about 2M synthetic near-eye gaze images, and its repository license is GPL-3.0. It may be worth a slice of its own for the synthetic-data phase.
