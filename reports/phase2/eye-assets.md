# Phase 2 slice: eye-assets (eye geometry, iris and periocular textures, NIR appearance data, near-eye renderers)

Checked on 2026-12-03 (the evidence headers carry the UTC date, 2026-12-02). No terms were accepted, no form or email was sent, no account was created, nothing was bought, nothing was rendered, and the GPU was not used. Blender 4.5.17 was started once in background mode on the CPU (`--factory-startup --disable-autoexec`, no render) to list the meshes of one `.blend`. Evidence copies are in `reports/phase2/evidence/eye-assets/`. Files opened on the CPU are in `data/_phase2/eye-assets/` (401 MB): the CC0 MakeHuman system assets pack (281 MB), the CC0 Blender Human Base Meshes bundle (50 MB), the MPFB2 `base.obj`, the NIST skin reflectance table (2 MB), and raw HTML copies. Each was free to fetch with no agreement step. No iris image set was downloaded.

Whole heads are in `reports/phase2/head-models.md`. RIT-Eyes, the Swirski eyemodel, NVGaze synthetic, OpenSFEDS and UnityEyes are in `reports/phase0/synthetic-sources.md` (NVGaze in `reports/phase0/nvgaze.md`). They are named below only where a finding here changes them.

## Summary

| asset | obtainable now | distinct identities | separate eyeball geometry | commercial use of renders | distribution of a model trained on renders | stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| MakeHuman / MPFB2 eyes, eyelashes and skins | yes | parametric heads (see head-models); 9 RGB iris textures plus a procedural iris; 4 + 5 eyelash meshes; 23 system skins plus 23 female and 13 male CC0 skins | yes (two shells per eye, the outer one a cornea layer) | yes | yes | none |
| UnityEyes 2 (carries the UnityEyes source and its assets) | yes (GitHub, prebuilt zips) | 20 scanned eye-region skins plus a PCA shape model; 5 RGB iris textures | yes | unclear (MIT code; skin textures derive from bought head scans) | unclear | none |
| U2Eyes (Unity project) | yes (GitHub) | same 20 skins and 5 irises as UnityEyes; 1,000 generated users in the paper | yes | no (CC BY-NC-SA 4.0) | unclear | none |
| SynthesEyes dataset | yes (Cambridge repository) | 10 eye-region models, renders only | no (images only) | no (CC BY-NC-SA 4.0) | unclear | none |
| LEyes | yes (GitHub) | none (2D Gaussian blobs, no eye model) | no | no (CC BY-NC-SA 4.0) | unclear | none |
| Blender Human Base Meshes eye | yes | 1 realistic and 1 stylised eye, geometry only | yes | yes (CC0, secondary source) | yes | none |
| Wikihuman (Digital Emily 2) eye | no (no eye data was released) | 0 | no | no (the head is non-commercial) | no | none (nothing to obtain) |
| Poly Haven | yes | 0 eye, iris or skin assets | no | yes (CC0) | yes | none |
| ambientCG | yes | 0 eye, iris or skin assets | no | yes (CC0) | yes | none |
| CASIA-IrisV4 (real NIR iris images) | no (the download host does not resolve; only unofficial mirrors) | more than 1,800 real and 1,000 synthetic subjects | no | no | unclear | STOP: terms |
| ND-IRIS-0405 (real NIR iris images) | by application | 356 subjects | no | no | unclear | STOP: terms |
| PolyU Cross-Spectral Iris (paired NIR and visible) | by application | 209 subjects | no | no | unclear | STOP: terms |
| NIST skin reflectance reference data (250-2500 nm) | yes | 100 subjects (spectra) | no | yes | yes | none |
| Iris NIR references (Daugman melanin page, NISTIR 8252) | yes (reading) | n/a | no | n/a | n/a | none |
| "Digitally Prototype Your Eye Tracker" (Lin et al., arXiv 2503.16742) | no (not released) | 195 scanned identities, NIR 850 nm | no | n/a | n/a | none (nothing to obtain) |
| GazePrior (arXiv 2605.22359) | no (not released) | over 400 subjects in its training data | no | n/a | n/a | none (nothing to obtain) |
| Synthetic iris generators and sets (iWarpGAN, WVU synthetic iris) | no (code without weights) / by application | WVU: 1,000 texture classes and 5,000 model subjects | no | no | unclear | STOP: terms (WVU) |

Findings that change the plan:

- **MakeHuman / MPFB2 is the only eye source found that is CC0 end to end and plugs into Blender.** Its high-poly eye has two shells per eye, the outer one a refractive cornea layer, and an IK helper rotates the eyes apart from the head. The procedural eye shader has a `PupilSize` input. Its gaps for this project: the eyelids do not follow gaze, the iris and skin textures are RGB, the whole-body skin map gives only 2.3 to 5.2 texels per mm around the eye, and the eye proxy is fitted to a 27.6 mm wide helper, wider than the 24 mm eyeball of the SynthesEyes model.
- **The UnityEyes source and assets are public on GitHub with an MIT licence that Erroll Wood committed in 2018.** Phase 0 recorded UnityEyes as having no licence. UnityEyes 2 (UIUC, ETRA 2025) carries that history and adds multi-camera near-eye control, pupil and iris size in millimetres, and gaze-coupled eyelids. Its 20 eye-region skins come from 3D head scans that the SynthesEyes paper says were bought from Ten24 3D Scan Store. The store's current terms forbid releasing derivatives under open-source licences, so the MIT grant over those textures is unclear. Treat renders as research-only until Wood or the store confirms.
- **No public NIR iris texture with commercial rights was found.** CASIA, ND-IRIS-0405 and PolyU are research-only and hold real people's irises, which are biometric identifiers. CASIA's download host no longer resolves, and the Hugging Face copies of CASIA are uploads that CASIA's terms do not allow.
- **NIR data says iris colour does not matter much at 850 to 940 nm, but structure does.** Melanin absorption nearly vanishes above 700 nm (Daugman), and dark irises match better than light ones at NIR wavelengths (NISTIR 8252). Skin tone differences also shrink: across NIST's 100 subjects the brightest to darkest skin ratio falls from 3.66 at 550 nm to 1.36 at 850 nm and 1.24 at 940 nm (computed here). The renderer should vary iris structure and NIR skin albedo, not RGB colour (inferred).
- **The two Meta near-eye NIR sources are not released.** Lin et al. scanned 195 identities at 850 nm, and GazePrior trains on that set (over 400 subjects by its own count). Neither paper nor project page links code or data.

## MakeHuman / MPFB2 eyes, eyelashes and skins

### Access

- The eyes, four eyelash meshes, eyebrows and 23 skins ship in the "MakeHuman system assets" pack, a CC0 zip with two mirrors and no login: https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip (second mirror https://files2.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip). The page states 267 MB. My download was 280,737,770 bytes, with no login [confirmed: https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html; byte count in the header of `evidence/eye-assets/makehuman_system_assets_eyes_inspection.txt`]. The head-models slice found that the first mirror blocked its script, while my request to it succeeded.
  > [reports/phase2/evidence/eye-assets/mh_system_assets_pack.txt] Makehuman system assets: mirror1, mirror2 (267 mb)
  > [reports/phase2/evidence/eye-assets/makehuman_assetpacks.txt] MPFB2 users will want at least the “Makehuman system assets”.
- Five more eyelash meshes by Mindfront are in the `eyelashes01` pack, 3 MB, CC0 [confirmed: https://static.makehumancommunity.org/assets/assetpacks/eyelashes01.html]. The page's own label says "eyebrows", but the five assets are eyelashes.
  > [reports/phase2/evidence/eye-assets/mh_eyelashes01_pack.txt] A set of high-res eyebrows by Mindfront: mirror1, mirror2 (3 mb)
  > [reports/phase2/evidence/eye-assets/mh_eyelashes01_pack.txt] clothes mindfront_eyelashes_01.png mindfront_eyelashes_01.png mindfront_eyelashes_01 Mindfront asset repo CC0
- More skins: `skins01` (23 natural female skins, 99 MB) and `skins02` (13 natural male skins, 72 MB), both CC0 [confirmed: https://static.makehumancommunity.org/assets/assetpacks/skins01.html, https://static.makehumancommunity.org/assets/assetpacks/skins02.html].
  > [reports/phase2/evidence/eye-assets/mh_skins01_pack.txt] Natural female skins, shared under CC0: mirror1, mirror2 (99 mb)
  > [reports/phase2/evidence/eye-assets/mh_skins02_pack.txt] Natural male skins, shared under CC0: mirror1, mirror2 (72 mb)
- Into Blender: the MPFB extension 2.0.18, 43.8 MB, for Blender 4.2 LTS and newer, from https://extensions.blender.org/add-ons/mpfb/ [confirmed: that page]. The packs install from inside MPFB.
  > [reports/phase2/evidence/eye-assets/mpfb_extension_page.txt] Blender 4.2 LTS and newer
  > [reports/phase2/evidence/eye-assets/mpfb_extension_page.txt] To install a pack: MPFB tab → Apply assets → Library settings → Load pack from zip file, pick the zip you downloaded, then restart Blender.
- Who: anyone. Price: free [confirmed: the pack pages show no gate].

### Contents

- What it is: eye, eyelash and skin assets for the MakeHuman parametric human. Head shape, sex, age and ethnicity are parametric (`reports/phase2/head-models.md`).
- Eye meshes [confirmed: zip listing and a connected-parts script, `evidence/eye-assets/makehuman_system_assets_eyes_inspection.txt`]:
  - `high-poly`: 1,064 vertices and 1,020 faces in four parts, two shells per eye. The outer shell reaches 0.028 units (2.8 mm) further forward than the inner one, which matches a cornea layer over an iris-and-sclera shell. Both shells are front caps, not full spheres (the inner one is 30.9 mm wide and 21.2 mm deep in mesh units, before fitting) [confirmed: measured; "cornea layer" inferred from the shape and the material below].
    > [reports/phase2/evidence/eye-assets/makehuman_system_assets_eyes_inspection.txt] eyes/high-poly/high-poly.obj: vertices=1064 faces=1020 components=4
  - `low-poly`: 96 vertices, one cap per eye.
  - Size: MPFB fits the eye proxy to the base mesh's eye helper, which is 27.6 mm wide in x. MakeHuman units are decimetres (the base body is 16.66 units tall) [confirmed: computed on `base.obj`, `evidence/eye-assets/makehuman_eye_region_texel_density.txt`]. The SynthesEyes eyeball has a 12 mm radius, so 24 mm across (SynthesEyes section). The MakeHuman eye may therefore be about 15% too large [inferred: the `.mhclo` scale factors were not evaluated].
    > [reports/phase2/evidence/eye-assets/makehuman_eye_region_texel_density.txt] helper-l-eye x extent: 0.2763 units = 27.6 mm (the eye helper the eye proxy is fitted to).
- Iris textures: nine RGB photo-style textures (blue, bluegreen, brown, brownlight, deepblue, green, grey, ice, lightblue), each a 1024 x 1024 RGBA PNG for the whole eyeball UV [confirmed: inspection file].
  > [reports/phase2/evidence/eye-assets/makehuman_system_assets_eyes_inspection.txt] eyes/materials/brown_eye.png: PNG image data, 1024 x 1024, 8-bit/color RGBA, non-interlaced
- Procedural eye: MPFB also has a node-based "procedural eye material". Its saved defaults include `PupilSize`, iris colours and ring sections, and an outer layer with IOR 1.33 and full transmission. The pupil size is therefore a shader input, not geometry [confirmed: `src/mpfb/data/settings/eye_settings.default.json` in https://github.com/makehumancommunity/mpfb2; "shader input" inferred from the node names in `procedural_eyes.json`].
  > [reports/phase2/evidence/eye-assets/mpfb2_eye_settings.default.json] "PupilSize": 0.30000001192092896
  > [reports/phase2/evidence/eye-assets/mpfb2_eye_settings.default.json] "OuterLayerIOR": 1.3300000429153442
  > [reports/phase2/evidence/eye-assets/mpfb2_docs_eyesettings.md] The "Eye material save files" panel saves and loads the shader parameters of the procedural eye material.
- Eyelashes: four meshes in the system pack (`eyelashes01` to `04`, 250 vertices each) and five in `eyelashes01` [confirmed: inspection file; pack page].
- Skins: 23 skin folders in the system pack (young, middle-aged and old; African, Asian and Caucasian; female and male; plus one toon and two suit skins). Each is a 2048 x 2048 diffuse map for the whole body [confirmed: inspection file].
  > [reports/phase2/evidence/eye-assets/makehuman_system_assets_eyes_inspection.txt] == skins/ folders in makehuman_system_assets_cc0.zip (count: 23)
- Formats: OBJ meshes with `.mhclo` fitting data, `.mhmat` materials and PNG textures. MPFB loads them into Blender 4.2 or later [confirmed: zip listing; extension page].
- Download size: 281 MB for the system pack, 3 MB for the extra lashes, 99 MB and 72 MB for the skin packs [confirmed: pages above].

### Fit

- **Eyeball rotation apart from the head: yes.** MPFB's eye helpers add an IK target per eye bone (`eye.L`, `eye.R`) under a master target [confirmed: https://github.com/makehumancommunity/mpfb2 `docs/entities/rigging/eyehelpers.md`].
  > [reports/phase2/evidence/eye-assets/mpfb2_docs_eyehelpers.md] An `IK` constraint (chain length = 1) on each eye bone points it at the corresponding IK target.
- **Eyelids follow gaze: no, not found.** The helper names the lid bones, but its base class only declares them, and no code ties them to the eye rotation [searched, not found: `eyehelpers.py`, code search for "eyelid" in the repository]. The rig does have expression targets for lid closure, "opened-up" and "slit", so a script could drive them from the gaze [confirmed: target list; inferred: scripting].
  > [reports/phase2/evidence/eye-assets/mpfb2_eyehelpers_py.txt] """Abstract method for getting the name of the lower eyelid bone, must be overriden by rig specific implementation classes."""
  > [reports/phase2/evidence/eye-assets/mpfb2_eye_targets_listing.txt] src/mpfb/data/targets/expression/units/caucasian/eye-left-opened-up.target.gz
- **Texture resolution near the eye: low.** With the 2048 x 2048 whole-body map, the skin within 15 mm of the eye centre gets 5.2 texels per mm and the skin within 25 mm gets 2.3 [confirmed: computed from the base-mesh UVs, `evidence/eye-assets/makehuman_eye_region_texel_density.txt`]. The head-models slice measured about 2.6. The project's VRGaze cache is 200 x 200 pixels per eye (`report.md`, Phase 1 cache table). If that crop spans about 40 mm, the camera samples about 5 pixels per mm, so the skin map is at or below the camera's sampling [inferred: the 40 mm span is assumed].
  > [reports/phase2/evidence/eye-assets/makehuman_eye_region_texel_density.txt] body faces within 25 mm of left-eye centre: 590; surface 4482 mm^2; UV fraction 0.00564; at 2048x2048 map: 2.30 texels per mm
- **Near-infrared: not provided.** All textures are RGB. They need a conversion rule (see the NIR sections below) [inferred].
- **Near-eye renders with this asset in a paper:** none found [searched, not found: web search for MakeHuman or MPFB with synthetic eye images and near-eye gaze].
- Verdict: it can drive a near-eye render of one eye and its surroundings in the Swirski Blender scene with commercially clean assets. It needs a lid-gaze driver, a NIR texture conversion, and probably a smaller eye scale [inferred].

### License

- Name: CC0 1.0 for the assets. GPL-3.0 for the MPFB code and AGPL for the MakeHuman application code. Original texts: https://static.makehumancommunity.org/about/license.html and `LICENSE.md` / `LICENSE.ASSETS.md` in https://github.com/makehumancommunity/mpfb2 [confirmed: both].
  > [reports/phase2/evidence/eye-assets/makehuman_license.txt] All core assets are shared under Creative Commons, CC0.
  > [reports/phase2/evidence/eye-assets/makehuman_license.txt] The source code of MPFB is shared under GPL and the source code of MakeHuman is shared under AGPL.
  > [reports/phase2/evidence/eye-assets/mpfb2_LICENSE.md.txt] These assets have been released under CC0 1.0 Universal.
  > [reports/phase2/evidence/eye-assets/mpfb2_LICENSE.md.txt] It is the opinion of the MakeHuman team that no output from MPFB contains any trace of program logic.
  > [reports/phase2/evidence/eye-assets/mpfb2_LICENSE.md.txt] We regard these things as your data, which is yours to handle as you see fit.
- The eye files carry the same grant in their headers [confirmed: `eyes/high-poly/high-poly.obj` header in the inspection file].
  > [reports/phase2/evidence/eye-assets/makehuman_system_assets_eyes_inspection.txt] This asset was explicitly released as CC0 in september 2020.
- Not every MakeHuman pack is CC0. Some packs are CC-BY. The eye, eyelash and skin packs named here are all CC0 [confirmed: asset packs page].
  > [reports/phase2/evidence/eye-assets/makehuman_assetpacks.txt] Mesh assets shared under CC-BY:
- Assets (eyes, eyelashes, skins):
  - Commercial use: **yes**.
  - Redistribution of the asset: **yes**.
  - Distribution of rendered images: **yes**.
  - Distribution of a model trained on renders: **yes** [inferred: CC0 assets, and the team claims no rights over renders].
- MPFB code (GPL-3.0): it is not part of the renders. A model trained on renders does not carry it [inferred: the licence text, section D].

### Stop conditions

- **none.** No gate, no price, 281 MB for the main pack.

## UnityEyes 2 (and the UnityEyes source it carries)

### Access

- Source: https://github.com/alexanderdsmith/UnityEyes2, MIT, a Unity project (editor 6000.3.17f1) [confirmed: GitHub API; `ProjectSettings/ProjectVersion.txt`].
  > [reports/phase2/evidence/eye-assets/unityeyes2_repo_tree_excerpt.txt] Unity editor version: m_EditorVersion: 6000.3.17f1
- Prebuilt apps on Google Drive, linked from the README with no form: Linux 255.9 MB at https://drive.google.com/file/d/1OPNL3Gctg4NoP53jbfwYQi47Su4yTnv0/view?usp=sharing, Windows 260.9 MB, macOS 267.1 MB [confirmed: README; the Linux link answers 200]. I did not download a build. The repository lists the assets.
  > [reports/phase2/evidence/eye-assets/unityeyes2_README.md.txt] (.zip, 255.9 MB) *Note: tested on Ubuntu 26.04 LTS*
- Paper: Smith, Muthumanickam, Feng, Ding, Hauser, "UnityEyes 2: Open source synthetic eye generation for camera-based eye tracking with machine learning", ETRA 2025, DOI 10.1145/3715669.3726838. PDF: https://motion.cs.illinois.edu/papers/ETRA2025_Smith_UnityEyes2.pdf [confirmed: Semantic Scholar API, `evidence/eye-assets/unityeyes2_semanticscholar.json`; the PDF].
  > [reports/phase2/evidence/eye-assets/unityeyes2_etra25_paper.txt] UnityEyes 2 is available as an open-source tool on GitHub.
- Who: anyone. Price: free.

### Contents

- What it is: a Unity-based generator of labelled eye-region images. It is "based on the original UnityEyes source" [confirmed: paper sec. 3]. The repository history starts with Erroll Wood's commits of 2016, and Wood added the MIT `LICENSE` in 2018 [confirmed: commit list, `evidence/eye-assets/unityeyes2_license_history.txt`].
  > [reports/phase2/evidence/eye-assets/unityeyes2_etra25_paper.txt] UnityEyes 2 is based on the original UnityEyes source [Wood
  > [reports/phase2/evidence/eye-assets/unityeyes2_license_history.txt] a096e12 2016-06-20T09:26:38Z errollw | Initial commit of project
- Identities: 20 eye-region skins (`f01` to `f05`, `m01` to `m15`). Each has a colour map, a "look down" colour map and a 16-bit displacement map, all 2048 x 2048. Eye-region shape comes from a PCA model (`ShapePCA/`). There are five iris textures (amber, brown, green, grey, grey_1) at 1024 x 1024 [confirmed: tree, `evidence/eye-assets/unityeyes2_repo_tree_excerpt.txt`; PNG headers, `evidence/eye-assets/unityeyes2_texture_sizes.txt`]. The paper also counts 20 face meshes.
  > [reports/phase2/evidence/eye-assets/unityeyes2_repo_tree_excerpt.txt] count skin colour textures: 20
  > [reports/phase2/evidence/eye-assets/unityeyes2_texture_sizes.txt] Assets/Resources/SkinTextures/f01_color.png 2048x2048 bitdepth=8 colortype=2
  > [reports/phase2/evidence/eye-assets/unityeyes2_etra25_paper.txt] environments and 20 different face meshes by adjusting the pitch
- Parts: the eyeball is separate geometry (`Assets/Eyeball/eyeball.3ds`, with height and gloss maps), as are the eyelashes (`Assets/Lashes/eye_lashes.3ds`, four lash textures) and the eye-region skin mesh. There is no head [confirmed: tree]. A cornea bulge was not checked in the mesh. The SynthesEyes eye model by the same first author has one (SynthesEyes section) [not searched: `eyeball.3ds` was not opened].
- Eye controls: pupil diameter in millimetres, supported range 2.5 to 8.7 mm, sampled per frame. Iris diameter in millimetres, on a mesh iris ring of radius 5.8696 mm. Eye yaw and pitch with noise [confirmed: README].
  > [reports/phase2/evidence/eye-assets/unityeyes2_README.md.txt] Supported range **2.5 mm – 8.7 mm**
  > [reports/phase2/evidence/eye-assets/unityeyes2_README.md.txt] The eyeball mesh has a fixed iris-ring radius of 5.8696 mm, so internally `irisSize = mm / 11.7392`.
- Camera and light controls: any number of pinhole cameras with intrinsics in pixels, extrinsics relative to the eye, a moving camera-array centre with noise (slippage), and point lights that can ride on the camera array. Light colour is RGB. No infrared mode was found [confirmed: README; searched, not found: "infrared", "IR", "NIR", "wavelength" in the README].
- Outputs: images, pupil centre, optical axis in 3D, eyeball centre, and the original UnityEyes 2D landmarks, all relative to each camera [confirmed: paper sec. 3].
- File formats: Unity project; assets are 3DS meshes, PNG textures and text PCA files. Into Blender: no add-on. The 3DS meshes, PNG maps and the PCA mean mesh could be imported by hand [inferred: not tried].
- Download size: about 256 MB per build; the repository is 246 MB [confirmed: README; GitHub API `size` 246165 KB].

### Fit

- **Eyeball rotation apart from the head: yes** (eye yaw and pitch are parameters) [confirmed: README].
- **Eyelids follow gaze: yes.** The eye-region controller reads the eyeball's vertical rotation, rotates the lid vertex loops by it, and blends towards the "look down" skin texture [confirmed: `Assets/EyeRegionController.cs`, excerpt in `evidence/eye-assets/unityeyes2_EyeRegionController_excerpt.txt`].
  > [reports/phase2/evidence/eye-assets/unityeyes2_EyeRegionController_excerpt.txt] float rot = eyeball.transform.eulerAngles.x;
  > [reports/phase2/evidence/eye-assets/unityeyes2_EyeRegionController_excerpt.txt] // blend between look up and look down texture
- **Texture resolution near the eye: high.** The 2048 x 2048 skin maps cover the eye region only, not a whole body [confirmed: sizes; texels per mm not measured].
- **Near-eye renders with this asset:** the UnityEyes 2 paper trained pupil-centre networks for a custom three-camera rig at 640 x 480 and tested them on 263 hand-labelled frames (paper sec. 4, Table 1) [confirmed: UnityEyes 2 paper]. OpenSFEDS used the original UnityEyes for an on-axis near-eye set (`reports/phase0/synthetic-sources.md`).
  > [reports/phase2/evidence/eye-assets/unityeyes2_etra25_paper.txt] three 640×480 camera views. These results indicate that configuring
- **Near-infrared: not provided.** The skins are RGB scans and the lights are RGB. A NIR look needs texture conversion [inferred].
- **Swirski scene:** it renders in Unity, not Blender, so the project would either run it as a second renderer with the VRGaze camera in its JSON config, or port its eye, lashes and eye-region meshes into Blender [inferred].
- Verdict: the best near-eye identity assets found (scanned periocular skin with gaze-coupled lids), held back by the licence question below [inferred].

### License

- Code: **MIT**. Original text: `LICENSE` in https://github.com/alexanderdsmith/UnityEyes2. Erroll Wood committed it on 2018-04-29. Smith and Muthumanickam added their names in 2025 [confirmed: licence history].
  > [reports/phase2/evidence/eye-assets/unityeyes2_LICENSE.txt] Copyright (c) 2018 Erroll Wood
  > [reports/phase2/evidence/eye-assets/unityeyes2_LICENSE.txt] to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
  > [reports/phase2/evidence/eye-assets/unityeyes2_license_history.txt] f907980 2018-04-29T17:23:00Z Erroll Wood | Create LICENSE
- Bundled skin textures and eye-region shapes: no separate licence. The MIT text covers "this software and associated documentation files". Whether that includes scan-derived textures is unclear [inferred].
- Upstream: the SynthesEyes paper (same lab, same `f01`-style model names) built its eye-region models from Ten24 3D Scan Store head scans. That UnityEyes' 20 faces come from the same store is my inference from the shared names and authors [confirmed: SynthesEyes paper sec. 3.B; inferred for UnityEyes].
  > [reports/phase2/evidence/eye-assets/syntheseyes_arxiv_1505.05916.txt] head scans captured by a professional photogrammetry studio
  > [reports/phase2/evidence/eye-assets/syntheseyes_arxiv_1505.05916.txt] 1 Ten24 3D Scan Store
- The store's current terms bind its buyers and forbid open-source release of derivatives and free distribution of AI training sets made from its scans. The terms in force when Cambridge bought the scans (about 2014-2015) are unknown [confirmed: https://www.3dscanstore.com/terms-and-conditions-licensing; earlier terms not searched].
  > [reports/phase2/evidence/eye-assets/3dscanstore_terms.txt] - Release the 3D models or scans or derivative products under Open Source Licences
  > [reports/phase2/evidence/eye-assets/3dscanstore_terms.txt] -Resell or freely distributing AI training data sets derived either from the 3D models on this site or as pack of images or renders created using 3D scan store asserts.
- Code:
  - Commercial use: **yes**. Redistribution: **yes**, with the MIT notice [confirmed: MIT text].
- Bundled skin textures and the renders made with them:
  - Commercial use: **unclear**.
  - Redistribution of the asset: **unclear**.
  - Distribution of rendered images: **unclear**.
  - Distribution of a model trained on renders: **unclear**.
  - All four are inferred: Wood's MIT grant reads as permissive, but he may not have held the rights to grant it over the scan-derived textures. Treat renders as research-only until Wood or 3D Scan Store confirms.

### Stop conditions

- **none.** No gate, no price. The licence question above is an operator decision, not a gate.

## U2Eyes

### Access

- Unity project: https://github.com/benoit-bossavit/U2Eyes. The project page https://www.unavarra.es/gi4e/code/u2eyes links it as its download [confirmed: both].
  > [reports/phase2/evidence/eye-assets/u2eyes_page.txt] You can download the files in this repository.
- Image dataset: the ICCVW 2019 paper says a reduced version is public, but the text extract carries no URL. The project page links only the code and the paper [searched, not found: project page links; paper text].
  > [reports/phase2/evidence/eye-assets/u2eyes_iccvw2019_paper.txt] of the dataset is publicly available (link). Each user is
- Who: anyone. Price: free.

### Contents

- What it is: a binocular generator built on UnityEyes. Each user is a PCA face shape, a skin texture, an eye texture, an iris size and kappa angles [confirmed: README].
  > [reports/phase2/evidence/eye-assets/u2eyes_README.md.txt] A user is identified (userid.xml file) by a different face shape (PCA model offered by UnityEyes), skin-textures, eye-textures, iris size, kappa angles, amongst other parameters.
- Assets: the same 20 eye-region skins and 5 iris textures as UnityEyes 2, plus `eyeball.3ds` and `eye_lashes.3ds` [confirmed: tree, `evidence/eye-assets/u2eyes_repo_tree_excerpt.txt`].
  > [reports/phase2/evidence/eye-assets/u2eyes_repo_tree_excerpt.txt] count iris textures: 5
  > [reports/phase2/evidence/eye-assets/u2eyes_iccvw2019_paper.txt] model offered by UnityEyes, whereas the 20 skin-textures
- Paper dataset: 1,000 users with 5,875 images each, about 6 million images in total, rendered at 4K (3840 x 2160) from a remote camera [confirmed: https://openaccess.thecvf.com/content_ICCVW_2019/papers/OpenEDS/Porta_U2Eyes_A_Binocular_Dataset_for_Eye_Tracking_and_Gaze_Estimation_ICCVW_2019_paper.pdf, sec. 3].
  > [reports/phase2/evidence/eye-assets/u2eyes_iccvw2019_paper.txt] U2Eyes database includes 1000 users, at a rate of 5,875
- Formats and Blender: Unity 2021.3.26f1 project. No Blender add-on [confirmed: `ProjectVersion.txt` in the tree excerpt].

### Fit

- Same eye model and lid behaviour as UnityEyes (inferred: same source). Built for a remote, binocular camera, not a near-eye one. The UnityEyes 2 paper measured 1.3 images per second for U2Eyes against 85.7 for UnityEyes 2 [confirmed: UnityEyes 2 paper sec. 3].
  > [reports/phase2/evidence/eye-assets/unityeyes2_etra25_paper.txt] per second, and U2Eyes generates 1.3 images per second.
- It adds nothing for this project that UnityEyes 2 lacks except per-user kappa and iris size, and its licence is stricter [inferred].

### License

- Name: CC BY-NC-SA 4.0 for the whole project, code and assets. Original text: `LICENSE.md` in the repository [confirmed: README; project page; LICENSE].
  > [reports/phase2/evidence/eye-assets/u2eyes_README.md.txt] This project is licensed under a Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License.
  > [reports/phase2/evidence/eye-assets/u2eyes_LICENSE.md.txt] __NonCommercial__ means not primarily intended for or directed towards commercial advantage or monetary compensation.
- Commercial use: **no**.
- Redistribution of the asset: **yes**, non-commercially and under the same licence.
- Distribution of rendered images: **yes**, non-commercially, if renders count as Adapted Material [inferred].
- Distribution of a model trained on renders: **unclear** [inferred].
- Upstream: the same scan question as UnityEyes 2 [inferred].

### Stop conditions

- **none.**

## SynthesEyes dataset

### Access

- Cambridge Apollo repository: https://www.repository.cam.ac.uk/items/f9464c88-5797-4f28-824c-10003a9704f7, one file `syntheseyes_data.zip`, 291.14 MB, DOI 10.17863/CAM.57942, direct link https://www.repository.cam.ac.uk/bitstreams/51ab1d63-1322-4371-a1b7-5b5508ceca31/download [confirmed: Apollo page]. Project page: https://www.cl.cam.ac.uk/research/rainbow/projects/syntheseyes/ [confirmed]. Not downloaded.
  > [reports/phase2/evidence/eye-assets/syntheseyes_apollo.txt] syntheseyes_data.zip (291.14 MB)
- Who: anyone. Price: free.

### Contents

- What it is: renders only. 11,382 close-up eye images of 120 x 80 pixels in 10 folders, one per eye-region model, each with a pickle holding `look_vec`, `head_pose` and 2D and 3D landmarks [confirmed: project page].
  > [reports/phase2/evidence/eye-assets/syntheseyes_page.txt] The dataset contains 11,382 synthesized close-up images of eyes.
- The models behind it are described but not released. The eyeball is two spheres (r = 12 mm, and 8 mm for the corneal bulge) over a flattened inner sphere for iris and sclera, with blend shapes for pupil dilation and iris size and four iris photo-textures. The eyelids move with gaze through blend shapes. The eye-region skin comes from Ten24 head scans [confirmed: https://arxiv.org/abs/1505.05916, sec. 3.A-3.D; LaTeX source in https://github.com/errollw/SynthesEyesICCV15, which has no licence].
  > [reports/phase2/evidence/eye-assets/syntheseyes_arxiv_1505.05916.txt] with two spheres (r1 = 12mm, r2 = 8mm [22]), the latter
  > [reports/phase2/evidence/eye-assets/syntheseyes_arxiv_1505.05916.txt] for dilated and constricted pupils, as well as large and small
  > [reports/phase2/evidence/eye-assets/syntheseyes_iccv15_04_model.tex.txt] Vertical saccades are always accompanied by eyelid motion, so we need to control eyelid positions according to the gaze vector.

### Fit

- No geometry or textures to put in Blender. The images are 120 x 80, in visible light, from remote-style viewpoints, so they do not fit a near-eye IR camera [inferred]. Its value is the eye-model design, which UnityEyes and UnityEyes 2 inherit [inferred].

### License

- Name: CC BY-NC-SA 4.0, from the Apollo record [confirmed: Apollo page].
  > [reports/phase2/evidence/eye-assets/syntheseyes_apollo.txt] Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)
- Commercial use: **no**. Redistribution: **yes**, non-commercially under the same licence. Distribution of rendered images: n/a (the asset is images). Distribution of a model trained on it: **unclear** [inferred].

### Stop conditions

- **none.**

## LEyes

### Access

- https://github.com/dcnieho/Byrneetal_LEyes. Large files (trained models, results) moved to a Box share (`lu.box.com`) named in the README [confirmed: README].
- Paper: https://arxiv.org/abs/2309.06129 (Behavior Research Methods 2025).
- Who: anyone. Price: free.

### Contents

- What it is: a generator of simple synthetic images for pupil and corneal-reflection detection. It draws features as 2D Gaussian distributions, not a rendered eye [confirmed: arXiv abstract and sec. 3].
  > [reports/phase2/evidence/eye-assets/arxiv_2309.06129_leyes_abs.txt] only models key image features required for video-based eye tracking using simple light distributions
- No identities, no eyeball, no eyelids, no textures [inferred from the above].

### Fit

- None for appearance. It could supplement pupil and glint detection, which this project does not train [inferred].

### License

- The GitHub API reports no licence file. The README puts the code and model under CC BY-NC-SA 4.0 and adds data conditions [confirmed: `evidence/eye-assets/leyes_repo_meta.json`; README].
  > [reports/phase2/evidence/eye-assets/leyes_README.md.txt] The code and model are licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 (CC NC-BY-SA 4.0) license.
  > [reports/phase2/evidence/eye-assets/leyes_README.md.txt] Data are available by permission of the authors.
- Commercial use: **no**. Redistribution: **yes**, non-commercially. Distribution of rendered images: **yes**, non-commercially. Distribution of a model trained on its images: **unclear** [inferred].

### Stop conditions

- **none.**

## Blender Human Base Meshes eye

### Access

- https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.1.0.zip, 49,732,301 bytes, dated 2023-11-14, no login [confirmed: HEAD and download]. The www.blender.org copy of the link answered 403 to my script.
- Who: anyone. Price: free.

### Contents

- One `.blend` with sculpting base meshes, among them "Base Mesh - Eye" [confirmed: https://wiki.blender.org/features/asset_system/asset_bundles/human_base_meshes/].
  > [reports/phase2/evidence/eye-assets/blender_human_base_meshes_wiki.txt] Base Mesh - Eye
- "Eye - Realistic" has 946 vertices in two parts: a sphere 33.7 mm across and a disc 16.7 mm across and 0.9 mm thick, which reads as an iris plate. The eyes inside the realistic bodies are single 24 mm spheres. No object has a material texture, and the only image in the file is the empty render result [confirmed: Blender CPU listing, `evidence/eye-assets/blender_human_base_meshes_inspection.txt`; "iris plate" inferred].
  > [reports/phase2/evidence/eye-assets/blender_human_base_meshes_inspection.txt] OBJ 'Eye - Realistic' verts=946 faces=944 parts=2 dims_m=(0.0337,0.0337,0.0337) uv_layers=1 materials=[] shape_keys=[]
  > [reports/phase2/evidence/eye-assets/blender_human_base_meshes_inspection.txt] images in the .blend: 1
- Formats: `.blend`, native to Blender 3.2 or later [confirmed: CG Channel article below].

### Fit

- Geometry only: no cornea shell, no iris texture, no rig, no lids. It adds nothing over the MPFB eye [inferred].

### License

- CC0, per CG Channel. The zip holds no licence file, and the blender.org demo-files page answered 403 to my script, so the primary statement was not read [confirmed: https://www.cgchannel.com/2023/06/download-blender-studios-free-human-base-meshes; zip listing].
  > [reports/phase2/evidence/eye-assets/blender_human_base_meshes_cgchannel.txt] The Human Base Meshes bundle is available free under a Creative Commons CC0 licence.
  > [reports/phase2/evidence/eye-assets/blender_human_base_meshes_inspection.txt] license or readme files in the zip: 0
- Commercial use: **yes**. Redistribution: **yes**. Distribution of rendered images: **yes**. Distribution of a model trained on renders: **yes** [inferred: CC0, secondary source].

### Stop conditions

- **none.**

## Wikihuman (Digital Emily 2) eye

### Access

- The Digital Emily 2 page at USC ICT lists a head model (Alembic and OBJ), skin maps, a shader, calibration and reference images. It lists no eye model [confirmed: https://vgl.ict.usc.edu/Data/DigitalEmily2/].
  > [reports/phase2/evidence/eye-assets/digital_emily2_ict_page.txt] Model: The model is provided in Alembic format and OBJ format.
  > [reports/phase2/evidence/eye-assets/digital_emily2_ict_page.txt] NOTE: By downloading this image, you agree to use this image for research and illustration purposes only
- The Wikihuman eye work was a Disney Research Zurich scan of Mike Seymour's eyes, announced in blog posts [confirmed: https://www.chaos.com/cn/wikihuman-project-eyeing-disney-zurich-research].
  > [reports/phase2/evidence/eye-assets/wikihuman_eye_chaos_blog.txt] Fortunately, Disney Research Zurich stepped in and offered use their pioneering scanning system to create digital versions of Mike’s eyes.
- No eye data download was found. A request to `www.wikihuman.org` now ends at chaos.com [confirmed: curl in this session]. The Wayback Machine holds 301 captured URLs under `www.wikihuman.org/index.php/`, and none is an eye data page [searched, not found: CDX listing, `evidence/eye-assets/wikihuman_wayback_url_list.txt`; the archived "eye scanning research" post].
  > [reports/phase2/evidence/eye-assets/wikihuman_wayback_url_list.txt] Total captured URLs: 301

### Contents

- No eye asset. The Emily 2 head OBJ zip is 18.1 MB and the textures zip 903 MB [confirmed: HEAD, `evidence/eye-assets/digital_emily2_head_checks.txt`]. The head belongs to the head-models slice.

### Fit

- None: there is no eye to use [inferred].

### License

- Digital Emily 2 assets are free but non-commercial [confirmed: https://www.cgchannel.com/2015/06/download-digital-human-labs-digital-emily-2-model/].
  > [reports/phase2/evidence/eye-assets/digital_emily2_cgchannel.txt] All of the downloads are free, but the assets are only licensed for non-commercial use.
- Commercial use: **no**. Redistribution: **no** (the page note forbids transfer). Distribution of rendered images: **no** for commercial work. Distribution of a model trained on renders: **no** for commercial work [inferred].

### Stop conditions

- **none** (nothing to obtain).

## Poly Haven

### Access

- https://polyhaven.com, with an open API at https://api.polyhaven.com/assets. No login [confirmed].

### Contents

- 2,396 assets: 1,000 HDRIs, 874 textures, 522 models. A whole-word search of ids, names, tags and categories for eye, iris, pupil, cornea, sclera, eyelash, skin, human, face and head found no eye, iris or human-skin asset. The hits were rock faces, animal-head sculptures, a magnifying glass and a lychee [confirmed: API, `evidence/eye-assets/polyhaven_api_search.txt`].
  > [reports/phase2/evidence/eye-assets/polyhaven_api_search.txt] total assets: 2396 by type (0=hdri,1=texture,2=model): {2: 522, 0: 1000, 1: 874}

### Fit

- No eye or skin texture. Its HDRIs can supply environment reflections on the cornea, as RIT-Eyes did with HDRI Haven maps (`reports/phase0/synthetic-sources.md`) [inferred]. In a near-eye headset the scene is mostly dark and lit by the LEDs, so this matters little [inferred].

### License

- CC0 for all assets [confirmed: https://polyhaven.com/license].
  > [reports/phase2/evidence/eye-assets/polyhaven_license.txt] Our assets are all licensed as CC0, which is effectively Public Domain even in jurisdictions that do not support the Public Domain.
- Commercial use: **yes**. Redistribution: **yes**. Distribution of rendered images: **yes**. Distribution of a model trained on renders: **yes** [inferred: CC0].

### Stop conditions

- **none.**

## ambientCG

### Access

- https://ambientcg.com, with an open API at https://ambientcg.com/api/v2/full_json. No login [confirmed].

### Contents

- 2,943 assets. Queries for eye, eyes, eyeball, iris, pupil, sclera, cornea, eyelash, face and head returned nothing. "skin" returned one leather material, and "human" one road-marking texture [confirmed: API, `evidence/eye-assets/ambientcg_api_search.txt`].
  > [reports/phase2/evidence/eye-assets/ambientcg_api_search.txt] query=skin numberOfResults=1 assets=Leather008

### Fit

- None for eyes or periocular skin [inferred].

### License

- CC0 for all assets [confirmed: https://docs.ambientcg.com/license/].
  > [reports/phase2/evidence/eye-assets/ambientcg_license.txt] All ambientCG assets are provided under the Creative Commons CC0 1.0 Universal License.
- Commercial use: **yes**. Redistribution: **yes**. Distribution of rendered images: **yes**. Distribution of a model trained on renders: **yes** [inferred: CC0].

### Stop conditions

- **none.**

## CASIA-IrisV4

### Access

- Project page: https://nlpr-sir.github.io/dataset/casia-irisv4. Its download links all point to the host `biometrics.idealtest.org`, which does not resolve [confirmed: page; DNS failure in `evidence/eye-assets/casia_access_check.txt`].
  > [reports/phase2/evidence/eye-assets/casia_access_check.txt] curl: (6) Could not resolve host: biometrics.idealtest.org
- The NIST catalogue still lists it as publicly available from the website [confirmed: https://tsapps.nist.gov/BDBC/Search/Details/224].
  > [reports/phase2/evidence/eye-assets/nist_bdbc_224_casia_irisv4.txt] Publicly available; download from website
- Unofficial copies on Hugging Face: `chitradrishti/CASIA-IRIS` (ungated, four subset zips) and `skyyttr/CASIA-Iris-Thousand` (tagged MIT) [confirmed: Hugging Face API, `evidence/eye-assets/huggingface_casia_mirrors.txt`]. CASIA's terms forbid such redistribution, so these copies should not be used [inferred: from the quote under License]. I did not download them.
  > [reports/phase2/evidence/eye-assets/huggingface_casia_mirrors.txt] {"id":"chitradrishti/CASIA-IRIS","gated":false
- Who: the page names no restriction on who may download.

### Contents

- What it is: a library of real iris images, plus one synthetic subset. 54,601 images from more than 1,800 real and 1,000 synthetic subjects, 8-bit grey JPEG, under near-infrared illumination or synthesised. 1.86 GB in total [confirmed: project page].
  > [reports/phase2/evidence/eye-assets/casia_irisv4_page.txt] CASIA-IrisV4 contains a total of 54,601 iris images from more than 1,800 genuine subjects and 1,000 virtual subjects. All iris images are 8 bit gray-level JPEG files, collected under near infrared illumination or synthesized.
  > [reports/phase2/evidence/eye-assets/casia_irisv4_page.txt] Download the whole database (1.86GB)
- Subsets: Interval (own close-up camera with a circular NIR LED array), Lamp, Twins (100 pairs), Distance (3 m), Thousand (20,000 images from 1,000 subjects) and Syn (10,000 synthetic images of 1,000 classes) [confirmed: project page].
  > [reports/phase2/evidence/eye-assets/casia_irisv4_page.txt] CASIA-Iris-Thousand contains 20,000 iris images from 1,000 subjects
  > [reports/phase2/evidence/eye-assets/casia_irisv4_page.txt] CASIA-Iris-Syn contains 10,000 synthesized iris images of 1,000 classes.
- Wavelength: not stated. Image resolution: not in the page text (Table 1 is an image) [searched, not found: project page, NIST listing].
- Subject IDs are in the file names [confirmed: project page section 3].

### Fit

- **Could the images serve as iris textures?** In principle yes. The Interval subset is close-up NIR with "very clear iris images" suited to "detailed texture features". The iris annulus would have to be unwrapped, the lids and the LED reflections removed, and the result mapped onto the eye mesh [confirmed: page for the description; inferred: the workflow].
  > [reports/phase2/evidence/eye-assets/casia_irisv4_page.txt] CASIA-Iris-Interval is well-suited for studying the detailed texture features of iris images.
- Each texture would be a real person's iris, a biometric identifier. Every rendered image would carry it [inferred].
- Not usable now: the official host is down and the terms are research-only [confirmed: above].

### License

- Terms on the project page, section 4: research and education only, all rights reserved, no distribution [confirmed: project page].
  > [reports/phase2/evidence/eye-assets/casia_irisv4_page.txt] The database is released for research and educational purposes.
  > [reports/phase2/evidence/eye-assets/casia_irisv4_page.txt] Any person or organization is not permitted to distribute, publish, copy, or disseminate this database.
- Commercial use: **no**.
- Redistribution of the asset: **no**.
- Distribution of rendered images: **no**, because renders would publish portions of the images [inferred].
- Distribution of a model trained on renders: **unclear** [inferred].

### Stop conditions

- **STOP: terms.** Use binds the user to research-only, no-distribution terms. The official download host does not resolve, and the mirrors are unauthorised.

## ND-IRIS-0405

### Access

- Notre Dame CVRL data page: https://cvrl-web.crc.nd.edu/projects/data/. A legal officer of the requesting institution signs the licence agreement and sends it to CVRL. Download instructions follow approval [confirmed: data page; licence agreement PDF https://cvrl.nd.edu/media/django-summernote/2018-09-19/397132ea-96bd-4f41-b796-7ffd63021e41.pdf; NIST listing https://tsapps.nist.gov/BDbC/Search/Details/371].
  > [reports/phase2/evidence/eye-assets/nd_iris_0405_license_agreement.txt] To receive a copy of the imagery, a legal officer of Researcher’s institution must sign this document and agree to observe the restrictions listed below.
  > [reports/phase2/evidence/eye-assets/nist_bdbc_371_nd_iris_0405.txt] We cannot accept licenses signed by students or faculty members.
- Who: institutions only, case by case. Price: none stated.

### Contents

- What it is: a library of real iris images. 64,980 images from 356 subjects (712 irises), 2004-2005, about 20.5 GB [confirmed: data page; technical report https://arxiv.org/abs/1606.04853].
  > [reports/phase2/evidence/eye-assets/nd_cvrl_data_page.txt] Data Type: IR Iris Still, Approximate Download Size: 20.5 GB
  > [reports/phase2/evidence/eye-assets/nd_iris_0405_tech_report_arxiv_1606.04853.txt] The ND 2004-2005 iris image dataset contains 64,980 images corresponding to 356 unique
- Camera: LG 2200 with three near-IR LEDs, 640 x 480 images. Wavelength in nm: not stated [confirmed: technical report sec. II.A; searched, not found: nm value in the report].
  > [reports/phase2/evidence/eye-assets/nd_iris_0405_tech_report_arxiv_1606.04853.txt] The LG 2200 system illuminates the ocular region using three near-IR LEDS
  > [reports/phase2/evidence/eye-assets/nd_iris_0405_tech_report_arxiv_1606.04853.txt] with 480 rows and 640 columns.
- Subjects: ages 18 to 75, 158 female and 198 male, 250 Caucasian, 82 Asian and 24 other [confirmed: technical report sec. III].

### Fit

- **Could the images serve as iris textures?** In principle yes, after unwrapping and cleaning, with the same biometric caveat as CASIA [inferred]. The agreement also forbids modifying the images without approval, and making textures modifies them [inferred].

### License

- Name: ND-IRIS-0405 Database License Agreement [confirmed: PDF above].
  > [reports/phase2/evidence/eye-assets/nd_iris_0405_license_agreement.txt] Without prior approval from UND, the ND-IRIS-0405 database, in whole or in part, may not be modified or used for commercial purposes.
  > [reports/phase2/evidence/eye-assets/nd_iris_0405_license_agreement.txt] will not be further distributed, published, copied, or disseminated in any way or form whatsoever, whether for profit or not.
- Commercial use: **no**.
- Redistribution of the asset: **no**.
- Distribution of rendered images: **no** without approval [inferred].
- Distribution of a model trained on renders: **unclear** [inferred].

### Stop conditions

- **STOP: terms.** Needs an institution-signed licence.

## PolyU Cross-Spectral Iris Images Database

### Access

- https://www4.comp.polyu.edu.hk/~csajaykr/polyuiris.htm. Apply through an online form, then get download instructions by email [confirmed: page].
  > [reports/phase2/evidence/eye-assets/polyu_cross_spectral_iris_page.txt] Visit the online application link and provide all the details in this application form;
- Who: applicants the authors approve. Price: none stated.

### Contents

- What it is: real iris images taken at the same moment in NIR and in visible light. 12,540 images from 209 subjects, both eyes, 15 instances each, 640 x 480, with pixel-to-pixel correspondence between the two bands [confirmed: page].
  > [reports/phase2/evidence/eye-assets/polyu_cross_spectral_iris_page.txt] with pixel correspondences in both the near-infrared and visible iris images.
- Wavelength: not stated on the page [searched, not found: page].

### Fit

- **Could the images serve as iris textures?** Yes in principle, with the biometric caveat. Its real value is different: it is the only paired visible and NIR iris set found. It could fit a visible-to-NIR mapping for the RGB iris textures of MakeHuman or UnityEyes [inferred].

### License

- All rights reserved; commercial use and distribution prohibited [confirmed: page].
  > [reports/phase2/evidence/eye-assets/polyu_cross_spectral_iris_page.txt] All the rights of The Hong Kong Polytechnic University Cross-Spectral Iris Images are reserved and commercial use/distribution of this database is strictly prohibited.
- Commercial use: **no**. Redistribution: **no**. Distribution of rendered images: **no** [inferred]. Distribution of a model trained on renders or on a mapping fitted to it: **unclear** [inferred].

### Stop conditions

- **STOP: terms.** Application form.

## NIST skin reflectance reference data

### Access

- Catalogue: https://catalog.data.gov/dataset/reference-data-set-of-human-skin-reflectance. Data file: https://opendata.nist.gov/1832_Data_JResNIST_skinrefl%20v3.txt (2,119,696 bytes), downloaded with no login. Paper: Cooksey, Allen, Tsai, J. Res. NIST 122:26 (2017), https://nvlpubs.nist.gov/nistpubs/jres/122/jres.122.026.pdf [confirmed: all three].
- Who: anyone. Price: free.

### Contents

- 100 subjects, three spectra each and their average, 250 to 2500 nm, measured on a 25 mm circle on the inside of the right forearm [confirmed: catalogue; paper].
  > [reports/phase2/evidence/eye-assets/nist_skin_reflectance_datagov.txt] This data set contains 100 reference reflectance spectra of human skin, spanning the wavelength region from 250 nm to 2500 nm.
  > [reports/phase2/evidence/eye-assets/nist_skin_reflectance_jres_122_026.txt] The test area was a 25 mm diameter circle located on the inside of the subject’s right forearm.
- Computed here over the 100 averages: mean reflectance 0.316 at 550 nm, 0.603 at 850 nm and 0.532 at 940 nm. The brightest-to-darkest ratio across subjects is 3.66 at 550 nm, 1.36 at 850 nm and 1.24 at 940 nm [confirmed: script output, `evidence/eye-assets/nist_skin_reflectance_stats.txt`].
  > [reports/phase2/evidence/eye-assets/nist_skin_reflectance_stats.txt] spread (max/min across subjects) at 550 nm = 3.66, at 850 nm = 1.36, at 940 nm = 1.24
  > [reports/phase2/evidence/eye-assets/nist_skin_reflectance_stats.txt] 850 nm: mean 0.603  min 0.489  max 0.664  max/min 1.36

### Fit

- It gives a NIR albedo target per skin tone. An RGB skin texture can be rescaled so its mean matches a value drawn from 0.49 to 0.66 at 850 nm (0.47 to 0.58 at 940 nm). It is forearm skin, not periocular, and it has no spatial texture [inferred].
- It tells the renderer what to vary: in NIR the skin-tone range is a third of the visible one, so most visible-light tone variety would be wasted [inferred: from the ratios].

### License

- NIST data made by NIST staff is not under US copyright (17 U.S.C. §105) and may be under foreign copyright. The catalogue lists access level public and the NIST licence page [confirmed: https://www.nist.gov/open/license; catalogue].
  > [reports/phase2/evidence/eye-assets/nist_open_license.txt] Data/works created by NIST employees that are not covered by the Standard Reference Data Act are subject to 17 U.S.C. §105 and generally are not subject to copyright protection within the United States.
  > [reports/phase2/evidence/eye-assets/nist_skin_reflectance_datagov.txt] accessLevel public
- Commercial use: **yes**. Redistribution: **yes** in the US, with the NIST statement. Distribution of rendered images: **yes**. Distribution of a model trained on renders: **yes** [inferred: no US copyright].

### Stop conditions

- **none.**

## Iris NIR appearance references (Daugman melanin page, NISTIR 8252)

### Access

- J. Daugman, "Absorption spectrum of melanin": https://www.cl.cam.ac.uk/~jgd1000/melanin.html [confirmed].
- NISTIR 8252, "IREX IX Part Two: Multispectral Iris Recognition", free of charge: https://nvlpubs.nist.gov/nistpubs/ir/2019/NIST.IR.8252.pdf [confirmed].
- Lin et al. (arXiv 2503.16742) on why they captured at 850 nm [confirmed: https://arxiv.org/html/2503.16742].

### Contents

- Melanin absorbs little above 700 nm, so iris colour plays almost no role in the 700 to 900 nm band. Iris reflectance is nearly flat there, and pigment spots vanish. The iris looks brighter at longer wavelengths because sclera and skin get darker [confirmed: Daugman page].
  > [reports/phase2/evidence/eye-assets/daugman_melanin_page.txt] In the near infrared wavelengths of light used for iris recognition (700nm - 900nm), iris pigmentation and apparent colour in the visible band (400nm - 700nm) play almost no role.
  > [reports/phase2/evidence/eye-assets/daugman_melanin_page.txt] although the iris looks much brighter in video images acquired in the longer wavelengths simply because the sclera and skin are much darker (less reflective) in those wavelengths
- NISTIR 8252 tested matchers on a multispectral set of about 250,000 iris samples from over 200 subjects (SMU's CMID). Matching works best near 850 to 910 nm, and darker irises match better than lighter ones at NIR wavelengths [confirmed: NISTIR 8252, Executive Summary].
  > [reports/phase2/evidence/eye-assets/nist_ir_8252.txt] It contains about a quarter-million iris samples from over 200 subjects, by far the largest of its kind as of this writing.
  > [reports/phase2/evidence/eye-assets/nist_ir_8252.txt] However, at standard NIR wavelengths darker irises tend to match better than lighter irises.
  > [reports/phase2/evidence/eye-assets/nist_ir_8252.txt] Nearly every matcher performs better at 910 nm
- Lin et al. captured at the target wavelength because RGB and NIR eye images differ, and they flag skin as wavelength-dependent [confirmed: arXiv 2503.16742 secs. 3.1 and 5].
  > [reports/phase2/evidence/eye-assets/arxiv_2503.16742_html.txt] As noted in [20], there is a domain gap between RGB images and NIR images used for eye tracking,
  > [reports/phase2/evidence/eye-assets/arxiv_2503.16742_html.txt] This consideration is important because human skin exhibits differing reflections under infrared illumination [26]
- Whether the CMID images in NISTIR 8252 are public [not searched].

### Fit

- A visible-light iris texture looks wrong in NIR mainly through its colour and pigment spots, not its fibre structure. A first NIR iris can therefore keep the texture's relief and luminance structure, drop colour and freckles, and set iris brightness above the skin and sclera. That brightness is no longer tied to eye colour [inferred from the quotes above].
- The Swirski eyemodel's two IR iris textures were made this way by hand. RIT-Eyes rendered skin from the red channel (`reports/phase0/synthetic-sources.md`) [inferred: the same idea].

### License

- Reading and citing only; no asset is taken. NISTIR 8252 is a free US government publication [confirmed: its cover]. The Daugman page states no licence [searched, not found: the page].
- Commercial use, redistribution, rendered images, trained model: **n/a**.

### Stop conditions

- **none.**

## "Digitally Prototype Your Eye Tracker" (Lin et al., arXiv 2503.16742)

### Access

- No code, data or project link in the arXiv abstract or HTML, and no repository on GitHub [searched, not found: https://arxiv.org/abs/2503.16742, https://arxiv.org/html/2503.16742, `gh search repos`, `evidence/eye-assets/github_search_eye_renderers.txt`]. The authors are at Meta and the University of Toronto [confirmed: arXiv HTML author block].

### Contents

- A light dome with 20 NIR cameras and 16 LEDs at 850 nm. It reconstructs the eye and periocular region of real people as NeRF and mesh hybrids: 195 identities, 114 gaze targets each, right eye only, gaze within ±35° [confirmed: arXiv HTML secs. 1, 3.1, 4.1.2, 5].
  > [reports/phase2/evidence/eye-assets/arxiv_2503.16742_html.txt] The setup (Fig. 2) is composed of 20 NIR cameras (model type: IDS UI-3370CP-NIR) and 16 point lights of NIR LEDs at 850 nm (OSRAM LZ1-10R702)
  > [reports/phase2/evidence/eye-assets/arxiv_2503.16742_html.txt] There are 114 gaze representations per identity across 195 identities in the digital eye tracker

### Fit

- This would be the ideal source: real NIR appearance, many identities, any camera layout. It is not released [inferred].

### License

- None published. Commercial use, redistribution, rendered images, trained model: **n/a** (nothing released).

### Stop conditions

- **none** (nothing to obtain).

## GazePrior (arXiv 2605.22359)

### Access

- The project page links the paper, ControllableGaze and Project Aria's eye-tracking repository, but no GazePrior code or data. GitHub search finds no repository [searched, not found: https://corentindumery.github.io/projects/gazeprior.html, arXiv HTML links, `gh search repos gazeprior`].

### Contents

- A conditional radiance-field prior over identity, gaze and lighting, pretrained on the Lin et al. capture set. It retargets annotated headset data to new camera layouts [confirmed: arXiv HTML sec. 4.1; project page].
  > [reports/phase2/evidence/eye-assets/arxiv_2605.22359_html.txt] It includes over 400 subjects with variations in gaze direction and light settings.
- Result: the public Aria model trained only on GazePrior data reaches 5.85°, against 12.5° for other baselines and 4.35° for real Aria labels [confirmed: project page].
  > [reports/phase2/evidence/eye-assets/gazeprior_project_page.txt] GazePrior data cuts average gaze error to 5.85° compared with 12.5° for other baselines without any

### Fit

- Not usable; it shows what real NIR identities buy over hand-built ones [inferred].

### License

- None published. All four answers **n/a**.

### Stop conditions

- **none** (nothing to obtain).

## Synthetic iris generators and sets (iWarpGAN, WVU synthetic iris)

### Access

- iWarpGAN: https://github.com/yadavshi/iWarpGAN holds training code without a licence file or trained weights. It must be trained on a real iris set [confirmed: `evidence/eye-assets/synthetic_iris_repos.txt`].
- WVU synthetic iris collection: a README at https://github.com/CITeR-Research/Dataset-Synthetic-Iris-Collection says it is released under the CITeR Database Release Agreement. The WVU page it names answered 421 to my script [confirmed: README; WVU page not read].
  > [reports/phase2/evidence/eye-assets/synthetic_iris_repos.txt] Available to researchers under the CITeR Database Release Agreement.
- Other GitHub hits (`worldcoin/synthetic-iris-generator`: an empty README; a few small GAN projects) offer no usable set [confirmed: search log, `evidence/eye-assets/github_search_eye_renderers_2.txt`].

### Contents

- WVU: texture-based synthetic irises (1,000 classes, 7 samples each) and model-based ones (5,000 subjects, both eyes, 16 images per class) [confirmed: README].
  > [reports/phase2/evidence/eye-assets/synthetic_iris_repos.txt] Databases of synthetic irides: texture based (1000 classes with 7 samples per class) and model based (5000 subjects, left and right eye; Each class has 16 images).

### Fit

- Synthetic NIR irises would avoid the biometric problem of real irises. None is free to use now [inferred].

### License

- iWarpGAN: no licence, so default copyright [inferred]. WVU: an agreement, terms not read. Commercial use: **no** (iWarpGAN) / **unclear** (WVU). Redistribution: **no**. Rendered images and trained model: **unclear**.

### Stop conditions

- **STOP: terms** for the WVU set (release agreement).

## Covered elsewhere

- RIT-Eyes, the Swirski eyemodel, OpenSFEDS and UnityEyes: `reports/phase0/synthetic-sources.md`. NVGaze synthetic: `reports/phase0/nvgaze.md`.
- One change to Phase 0: that report records UnityEyes as having no licence. The UnityEyes source now public in the UnityEyes 2 repository carries an MIT licence that Erroll Wood committed in 2018 (UnityEyes 2 section). Whether it covers the 2016 UnityEyes download is unclear [inferred].
- Face-based generators were skipped as out of scope (`research.md` section 9): ControllableGaze (linked from the GazePrior page) and GazeGene.

## Shortlist

This ranking is my inference.

1. **MakeHuman / MPFB2 eyes, eyelashes and CC0 skins.** It is the only option that is commercially clean end to end, plugs into Blender, and gives unlimited head identities (the head-models slice) with separate eyes and a cornea layer. Its weaknesses can be fixed in the scene: a lid driver, a NIR texture rule, and perhaps a smaller eye. First test: in the project's Blender 4.5.17, build one MPFB character with high-poly eyes, the procedural eye material and eye IK. Put the fitted VRGaze camera and LED ring from `configs/swirski_vrgaze.toml` around its left eye. When the GPU is free, render a 9-point gaze grid at 200 x 200. Check three things: the projected pupil centre matches the IK label, the lids do not cut the cornea at ±30° pitch, and the iris, sclera and skin grey levels sit near those of VRGaze crops after an NIR conversion.
2. **UnityEyes 2 eye-region assets.** They have the most realistic near-eye identity content found: 20 scanned periocular skins at 2048 x 2048, gaze-coupled lids, and pupil and iris sizes in millimetres. Its MIT code also allows a second renderer with multi-camera near-eye control. It ranks second because the scan-derived textures may not be Wood's to license, so the results would be research-only for now. First test: import `eyeball.3ds`, `eye_lashes.3ds` and one PCA eye-region mesh with `f01` maps into the Swirski scene, or run the Linux build with a `camera_config.json` holding the VRGaze camera. Then check that the eye-region mesh rebuilds from the PCA files and that lids, iris and pupil land where the label says.
3. **NIST skin reflectance data, used with the Daugman and NISTIR 8252 guidance, as the NIR conversion rule.** It does not add identities, but every asset above ships RGB textures, and this is the only free, citable NIR data found. First test: convert the Swirski head's skin and one MPFB skin to NIR albedo drawn from the NIST 850 nm range, and convert the iris to luminance-only relief. Render the existing pilot frames again, and compare skin, sclera and iris grey-level ratios with VRGaze crops before training anything.

## Open questions

1. **Do the UnityEyes skin textures carry Wood's MIT grant?** And did the Ten24 terms at purchase time allow it? Settled by Erroll Wood (or Cambridge) saying what the 2018 licence covers, and 3D Scan Store saying which terms applied to the scans. Until then, UnityEyes 2 and U2Eyes renders are research-only.
2. **Was the original UnityEyes repository public with that licence?** Phase 0 recorded no licence for the 2016 zip. Settled by finding Wood's original repository, or by asking him.
3. **How large are MPFB eyes after fitting, and does it matter?** The helper is 27.6 mm wide against a 24 mm eyeball. Settled by applying the `.mhclo` fit in MPFB on the CPU and measuring the fitted eye.
4. **Can MPFB lids follow gaze well enough?** No built-in coupling was found. Settled by driving the "closure" and "opened-up" targets from the eye bone's pitch and checking lid position against VRGaze images.
5. **Is there a free NIR iris texture with commercial rights?** None was found. CASIA, ND-IRIS-0405 and PolyU are research-only and biometric. Settled by the operator either accepting a converted-RGB iris (Fit of the NIR references) or applying for a set and accepting research-only results.
6. **Is CASIA moving to a new host?** Its download host does not resolve. Settled by a message to CASIA, which this run may not send.
7. **Are the CMID multispectral images of NISTIR 8252 available?** Not searched. Settled by reading the report's data section or asking NIST.
8. **Will Meta release the Lin et al. captures or GazePrior?** Neither page promises it. Settled by watching the ETRA 2026 version and the project page.
9. **Is there a cornea bulge in the UnityEyes `eyeball.3ds`?** Not opened. Settled by importing it on the CPU and measuring the front curvature.
