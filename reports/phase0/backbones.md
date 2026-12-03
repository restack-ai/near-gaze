# Phase 0 slice: backbones

Checked on 2026-12-02. Every fetch was anonymous: no account, no token, no form, no license acceptance. DINOv3 code and weights were not downloaded or run, because the DINOv3 License says that using the materials counts as accepting it. Saved copies are in `reports/phase0/evidence/backbones/`. The arXiv PDFs are in `data/_phase0/backbones/`.

## Summary

| asset | obtainable now | size | subjects | gaze label type | commercial use | stop condition |
| --- | --- | --- | --- | --- | --- | --- |
| DINOv3 (code and weights) | after terms. The Meta form and the official HF repos also need approval. The `timm/` HF mirrors have no gate, but using them still accepts the license. | ViT-S/16 86.4 MB, ViT-B/16 342.7 MB, ConvNeXt-T 111.3 MB (safetensors) | not applicable | not applicable | yes, with conditions: pass the license on, attribute, follow trade-control and privacy-law terms | STOP: terms |
| DINOv2 (code and weights) | yes. Public CDN and ungated HF repos. | ViT-S/14 88.3 MB, ViT-B/14 346.4 MB (.pth) | not applicable | not applicable | yes (Apache 2.0) | none |
| DistillGaze (arXiv 2604.02509) | no. No code, weights, or data released. | not applicable | paper: 2,222 Aria participants plus 998 synthetic subjects, none released | not applicable | not applicable (nothing released) | none |

## DINOv3

### Access

Code: the GitHub repository is public and needs no login [confirmed: https://api.github.com/repos/facebookresearch/dinov3]. GitHub reports its license as `other` / `NOASSERTION`. The README puts code and weights under the same license:

> [reports/phase0/evidence/backbones/dinov3_README.md] DINOv3 code and model weights are released under the DINOv3 License.

The code is part of the "DINO Materials", and using any part of them binds the user to the license. Running the DINOv3 code is therefore an acceptance step too, not only downloading the weights:

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] By clicking “I Accept” below or by using or distributing any portion or element of the DINO Materials, you agree to be bound by this Agreement.

Weights. There are three routes. None was used.

1. Meta request form at https://ai.meta.com/resources/models-and-libraries/dinov3-downloads/ [confirmed: https://ai.meta.com/resources/models-and-libraries/dinov3-downloads/]. The page includes the license text (the August 14, 2025 version) and a confirmation message that promises an email. The README says that approval returns an email with the weight URLs:
   > [reports/phase0/evidence/backbones/meta_dinov3-downloads-page.txt] Thank you for submitting a request. We will email you with more information regarding your download.

   > [reports/phase0/evidence/backbones/dinov3_README.md] Please follow the link provided below to get access to all the model weights: once accepted, an e-mail will be sent with the complete list of URLs pointing to all the available model weights (both backbones and adapters).

   Steps: open the page, fill in the form, accept the license, submit, wait for the email, then fetch each URL with `wget`, as the README advises. The form fields are drawn by JavaScript and are not in the static HTML [searched, not found: static HTML of the downloads page]. An email address is required [inferred: the confirmation text promises an email].
2. Official Hugging Face repositories `facebook/dinov3-*`. The API field `"gated"` reads `"manual"` for all five repositories checked: ViT-S/16, ViT-S+/16, ViT-B/16, ConvNeXt-T, and ConvNeXt-S [confirmed: https://huggingface.co/api/models/facebook/dinov3-vitb16-pretrain-lvd1689m] [confirmed: https://huggingface.co/api/models/facebook/dinov3-vits16-pretrain-lvd1689m] [confirmed: https://huggingface.co/api/models/facebook/dinov3-convnext-tiny-pretrain-lvd1689m]. Without a token, a file fetch returns HTTP 401:
   > [reports/phase0/evidence/backbones/hfapi_dinov3-vitb16-pretrain-lvd1689m.json] "gated":"manual"

   > [reports/phase0/evidence/backbones/hf401_dinov3-vits16-pretrain-lvd1689m.md.txt] Access to model facebook/dinov3-vits16-pretrain-lvd1689m is restricted. You must have access to it and be authenticated to access it. Please log in.

   > [reports/phase0/evidence/backbones/hfpage_dinov3-vits16-pretrain-lvd1689m.txt] You need to agree to share your Hugging Face information to access this model

   Steps, read from `cardData.extra_gated_fields`:
   1. Create a Hugging Face account and log in.
   2. Open each model page, for example https://huggingface.co/facebook/dinov3-vits16-pretrain-lvd1689m.
   3. Fill in First Name, Last Name, Date of birth, Country, Affiliation, and Job title. Job title is a choice of Student, Research Graduate, AI researcher, AI developer/engineer, Reporter, or Other. The gate also records location from the IP address (`"geo":"ip_location"`).
   4. Tick the acceptance checkbox and press Submit.
   5. Wait for manual approval.
   6. Download with an HF token.
   > [reports/phase0/evidence/backbones/hfapi_dinov3-vits16-pretrain-lvd1689m.json] By clicking Submit below I accept the terms of the license and acknowledge that the information I provide will be collected stored processed and shared in accordance with the Meta Privacy Policy

   Each repository carries its own gate configuration. Whether one approval covers all repositories is unknown [inferred: the gate fields are stored per repository].
3. `timm/` mirrors on Hugging Face, created in September 2025. They have no gate (`"gated":false`), and their card names the same DINOv3 License [confirmed: https://huggingface.co/api/models/timm/vit_base_patch16_dinov3.lvd1689m] [confirmed: https://huggingface.co/api/models/timm/vit_small_patch16_dinov3.lvd1689m] [confirmed: https://huggingface.co/timm/vit_small_patch16_dinov3.lvd1689m]. Anyone can download them without an account, but using them is still acceptance under the clause quoted above. The `timm` conversion also changed the weights a little:
   > [reports/phase0/evidence/backbones/hfapi_timm_vit_base_patch16_dinov3.lvd1689m.json] "gated":false

   > [reports/phase0/evidence/backbones/hfcard_timm_vit_small_patch16_dinov3.lvd1689m.md] license_name: dinov3-license

   > [reports/phase0/evidence/backbones/hfcard_timm_vit_small_patch16_dinov3.lvd1689m.md] The original model weights ended up with all QKV projection biases being zeroes. For `timm`, have disabled the QKV bias (`qkv_bias=False`) for the models and not loaded the zero weights.

Unofficial re-uploads by individual users also show up in Hub search, for example `camenduru/` and `Tooony133/`. Their provenance is unknown, so do not use them [confirmed: https://huggingface.co/api/models?search=dinov3&sort=downloads&direction=-1&limit=30].

Who may get the weights: any adult who is not a target of trade controls (license §1.b.v). On the official routes Meta also approves each request by hand, and the approval criteria are not published [searched, not found: README, model card, downloads page HTML].

### Contents

The model card lists 12 models. Ten are pretrained on web data (LVD-1689M): one ViT-7B, five ViT models distilled from it (S, S+, B, L, H+), and four ConvNeXt models distilled from it (T, S, B, L). Two are pretrained on satellite data [confirmed: https://raw.githubusercontent.com/facebookresearch/dinov3/main/MODEL_CARD.md].

| variant | patch | params (model card) | weight file, `facebook/` HF (safetensors) | weight file, `timm/` mirror (safetensors) |
| --- | --- | --- | --- | --- |
| ViT-S/16 (distilled) | 16 | 21M | 86,406,384 B | 86,362,376 B |
| ViT-S+/16 (distilled) | 16 | 29M | 114,794,096 B | not checked |
| ViT-B/16 (distilled) | 16 | 86M | 342,662,192 B | 342,579,728 B |
| ConvNeXt-Tiny (distilled) | conv | 29M (timm card: 27.8M) | 111,299,216 B | 111,298,008 B |
| ConvNeXt-Small (distilled) | conv | 50M | 197,854,928 B | not checked |

Sources: the HF API `siblings[].size` field [confirmed: https://huggingface.co/api/models/facebook/dinov3-vits16-pretrain-lvd1689m?blobs=true] [confirmed: https://huggingface.co/api/models/facebook/dinov3-vitb16-pretrain-lvd1689m?blobs=true] and the model card:

> [reports/phase0/evidence/backbones/dinov3_MODEL_CARD.md] ViT-S (21M parameters): patch size 16, embedding dimension 384, 4 register tokens, 6 heads, MLP FFN, RoPE

> [reports/phase0/evidence/backbones/dinov3_MODEL_CARD.md] ViT-B (86M parameters): patch size 16, embedding dimension 768, 4 register tokens, 12 heads, MLP FFN, RoPE

> [reports/phase0/evidence/backbones/dinov3_MODEL_CARD.md] ConvNeXt Tiny (29M parameters)

Pretraining data, as the model card names it: LVD-1689M, drawn from public Instagram posts. These are natural RGB images with no IR or monochrome domain [inferred: the model card and paper §3.1 describe only web photos].

> [reports/phase0/evidence/backbones/dinov3_MODEL_CARD.md] Web dataset (LVD-1689M): a curated dataset of 1,689 millions of images extracted from a large data pool of 17 billions web images collected from public posts on Instagram

Pretraining resolution (https://arxiv.org/abs/2508.10104):

- Main training used global crops of 256 px and local crops of 112 px (§3.2).
- The 7B model then had a short high-resolution phase with global crops of 512 and 768 (§5.1 and App. C).
- Distillation of the small models "uses the same training objective as in the first training phase" (§5.2).
- The paper does not say whether the distilled ViT-S and ViT-B also went through the high-resolution phase [searched, not found: §5.1, §5.2, App. C].
- The only distillation config released for a ViT uses 256-px global crops. That config is for ViT-L. No ViT-S or ViT-B distillation config is released apart from `multidist_tests` [confirmed: https://raw.githubusercontent.com/facebookresearch/dinov3/main/dinov3/configs/train/dinov3_vitl16_lvd1689m_distilled.yaml].
- The `timm` cards give "Image size: 256 x 256" for ViT-S and ViT-B, and 224 for ConvNeXt-T.

> [reports/phase0/evidence/backbones/arxiv_2508.10104.txt] We use square images with a side length of 256/112 pixels for global/local crops

> [reports/phase0/evidence/backbones/arxiv_2508.10104.txt] Specifically, we consider global crop sizes from {512, 768} and local crop sizes from {112, 168, 224, 336} and train the model for 10k additional iterations.

> [reports/phase0/evidence/backbones/dinov3_config_vitl16_lvd1689m_distilled.yaml] global_crops_size: 256

> [reports/phase0/evidence/backbones/dinov3_MODEL_CARD.md] The models can accept larger images provided the image shapes are multiples of the patch size (16). If this condition is not verified, the model will crop to the closest smaller multiple of the patch size.

Fit to near-eye input: DistillGaze feeds 320×240 monochrome IR crops (arXiv 2604.02509 §4.1). At patch 16 that gives 20×15 = 300 patch tokens. That is fewer than the 256-px pretraining size (16×16 = 256 tokens) in one dimension and more in the other. The single IR channel has to be copied into three RGB channels [inferred: from the model card crop rule and the DistillGaze input size].

A related small model that is not DINOv3: EUPE ViT-T/S/B on `timm/`. ViT-T has 5.5M params at 256×256, and the models are distilled on LVD-1689M. Its license is FAIR Noncommercial Research, not DINOv3 [confirmed: https://huggingface.co/api/models/timm/vit_tiny_patch16_dinov3_qkvb.eupe_lvd1689m]. It is noncommercial, so it is useful only as a research-only comparison.

> [reports/phase0/evidence/backbones/hfcard_timm_vit_tiny_patch16_dinov3_qkvb.eupe_lvd1689m.md] license: fair-noncommercial-research-license

Subject IDs and session IDs: not applicable.

### Gaze labels

not applicable

### License

Name: DINOv3 License, a custom Meta license that is not open source. Original text: https://ai.meta.com/resources/models-and-libraries/dinov3-license/ [confirmed: https://ai.meta.com/resources/models-and-libraries/dinov3-license/]. The HF model cards link there. The repository copy is https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md [confirmed: https://raw.githubusercontent.com/facebookresearch/dinov3/main/LICENSE.md].

The two copies differ. The Meta page is dated August 14, 2025 and requires a "Built with DINOv3" notice. The repository copy is dated August 19, 2025 and has no such notice. Its only change since the first import (commit `ffb4bb8`) is the date and the list of sections that survive termination. The first import did not have the "Built with" clause either [confirmed: https://api.github.com/repos/facebookresearch/dinov3/commits/ffb4bb89c6558ca3244655c25a3955d01788b732] [confirmed: https://raw.githubusercontent.com/facebookresearch/dinov3/11c5863838518425a70b32aa11546a9583ae28e2/LICENSE.md]. The texts do not say which copy governs, so this is unclear. The safe course is to meet both.

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] DINOv3 License August 14, 2025

> [reports/phase0/evidence/backbones/dinov3_LICENSE.md] Last Updated: August 19, 2025

Grant, which covers commercial use. Neither copy uses the word "commercial" or has a field-of-use limit [searched, not found: both license texts, the word "commercial"]:

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] You are granted a non-exclusive, worldwide, non-transferable and royalty-free limited license under Meta’s intellectual property or other rights owned by Meta embodied in the DINO Materials to use, reproduce, distribute, copy, create derivative works of, and make modifications to the DINO Materials.

Redistribution and derivatives. The Meta page version:

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] i. Distribution of DINO Materials, and any derivative works thereof, are subject to the terms of this Agreement. If you distribute or make the DINO Materials, or any derivative works thereof, available to a third party, you may only do so under the terms of this Agreement. You shall (A) provide a copy of this Agreement with any such DINO Materials; and (B) prominently display “Built with DINOv3” on a related website, user interface, blogpost, about page, or product documentation.

The repository version:

> [reports/phase0/evidence/backbones/dinov3_LICENSE.md] i. Distribution of DINO Materials, and any derivative works thereof, are subject to the terms of this Agreement. If you distribute or make the DINO Materials, or any derivative works thereof, available to a third party, you may only do so under the terms of this Agreement and you shall provide a copy of this Agreement with any such DINO Materials.

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] ii. If you submit for publication the results of research you perform on, using, or otherwise in connection with DINO Materials, you must acknowledge the use of DINO Materials in your publication.

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] a. Subject to Meta’s ownership of DINO Materials and derivatives made by or for Meta, with respect to any derivative works and modifications of the DINO Materials that are made by you, as between you and Meta, you are and will be the owner of such derivative works and modifications.

Other limits that matter for a product:

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] You agree not to use, or permit others to use, DINO Materials for any activities subject to the International Traffic in Arms Regulations (ITAR) or end uses prohibited by Trade Controls, including those related to military or warfare purposes, nuclear industries or applications, espionage, or the development or use of guns or illegal weapons.

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] iv. Your use of the DINO Materials will not involve or encourage others to reverse engineer, decompile or discover the underlying components of the DINO Materials.

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] Meta may modify this Agreement from time to time; provided that they are similar in spirit to the current version of the Agreement, but may differ in detail to address new problems or concerns. All such changes will be effective immediately. Your continued use of the DINO Materials after any modification to this Agreement constitutes your agreement to such modification.

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] Upon termination of this Agreement, you shall delete and cease use of the DINO Materials.

Is a 256K-parameter student distilled from a DINOv3 teacher a derivative? **Unclear.** The definition that decides it covers the trained weights but says nothing about models trained on their outputs:

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] “DINO Materials” means, collectively, Documentation and the models, software and algorithms, including machine-learning model code, trained model weights, inference-enabling code, training-enabling code, fine-tuning enabling code, and other elements of the foregoing distributed by Meta and made available under this Agreement.

The Agreement never defines "derivative works" [searched, not found: both license texts]. It has no clause that extends its terms to models trained on DINO outputs. The word "output" appears only in the warranty disclaimer (§3) and the litigation clause (§5.b):

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] THE DINO MATERIALS AND ANY OUTPUT AND RESULTS THEREFROM ARE PROVIDED ON AN “AS IS” BASIS

Reading:

- A DINOv3 ViT-B teacher fine-tuned or self-distilled on eye images is a derivative work. Its weights are modified DINO Materials [inferred: §1.a "make modifications to the DINO Materials"].
- A 256K FBNet student does not copy any DINOv3 weights and is trained only on the teacher's features or pseudo-labels. The text does not clearly cover it. "Derivative work" falls back to its copyright-law meaning under California law (§7), and the text does not settle how that applies to a model trained on another model's outputs [inferred: no definition and no outputs clause]. Counsel would have to settle this.
- If the student is a derivative work, it can still be shipped commercially, but only under the DINOv3 License, with a copy of the license and the "Built with DINOv3" notice from the Meta page version.

Verdicts:

- Commercial use: **yes**. The grant has no noncommercial limit. The conditions are the license copy, the "Built with DINOv3" notice (Meta page version), acknowledgement in publications, the trade-control and military exclusions, compliance with privacy law, and acceptance of any unilateral change Meta makes.
- Redistribution of the weights: **yes**, but only under the DINOv3 License with a copy attached. A redistributed copy cannot be relicensed.
- Distribution of a model trained on the asset: **yes** for a fine-tuned DINOv3 teacher, which stays under the DINOv3 License. **Unclear** for a student trained only on teacher outputs.

Terms that reach the data side. There is no clause about biometric data, identifying people, faces, or surveillance [searched, not found: both license texts, the words "biometric", "identif", "surveil", "facial"]. The only data-side term is the duty to comply with privacy law:

> [reports/phase0/evidence/backbones/meta_dinov3-license-page.txt] iii. Your use of the DINO Materials must comply with applicable laws and regulations, including Trade Control Laws and applicable privacy and data protection laws.

Under this clause, processing eye images (biometric data) unlawfully is also a breach of the license. A breach lets Meta terminate the license, which forces deletion of the materials (§6) [inferred: from §1.b.iii and §6 together]. The HF gate's privacy notice covers the requester's own form data, not the project's data.

### Unverified items from the brief

- `research.md` §3.3 lists no `[미확인]` item for DINOv3. §4 Phase 0 asks for "DINOv3 가중치의 라이선스와 접근 조건". Verdict: a custom DINOv3 License. Commercial use is allowed with conditions. Access is through the Meta form or HF manual approval, or through ungated `timm/` mirrors that still require accepting the license. See above.
- §3.1 "DINOv3 임베딩은 gaze가 아니라 사람(subject)별로 뭉친다" is checked under DistillGaze below.

### Stop conditions

STOP: terms. Every route to the weights requires accepting the DINOv3 License, and so does running the code. The official routes also need an account, personal details, a consent checkbox, and manual approval. The `timm/` mirrors need no form, but the license treats use as acceptance. The operator must decide whether to accept the license. If accepted, the `timm/` route avoids the approval wait.

## DINOv2

### Access

Code: the GitHub repository is public. Its license is detected as Apache-2.0 [confirmed: https://api.github.com/repos/facebookresearch/dinov2].

Weights: plain HTTPS downloads from Meta's CDN, with no login, form, or gate. HEAD requests returned 200 [confirmed: https://dl.fbaipublicfiles.com/dinov2/dinov2_vits14/dinov2_vits14_pretrain.pth] [confirmed: https://dl.fbaipublicfiles.com/dinov2/dinov2_vitb14/dinov2_vitb14_pretrain.pth]. `torch.hub.load('facebookresearch/dinov2', 'dinov2_vits14')` pulls the same files. The HF repositories `facebook/dinov2-small`, `facebook/dinov2-base`, `facebook/dinov2-with-registers-small`, and `facebook/dinov2-with-registers-base` all have `"gated":false` [confirmed: https://huggingface.co/api/models/facebook/dinov2-small] [confirmed: https://huggingface.co/api/models/facebook/dinov2-base].

> [reports/phase0/evidence/backbones/hfapi_dinov2-base.json] "gated":false

> [reports/phase0/evidence/backbones/dinov2_weight_url_headers.txt] content-length: 346378731

Who may get them: anyone.

### Contents

| variant | patch | params (model card) | .pth on CDN | HF safetensors |
| --- | --- | --- | --- | --- |
| ViT-S/14 (distilled) | 14 | 21M | 88,283,115 B | 88,249,960 B (`dinov2-small`) |
| ViT-S/14 + 4 registers | 14 | 21M | 88,291,785 B | 88,256,200 B (`dinov2-with-registers-small`) |
| ViT-B/14 (distilled) | 14 | 86M | 346,378,731 B | 346,345,912 B (`dinov2-base`) |
| ViT-B/14 + 4 registers | 14 | 86M | 346,393,545 B | 346,358,296 B (`dinov2-with-registers-base`) |

Sizes come from the CDN `content-length` header and the HF API [confirmed: https://huggingface.co/api/models/facebook/dinov2-with-registers-base?blobs=true]. Model card [confirmed: https://raw.githubusercontent.com/facebookresearch/dinov2/main/MODEL_CARD.md]:

> [reports/phase0/evidence/backbones/dinov2_MODEL_CARD.md.txt] ViT-S (21M params): Patch size 14, embedding dimension 384, 6 heads, MLP FFN

> [reports/phase0/evidence/backbones/dinov2_MODEL_CARD.md.txt] ViT-B (86M params): Patch size 14, embedding dimension 768, 12 heads, MLP FFN

> [reports/phase0/evidence/backbones/dinov2_MODEL_CARD.md.txt] **Training data:** LVD-142M (see paper)

Pretraining data: LVD-142M, curated natural RGB images. Pretraining resolution: 224 px global crops and 98 px local crops (§5), then 518 px for a short phase at the end (§4) (https://arxiv.org/abs/2304.07193).

> [reports/phase0/evidence/backbones/arxiv_2304.07193.txt] The DINO algorithm requires forwarding both large crops (at resolution 224) and small crops (resolution 98).

> [reports/phase0/evidence/backbones/arxiv_2304.07193.txt] we increase the resolution of images to 518 × 518 during a short period at the end of pretraining

Fit to near-eye input: at patch 14, a 320×240 image is cropped to 308×238, which gives 22×17 = 374 patch tokens. That is more tokens than DINOv3 at patch 16 for the same image. The monochrome channel has to be copied into three channels [inferred: from the model card's crop-to-multiple rule].

Subject IDs and session IDs: not applicable.

### Gaze labels

not applicable

### License

Name: Apache License 2.0, for both the code and the weights of the DINOv2 backbones. Original text: https://github.com/facebookresearch/dinov2/blob/main/LICENSE [confirmed: https://raw.githubusercontent.com/facebookresearch/dinov2/main/LICENSE]. `research.md` says Apache 2.0, and that is confirmed for today.

> [reports/phase0/evidence/backbones/dinov2_README.md.txt] DINOv2 code and model weights are released under the Apache License 2.0.

> [reports/phase0/evidence/backbones/dinov2_MODEL_CARD.md.txt] **License:** Apache License 2.0

> [reports/phase0/evidence/backbones/hfcard_dinov2-small.md] license: apache-2.0

> [reports/phase0/evidence/backbones/dinov2_LICENSE.txt] 2. Grant of Copyright License. Subject to the terms and conditions of this License, each Contributor hereby grants to You a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce, prepare Derivative Works of, publicly display, publicly perform, sublicense, and distribute the Work and such Derivative Works in Source or Object form.

> [reports/phase0/evidence/backbones/dinov2_LICENSE.txt] patent license to make, have made, use, offer to sell, sell, import, and otherwise transfer the Work

> [reports/phase0/evidence/backbones/dinov2_LICENSE.txt] 4. Redistribution. You may reproduce and distribute copies of the Work or Derivative Works thereof in any medium, with or without modifications, and in Source or Object form, provided that You meet the following conditions:

> [reports/phase0/evidence/backbones/dinov2_LICENSE.txt] (a) You must give any other recipients of the Work or Derivative Works a copy of this License; and

> [reports/phase0/evidence/backbones/dinov2_LICENSE.txt] "Derivative Works" shall mean any work, whether in Source or Object form, that is based on (or derived from) the Work and for which the editorial revisions, annotations, elaborations, or other modifications represent, as a whole, an original work of authorship.

License history. From the first commit on 2023-04-17 until 2023-08-31, the repository was under CC BY-NC 4.0. Commit `81b2b64` on 2023-08-31 moved both code and models to Apache 2.0 [confirmed: https://raw.githubusercontent.com/facebookresearch/dinov2/fc49f49d734c767272a4ea0e18ff2ab8e60fc92d/LICENSE] [confirmed: https://api.github.com/repos/facebookresearch/dinov2/commits/81b2b6419385a321287de91e00282ef7cbd26f94]. The ViT-S and ViT-B files without registers on the CDN were last modified on 2023-04-13, so they are the same files that were first released under CC BY-NC. The README now places them under Apache 2.0 [inferred: from the `last-modified` headers and the current README].

> [reports/phase0/evidence/backbones/dinov2_LICENSE_at_fc49f49d73.txt] Attribution-NonCommercial 4.0 International

> [reports/phase0/evidence/backbones/dinov2_commit_81b2b64193_license_change.txt] Update code and models license from CC-BY-NC to Apache 2.0 in headers and other files.

> [reports/phase0/evidence/backbones/dinov2_commit_81b2b64193_license_change.txt] DINOv2 code and model weights are released under the CC-BY-NC 4.0 license.

Exceptions in the same repository. Cell-DINO code is CC BY-NC. Cell-DINO and XRay-DINO weights are under the FAIR Noncommercial Research License. The affected folders are `dinov2/*/cell_dino`, `dinov2/hub/xray_dino`, `scripts/cell_dino`, and `notebooks/cell_dino`. Do not vendor code from them.

> [reports/phase0/evidence/backbones/dinov2_README.md.txt] Code is released under the CC BY NC License.

> [reports/phase0/evidence/backbones/dinov2_README.md.txt] Model weights are released under the FAIR Noncommercial Research License.

Verdicts:

- Commercial use: **yes**.
- Redistribution: **yes**, with a copy of the license and the notices kept.
- Distribution of a model trained on the asset: **yes**. A fine-tuned DINOv2 is a Derivative Work and can be shipped under §4. A student trained only on outputs carries no Apache obligation [inferred: Apache conditions attach only to distributing the Work or Derivative Works].

Terms that reach the data side: none. Apache 2.0 has no field-of-use, biometric, or privacy clause [searched, not found: LICENSE, README, MODEL_CARD].

### Unverified items from the brief

- `research.md` §4 Phase 0 says "DINOv2(Apache 2.0으로 알려져 있음, 확인할 것)". Verdict: **confirmed** today for both code and weights of the DINOv2 backbones. The repository was CC BY-NC 4.0 until 2023-08-31. The Cell-DINO and XRay-DINO parts added in December 2025 are noncommercial.
- §3.3 lists no `[미확인]` item for DINOv2.

### Stop conditions

none. There is no gate, no click-through, and the download is under 1 GB.

## DistillGaze

### Access

No code, weights, or data have been released [searched, not found: paper text v1 and v2, arXiv abstract page (no comments field and no code link), the Hugging Face papers API (huggingface.co/api/papers/2604.02509 returns 404), HF model and dataset search for "distillgaze", GitHub repository search for "distillgaze" and for the paper title, the `facebookresearch` and `facebook` GitHub orgs searched for "gaze" and "eye tracking", and a web search]. The paper never says code or models will be released [searched, not found: words "github", "release", "code", "available" in https://arxiv.org/pdf/2604.02509]. Abstract page: [confirmed: https://arxiv.org/abs/2604.02509].

> [reports/phase0/evidence/backbones/arxiv_abs_2604.02509.txt] Submitted on 2 Apr 2026 (v1), last revised 2 Jul 2026 (this version, v2)

### Contents

The paper describes the setup but releases none of it (https://arxiv.org/abs/2604.02509, §4.1 and §4.2). The teacher is a DINOv3 ViT-B with 86M params. The student is a 256K-parameter FBNet shared between the two eyes. The real data is 2,222 Aria participants. The synthetic data is 165K Blender frames of 998 subjects.

> [reports/phase0/evidence/backbones/arxiv_2604.02509.txt] For VFM experiments, we initialize from the ViT-B variant of DINOv3 [38] (86M parameters).

> [reports/phase0/evidence/backbones/arxiv_2604.02509.txt] Our on-device ET pipeline contains 256K parameters and uses an FBNet [44] backbone shared between images of the left and right eyes.

> [reports/phase0/evidence/backbones/arxiv_2604.02509.txt] Our synthetic data comprise 165K frames from 998 subjects, rendered in Blender.

### Gaze labels

not applicable

### License

The paper is under the arXiv non-exclusive distribution license 1.0, which covers only the paper text [confirmed: https://arxiv.org/abs/2604.02509]. No code, weights, or data were released, so none has a license.

- Commercial use: not applicable, nothing released.
- Redistribution: not applicable.
- Distribution of a model trained on the asset: not applicable.

### Unverified items from the brief

These are the `[논문: DistillGaze]` claims in `research.md` §3.1 and §3.2. All match the paper (https://arxiv.org/abs/2604.02509):

- DINOv3 embeddings cluster by subject (Fig. 1a). **Confirmed.**
  > [reports/phase0/evidence/backbones/arxiv_2604.02509.txt] embeddings cluster by subject rather than gaze
- Linear probe 5.47 / 10.64 / 18.74, synthetic-only on-device model 3.48 / 7.41 / 14.84, adapted teacher 1.33 / 3.07 / 8.32 (Table 1). Student 1.44 / 3.29 / 8.45 and fully supervised 0.82 / 1.94 / 5.91 (Table 2). **Confirmed.**
- Split of 1,825 training and 397 validation participants (§4.1). **Confirmed.**
  > [reports/phase0/evidence/backbones/arxiv_2604.02509.txt] partitioned into training and validation splits of 1,825 and 397 participants, respectively.
- The paper also states the near-eye input format (§4.1). This is relevant to the backbone choice above.
  > [reports/phase0/evidence/backbones/arxiv_2604.02509.txt] Input images are captured by two global-shutter monochrome cameras under diffused infrared illumination.

  > [reports/phase0/evidence/backbones/arxiv_2604.02509.txt] Each eye camera captures at 640×480 resolution, which we downsample to 320×240 following [29].

### Stop conditions

none. Nothing is released, so there is nothing to obtain. The project has to build its own teacher and student.

## Open questions

1. **Which DINOv3 License text governs?** The Meta page (August 14, 2025) requires a "Built with DINOv3" notice. The repository `LICENSE.md` (August 19, 2025) does not. Settle it by asking Meta, or by always meeting the Meta-page version.
2. **Is a student distilled from a fine-tuned DINOv3 teacher a "derivative work"?** The license does not define the term and has no outputs clause. Settle it with a legal opinion. Until then, flag any student that came from a DINOv3 teacher as "DINOv3-dependent". DINOv2 as the teacher avoids the question.
3. **Could §1.b.iv ("discover the underlying components") be read to cover feature distillation?** I read it as aimed at reverse engineering, not distillation. It is untested, and settling it needs the same legal opinion.
4. **What does the Meta DINOv3 form ask, and how are requests judged?** The form is drawn by JavaScript. Settle by opening https://ai.meta.com/resources/models-and-libraries/dinov3-downloads/ in a browser without submitting.
5. **Does one Hugging Face approval cover every `facebook/dinov3-*` repository?** Settle by requesting one repository after the operator approves.
6. **Did the distilled DINOv3 ViT-S and ViT-B go through the 512/768 high-resolution phase?** The paper does not say. Settle by checking the checkpoint or asking on the GitHub issues. It matters little for 320×240 input.
7. **Will the DistillGaze authors release anything later?** Re-check the arXiv page and the `facebookresearch` org before Phase 3.
8. **Lead for another slice, not checked.** `gh search repos --owner facebookresearch gaze` lists `facebookresearch/OpenSFEDS`, described as "a near-eye gaze estimation dataset containing approximately 2M synthetic camera-photosensor image pairs". It is not in `research.md` §3.3. Its license and contents are unknown [not searched].
