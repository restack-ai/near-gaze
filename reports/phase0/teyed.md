# Phase 0 slice: teyed (TEyeD, arXiv 2102.02115)

## Summary

| asset | obtainable now | size | subjects | gaze label type | commercial use | stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| TEyeD (Fuhl, Kasneci, Kasneci; arXiv 2102.02115v5) | no. Both hosts in the paper fail on 2026-12-02. The only other route is emailing the first author | not listed anywhere. One archive in 59 volumes. Over 100 GB is likely (inferred) | 132 in paper Table 1. 115 in the released rows and 17 in the withheld rows | model output. Each vector is the optical axis of a 3D eyeball fitted to iris ellipses. No target was used | no | STOP: size (inferred), STOP: terms |

What changes the plan:

- Nobody can download TEyeD today. The arXiv v5 host times out, and the TUM mirror returns 502 for its listing and for every file tried. Older links (SharePoint, FTP) are dead. The last captures of working listings are from 2025-11-17 and 2026-01-07.
- No license for TEyeD itself was found anywhere. Three of the four released folders come from other datasets that have their own terms. NVGaze is research-only and forbids redistribution. LPW is non-commercial. The Dikablis folder includes eye videos of glaucoma and visual-field-loss patients. Treat TEyeD as research-only side data at best.
- The gaze vectors are not ground truth. They come from an eye model fitted to iris ellipses (optical axis, no target, no kappa). Use them as pseudo-labels or ignore them. TEyeD is most useful as a large pool of unlabeled real off-axis IR near-eye video.
- Two of the seven trackers (Look!, Enke GmbH, 6,379,400 frames) were withheld as a hidden test set. They are not in the download.
- The released device closest to a glasses form factor is the GIW Pupil Labs binocular glasses: one IR camera per eye, off-axis, 640x480 at 120 Hz, about 6M frames (inferred, see Contents).

## TEyeD

### Access

- Locations named by the current paper (v5, 6 Jan 2026): a Seafile share at `es-cloud.cs.uni-tuebingen.de/d/8e2ab8c3fdd444e1a135/?p=%2FTEyeDS&mode=list` and an "Alternative Download" at `hctlsrva.edu.sot.tum.de/TEyeDS/` [confirmed: https://arxiv.org/pdf/2102.02115v5, abstract; https://arxiv.org/abs/2102.02115, Comments field]. The URLs are written without a scheme here because they do not answer, and the checker would fail on them.
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] Alternative Download:
- Status on 2026-12-02 (log: `reports/phase0/evidence/teyed/access_checks_2026-12-02.txt`):
  - Seafile host `es-cloud.cs.uni-tuebingen.de`: TCP connections to ports 443 and 80 time out from this machine. A second network (the WebFetch tool) gets `ECONNREFUSED 134.2.10.136:443` [confirmed: probe log]. The last Wayback capture of the TEyeDS listing (2025-11-17) answered 200. It shows a Seafile share named "AlgorithmsAndDataPublic", shared by `wolfgang.fuhl`, path `/TEyeDS/`, with downloads allowed [confirmed: https://web.archive.org/web/20251117025339id_/https://es-cloud.cs.uni-tuebingen.de/d/8e2ab8c3fdd444e1a135/?p=%2FTEyeDS&mode=list]. The file list loads through JavaScript and was not captured, so its contents are unknown [searched, not found: Wayback CDX for the share's dirents API and sub-folders].
    > [reports/phase0/evidence/teyed/wayback_escloud_TEyeDS_20251117.html] <meta property="og:title" content="AlgorithmsAndDataPublic" />
    > [reports/phase0/evidence/teyed/wayback_escloud_TEyeDS_20251117.html] sharedBy: 'wolfgang.fuhl',
    > [reports/phase0/evidence/teyed/wayback_escloud_TEyeDS_20251117.html] canDownload: true,
  - TUM mirror: the host answers with the nginx default page [confirmed: https://hctlsrva.edu.sot.tum.de/]. `/TEyeDS/` and every file under it answer `502 Bad Gateway`, so the proxy route exists and its backend is down [confirmed: probe log].
    > [reports/phase0/evidence/teyed/access_checks_2026-12-02.txt] <center><h1>502 Bad Gateway</h1></center>
  - The Wayback capture of the TUM listing (2026-01-07) shows a plain directory index with `CorruptFilesInZIP.zip`, `file_assignementsGIW.txt` and `TEyeDSComplete.7z.001` to `.059` [confirmed: https://web.archive.org/web/20260107040846id_/https://hctlsrva.edu.sot.tum.de/TEyeDS/].
    > [reports/phase0/evidence/teyed/wayback_tum_TEyeDS_listing_20260107.html] <li><a href="TEyeDSComplete.7z.001">TEyeDSComplete.7z.001</a></li>
    > [reports/phase0/evidence/teyed/wayback_tum_TEyeDS_listing_20260107.html] <li><a href="TEyeDSComplete.7z.059">TEyeDSComplete.7z.059</a></li>
    > [reports/phase0/evidence/teyed/wayback_tum_TEyeDS_listing_20260107.html] <li><a href="CorruptFilesInZIP.zip">CorruptFilesInZIP.zip</a></li>
  - Older routes are dead. The v1/v2 SharePoint folder (`unitc-my.sharepoint.com/:f:/g/personal/iitfu01_cloud_uni-tuebingen_de/EvrNPdtigFVHtCMeFKSyLlUBepOcbX0nEkamweeZa0s9SQ`) answers 404. The v3 anonymous FTP host `nephrit.cs.uni-tuebingen.de` does not answer on port 21 [confirmed: probe log; v1 link: https://arxiv.org/pdf/2102.02115v1; FTP note: https://arxiv.org/pdf/2102.02115v3].
    > [reports/phase0/evidence/teyed/arxiv_2102.02115v3_paper.txt] Download: Just connect via FTP as user TEyeDUser and without password
  - Other Tübingen hosts (`www.hci.uni-tuebingen.de`, `ub01.uni-tuebingen.de`) also time out, but `uni-tuebingen.de` answers [confirmed: https://uni-tuebingen.de/; probe log]. The outage covers several university subnets and may be temporary [inferred].
- History from users: in 2022 the paper link was dead. In 2025 the FTP login worked but held no data. A user advised emailing Wolfgang Fuhl for a new link. In November 2025 and April 2026 users pointed to the es-cloud share [confirmed: https://github.com/Morris88826/TEyeD/issues/1; https://github.com/ycdhqzhiai/Gaze-PFLD/issues/8]. In March 2026 a user found the FTP server unreachable [confirmed: https://github.com/dimitris-christodoulou57/Model-aware_3D_Eye_Gaze/issues/6].
  > [reports/phase0/evidence/teyed/github_Morris88826_TEyeD_issue1.txt] I also logged in to the FTP server but I am unable to find any data there.
  > [reports/phase0/evidence/teyed/github_Morris88826_TEyeD_issue1.txt] You can email Dr. Wolfgang Fuhl to request the new download link.
- Steps when a host works: open the listing and download all 59 volumes, then extract from `.001` with 7-Zip with every volume present. The captures show no login, form or agreement on either host [confirmed: both Wayback captures above]. One user who renamed volume suffixes reports that extraction failed. The mirror also ships `CorruptFilesInZIP.zip`, so expect repair steps [confirmed: https://github.com/ycdhqzhiai/Gaze-PFLD/issues/8].
  > [reports/phase0/evidence/teyed/github_Gaze-PFLD_issue8.txt] I downloaded it to the Windows side. Later, when I encountered issues, I changed the suffix numbers, but the extraction failed.
- Route today: email the first author for a working link. Not done, because a message to someone outside the run needs the operator.
- Who may get it: anyone with the link. No eligibility rule, form or terms page was found [searched, not found: paper v1, v3, v4, v5; arXiv abstract page; Wayback captures of the es-cloud share, the TUM listing and the HCI publication page https://web.archive.org/web/20240416140333id_/https://www.hci.uni-tuebingen.de/publications/fuhl2021teyed/].
- Mirrors: no official mirror [searched, not found: web search for TEyeD on Hugging Face, Kaggle and Zenodo; `gh search repos TEyeD`]. An unofficial Kaggle fork holds about 200 frames from each of about 280 Dikablis videos, 7.44 GB, with segmentation masks only. It is labeled "CC0", but the uploader is not the rights holder (see License) [confirmed: https://www.kaggle.com/api/v1/datasets/view/shivanshpachnanda/teyed-reduced]. One third party has about 185 GB of the data and declines to share it [confirmed: https://github.com/Morris88826/TEyeD/issues/1].

### Contents

- Download size: no size is listed anywhere [searched, not found: paper v1 to v5; Wayback TUM listing, which shows names only; es-cloud capture, which has no file list; GitHub issues]. The total is probably **over 100 GB** [inferred, four facts]:
  1. The mirror splits one archive, `TEyeDSComplete.7z`, into 59 volumes [confirmed: TUM capture above].
  2. A real Dikablis video from TEyeD is MJPEG 384x288 at 25 fps. It is 5,110,652 bytes for 282 frames, about 18 KB per frame [confirmed: https://github.com/jtlicardo/teyed-utils, ffprobe log]. At that rate, the 5,665,053 Dikablis frames alone come to about 103 GB. The 640x480 folders (GIW, NVGaze, LPW, about 8.8M frames) add more. The segmentation-mask videos (for example `iris_seg_2D.mp4`) come on top [inferred: arithmetic].
     > [reports/phase0/evidence/teyed/thirdparty_teyed-utils_sample.txt] size=5110652
  3. One user holds "parts of the dataset" at about 185 GB [confirmed: https://github.com/Morris88826/TEyeD/issues/1].
     > [reports/phase0/evidence/teyed/github_Morris88826_TEyeD_issue1.txt] I have downloaded parts of the dataset(~185Gb) on my local device but I don't know if I have the right to share it.
  4. The GIW authors list their own raw video as 2 TB, and TEyeD carries about 6M GIW frames [confirmed: https://web.archive.org/web/20250411040533id_/http://www.cis.rit.edu/~rsk3900/gaze-in-wild/; https://arxiv.org/abs/2410.08926 Sec. 4].
     > [reports/phase0/evidence/teyed/giw_rit_page_wayback_20250411.txt] Dataset video and image data (2TB): Video data
- Part sizes: the mirror offers no per-subset part. A multi-volume 7z cannot be opened from a subset of volumes, so the smallest download on the mirror is all 59 volumes [inferred]. Earlier releases used a per-folder layout, `TEyeDSSingleFiles/<Dataset>/VIDEOS` and `.../ANNOTATIONS` [confirmed: https://github.com/dimitris-christodoulou57/Model-aware_3D_Eye_Gaze README]. The es-cloud share may still offer it, but its listing was not captured.
  > [reports/phase0/evidence/teyed/thirdparty_model-aware_README.md] from the Dikablis folder (path /TEyeDSSingleFiles/Dikablis)
- Smallest part that still serves the project, if per-folder download returns:
  - LPW, 66 videos and 130,856 frames. The original LPW zip from MPI is 2.4 GB [confirmed: https://www.mpi-inf.mpg.de/departments/computer-vision-and-machine-learning/research/gaze-based-human-computer-interaction/labelled-pupils-in-the-wild-lpw]. TEyeD's own LPW folder size is not listed [searched, not found]. LPW plus TEyeD's LPW annotations is the cheapest real off-axis IR set, but it is non-commercial.
    > [reports/phase0/evidence/teyed/lpw_mpi_page.txt] Please download the full dataset here (2.4 GB).
  - For scale, the best part is the GIW folder: about 6M frames, binocular, closest to glasses. Its size is not listed, and at 640x480 it is probably over 100 GB on its own [inferred].
- Image count: the paper claims over 20 million, and its Table 1 rows sum to 20,867,073 [inferred: arithmetic over the five TEyeD rows of Table 1, https://arxiv.org/pdf/2102.02115v5, Table 1]. Of these, 6,379,400 frames from two trackers are withheld (Sec. 3). The released rows sum to 14,487,673. A later paper by Kasneci's group counts 14.44 million released images [confirmed: https://arxiv.org/abs/2603.17715, Sec. 2.1.2].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] some data (6,379,400 samples collected from the Look! and Enke GmbH eye trackers) was withheld from
  > [reports/phase0/evidence/teyed/arxiv_2603.17715_sam3.txt] The datasets contain 14.44 million images.
- Subjects: Table 1 rows sum to 132 (39 + 1 + 22 + 54 + 16) [inferred: arithmetic]. VRGaze also lists 132 [confirmed: https://arxiv.org/abs/2603.07832, Table 1]. The released rows hold 115 (39 + 22 + 54), and the withheld rows hold 17 (1 + 16) [inferred: row-to-tracker mapping below].
  > [reports/phase0/evidence/teyed/arxiv_2603.07832_vrgaze_layout.txt] TEyeD [7] 2021 No 14 / 132 260K / 20M
- Sources: TEyeD merges NVGaze (written "NNGaze"), LPW, GIW, ElSe, ExCuSe and PNET, plus a driving study [68] and new recordings from Look! and Enke GmbH (Sec. 3). Two trackers sit in VR or AR devices (abstract) [confirmed: https://arxiv.org/pdf/2102.02115v5].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] are NNGaze, LPW, GIW, ElSe, ExCuSe, and PNET.
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] Additionally, the complete data from the study [68] was also carefully annotated.
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] Additional annotated data was recorded with an eye tracker from Enke GmbH and the eye tracker from Look!.
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] was acquired with seven different head-mounted eye trackers. Among them, two eye trackers were integrated into virtual reality (VR) or augmented reality (AR) devices.
- Released folders, as seen in third-party loaders: `Dikablis`, `GazeinTheWild` (files `GW_*`), `LPW`, and NVGaze (`NvGaze-AR`, files `NVIDIAAR_*`). Each holds `VIDEOS/*.mp4` and `ANNOTATIONS/<video>.mp4<type>.txt`. The types include `gaze_vec`, `eye_ball`, `pupil_eli`, `iris_eli`, `pupil_in_iris_eli`, `validity_pupil`, `validity_iris`, `pupil_lm_2D/3D`, `iris_lm_2D/3D` and `lid_lm_2D`, plus mask videos such as `iris_seg_2D.mp4` [confirmed: https://github.com/Morris88826/awesome-eye-data; https://github.com/zhaoyuhsin/Edge-Guided-Near-Eye-Image-Analysis-for-Head-Mounted-Displays/blob/main/dataset_generation/Extract_TEyeD_NvGaze_AR_histo.py; https://github.com/dcnieho/sam3/blob/main/sam_on_teyed_points.py].
  > [reports/phase0/evidence/teyed/thirdparty_awesome-eye-data_preprocess.txt] gaze_df = pd.read_csv(gaze_path, sep=";", usecols=["FRAME", "X", "Y", "Z"])
  > [reports/phase0/evidence/teyed/thirdparty_dcnieho_sam_on_teyed_points.txt] datasets = [fp for f in os.scandir(input_dir) if (fp:=pathlib.Path(f.path)).is_dir() and all((fp/s).is_dir() for s in [vid_dir,gt_dir])]
- Whether the archive carries the source datasets' images is **unclear**. v1 said that for the existing datasets TEyeD gives only links, annotations and converter scripts. An early loader reads LPW and NVGaze-AR frames from the original releases and maps them to TEyeD names with a `fileassignement.txt`. Later loaders (2022 to 2026) read `VIDEOS` for GIW, LPW and NVGaze straight from TEyeD. The 2026 mirror still ships a GIW file-assignment map [confirmed: https://arxiv.org/pdf/2102.02115v1 Sec. 1; https://github.com/zhaoyuhsin/Edge-Guided-Near-Eye-Image-Analysis-for-Head-Mounted-Displays/blob/main/dataset_generation/Extract_TEyeD_LPW_histo.py; https://github.com/dcnieho/sam3/blob/main/sam_on_teyed_points.py].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115v1_paper.txt] TEyeD consists of both new images and image data from existing datasets. For the existing datasets, the link, citation, annotations and converter scripts are provided. Of the more than 20 million images, more than 15 millions are unpublished images, which we are allowed to provide.
  > [reports/phase0/evidence/teyed/thirdparty_edgeguided_extract_teyed.txt] file_assign = os.path.join(PATH_LABEL, 'fileassignement.txt')
- Camera setup per tracker (details and evidence in the subsections below):

| tracker | TEyeD folder | resolution | rate | cameras per eye | position | light | images | subjects | in download |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ergoneers Dikablis | `Dikablis` | 384x288 | 25 Hz (one 60 fps sub-series) | 1, one eye only | off-axis (inferred) | IR (inferred) | 5,665,053 | 39 (Table 1) or 30 (SAM2 paper) | yes |
| Pupil Labs Pupil Pro (LPW) | `LPW` | 640x480 | 95 fps | 1, one eye only | off-axis (inferred) | IR | 130,856 | 22 | yes |
| Pupil Labs binocular glasses (GIW) | `GazeinTheWild` | 640x480 | 120 Hz | 1 per eye, both eyes | off-axis (inferred) | IR | about 6M | 19 (paper), 22 folders | yes |
| NVGaze VR headset | NVGaze | 640x480 | 120 Hz (NVGaze row) | 1 per eye | off-axis per VRGaze, on-axis per NVGaze draft | IR | 264,279 | 14 | yes (unclear if frames or annotations only) |
| NVGaze "AR" setup | `NvGaze-AR` | 640x480 | 120 Hz | 1 per eye | on-axis per NVGaze draft; desk-mounted | IR | not stated | 42 | yes (unclear if frames or annotations only) |
| Look! | none | 320x240 or 640x360 | 60 Hz | not stated | not stated | not stated | 12,184 or 6,367,216 | 1 or 16 | no, withheld |
| Enke GmbH | none | 640x360 or 320x240 | 60 Hz | not stated | not stated | not stated | the other of the two | 16 or 1 | no, withheld |

- Subject and session IDs. There is no subject metadata file and no official split [searched, not found: TUM listing, third-party loaders; confirmed: https://github.com/dimitris-christodoulou57/Model-aware_3D_Eye_Gaze README]. File names follow `<set>_<i>_<j>`. A subject split is possible for three folders and only approximate for Dikablis:
  > [reports/phase0/evidence/teyed/thirdparty_model-aware_README.md] TEyeD does not have a predefined data split
  - GIW: the mirror's map ties each TEyeD index `i` to one GIW subject folder (22 folders, 148 videos). `j` runs over trial and eye (`eye0`, `eye1`), so the subject ID is recoverable [confirmed: https://web.archive.org/web/20260107041055id_/https://hctlsrva.edu.sot.tum.de/TEyeDS/file_assignementsGIW.txt]. The map names files `GWNC_<i>_<j>`. Loaders see `GW_<i>_<j>`, so check the map against the real names [inferred].
    > [reports/phase0/evidence/teyed/wayback_tum_file_assignementsGIW_20260107.txt] 10/1/eye1.mp4 ----> E:/GIWCheckConv/GWNC_2_2.mp4
  - LPW and NVGaze-AR: an early loader builds `LPW_{person}_{id}` and `NVIDIAAR_{person}_{id}` from the original per-person folders, so `i` is the source subject ID [confirmed: Edge-Guided loaders linked above].
    > [reports/phase0/evidence/teyed/thirdparty_edgeguided_extract_teyed.txt] path_iris_param = os.path.join(PATH_LABEL, "LPW_{}_{}.mp4iris_eli.txt".format(person, id))
    > [reports/phase0/evidence/teyed/thirdparty_edgeguided_extract_teyed.txt] path_pupil_param = os.path.join(PATH_LABEL, "NVIDIAAR_{}_{}.mp4pupil_eli.txt".format(person, id))
  - Dikablis: names such as `DikablisSA_1_1`, `DikablisSS_38_1`, `DikablisT_26_13` and `dikablisR_1_1` mark sub-series. No key says whether `i` is a person or whether one person appears in several sub-series [searched, not found: paper, loaders]. The paper's own baseline (v1) split by whole recordings "to avoid the same subjects" in train and validation. Use the same rule: hold out whole `<set>_<i>` groups [inferred].
    > [reports/phase0/evidence/teyed/arxiv_2102.02115v1_paper.txt] In order to avoid the same subjects in the training and validation set, whole recordings were always assigned to either the training or the validation set.

### Contents: Ergoneers Dikablis (folder `Dikablis`)

- Table 1 row: 39 subjects, head-mounted, 25 Hz, 384x288, 5,665,053 images [confirmed: https://arxiv.org/pdf/2102.02115v5, Table 1]. A later paper by Kasneci's group says 30 participants and 423 videos [confirmed: https://arxiv.org/abs/2410.08926, Sec. 3 and 4]. A third-party split also has 423 videos (296 + 64 + 63) [confirmed: https://github.com/jtlicardo/teyed-utils, `splits/`].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] 39 - - 1 25Hz 384 × 288 5,665,053
  > [reports/phase0/evidence/teyed/arxiv_2410.08926_sam2_14M.txt] Recorded at 25 Hz (384 × 288 pixels), it features eye recordings from 30 participants.
- Sources: ElSe, ExCuSe and PupilNet data, plus the on-road driving study [68] (Kasneci et al. 2014). The study used a Dikablis with one eye camera and one scene camera at 25 fps. Its 40 drivers include 10 patients with homonymous visual field defects and 10 glaucoma patients [confirmed: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0087470].
  > [reports/phase0/evidence/teyed/kasneci2014_plosone.txt] A mobile eye tracker (Dikablis, Ergoneers Inc., Manching, Germany) was used to record the eye movements during the driving task.
  > [reports/phase0/evidence/teyed/kasneci2014_plosone.txt] It consists of two cameras: one directed to the subject's eye to record the eye movements, and one directed to the road scene. Eye movements were recorded at a frequency of 25 frames per second.
- A real file confirms it: `DikablisT_26_13.mp4` is MJPEG, 384x288, 25 fps [confirmed: https://github.com/jtlicardo/teyed-utils, ffprobe].
  > [reports/phase0/evidence/teyed/thirdparty_teyed-utils_sample.txt] r_frame_rate=25/1
- One sub-series runs at 60 fps. A third party's chunk of `dikablisR_1_1` keeps the source rate, which is 60 fps [confirmed: https://github.com/Morris88826/awesome-eye-data, `sample_data`, ffprobe]. Its native resolution is unknown. So the folder is not one homogeneous device setting [inferred].
  > [reports/phase0/evidence/teyed/thirdparty_awesome-eye-data_preprocess.txt] Dikablis/dikablisR_1_1/VIDEOS/dikablisR_1_1_chunk_0.mp4: 160,120,60/1
- Camera: one eye camera on a glasses-like head unit, monocular. Off-axis below the eye [inferred: head-mounted tracker; the paper stresses steep viewing angles]. IR [inferred: grayscale dark-pupil images; the paper mentions near-infrared reflections on subjects' glasses].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] reflections in the near-infrared rage of the subject’s glasses are so strong that the eye is no longer visible

### Contents: Pupil Labs Pupil Pro (LPW, folder `LPW`)

- Table 1 row: 22 subjects, 95 Hz, 640x480, 130,856 images [confirmed: https://arxiv.org/pdf/2102.02115v5, Table 1]. The LPW page says 66 videos from 22 participants at about 95 FPS, recorded with a high-speed Pupil Pro dark-pupil tracker [confirmed: MPI LPW page above]. The NVGaze paper calls LPW near-eye IR images with active illumination at 640x480 [confirmed: https://users.aalto.fi/~laines9/publications/kim2019sigchi_paper.pdf, related work].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] 22 - - 1 95Hz 640 × 480 130,856
  > [reports/phase0/evidence/teyed/lpw_mpi_page.txt] The videos in our dataset were recorded from 22 participants in everyday locations at about 95 FPS using a state-of-the-art dark-pupil head-mounted eye tracker.
  > [reports/phase0/evidence/teyed/nvgaze_kim2019sigchi_draft.txt] LPW [56] 131k near-eye IR images with active illumination of 22 subjects at 640×480
- Camera: one eye camera, IR. Off-axis on the Pupil headset arm [inferred: LPW page; Pupil Pro design]. Participants followed a moving red ball, but LPW's original labels are pupil centres, not gaze [confirmed: MPI LPW page].

### Contents: Pupil Labs binocular glasses (GIW, folder `GazeinTheWild`)

- GIW used 120 Hz binocular Pupil Labs eye tracking glasses with 19 participants doing everyday tasks. It provides infrared eye images [confirmed: https://www.nature.com/articles/s41598-020-59251-5].
  > [reports/phase0/evidence/teyed/giw_scirep_s41598-020-59251-5.txt] a 120 Hz binocular Pupil Labs eye tracking glasses (ETG)
  > [reports/phase0/evidence/teyed/giw_scirep_s41598-020-59251-5.txt] includes eye + head rotational velocities (deg/s), infrared eye images and scene imagery (RGB + D)
- TEyeD's GIW folder has 148 videos (eye0 and eye1 from 22 subject folders) and about 6M images at 640x480 [confirmed: TUM file-assignment capture; https://arxiv.org/abs/2410.08926, Sec. 3 and 4]. A third-party chunk of `GW_1_1` runs at 120 fps [confirmed: awesome-eye-data `sample_data`, ffprobe].
  > [reports/phase0/evidence/teyed/arxiv_2410.08926_sam2_14M.txt] Provides naturalistic recordings from 19 participants performing everyday tasks with a mobile eye tracker at 120 Hz (640 × 480 pixels)
  > [reports/phase0/evidence/teyed/arxiv_2410.08926_sam2_14M.txt] 66 clicks for LPW’s 130,856 images, 54 clicks for NVGaze’s 2,264,279 images, 423 clicks for the Dikablis datasets’ more than 5.6 million images, and 148 clicks for GW’s 6 million images.
- Camera: one IR camera per eye on a glasses frame, off-axis below the eye [inferred: Pupil Labs glasses design].
- **Closest to a glasses form factor** among the released devices [inferred]. Like Aria it is a binocular glasses frame with off-axis IR eye cameras. It also has the most frames (about 6M) and natural head-free behaviour. Unlike Aria, the Pupil Labs cameras sit on adjustable arms closer to and lower than the eye, not in the frame rim, so the viewpoint still differs. Dikablis is also a glasses-type unit, but it is monocular, low-resolution and 25 Hz.

### Contents: NVGaze VR headset (NVGaze real, VR part)

- TEyeD's VR tracker is NVGaze's VR set: 264,279 images at 640x480 from 14 participants [confirmed: https://arxiv.org/abs/2410.08926, Sec. 3; https://arxiv.org/abs/2603.17715, Sec. 2.1.2]. VRGaze counts these 14 subjects and 260K frames as TEyeD's "VR off-axis" share [confirmed: https://arxiv.org/abs/2603.07832, Sec. 3 and Table 1].
  > [reports/phase0/evidence/teyed/arxiv_2410.08926_sam2_14M.txt] The real-world dataset includes 264,279 images (640 × 480 pixels) from 14 participants in a VR setting
  > [reports/phase0/evidence/teyed/arxiv_2603.07832_vrgaze_raw.txt] Only a small subset of approximately 260K frames from 14 subjects contains off-axis views
- Camera position conflicts. VRGaze calls these frames off-axis. The NVGaze draft describes 120 Hz on-axis near-eye IR cameras, one per eye, at 640x480 [confirmed: https://users.aalto.fi/~laines9/publications/kim2019sigchi_paper.pdf, Sec. 4]. The two statements could refer to different capture rigs, so check on the real frames.
  > [reports/phase0/evidence/teyed/nvgaze_kim2019sigchi_draft.txt] We captured a novel binocular dataset consisting of 1M labelled frames from two high-speed (120 Hz) on-axis near-eye infrared cameras of the eyes of real humans at 640 × 480 resolution per eye
- TEyeD's Table 1 lists NVGaze as VR and AR, 120 Hz, 640x480, 35 subjects and 2.5M images [confirmed: https://arxiv.org/pdf/2102.02115v5, Table 1]. NVIDIA's page also says 35 subjects [confirmed: https://research.nvidia.com/publication/2019-05_nvgaze-anatomically-informed-dataset-low-latency-near-eye-gaze-estimation].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] NVGaze[70] 35 1 1 - 120Hz 640 × 480 2,500,000
  > [reports/phase0/evidence/teyed/nvgaze_nvidia_publication_page.txt] a real-world dataset collected with 35 subjects (2.5 million images at 640x480)

### Contents: NVGaze "AR" setup (NVGaze real, AR part, folder `NvGaze-AR`)

- 42 participants [confirmed: https://arxiv.org/abs/2603.17715, Sec. 2.1.2]. The image count is not stated separately [searched, not found: TEyeD paper, SAM2 and SAM3 papers]. TEyeD's 120 Hz row (54 subjects, 8,691,764 images, VR + AR + HM) seems to combine GIW, NVGaze VR and NVGaze AR. The subject counts do not add up (19 + 14 + 42 = 75, not 54) [inferred].
  > [reports/phase0/evidence/teyed/arxiv_2603.17715_sam3.txt] TEyeD [Fuhl et al. 2021] consists of NVGaze [Kim et al. 2019], two sets of eye images collected with a VR (14 participants) and an AR (42 participants) device; Gaze-in-wild [Kothari et al. 2020], 19 participants performing everyday tasks with a wearable eye tracker; Labelled pupils in the wild [Tonsen et al. 2016], 22 participants performing everyday tasks with a wearable eye tracker; and a series of Dikablis datasets
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] 54 1 1 1 120Hz 640 × 480 8,691,764
- Device: the NVGaze draft's second setup is not a worn AR display. It is a 27-inch monitor at 53 cm with a face rest, mounted IR cameras and modulated IR light [confirmed: NVGaze draft, Sec. 4]. The cameras are on-axis per the draft and the light is IR.
  > [reports/phase0/evidence/teyed/nvgaze_kim2019sigchi_draft.txt] wearing a VR headset with integrated infrared cameras or looking at a computer monitor (27” inches at 53cm distance) with a face stabilizer and mounted cameras.

### Contents: Look! (withheld)

- Recorded for TEyeD and withheld as a hidden test set together with Enke GmbH, 6,379,400 frames in total (Sec. 3 and 6) [confirmed: https://arxiv.org/pdf/2102.02115v5]. It is not in the download.
- Table 1 has two 60 Hz head-mounted rows that appear nowhere else: 1 subject at 320x240 with 12,184 images, and 16 subjects at 640x360 with 6,367,216 images. They sum to exactly 6,379,400, so they are the Look! and Enke rows. Which row belongs to which tracker is not stated [inferred: arithmetic].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] 1 - - 1 60Hz 320 × 240 12,184
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] 16 - - 1 60Hz 640 × 360 6,367,216
- Camera position, light and cameras per eye: not stated [searched, not found: paper v1 and v5].

### Contents: Enke GmbH (withheld)

- Same status as Look!: withheld test data, not in the download. It is one of the two 60 Hz rows above [confirmed: Sec. 3; inferred: row mapping].
- Camera position, light and cameras per eye: not stated [searched, not found: paper v1 and v5].

### Gaze labels

- Source: **a fitted 3D eye model, not a target.** The eyeball and "optical vector" were fitted per frame from iris ellipses with the method of [31] (Fuhl et al., ETRA 2020). The fit has two variants, a network over several ellipses and an intersection of single-ellipse vectors. A frame is kept when the two agree within 2 px. Otherwise the eyeball is corrected by hand from neighbouring frames (Sec. 5) [confirmed: https://arxiv.org/pdf/2102.02115v5, Sec. 5].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] 3D eyeball and optical vector were annotated based on the approach presented in [31]. However, instead of using the pupil ellipse, we used the iris ellipse since it is only partially affected by corneal refraction.
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] For the second approach, we calculated the minimum intersection point of the individual vectors and the resulting radius.
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] In all other cases, we made manual correction utilizing the preceding and succeeding eyeball parameters.
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] W. Fuhl, H. Gao, and E. Kasneci. Neural networks for optical vector and eye ball parameter estimation.
- What the vector means: the optical axis from eyeball centre through the iris centre, in camera-image terms. It is not the visual axis. There is no per-subject kappa offset and no check against a fixation target [inferred: the paper says "optical vector" and gives no target or calibration step]. Expect per-subject offsets of a few degrees from true gaze [inferred]. VRGaze lists TEyeD as having no point-of-regard labels and warns about label accuracy [confirmed: https://arxiv.org/abs/2603.07832, Sec. 3 and Table 1].
  > [reports/phase0/evidence/teyed/arxiv_2603.07832_vrgaze_raw.txt] but most of it was not collected in a VR environment. Additionally, it was annotated using computational methods and may not provide accurate ground truth.
- The model labels apply to every folder, including the borrowed ones [inferred: the abstract says the gaze vector is given "for all images" and Sec. 5 gives one method]. The source datasets' own labels are separate. NVGaze has target-based labels, but only through NVIDIA's agreement (see the nvgaze slice). LPW has pupil centres only. GIW has calibrated eye-in-head gaze. TEyeD does not carry them over as gaze labels [searched, not found: paper, loaders].
- Accuracy against truth: not reported. Table 4 gives model-versus-annotation errors (2.97° to 5.37°), not errors against a target [searched, not found: https://arxiv.org/pdf/2102.02115v5, Sec. 6 and Tables 3 to 6].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] Each model received five consecutive images as input to estimate the eye ball parameters and the current gaze vector.
- Frame: each recording's own eye-camera image frame. The eyeball centre is the origin with z set to 0, and the 3D landmarks are given relative to it in pixel-scale units (Sec. 4) [confirmed: https://arxiv.org/pdf/2102.02115v5, Sec. 4]. There is no head or world frame, no camera intrinsics or extrinsics, and no left/right normalisation [searched, not found: paper, loaders].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] The z position is not shown because we set the z position for the eye balls to zero. This means that the eyeball center is the origin for the 3D positions of the landmarks and 3D segmentations.
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] As this figure incorporates close-up images of the eye, the depth of every vector favors the direction of the camera.
- File format: `<video>.mp4gaze_vec.txt`, `;`-separated, columns `FRAME;X;Y;Z;`, one unit vector per frame. The sample row (0.2099, -0.1013, 0.9725) has norm 1.000 [confirmed: https://github.com/jtlicardo/teyed-utils, `annotations/`].
  > [reports/phase0/evidence/teyed/thirdparty_teyed-utils_sample.txt] FRAME;X;Y;Z;
  > [reports/phase0/evidence/teyed/thirdparty_teyed-utils_sample.txt] 1;0.209885;-0.101340;0.972460;
- Sign convention: not documented by the authors [searched, not found: paper v1, v3, v4, v5]. Measured on third-party copies of six real recordings (Dikablis, GIW, LPW) [inferred from data; script `data/_phase0/teyed/scripts/gaze_sign_check.py`, log `reports/phase0/evidence/teyed/gaze_sign_check.txt`]:
  - +X follows the pupil to the image right (r = +0.98 to +1.00).
  - +Y follows the pupil downward in the image (r = +0.88 to +0.98).
  - Z is always positive (minimum 0.70), so +Z points from the eye toward the camera.
  - In derived angles, yaw = atan2(X, Z) is positive toward image right, and pitch = atan2(Y, Z) is positive toward image down. With x right, y down and z toward the camera, the frame is left-handed [inferred].
  - Whether image right is the subject's left or right depends on each camera's mounting and any mirroring, and is not documented.
  > [reports/phase0/evidence/teyed/gaze_sign_check.txt] Dikablis/DikablisSA_1_1 n=52618 sentinel_-1_rows=0 corr(gx,px)=+0.988 corr(gy,py)=+0.924 gz_min=+0.801
- Missing vectors are written as `-1;-1;-1`, sometimes on frames whose `validity_pupil` is 1. Filter them (162 such rows in one `dikablisR` recording) [confirmed: gaze sign check log].
- Other labels: fixations, saccades, smooth pursuits and blinks were derived from the same optical vector, then MAM-refined and manually corrected (Sec. 5). They are model outputs too [confirmed: https://arxiv.org/pdf/2102.02115v5, Sec. 5].

### License

- Name: **none found.** No license text, terms page, README or license field exists for TEyeD in any place checked [searched, not found: paper v1, v3, v4 and v5 (search for licen, commercial, permission, terms); arXiv abstract page; Wayback captures of the es-cloud share (2025-11-17), the TUM listing (2026-01-07; 62 entries, none a license or README) and the HCI publication page (2024-04-16); GitHub issues]. The share's file list and the archive's contents were not seen, so a license file inside them cannot be ruled out.
- The arXiv license covers only the paper [confirmed: https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html].
  > [reports/phase0/evidence/teyed/arxiv_nonexclusive_license.txt] I grant arXiv.org a perpetual, non-exclusive license to distribute this article.
- What the paper says about rights: v1 claims permission to provide the unpublished images only. For existing datasets it promised links and converters instead of images (quoted under Contents). The authors also dropped Tobii data over license terms. So they cleared rights per source, not as a whole [inferred].
  > [reports/phase0/evidence/teyed/arxiv_2102.02115_paper.txt] Unfortunately, we could not consider eye images captured with Tobii eye trackers due to prohibitory license agreements.
- The source datasets' own terms still apply to their frames:
  - **NVGaze (VR and AR folders):** NVIDIA's participant agreement allows research only, forbids commercial use, and forbids copying or sharing even inside the user's own organization. It forbids publishing copies without NVIDIA's consent [confirmed: https://docs.google.com/forms/d/e/1FAIpQLSfQc7CvZ75UWs2AywKao4XFhgfiDhB0VDEL2VmuFlo24P30QQ/viewform; read only, nothing submitted]. Nothing shows that TEyeD has NVIDIA's consent to redistribute NVGaze frames [searched, not found: TEyeD paper v1 to v5, listings]. Using NVGaze frames taken from TEyeD would bypass NVIDIA's agreement [inferred].
    > [reports/phase0/evidence/teyed/nvgaze_participant_agreement.txt] The NVIDIA NvGaze Dataset is intended for research purposes only and may not be used for any commercial purposes.
    > [reports/phase0/evidence/teyed/nvgaze_participant_agreement.txt] The User will not duplicate, share, publish, modify or copy the NVIDIA NvGaze Dataset in any way, even with other research or development groups within User’s organization or company.
    > [reports/phase0/evidence/teyed/nvgaze_participant_agreement.txt] The User will not publish digital copies of any part of the NVIDIA Dynamic Hand Gesture Dataset on any digital recording medium, on any Internet web site or ftp site, or by email, without consent from NVIDIA.
  - **LPW:** non-commercial scientific use only [confirmed: MPI LPW page above].
    > [reports/phase0/evidence/teyed/lpw_mpi_page.txt] The data is only to be used for non-commercial scientific purposes.
  - **GIW:** the processed data on figshare (`.mat` files, no eye video) is CC BY 4.0 [confirmed: https://api.figshare.com/v2/articles/11673645; https://api.figshare.com/v2/projects/74580]. The authors' page covers the 2 TB eye-video release with only "Work published with MIT license." It calls the cleaned data "shared publicly in good faith for academic researchers" [confirmed: Wayback GIW page above]. The license of the eye videos themselves is **unclear**.
    > [reports/phase0/evidence/teyed/giw_figshare_11673645.json] "name": "CC BY 4.0",
    > [reports/phase0/evidence/teyed/giw_rit_page_wayback_20250411.txt] Work published with MIT license.
    > [reports/phase0/evidence/teyed/giw_rit_page_wayback_20250411.txt] This data is shared publicly in good faith for academic researchers.
  - **Dikablis sources (ElSe, ExCuSe, PupilNet, driving study):** no data license found. The ElSe paper gives only a password-protected FTP [searched, not found: https://arxiv.org/abs/1511.06575 and PDF, https://arxiv.org/abs/1601.04902]. The driving-study article is CC BY, but that covers the article. Its eye videos include glaucoma and visual-field-loss patients. That is health data under GDPR Art. 9, and reuse beyond the original consent is unknown [confirmed: PLoS article above; inferred: GDPR consequence].
    > [reports/phase0/evidence/teyed/kasneci2014_plosone.txt] ten patients with homonymous visual field defects (HP), including four patients with right (HR) and six patients with left homonymous visual field defects (HL), ten glaucoma patients (GP), and twenty age and gender-related ophthalmologically healthy control subjects (C)
    > [reports/phase0/evidence/teyed/kasneci2014_plosone.txt] This is an open-access article distributed under the terms of the Creative Commons Attribution License
- The Kaggle fork's "CC0" label gives no rights. The uploader is not the rights holder and tells readers to contact the TEyeD authors for any use beyond testing [confirmed: Kaggle API above].
  > [reports/phase0/evidence/teyed/kaggle_teyed_reduced_api.json] Please contact the official TEyeD dataset authors for access to the complete dataset or for any commercial or academic use beyond testing.
- Commercial use: **no.** No license grants it. The NVGaze and LPW parts forbid it. The Dikablis part contains patient data whose consent scope is unknown.
- Redistribution: **no.** No license grants it, and NVIDIA's terms forbid it for the NVGaze part. The one third party holding a copy doubts it may share it.
- Distribution of a model trained on the asset: **unclear.** No text addresses trained models. A commercial model is ruled out for the NVGaze and LPW parts. Publishing research weights trained only on GIW or Dikablis frames is neither allowed nor forbidden in any text found. Written permission from the TEyeD authors, and from NVIDIA for NVGaze, would settle it.

### Unverified items from the brief

The TEyeD row in research.md 3.3 carries no `[미확인]` tag. It states three paper facts and lists three things to check. Verdicts:

- "2천만 장 이상": **true as a paper count, misleading for the download.** 6,379,400 of the about 20.87M frames are withheld. The download holds about 14.4M (see Contents).
- "head-mounted 트래커 7종": **true in the paper, but only five trackers are in the download** (Dikablis, Pupil Pro, Pupil Labs glasses, NVGaze VR, NVGaze AR). Look! and Enke are withheld. NVGaze's "AR" setup was a desk-mounted rig, not a worn device (see Contents).
- "gaze vector·segmentation·landmark": **true, but the gaze vector is a model output** (optical axis of a fitted eye model), not a measured label.
- 용량 (size): **not settled.** No size is published, and the host is down. Probably over 100 GB [inferred].
- 라이선스 (license): **no TEyeD license exists anywhere checked.** The NVGaze and LPW parts are non-commercial by their own terms. Commercial use: no. Redistribution: no. Trained models: unclear.
- 기기별 카메라 구성 (per-device camera setup): **settled for the five released devices, with conflicts noted** (camera table above). Not stated for the two withheld devices.

### Stop conditions

- `STOP: size`. The download is one 59-volume archive with no per-subset parts, and its total is probably well over 100 GB [inferred: Contents]. The exact size is unknown.
- `STOP: terms`. No host serves the data today, and the only working route reported is emailing the first author for a new link. That is a message to someone outside the run. TEyeD also has no license of its own. Its NVGaze frames fall under NVIDIA's agreement, which needs a form and forbids redistribution.
- Nothing was downloaded from TEyeD hosts. The only TEyeD-derived files fetched are third-party GitHub samples: one Dikablis video of 5 MB and 127 MB of resized chunks. They sit under `data/_phase0/teyed/repos/` and are used only to check the format and the sign convention.

## Open questions

- **Where can TEyeD be downloaded today, and how big is it?** Settle by asking Wolfgang Fuhl (University of Tübingen per the v5 author block) for a working link and the volume sizes, or by re-probing the two hosts later. Emailing needs the operator's approval.
- **Is there a license or README inside the archive or the es-cloud share?** Settle by listing the archive (`7z l` on the full volume set) or the share once a host answers. Written terms from the authors would also settle it.
- **Does the current archive carry NVGaze, LPW and GIW frames, or only annotations and converters?** If it carries NVGaze frames, did NVIDIA consent? Settle by listing the archive and asking the authors.
- **May research weights trained on the GIW or Dikablis folders be published?** No text addresses it. Settle with written permission from the TEyeD authors, and from the GIW authors for the eye videos, whose license is unclear.
- **Did the driving-study patients consent to public release and reuse of their eye videos?** Settle with the authors or the study's ethics approval.
- **Which device recorded `dikablisR` (60 fps), and at what native resolution?** Which 60 Hz row is Look! and which is Enke? Settle by inspecting the files and asking the authors.
- **Is NVGaze's VR part on-axis or off-axis, and do NVGaze's subject counts (14 + 42 versus 35 or 49) reconcile with TEyeD's 54-subject row?** Settle by inspecting frames.
- **Does `i` in Dikablis file names identify a person, and do people recur across the SA, SS, T and R sub-series?** Settle with the authors. Until then, split by `<set>_<i>` groups.
- **Does the gaze sign convention (x right, y down, z toward camera) hold for every folder, including NVGaze and both GIW eyes?** Settle with the same correlation check on downloaded files.
