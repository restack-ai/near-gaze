#!/usr/bin/env bash
# Safe to rerun. Installs a portable Blender and the Swirski eyemodel under /data/near-gaze/tools/.
# The archive is checked against the SHA-256 that blender.org publishes before it is unpacked.
# The eyemodel clone is pinned to the merge of its Blender 4.x port (pull request #6).
set -euo pipefail

tools="${NEAR_GAZE_STORE:-/data/near-gaze}/tools"
blender_version=4.5.17
eyemodel_commit=68d9111
mkdir -p "$tools"

name="blender-$blender_version-linux-x64"
if [ ! -x "$tools/$name/blender" ]; then
  download="$tools/download-$blender_version"
  mkdir -p "$download"
  base="https://download.blender.org/release/Blender${blender_version%.*}"
  curl -fsSL -o "$download/$name.tar.xz" "$base/$name.tar.xz"
  curl -fsSL -o "$download/blender-$blender_version.sha256" "$base/blender-$blender_version.sha256"
  (cd "$download" && grep " $name.tar.xz\$" "blender-$blender_version.sha256" | sha256sum -c -)
  rm -rf "$tools/$name.tmp"
  mkdir "$tools/$name.tmp"
  tar -xJf "$download/$name.tar.xz" -C "$tools/$name.tmp"
  mv "$tools/$name.tmp/$name" "$tools/$name"
  rm -rf "$tools/$name.tmp" "$download"
fi
ln -sfn "$name" "$tools/blender"

if [ ! -d "$tools/eyemodel/.git" ]; then
  rm -rf "$tools/eyemodel.tmp"
  git clone --quiet https://github.com/LeszekSwirski/eyemodel "$tools/eyemodel.tmp"
  mv "$tools/eyemodel.tmp" "$tools/eyemodel"
fi
git -C "$tools/eyemodel" checkout --quiet "$eyemodel_commit"

"$tools/blender/blender" --version | head -1
git -C "$tools/eyemodel" log -1 --format='eyemodel %H %ad' --date=short
