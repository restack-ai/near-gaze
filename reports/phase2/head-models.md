# Phase 2 slice: head-models (multi-identity head geometry and skin for near-eye renders)

Checked on 2026-12-03 (the evidence headers carry the UTC date, 2026-12-02). No terms were accepted, no account was created, no form or email was sent, nothing was bought, and nothing was rendered. The GPU was not used. Evidence copies are in `reports/phase2/evidence/head-models/`, with a fetch log in `fetch_log.txt` there. Raw pages and the files opened on the CPU are in `data/_phase2/head-models/` (about 400 MB): the MPFB 2.0.18 extension zip and the CC0 `skins01` pack, six ICT-FaceKit OBJ files, one Rocketbox FBX, and the MB-Lab `humanoid_library.blend`. Each of those was free to fetch with no agreement step.

Labels follow `reports/phase0/brief.md`. "Measured" facts are tagged `[confirmed: ...]` with the file I opened, or `[inferred: ...]` when a number rests on an assumption.

## Summary

| asset | obtainable now | distinct identities | separate eyeball geometry | commercial use of renders | distribution of a model trained on renders | stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| MakeHuman / MPFB2 (Blender extension) | yes | parametric, unlimited (sex, age, three-way ethnicity mix, 68 eye-region targets); 23 female + 13 male CC0 skins in two packs | yes (high-poly eye with a glass layer, or low-poly sphere) | yes (CC0 assets; the team claims no rights over output) | yes (CC0 assets; GPL code is not in the output) | none |
| MB-Lab 1.8.1 (archived) | yes | parametric; 8 realistic base characters (4 ethnicities x 2 sexes) | no (eyes are part of the body mesh; eye material only) | yes (license text says renders are not derivatives) | unclear (the license speaks only of renders and 3D models) | none |
| Human Generator V4 (paid add-on) | by purchase ($68 personal, $128 commercial) | parametric with face sliders and a batch generator | yes (an "eye object" in the API) | yes with the $128 commercial licence | unclear (no AI clause) | STOP: purchase |
| ICT-FaceKit (ICT Face Model Light) | yes | statistical: 100 identity PCA modes from light-stage scans | yes (sclera, iris, lacrimal fluid, occlusion, lashes as separate parts) | yes (MIT) | yes (MIT) | none |
| FLAME 2023 Open | after terms (account sign-up on the MPI site) | statistical: 300 shape components from 3,800 head scans | yes (articulated eyeballs) | yes (CC BY 4.0, with a pornography and defamation carve-out) | yes (CC BY 4.0) | STOP: terms |
| FLAME 2017-2023 academic models, FLAME texture space | after terms | as above | yes | no | no | STOP: terms |
| Basel Face Model 2017 / 2019 | after terms (name, institution, email) | statistical, built from 200 neutral face scans | no (face surface) | no | no | STOP: terms |
| Universal Head Model (UHM, Imperial/York) | by application (signed by academic staff) | statistical (LSFM face + LYHM head, with eye and ear models) | yes, per the README | no | no | STOP: terms |
| FaceScape | by application (signed licence by email) | 847 released subjects x 20 expressions; bilinear model | no (scans) | no | no | STOP: terms, STOP: size |
| Headspace dataset / LYHM | by application (university academic only) | 1,519 scanned subjects; LYHM built from 1,212 | no (scans) | no | no | STOP: terms |
| 3D Scan Store retail head packs (Ten24) | by purchase | 6 to 48 heads per bundle; 114 HD and 104 SD heads listed | yes (eyes, lens, wet layer, lashes) | yes for R&D inside the company or one commercial project, depending on licence | unclear (datasets may not be distributed; model not addressed) | STOP: purchase |
| SP-6M (Ten24 enterprise head dataset) | by application ("contact us") | 7,632 scanned individuals | yes in "complete retopologised faces" | yes, per the site summary (licence text not public) | unclear (licence text not public) | STOP: terms |
| Reallusion Character Creator 5 | by purchase, plus an Enterprise licence for AI use | parametric plus content packs | unclear (not checked in a file) | yes for ordinary renders | no without an Enterprise licence | STOP: purchase, STOP: terms |
| MetaHuman (Epic) | after terms (Epic account and Unreal Engine EULA) | parametric, built from Epic's scan database | yes (left and right eye meshes) | yes | no on the current FAQ; Epic announced a change in Oct 2026 that I could not read | STOP: terms |
| Daz Genesis 9 | after terms (free Daz account, $0 starter bundle) | parametric base plus paid characters | yes ("Genesis 9 Eyes" figure, separate tear and lash figures) | yes (two-dimensional works clause) | unclear (AI clause targets content generators) | STOP: terms |
| Microsoft Rocketbox avatars | yes | 115 hand-made characters | no (one mesh; eyes skinned to LEye/REye bones) | yes (MIT) | yes (MIT) | none |

Findings that change the plan:

- **MPFB2 is the only multi-identity head source found that is free, needs no gate, and has no output restriction.** Its assets are CC0, its eyes are separate geometry with a glass (cornea) layer, and an eye IK helper turns the eyes toward a target. Its weak point is skin detail: the CC0 skins are 2048 x 2048 for the whole body, about 2.6 texels per mm around the eye (measured on the base mesh UVs).
- **ICT-FaceKit has the best eye-region geometry under a clean licence (MIT), but no skin texture.** Its `eyeLook*` blendshapes move only the lids and leave the eyeball still (measured), so a renderer can rotate the eyeball and drive the lids from the same gaze. The light model has 0 albedo modes.
- **FLAME 2023 Open moved to CC BY 4.0 in November 2025.** Commercial use is allowed, but the file sits behind a sign-up, and the FLAME texture space stays CC BY-NC-SA.
- **The heads the near-eye literature actually used are 3D Scan Store scans** (SynthesEyes, NVGaze via SynthesEyes, RIT-Eyes). They cost £260 for 48 heads with a personal licence plus £1,000 for the Business R&D option, and the store forbids distributing AI training sets made from renders. Ten24 now sells the same capture pipeline as an enterprise dataset of 7,632 people "licensed for ... AI research", price not public.
- **Every commercial character tool blocks or clouds AI use.** Reallusion forbids it without an Enterprise licence. The MetaHuman FAQ I fetched forbids it. A secondary source says Epic is removing that clause, but I could not read Epic's own change log. Daz and Human Generator do not settle whether a gaze regressor counts.
- **No statistical face model with an academic licence is usable for a commercial path.** BFM, FaceScape, Headspace/LYHM, UHM, and the older FLAME versions are all non-commercial, and most need a signature from university staff.

## MakeHuman / MPFB2

### Access

- MPFB2 is a Blender extension on the official extensions platform, https://extensions.blender.org/add-ons/mpfb/ ("Get Add-on" or "Drag and Drop into Blender"). Version 2.0.18, 43.8 MB, "Blender 4.2 LTS and newer", GPL-3.0-or-later [confirmed: https://extensions.blender.org/add-ons/mpfb/]. I downloaded the zip with no login; its SHA-256 matched the hash in the download URL [confirmed: `data/_phase2/head-models/mpfb/dl/mpfb-2.0.18.zip`].
- Asset packs (skins, eyes materials, body parts) download separately as zips from the MakeHuman site. The page for `skins01` links two mirrors. The primary mirror `files.makehumancommunity.org` answered my script with an "Access Forbidden" page; the second mirror served the 99.4 MB zip [confirmed: https://files2.makehumancommunity.org/asset_packs/skins01/skins01_cc0.zip]. The site's news list carries an item "Banning AI bots by IP", which may explain the block [confirmed: https://static.makehumancommunity.org/about/license.html, news menu].
- Source code: https://github.com/makehumancommunity/mpfb2 [confirmed: README fetched].
- Who: anyone. "There is no requirement to share your email address in order to download" [confirmed: https://static.makehumancommunity.org/mpfb/faq/is_it_really_free.html].
- Price: none [confirmed: same page].

### Contents

- Type: parametric human generator. One base mesh ("hm08") with a fixed vertex count; shape comes from morph targets [confirmed: https://static.makehumancommunity.org/mpfb/docs/assets/concept_basemesh_and_helpers.html]. The bundled `base.obj` has 19,158 vertices and 18,486 faces, including helper geometry for the eyes, lashes, teeth and tongue [confirmed: opened `data/_phase2/head-models/mpfb/ext/data/3dobjs/base.obj`].
- Identity span: randomisation draws gender, age (discrete Baby, Child, Young, Middle age, Old, or continuous), muscle, weight, height, proportions, and a three-way race mix "Asian, Caucasian and African" normalised to sum 1 [confirmed: https://static.makehumancommunity.org/mpfb/docs/randomization/phenotype.html]. A batch makes 1 to 100 characters with per-character seeds stored on the mesh [confirmed: https://static.makehumancommunity.org/mpfb/docs/randomization/batch.html]. The extension ships 68 eye-region targets (34 per side) under `data/targets/eyes` (eye bag, corner, height, push, scale, translate) [confirmed: listed the extracted extension].
- Skins: `skins01` has 23 natural female skins and `skins02` 13 natural male skins, all CC0 [confirmed: https://static.makehumancommunity.org/assets/assetpacks/skins01.html and https://static.makehumancommunity.org/assets/assetpacks/skins02.html]. Every PNG in `skins01` is 2048 x 2048 [confirmed: read the PNG headers in `data/_phase2/head-models/mpfb/skins01`]. Skin randomisation can match skin names to the generated gender, age, and race [confirmed: https://static.makehumancommunity.org/mpfb/docs/randomization/skin.html].
- Eyes: separate eyeball assets, "High poly: This has an outer glass layer which is only visible when using procedural eyes" and "Low poly: This is a simple sphere with only one layer". Eye materials are texture based or procedural [confirmed: https://static.makehumancommunity.org/mpfb/docs/characters/bodyparts.html]. The eyeball meshes are not in the extension zip; they come with the system asset packs [confirmed: no eye OBJ or proxy in the extracted extension]. Iris textures come in `system_eye_materials01` and later packs, CC0 [confirmed: https://static.makehumancommunity.org/assets/assetpacks/system_eye_materials01.html].
- Eyelids, eyelashes, eyebrows: lids are part of the body mesh; lashes and brows are separate body-part assets [confirmed: bodyparts page above; helper groups in `base.obj`].
- Formats and Blender: native Blender extension, Blender 4.2 LTS and newer [confirmed: extension page]. Download sizes: 43.8 MB extension, 99 MB `skins01`, 72 MB `skins02` [confirmed: extension page; skins pages].

### Fit

- Eyeball rotation apart from the head: yes. The eye IK helper makes "the eyes will rotate to points their respective IK target" with the master target parented to none, root, or head [confirmed: https://static.makehumancommunity.org/mpfb/docs/rigging_posing/rig_helpers.html].
- Eyelids following gaze: [searched, not found: MPFB rig-helpers, body-parts, and randomisation docs]. The site advertises "Asset packs with visemes and face units" [confirmed: news menu on https://static.makehumancommunity.org/about/license.html], but I did not open that pack, so whether a lid-follow shape exists is open. A renderer would likely need a driver from the eye bone to lid shape keys [inferred: no such mechanism documented].
- Cornea bulge: the high-poly eye has an outer glass layer [confirmed: bodyparts page]. Whether its curvature is anatomical is [not searched].
- Texture near the eye: about 2.6 texels per mm at 2048 x 2048, or 5.2 at a hypothetical 4096 upscale [inferred: measured UV area against 3D area of the 614 body faces within one eyeball diameter of the left eye helper in `base.obj`, scaled by assuming a 24 mm eyeball]. That is coarse for a camera a few centimetres from the eye, where pores and lashes span many pixels [inferred].
- IR appearance: textures are visible-light albedo; an IR look needs a remap such as RIT-Eyes' use of the red channel [inferred: RIT-Eyes sec. 2, https://arxiv.org/pdf/2006.03642].
- Near-eye renders with MakeHuman or MPFB in a paper: [searched, not found: one web search for MakeHuman, MPFB, FLAME, ICT FaceKit or MetaHuman with near-eye synthetic eye tracking].

### License

- Name and text: split licence. Code GPL-3.0 (MPFB) or AGPL (MakeHuman 1.x); assets CC0 1.0. Original text: https://raw.githubusercontent.com/makehumancommunity/mpfb2/master/LICENSE.md and https://static.makehumancommunity.org/about/license.html.
  > [reports/phase2/evidence/head-models/makehuman_license_page.txt] All core assets are shared under Creative Commons, CC0.
  > [reports/phase2/evidence/head-models/mpfb_license.txt] These assets have been released under CC0 1.0 Universal.
  > [reports/phase2/evidence/head-models/mpfb_license.txt] As the assets have been released under CC0, there is no limitation on what you can do with this combined output.
  > [reports/phase2/evidence/head-models/mpfb_license.txt] The MPFB source (as defined per the above) is released under GPLv3.
  > [reports/phase2/evidence/head-models/mpfb_faq_ai_legal.txt] Yes. The GPL license does not prevent you from using MPFB somewhere in an AI toolchain.
  > [reports/phase2/evidence/head-models/mpfb_extension_page.txt] The addon is GPL and the asset packs are CC0 or CC-BY, so what you make is yours, commercial work included.
  > [reports/phase2/evidence/head-models/mpfb_faq_sell.txt] Note that if you use a third party asset shared under a different license it is your responsibility to fulfill the obligations of that license.
- Code (GPL-3.0): commercial use yes; redistribution yes under GPL; it does not reach renders or models trained on them, per the output clause above.
- Bundled and pack assets (CC0, some packs CC-BY): commercial use **yes**. Redistribution of the asset **yes** (CC0; attribution for any CC-BY pack). Distribution of rendered images **yes**. Distribution of a model trained on renders **yes**. Check each pack's per-asset licence column before use: `skins01` and `skins02` list CC0 on every row [confirmed: skins pages].

### Stop conditions

none. Note for the operator: the primary file mirror blocks scripted downloads, so a human may need to fetch asset packs through a browser.

## MB-Lab

### Access

- Repository https://github.com/animate1978/MB-Lab, archived, last push 2024-07-21 [confirmed: GitHub API]. The README calls 1.8.1 the "Final version of MB-Lab as development has moved onto Charmorph" and requires Blender 4.0.0+ [confirmed: https://raw.githubusercontent.com/animate1978/MB-Lab/master/README.md].
- Steps: download the repository zip and install it as a Blender add-on. Who: anyone. Price: none [confirmed: public GitHub].

### Contents

- Type: parametric character editor (fork of ManuelBastioniLAB). The character list holds 8 realistic human bases, Caucasian, Asian, Afro and Latino, female and male, plus anime, elf and dwarf bases [confirmed: `data/characters_config.json`, saved in `data/_phase2/head-models/mblab/`].
- Parts: one mesh object per base (`MBLab_human_female`, `MBLab_human_male`) with an eye material that has iris and cornea nodes; no separate eye object and no eye bone name found [confirmed: strings of `humanoid_library.blend`; searched, not found: bone names containing "eye"]. A separate face rig exists in `data/face_rig` [confirmed: repository listing].
- Textures: body albedo 2048 x 2048 for the whole body; eye albedo 4096 x 4096 [confirmed: PNG headers of `hum_f_cauc_albedo.png` and `eyes_albedo.png` read over HTTP range].
- Size: repository about 215 MB [confirmed: GitHub API `size` 220006 KB].

### Fit

- Eyeball rotation apart from the head: unclear. Eyes are in the body mesh, and I found no eye bone [confirmed: as above]. The face rig may add one [not searched].
- Eyelids following gaze: [not searched].
- Texture near the eye: same order as MPFB, a 2048 body atlas [inferred: same atlas size, not measured on the UVs].
- Near-eye renders in a paper: [searched, not found: same single search as MPFB].

### License

- Name and text: code GPL-3.0, data AGPL-3.0, generated 3D models AGPL-3.0, renders free. Original text: https://raw.githubusercontent.com/animate1978/MB-Lab/master/license.txt and https://mb-lab-docs.readthedocs.io/en/latest/license.html.
  > [reports/phase2/evidence/head-models/mblab_license_txt.txt] (for example .obj and .mtl), all the images and all the json files are released under GNU Affero General Public License 3.
  > [reports/phase2/evidence/head-models/mblab_license_txt.txt] Rendered two-dimensional images or two-dimensional videos of a scene that includes 3D models generated with ManuelbastioniLAB are not considered a derived product of the licensed 3D database and 3D base models.
  > [reports/phase2/evidence/head-models/mblab_license_txt.txt] Also the author of the 2D rendering can use any license for the two-dimensional image/video created by him and of course he can use his two-dimensional image/video for commercial projects.
  > [reports/phase2/evidence/head-models/mblab_license_txt.txt] [*] For example, an orthographic rendering of a shadeless plane with lab textures on it, will be considered as reverse engineering scene for textures extraction.
- Commercial use: **yes** for renders.
- Redistribution of the asset: **yes** under AGPL-3.0 only.
- Distribution of rendered images: **yes**, as long as the scene is not a texture-extraction setup. A close-up of one eye region is not that example, but it is the closest case to it [inferred].
- Distribution of a model trained on renders: **unclear**. The licence speaks of 3D models and 2D renders only [inferred].

### Stop conditions

none. The project is archived, so bugs will not be fixed.

## Human Generator V4

### Access

- Sold on Superhive (formerly Blender Market): https://superhivemarket.com/products/humgen3d. Commercial Use $128, Personal/Portfolio Use $68, Blender 3.6 to 5.2 [confirmed: product page]. The vendor's page states the same prices and offers a limited trial by email [confirmed: https://humgen3d.com/pricing].
- Who: any buyer; one licence per user [confirmed: https://humgen3d.com/docs/faq/human-generator-asset-license].

### Contents

- Type: parametric generator with face sliders, randomisation, a batch generator, and a Python API [confirmed: https://humgen3d.com/docs/guide/face, https://humgen3d.com/docs/batch, https://humgen3d.com/docs/api].
- Skin: "each at 4 resolution levels"; 4K by default, 8K in an optional pack included with the purchase [confirmed: https://humgen3d.com/docs/guide/skin].
- Eyes: an eye object with iris and sclera colour controls [confirmed: https://humgen3d.com/docs/api/human, "Subclass used to access and change the eye object and material."; https://humgen3d.com/docs/guide/skin].
- Number of base humans, download size, eyelid rig: [not searched; the product files are behind the purchase].

### Fit

- Eyeball rotation, lid follow, texture near the eye: [not searched: needs the purchased files]. 4K or 8K full-body maps would give roughly 2 to 4 times MPFB's 2.6 texels per mm if the UV layout is similar [inferred: resolution ratio only].
- Near-eye renders in a paper: [searched, not found: same single search].

### License

- Name and text: add-on GPL; digital assets under the "Human Generator Asset License", https://humgen3d.com/docs/faq/human-generator-asset-license; summary at https://humgen3d.com/docs/faq/license-faq.
  > [reports/phase2/evidence/head-models/humgen_asset_license.txt] This license does not cover the use of the Human Generator add-on and source code, these are licensed under the GNU General Public License.
  > [reports/phase2/evidence/head-models/humgen_asset_license.txt] Use of assets in commercial software and video games, provided that the Product cannot be extracted and re-used by the end-users.
  > [reports/phase2/evidence/head-models/humgen_asset_license.txt] License does not allow sharing/selling the digital assets in a way they can be extracted and re-used, this includes any modified digital asset derived from the original the Product.
- Commercial use: **yes** with the commercial licence; **no** with the personal one ("Commercial renders/animations" is "No" for personal in the summary table) [confirmed: license FAQ].
- Redistribution of the asset: **no**.
- Distribution of rendered images: **yes** with the commercial licence.
- Distribution of a model trained on renders: **unclear**. Neither licence page mentions AI, machine learning, or datasets [searched, not found: asset license, license FAQ, pricing FAQ].

### Stop conditions

STOP: purchase ($68 or $128, [confirmed: https://humgen3d.com/pricing]).

## ICT-FaceKit (ICT Face Model Light)

### Access

- Repository https://github.com/ICT-VGL/ICT-FaceKit, MIT, last push 2020-12-01, about 222 MB [confirmed: GitHub API]. Clone or download; no gate. Who: anyone. Price: none.
- The "Full ICT Face Model" (albedo, displacement, FBX rig) "will be released under a different USC specific license" and is reached by contacting the authors [confirmed: https://raw.githubusercontent.com/ICT-VGL/ICT-FaceKit/master/README.md].

### Contents

- Type: statistical (linear morphable) face and head model from light-stage scans. "ICT Face Model Light includes a set of 100 PCA modes of linear morph targets", plus 53 ARKit-style expression shapes [confirmed: README].
- Parts, as separate vertex ranges of one 26,719-vertex topology: face, head and neck, mouth socket, eye sockets, gums and tongue, teeth, eyeball left and right (sclera and iris), lacrimal fluid, eye blend, eye occlusion, eyelashes [confirmed: README table]. A `PupilDilate_L/R` shape exists [confirmed: repository `FaceXModel/` listing].
- Textures: none in the light model ("#PCA Identity albedo modes" 0) [confirmed: README].
- Files: `FaceXModel/` holds 160 files, 386 MiB of OBJ (neutral mesh, `identity000`-`identity099`, expression shapes) [confirmed: GitHub API]. Python scripts read and sample the model [confirmed: README]. The `Blender/Scripts/ICTFaceKit.py` script (4 KB) is the only Blender entry point [confirmed: GitHub API]; supported Blender versions are not stated [searched, not found: README].

### Fit

- Eyeball rotation apart from the head: possible by rotating the eyeball vertex range as a rigid part. The `eyeLookUp_L`, `eyeLookDown_L`, and `eyeLookOut_L` shapes move 0.000 units on every left-eyeball vertex and up to 0.37, 0.77, and 0.26 units on skin within 1.5 eyeball widths of the eye, and 0.000 on skin farther than 3 eyeball widths [confirmed: compared the OBJ files in `data/_phase2/head-models/ict/` against `generic_neutral_mesh.obj`]. So the shapes are lid-follow corrections, and the eyeball itself must be rotated by the renderer [inferred].
- Eyelids following gaze: yes, through those `eyeLook*` shapes weighted by the gaze angle [inferred: from the measurement above]. The README maps them to FACS AU61 to AU64 [confirmed: README].
- Pupil: `PupilDilate_L` moves eyeball vertices by up to 0.48 units and no skin [confirmed: same comparison].
- Texture near the eye: none supplied; skin must come from another source or a procedural shader [confirmed: README albedo modes 0].
- Near-eye renders in a paper: [searched, not found: same single search].

### License

- Name and text: MIT, https://raw.githubusercontent.com/ICT-VGL/ICT-FaceKit/master/LICENSE.
  > [reports/phase2/evidence/head-models/ictfacekit_license.txt] MIT License Copyright (c) 2020 USC Institute for Creative Technologies
  > [reports/phase2/evidence/head-models/ictfacekit_license.txt] to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software
  > [reports/phase2/evidence/head-models/ictfacekit_readme.txt] ICT-FaceKit is released under the MIT license.
  > [reports/phase2/evidence/head-models/ictfacekit_readme.txt] The full model will be released under a different USC specific license.
- The MIT grant covers the whole repository, including the model files ("this software and associated documentation files") [inferred: no separate data licence in the repository].
- Commercial use: **yes**. Redistribution of the asset: **yes** (keep the notice). Distribution of rendered images: **yes**. Distribution of a model trained on renders: **yes**.
- Light-stage scan subjects' consent for derived identities: [not searched].

### Stop conditions

none.

## FLAME (2023 Open and academic versions)

### Access

- Site https://flame.is.tue.mpg.de/. The FLAME 2023 Open download link (https://download.is.tue.mpg.de/download.php?domain=flame&sfile=FLAME2023Open.zip) returns the sign-in page to an anonymous request [confirmed: fetched it, saved as `flame_open_download_link.txt`]. The home page says "Please sign up and agree to the license for access to the model or registered D3DFACS data." [confirmed: https://flame.is.tue.mpg.de/].
- Steps: register an account on the MPI site, sign in, accept the licence, download. Who: anyone who registers for the Open model; the academic models are non-commercial only.
- Price: none. Download size: [searched, not found: home and licence pages].
- A third-party FLAME Blender add-on is listed in a web search result (https://github.com/hannesdelbeke/FLAME-Blender-Add-on) [inferred: search listing only; I did not read the repository or its licence]. The official "FLAME Blender Add-on (FLAME 2020)" is under the academic licence [confirmed: https://flame.is.tue.mpg.de/modellicense.html].

### Contents

- Type: statistical head model. "FLAME uses a linear shape space trained from 3800 scans of human heads", with "an articulated jaw, neck, and eyeballs" [confirmed: home page]. 300 shape and 100 expression components [confirmed: home page, viewer description].
- Eye region: "05/23: Updated FLAME with revised eye region (FLAME2023)"; the Open model is FLAME 2023 with a converter for expression parameters [confirmed: home page news].
- Texture: a separate FLAME texture space under CC BY-NC-SA 4.0 [confirmed: https://flame.is.tue.mpg.de/texturelicense.html].
- Mesh resolution and eyelid shapes: [inferred: from memory, not fetched] FLAME has about 5,000 vertices, which is coarse around the lids.

### Fit

- Eyeball rotation: yes, articulated eyeballs [confirmed: home page].
- Eyelids following gaze: [not searched: needs the model file].
- Texture near the eye: commercial path has none; the texture space is non-commercial [confirmed: texture licence].
- Near-eye renders in a paper: [searched, not found: same single search].

### License

- FLAME 2023 Open: CC BY 4.0 with extra use limits, https://flame.is.tue.mpg.de/modellicense.html.
  > [reports/phase2/evidence/head-models/flame_home.txt] 11/25: Released FLAME 2023 Open Model with the Open Source License (CC-BY-4.0); previous versions are only available for non-commercial research purposes.
  > [reports/phase2/evidence/head-models/flame_license.txt] The following license applies ONLY to the FLAME 2023 Open model; all other models are covered by the non-commercial license above.
  > [reports/phase2/evidence/head-models/flame_license.txt] The FLAME model is under a Creative Commons Attribution license. Hence, Max-Planck grants you the right to share and adapt the model for any purpose, including commercial use under following terms:
  > [reports/phase2/evidence/head-models/flame_license.txt] The model may not be used for pornographic purposes or to generate pornographic material whether commercial or not.
  - Commercial use **yes**; redistribution of the asset **yes** with credit; distribution of rendered images **yes**; distribution of a model trained on renders **yes** [inferred: CC BY grants "any purpose"; the carve-outs do not cover gaze estimation].
- FLAME 2017, 2019, 2020, 2023 and the Blender add-on: academic licence.
  > [reports/phase2/evidence/head-models/flame_license.txt] The following license applies to these models only: FLAME 2017, FLAME 2019, FLAME 2020, FLAME 2023, FLAME Blender Add-on (FLAME 2020)
  > [reports/phase2/evidence/head-models/flame_license.txt] This license also prohibits the use of the Software to train methods/ algorithms/neural networks/etc. for commercial, pornographic, military, surveillance, or defamatory use of any kind.
  - Commercial use **no**; redistribution **no**; rendered images **unclear** for publication, **no** for commercial use; trained model **no** for commercial use.
- Texture space: CC BY-NC-SA 4.0.
  > [reports/phase2/evidence/head-models/flame_texture_license.txt] The Texture is under a Creative Commons BY-NC-SA 4.0 license.
  - Commercial use **no**; redistribution **yes** non-commercially under the same licence; rendered images **yes** non-commercially; trained model **unclear**.

### Stop conditions

STOP: terms. The Open model needs an account on the MPI site, which the brief forbids me to create. The operator would create it.

## Basel Face Model 2017 / 2019

### Access

- https://faces.dmi.unibas.ch/bfm/bfm2019.html (and the 2017 page). Steps: tick the licence box, give "your real full name, institution, and valid e-mail address", solve a captcha; credentials and the link come by email [confirmed: page]. Commercial licences through Unitectra [confirmed: page].
- Licence PDF: https://faces.dmi.unibas.ch/bfm/BFM2019_NonCommercial_License_Agreement.pdf.

### Contents

- Type: statistical face model. BFM 2017 is built from "100 male and 100 female shape examples", the same number of colour examples, and 160 expression examples [confirmed: https://arxiv.org/pdf/1709.08398, sec. IV (Data)].
- Eyes: face surface only; no eyeball geometry [inferred: the paper models the face surface; I did not open the model file]. Size: [not searched].

### Fit

- No separate eyeball, no lid-follow shapes, and per-vertex colour rather than a high-resolution texture [inferred: from the paper's shape-and-colour model]. Poor fit for a near-eye render.

### License

- BFM non-commercial licence.
  > [reports/phase2/evidence/head-models/bfm2019_page.txt] NON-COMMERCIAL USE: The license granted is for internal, non-commercial research, evaluation or testing purposes only.
  > [reports/phase2/evidence/head-models/bfm2019_page.txt] NO DISTRIBUTION: You are not allowed to sublicense or distribute the DATA in whole or in part to any third party.
  > [reports/phase2/evidence/head-models/bfm2019_license_agreement.txt] 3.3 LICENSEE shall not reverse engineer, disassemble or modify the DATA, or create derivatives
- Commercial use **no**. Redistribution **no**. Distribution of rendered images **unclear** (derivatives are barred). Distribution of a model trained on renders **no** for any for-profit purpose.

### Stop conditions

STOP: terms (licence acceptance plus name and email).

## Universal Head Model (UHM)

### Access

- https://github.com/steliosploumpis/Universal_Head_3DMM. A user agreement (`user_agreement.pdf` in the repository) must be "completed by a full-time academic staff member (not a student) or a craniofacial clinician", signed, and emailed; the README then points to a Google Drive file [confirmed: README]. I did not open the Drive link.

### Contents

- Type: statistical head model combining LSFM (face) and LYHM (head), "the most complete 3DMM of the human head to date that includes face, cranium, ears, eyes, teeth and tongue", with eye and eye-region models and gaze and eye colour parameters [confirmed: README abstract]. Size and formats: [not searched].

### Fit

- Has an eye model, so gaze can be posed [confirmed: README]. Lid follow and texture resolution: [not searched].

### License

- User agreement, research and education only.
  > [reports/phase2/evidence/head-models/uhm_readme.txt] 1. The models are used for non-commercial research and education purposes only.
  > [reports/phase2/evidence/head-models/uhm_readme.txt] 2. You agree not copy, sell, trade, or exploit the model for any commercial purposes.
- Commercial use **no**. Redistribution **no**. Rendered images **unclear** for research publication, **no** commercially. Trained model **no** commercially.

### Stop conditions

STOP: terms (signed agreement by academic staff).

## FaceScape

### Access

- Project page https://nju-3dv.github.io/projects/FaceScape/; the old site at facescape.nju.edu.cn "has been decommissioned" [confirmed: project page; the old host did not resolve from here]. Tools: https://github.com/zhuhao-nju/facescape.
- Steps: complete the licence agreement and email it with the subject "[FaceScape Dataset Request]"; downloads are on Google Drive or Baidu Netdisk. Students must ask a supervisor [confirmed: project page].

### Contents

- Type: library of registered face scans plus a bilinear model. 847 released subjects x 20 expressions = 16,940 models, "roughly 90% of the complete data"; TU models 120 GB; bilinear model 4.67 GB with 50 or 300 identity parameters; textures and displacement maps "reach 4K resolution" [confirmed: project page].
- Eye texture privacy: "some of the model's texture maps (index: 360 - 847) were mosaics around the eyes" [confirmed: project page].
- Eyeballs: none as separate geometry [inferred: these are registered face scans].

### Fit

- Poor for near-eye: no eyeball, and over half the textures are mosaicked around the eyes [confirmed: as above].

### License

- FaceScape licence agreement (text sent on request; key points on the project page).
  > [reports/phase2/evidence/head-models/facescape_project.txt] NO COMMERCIAL USE: The license granted is for internal, non-commercial research, evaluation or testing purposes only.
  > [reports/phase2/evidence/head-models/facescape_project.txt] RESTRICTED USE IN RESEARCH: The portraits including images and rendered model cannot be published in any form, except for the data as listed in the publishable list.
- Commercial use **no**. Redistribution **no**. Distribution of rendered images **no** except for the publishable list. Trained model **no** commercially.

### Stop conditions

STOP: terms (signed licence). STOP: size (the TU models are 120 GB).

## Headspace dataset / Liverpool-York Head Model (LYHM)

### Access

- https://www-users.york.ac.uk/~np7/research/Headspace/ and https://www-users.york.ac.uk/~np7/research/LYHM/. The agreement form (ver 08), https://www-users.york.ac.uk/~np7/research/LYHM/LYHMagreement08.pdf, is signed by a university academic and emailed; files come through Google Drive to an email linked to a Google account [confirmed: both pages and the form].

### Contents

- Headspace: 1,519 subjects scanned with a 3dMD head system, wearing latex caps; OBJ with BMP texture (texture for over 80% of subjects); per-subject metadata includes "eye color"; 38 GB tarball [confirmed: Headspace page].
- LYHM: shape and texture 3DMMs built from 1,212 subjects; Matlab package 205 MB; MICA FLAME registrations 137 MB [confirmed: agreement form].
- Eyeballs: none as separate geometry [inferred: surface scans].

### Fit

- Poor for near-eye: scanned eye surfaces, no eyeball, and 3dMD textures are not made for close-ups [inferred].

### License

- LYHM and Headspace user agreement.
  > [reports/phase2/evidence/head-models/lyhm_agreement08.txt] 1. The LYHM models and Headspace dataset are available for non-commercial research and education purposes only.
  > [reports/phase2/evidence/head-models/lyhm_agreement08.txt] 2. The LYHM models and Headspace dataset, or any portion thereof, will not be copied, sold, traded or exploited for any commercial purposes.
  > [reports/phase2/evidence/head-models/headspace_page.txt] The dataset is free for University-based non-commercial research.
- Commercial use **no**. Redistribution **no**. Rendered images **unclear** for research publication, **no** commercially. Trained model **no** commercially.

### Stop conditions

STOP: terms (signed agreement by university staff).

## 3D Scan Store retail head packs (Ten24)

### Access

- Store https://www.3dscanstore.com/; terms https://www.3dscanstore.com/terms-and-conditions-licensing. Buy a pack and choose a licence tier at checkout. Who: any buyer.
- Example price, the 48-head SD bundle (https://www.3dscanstore.com/sd-heads/retop-head-bundles/male-female-3d-head-model-48xbundle): £260.00 shown against £649.99 for the Personal Single User Licence; the "Business R&D Licence" option adds £1,000.00 and the "Business Commercial Single Project Licence" adds £3,688.50 [confirmed: product page]. The 10-head HD Pack 01 is £179.60 against £449.00, with R&D +£827.20 and commercial +£1,457.25 [confirmed: https://www.3dscanstore.com/hd-head-scans/hd-head-bundles/10xhd-head-scan-pack-01]. The discounts shown may be temporary [inferred: timer on the page].
- One free HD head exists, "Personal use only please contact us for commercial use", 1.9 GB [confirmed: https://www.3dscanstore.com/blog/Free-3D-Head-Model].

### Contents

- Type: library of photogrammetry head scans, retopologised. The menu lists 114 HD head scans, 104 SD head scans, and bundles [confirmed: terms page menu]. The 48-head bundle: "Each head model comes with eyes, mouth, teeth and lashes", 16K PSD and 8K JPG albedo, specular, gloss, normal, translucency maps, ZBrush tool, OBJ exports; all retopologised heads "share the same point order and UV maps" [confirmed: product page]. HD packs include "Head, Teeth, Tongue, Eye balls, Lens, Eye Wet, Lashes, Brows" in FBX and ZTL [confirmed: HD Pack 01 page]. The free head ships a Blender 3.2.2 render scene [confirmed: free head page].

### Fit

- The near-eye literature used these heads. SynthesEyes took "high-quality head scans" from the Ten24 3D Scan Store (10K diffuse textures, 0.1 mm geometry), removed the scanned eyeball, placed its own posable eyeball, retopologised the eye region, and drove eyelids from the gaze [confirmed: https://arxiv.org/pdf/1505.05916, sec. III.B to III.D]. RIT-Eyes bought 24 heads from the store, used the red channel of the 8K colour map for IR skin, and replaced the eyeballs and lashes [confirmed: https://arxiv.org/pdf/2006.03642, sec. 2]. NVGaze used heads "retouched by Wood et al." [inferred: from `reports/phase0/nvgaze.md`; I did not refetch the NVGaze paper in this session].
- Eyeball rotation apart from the head: the shipped eyes are separate meshes, so yes after rigging [confirmed: product pages]. Lids following gaze: not out of the box; both papers built their own lid deformation [confirmed: SynthesEyes sec. III.D].
- Texture near the eye: 8K to 16K head maps, far denser than any generator here [confirmed: product pages; inferred: no measurement of texels per mm].

### License

- 3D Scan Store licence agreement.
  > [reports/phase2/evidence/head-models/scanstore_terms.txt] - Use of the scan or model for research and development of a commercial project within the confines of the company or studio
  > [reports/phase2/evidence/head-models/scanstore_terms.txt] - Using the scan data or any derivative of the data within a commercial product or project
  > [reports/phase2/evidence/head-models/scanstore_terms.txt] -Resell or freely distributing AI training data sets derived either from the 3D models on this site or as pack of images or renders created using 3D scan store asserts.
  > [reports/phase2/evidence/head-models/scanstore_terms.txt] - Sell or freely distribute character generators or digital humans created using AI training data derived from 3d scan store models, scans or texture maps.
  > [reports/phase2/evidence/head-models/scanstore_terms.txt] - Release the 3D models or scans or derivative products under Open Source Licences
- Commercial use: **yes** with the Business R&D licence for in-house R&D, or with a Commercial Single Project licence for one product; **no** with the personal licence (the second quote is in its "does not allow" list).
- Redistribution of the asset: **no**.
- Distribution of rendered images: **no** as a dataset (third quote); single images inside a product, **yes** with the commercial licence.
- Distribution of a model trained on renders: **unclear**. The terms ban distributing training sets and "character generators or digital humans" made from them; a gaze regressor is neither, but it could count as a "derivative of the data" [inferred].

### Stop conditions

STOP: purchase (£260 to £3,948.50 for 48 heads depending on licence, [confirmed: product page]). Written confirmation from Ten24 on trained-model distribution would also be needed.

## SP-6M (Ten24 enterprise head dataset)

### Access

- https://www.sp-6m.com/, linked from the 3D Scan Store menu as "Enterprise Dataset" [confirmed: page; 3D Scan Store menu HTML]. Access is through "CONTACT US". Price and licence text are not published [searched, not found: page].

### Contents

- "RAW 3D Scans from 7632 individuals", each with 11 expressions, plus RAW CR2 images, retopologised neutral faces, and "Fully retopologised faces including eyes, teeth, and hair systems"; one shared topology and UV layout; 16384 x 16384 textures; over 70 cameras per capture [confirmed: page].

### Fit

- Same scanner and topology lineage as the retail heads, at 160 times the identity count [inferred: 7,632 against 48]. Eyes are included in the complete faces [confirmed: page]. Rig and lid behaviour: [not searched].

### License

- No licence text is public. The site summary:
  > [reports/phase2/evidence/head-models/scanstore_enterprise_sp6m.txt] All data is licensed for responsible commercial use, including games, film, advertising, and AI research. Explicit restrictions prohibit use in sexually explicit content, surveillance, biometric identification, or other high-risk or unethical applications.
- Commercial use **yes** per the summary. Redistribution **unclear**. Rendered images **unclear**. Trained model **unclear**. Whether gaze tracking falls under the "surveillance" or "biometric identification" exclusions needs Ten24's answer [inferred].

### Stop conditions

STOP: terms (enquiry and an enterprise contract; price unknown).

## Reallusion Character Creator 5

### Access

- Product https://www.reallusion.com/character-creator/ (free trial and purchase) [confirmed: page]. Store page https://www.reallusion.com/plan-and-pricing/individual/perpetual/character-creator-5-3101 lists the perpetual licence, but the price loads by script [searched, not found: price in the page text].
- AI use needs an Enterprise licence negotiated with sales [confirmed: Content EULA, below].

### Contents

- Type: parametric generator with content packs and plug-ins (Headshot 3, SkinGen, ActorMIXER) [confirmed: store page]. Blender path: "CC Tools for Blender" and "Auto Setup for Blender" [confirmed: product page].
- Eyes, texture resolution, identity count: [not searched: behind purchase].

### Fit

- [not searched]. The licence blocks the use regardless of fit.

### License

- Software EULA https://www.reallusion.com/Content/EULA/AP/EULA_AP.htm and Content EULA https://www.reallusion.com/Content/EULA/EULA.htm; comparison table https://www.reallusion.com/license/content.html.
  > [reports/phase2/evidence/head-models/reallusion_ap_eula.txt] B. Use for AI training, machine learning, or synthetic data generation purpose.
  > [reports/phase2/evidence/head-models/reallusion_ap_eula.txt] B. Use of Reallusion content assets (e.g., characters, motions, materials) in AI training or synthetic data generation.
  > [reports/phase2/evidence/head-models/reallusion_content_eula.txt] e. AI & Machine Learning: For machine learning, artificial intelligence (AI) training, fine-tuning, or model validation;
  > [reports/phase2/evidence/head-models/reallusion_content_eula.txt] Any use of the Content not expressly permitted under the Standard License requires an Enterprise License.
  > [reports/phase2/evidence/head-models/reallusion_content_policy.txt] Enterprise Licensing can be requested for special arrangements such as AI training, machine learning, and the integration of Reallusion assets into applications and services.
- The first quote restricts characters made from the CC base model; the second is the education licence; the third and fourth bind content assets [confirmed: AP EULA sections 5.2 and 6.3; Content EULA sections 2.1(C) and 2.2].
- Commercial use **yes** for ordinary renders; **no** for synthetic training data without Enterprise. Redistribution **no**. Rendered images for a training set **no**. Trained model **no** without Enterprise.

### Stop conditions

STOP: purchase (software) and STOP: terms (Enterprise licence for AI use, price not public).

## MetaHuman (Epic Games)

### Access

- Licensing page `www.metahuman.com/license` (written without the scheme on purpose: it answers 200 to a browser and to curl, but Python's urllib without a cookie jar loops through Epic's silent-login redirect, so `scripts/check_phase0.py` reports 302; the fetched copy is `metahuman_license.txt`, and the FAQ answers are decoded into `metahuman_license_faq.txt`): MetaHuman is part of the standard Unreal Engine licence, free under $1 million USD annual revenue, usable "across all engines and creative software" [confirmed: page and its FAQ data]. Access needs an Epic account and acceptance of the Unreal Engine EULA, https://www.unrealengine.com/eula/unreal [inferred: from the licensing page; Epic's EULA pages refuse scripted fetches].
- Who: anyone with an Epic account. Price: none below the revenue threshold.

### Contents

- Type: parametric generator in Unreal Engine (MetaHuman Creator), exported to other tools.
- Eyes: "The MI_EyeL_Baked and MI_EyeR_Baked material instances are assigned to the eye meshes" with sclera, cornea, iris, and pupil controls [confirmed: https://dev.epicgames.com/documentation/metahuman/metahuman-materials-and-textures?lang=en-US].
- Textures: the "UE Cine" assembly bakes normal and specular maps up to 8K [confirmed: same page].
- Blender path: [not searched].

### Fit

- Separate eye meshes and 8K maps suit close-ups [confirmed: materials page]. Lid follow and Blender export: [not searched].

### License

- MetaHuman licensing FAQ, from the FAQ data block of `www.metahuman.com/license`.
  > [reports/phase2/evidence/head-models/metahuman_license_faq.txt] you may not use MetaHuman characters or animation curves to build or enhance any database or train or test artificial intelligence, machine learning, deep learning, neural networks, or similar technologies
  > [reports/phase2/evidence/head-models/metahuman_license_faq.txt] This includes the use of rendered output from MetaHuman digital characters and animation curves, if created to replicate the functionality of MetaHuman.
  > [reports/phase2/evidence/head-models/metahuman_license_faq.txt] Yes. The Unreal Engine EULA provides for MetaHuman characters and animation to be used across all engines and creative software, subject to applicable terms.
- Reported change (secondary source, https://indietooling.com/posts/unreal-eula-ai-training-ban, dated 29 October 2026):
  > [reports/phase2/evidence/head-models/indietooling_ue_ai.txt] Epic is working to remove the clause in its Unreal Engine EULA that stops anyone using Unreal Engine or MetaHuman output to train AI.
  > [reports/phase2/evidence/head-models/indietooling_ue_ai.txt] Treat all of this as pending until Epic publishes a new change log entry.
  A web search summary said Epic's change log lists "EULA update 22 (October 30, 2026)" removing those limits, but https://www.unrealengine.com/eula-change-log/unreal and Epic's announcement answered my script with a JavaScript challenge, so I could not read them [searched, not found: no readable copy].
- Commercial use **yes** (renders). Redistribution **no** as raw assets [inferred: EULA not read]. Distribution of rendered images **yes**. Distribution of a model trained on renders **no** on the FAQ fetched today; **unclear** given the reported update.

### Stop conditions

STOP: terms (Epic account and EULA; the AI clause must be checked by a person in a browser).

## Daz Genesis 9

### Access

- Genesis 9 Starter Essentials, $0.00, "included for FREE with your Daz Base membership and Daz Studio download", installed through Daz Install Manager; optional "Interactive License $50.00" [confirmed: https://www.daz3d.com/genesis-9-starter-essentials]. A Daz account is needed to check out a $0 product [inferred: store checkout flow]. Paid characters vary in price [not searched].
- Blender path: "Daz to Blender" bridge [confirmed: site menu on the product page].

### Contents

- Type: parametric base figure with morphs, plus paid characters. The core file list has separate "Genesis 9 Eyes", "Genesis 9 Tear", "Genesis 9 Eyelashes", and "Genesis 9 Mouth" figures, eye morphs `facs_bs_EyePupilsDilate`, `head_bs_EyeIrisSizeLarger` and `...Smaller`, and FACS eye-look and eyelid morphs [confirmed: https://docs.daz3d.com/public/read_me/index/86958/file_list_core].
- Texture resolution and size: [not searched].

### Fit

- Separate eyes with pupil and iris-size morphs, a tear (wet) layer, and FACS lid shapes [confirmed: file list]. Whether lids follow gaze automatically: [not searched].

### License

- Daz EULA https://www.daz3d.com/eula.
  > [reports/phase2/evidence/head-models/daz_eula.txt] the Content License expressly excludes the use, incorporation, or input of any Content, in whole or in part, in connection with i) any AI engine, program, or system
  > [reports/phase2/evidence/head-models/daz_eula.txt] For the purposes of this EULA, "AI" means any method of artificial intelligence such as deep learning, neural networks, or any other similar technologies intended to consume and analyze content for the intent of auto-generating new content.
  > [reports/phase2/evidence/head-models/daz_eula.txt] publish, market, distribute, transfer, sell or sublicense User's two-dimensional animations, renderings and other works
- Commercial use **yes** for renders. Redistribution **no**. Distribution of rendered images **yes**, unless the content can be extracted from them. Distribution of a model trained on renders **unclear**: the AI exclusion targets systems that auto-generate content, and a gaze regressor does not, but clause ii) bars "any activity contrary to the intended use" [inferred]. Daz also sells its own licensed synthetic training data [confirmed: https://daz3d.com/ai-training-data].

### Stop conditions

STOP: terms (Daz account; the AI question needs Daz's answer).

## Microsoft Rocketbox avatars

### Access

- https://github.com/microsoft/Microsoft-Rocketbox, MIT, last push 2022-10-02, about 3.9 GiB [confirmed: GitHub API]. Clone or download single avatars over HTTP; no gate.

### Contents

- Type: library of hand-made rigged characters. "The Microsoft Rocketbox Avatar library consists of 115 characters and avatars fully rigged and with high definition"; 117 avatar folders in `Assets/Avatars` (Adults, Children, Professions) [confirmed: README; repository tree].
- Faces: "Release of avatars with facial blendshapes (15 visemes, 48 FACS, 30 for the Vive facial tracker)" and ARKit shapes [confirmed: README]. In `Female_Adult_01_facial.fbx` there is one mesh, 81 bones including `Bip01 LEye`, `Bip01 REye`, and blink bones, and blendshapes including `AK_11_EyeLookDownLeft` to `AK_18_EyeLookUpRight` and `AU_61`-`AU_64` eye turns [confirmed: parsed the FBX in `data/_phase2/head-models/rocketbox/`].
- Textures: head colour, normal, and specular maps of 2048 x 2048 per avatar [inferred: each TGA in the repository tree is 12,582,956 bytes, which is 2048 x 2048 x 3 bytes plus a TGA header and footer].
- Format: FBX; Blender imports FBX natively [inferred].

### Fit

- Eyes rotate through bones but are not separate geometry [confirmed: FBX parse]. Lid follow exists as ARKit eye-look shapes [confirmed: FBX parse]. Texture near the eye is a 2048 map for the head only, so denser than MPFB's body atlas, but game-level [inferred: not measured]. No cornea geometry found [searched, not found: FBX object names].

### License

- MIT, https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/LICENSE.md.
  > [reports/phase2/evidence/head-models/rocketbox_readme.txt] The library of avatars is now released under MIT License.
  > [reports/phase2/evidence/head-models/rocketbox_license.txt] Permission is hereby granted, free of charge, to any person obtaining a copy
- Commercial use **yes**. Redistribution **yes**. Distribution of rendered images **yes**. Distribution of a model trained on renders **yes**.

### Stop conditions

none.

## Shortlist

This ranking is my inference from the facts above. It ranks what the project could start with, not what is best in the abstract.

1. **MPFB2 with its CC0 skins.** It gives unlimited identities spanning sex, age, and three ethnic weights, separate eyes with a glass layer, eye aiming, and a script API, with no licence limit on renders or trained models. Its two gaps are coarse skin around the eye (2.6 texels per mm) and no documented lid follow. First test: batch 4 random heads with high-poly eyes, put the Swirski eyeball and IR lights in place of the MPFB eye material, aim the eyes with the IK helper over ±30°, and render 200 frames per head through the fitted VRGaze camera on the CPU or after the GPU is free. Check by eye that the lids cover the eyeball edge at every gaze and that the iris-to-aperture ratio looks closer to VRGaze than the Swirski head does. Then train on 4 heads and compare with the one-head pilot's 13.89°.
2. **ICT-FaceKit.** It has the best eye-region geometry under MIT: separate eyeballs, lacrimal fluid, occlusion meshes, lashes, lid-follow shapes, and pupil dilation, over 100 identity modes. It has no skin texture, so it needs a procedural IR skin or an MPFB skin baked across UVs. First test: import the neutral mesh and 4 random identities as OBJ, rotate the eyeball vertex range by the gaze and weight the matching `eyeLook*` shapes, and check for lid-eyeball intersections at ±30°. Render the same 200 frames per head with a procedural skin.
3. **3D Scan Store, 48-head SD bundle with the Business R&D licence.** It is the proven route: real skin at 8K to 16K, used by SynthesEyes, NVGaze, and RIT-Eyes. It costs about £1,260 at today's discount and forbids distributing the rendered dataset, and trained-model distribution needs Ten24's written answer. First test: buy only after the operator decides; then rig 2 heads with the Swirski eyeball and compare their renders with the MPFB heads at the same camera.

FLAME 2023 Open is the alternative to rank 2 if the operator creates the MPI account. It is commercially clean (CC BY 4.0) and has articulated eyes, but its texture space is non-commercial and its mesh is coarse [inferred: from memory, not fetched].

## Open questions

1. **Did Epic remove the MetaHuman AI-training ban?** The MetaHuman FAQ fetched today still bans it; a secondary source reports Epic's plan; Epic's change log refused scripted reads. Reading https://www.unrealengine.com/eula-change-log/unreal in a browser would settle it.
2. **Does an MPFB asset pack give lid-follow shapes?** The "visemes and face units" packs were not opened. Opening the pack, or a quick Blender test, would settle it.
3. **How large is FLAME 2023 Open, and does its 2023 eye region include lid shapes?** It needs the operator's MPI account.
4. **Would Ten24 allow a gaze model trained on 3D Scan Store or SP-6M renders to ship?** Their terms ban distributing training sets, not models. A written question to Ten24 would settle it, along with SP-6M's price and whether gaze tracking counts as "surveillance".
5. **Does a gaze regressor count as "AI" under the Daz EULA, and is AI use covered by the Human Generator asset licence?** Neither text answers it. Written answers from Daz and from the Human Generator authors would settle it.
6. **What texture density near the eye do Human Generator, Daz, MetaHuman, and Character Creator give?** I measured only MPFB and read file sizes for Rocketbox. Each needs the files.
7. **What is the IR appearance of skin?** Every asset here ships visible-light albedo. RIT-Eyes used the red channel; the project must choose a mapping, whichever asset it picks.
8. **Who consented to the ICT light-stage scans behind the 100 PCA modes?** Not searched. It matters only if the operator wants a consent trail for every identity.
9. **Not covered by this slice:** Renderpeople, Triplegangers, TexturingXYZ, FaceGen, Blender Studio's Human Base Meshes, CharMorph (MB-Lab's successor), NPHM, FaceVerse, LSFM, and CC-licensed single scans on Sketchfab [not searched]. A second pass would check them.
