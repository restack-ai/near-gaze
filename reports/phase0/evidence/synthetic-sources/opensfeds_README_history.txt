# git log -p README.md of https://github.com/facebookresearch/OpenSFEDS (cloned 2026-12-02)
commit 28fbb975f839004519a45a629f36c2c3a093d494
Author: Mahsa Shakeri <mahsashakeri@meta.com>
Date:   2024-04-18

    Update README.md

diff --git a/README.md b/README.md
index 2af3c53..4fd95f2 100644
--- a/README.md
+++ b/README.md
@@ -9,7 +9,7 @@ The paper introducing and describing the dataset is available [here](https://dl.
 
 Detailed dataset description can be found <a href="dataset description.pdf">here</a>.
 
-Data can be downloaded from [here](https://www.dropbox.com/sh/nmmrfllu54era5b/AAD49Ktl2P53clBtinsK5NDNa?dl=0). Access to data set requires request by email.
+Data can be downloaded upon request. Please request access by sending an email to <a href="mailto:mahsashakeri@meta.com">mahsashakeri@meta.com</a> or <a href="mailto:c.palmero.cantarino@gmail.com">c.palmero.cantarino@gmail.com</a>.
 
 # License
 The dataset is licensed under the <a href="LICENSE">GNU General Public License v3.0</a> license.

commit 4351a94d0fe7b1ac82f4c3049863e0a35a12c6ed
Author: Mahsa Shakeri <mahsashakeri@meta.com>
Date:   2023-07-06

    Update README.md

diff --git a/README.md b/README.md
index 8b59b0f..2af3c53 100644
--- a/README.md
+++ b/README.md
@@ -9,7 +9,7 @@ The paper introducing and describing the dataset is available [here](https://dl.
 
 Detailed dataset description can be found <a href="dataset description.pdf">here</a>.
 
-Data can be downloaded from [here](https://www.dropbox.com/scl/fo/296vq1p80gazokbooqye0/h?rlkey=je0q2imcuxzs2qju78qerwo4o&dl=0). Access to data set requires request by email.
+Data can be downloaded from [here](https://www.dropbox.com/sh/nmmrfllu54era5b/AAD49Ktl2P53clBtinsK5NDNa?dl=0). Access to data set requires request by email.
 
 # License
 The dataset is licensed under the <a href="LICENSE">GNU General Public License v3.0</a> license.

commit 293fa1d6e37a19cc093d6ee5db28f5d85b04179f
Author: Mahsa Shakeri <mahsashakeri@meta.com>
Date:   2023-07-06

    Update README.md

diff --git a/README.md b/README.md
index b5e7c78..8b59b0f 100644
--- a/README.md
+++ b/README.md
@@ -9,7 +9,7 @@ The paper introducing and describing the dataset is available [here](https://dl.
 
 Detailed dataset description can be found <a href="dataset description.pdf">here</a>.
 
-Data can be downloaded from [here]([https://www.dropbox.com/home/StaticUnityEyesFusionV2_/OpenSFEDS](https://www.dropbox.com/scl/fo/296vq1p80gazokbooqye0/h?rlkey=je0q2imcuxzs2qju78qerwo4o&dl=0)). Access to data set requires request by email.
+Data can be downloaded from [here](https://www.dropbox.com/scl/fo/296vq1p80gazokbooqye0/h?rlkey=je0q2imcuxzs2qju78qerwo4o&dl=0). Access to data set requires request by email.
 
 # License
 The dataset is licensed under the <a href="LICENSE">GNU General Public License v3.0</a> license.

commit e13e7edf88c852d8352e3b16e43b8a46a23bfbde
Author: Mahsa Shakeri <mahsashakeri@meta.com>
Date:   2023-07-06

    Update README.md

diff --git a/README.md b/README.md
index 5a28b31..b5e7c78 100644
--- a/README.md
+++ b/README.md
@@ -9,7 +9,7 @@ The paper introducing and describing the dataset is available [here](https://dl.
 
 Detailed dataset description can be found <a href="dataset description.pdf">here</a>.
 
-Data can be downloaded from [here](https://www.dropbox.com/home/StaticUnityEyesFusionV2_/OpenSFEDS). Access to data set requires request by email.
+Data can be downloaded from [here]([https://www.dropbox.com/home/StaticUnityEyesFusionV2_/OpenSFEDS](https://www.dropbox.com/scl/fo/296vq1p80gazokbooqye0/h?rlkey=je0q2imcuxzs2qju78qerwo4o&dl=0)). Access to data set requires request by email.
 
 # License
 The dataset is licensed under the <a href="LICENSE">GNU General Public License v3.0</a> license.

commit 57af19f16d79462e80e08ef61715306ba5df232c
Author: Mahsa Shakeri <mahsashakeri@fb.com>
Date:   2023-07-06

    Initial commit

diff --git a/README.md b/README.md
new file mode 100644
index 0000000..5a28b31
--- /dev/null
+++ b/README.md
@@ -0,0 +1,15 @@
+# OpenSFEDS dataset
+
+The OpenSFEDS dataset (Open Sensor Fusion Eyes Data Set) is a novel dataset of 2.25M synthetic, time-synchronized eye-image pairs captured using a simulated RGB camera (640 x 480 px) and a set of 16 simulated photosensors placed on an on-axis sensor grid. The dataset has been created using a simulation framework based on UnityEyes, allowing for the synthesis of wide subjects’ appearance, illumination, and camera position variability. 
+The dataset includes two subsets:
+- OpenSFEDS-Static: 450K independent image pairs, with uniform gaze distribution covering ±25◦ of visual angle.
+- OpenSFEDS-Temporal: 1.8K, 2s sequences of image pairs at 500 Hz with gaze extracted from real eye movement traces of the GazeBase dataset, featuring smooth pursuits, fixations, and saccades.
+
+The paper introducing and describing the dataset is available [here](https://dl.acm.org/doi/abs/10.1145/3588015.3588407).
+
+Detailed dataset description can be found <a href="dataset description.pdf">here</a>.
+
+Data can be downloaded from [here](https://www.dropbox.com/home/StaticUnityEyesFusionV2_/OpenSFEDS). Access to data set requires request by email.
+
+# License
+The dataset is licensed under the <a href="LICENSE">GNU General Public License v3.0</a> license.
