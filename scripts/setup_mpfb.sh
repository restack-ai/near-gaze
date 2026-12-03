#!/usr/bin/env bash
# Safe to rerun. Installs the MPFB 2.0.18 extension into the project's Blender 4.5.17 and the CC0 MakeHuman system
# assets pack into MPFB's user data, all under /data/near-gaze/tools/mpfb/. Needs scripts/setup_render.sh first.
#
# Blender keeps its user files in tools/mpfb/blender-user (BLENDER_USER_RESOURCES), never in the home directory.
# The extension zip is checked against the SHA-256 that extensions.blender.org publishes for it. The asset pack has no
# published checksum, so it is pinned to the SHA-256 of the first download. Every download is recorded with its URL,
# SHA-256, size, and license line in tools/mpfb/downloads.tsv. Only the eyes, eyebrows, eyelashes, and skins of the
# pack are unpacked, after a check that no member path leaves the target folder.
set -euo pipefail

tools="${NEAR_GAZE_STORE:-/data/near-gaze}/tools"
root="$tools/mpfb"
blender="$tools/blender/blender"
export BLENDER_USER_RESOURCES="$root/blender-user"
mkdir -p "$root/downloads" "$BLENDER_USER_RESOURCES"
cd "$root/downloads"

mpfb_version=2.0.18
mpfb_sha256=c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad
pack_sha256=b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107
index_url="https://extensions.blender.org/api/v1/extensions/?blender_version=4.5.17&platform=linux-x64"
pack_urls=(
  https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
  https://files2.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
)

fetch() {  # fetch <url> <file>: download to a temporary name, then rename into place
  curl -fsSL --retry 3 -A near-gaze-research -o "$2.part" "$1" && mv "$2.part" "$2"
}

# The published hash: the extension index lists each version's archive URL and SHA-256.
fetch "$index_url" index.json
read -r mpfb_url published < <(python3 -I - index.json "$mpfb_version" <<'EOF'
import json, sys
entry = next(e for e in json.load(open(sys.argv[1]))["data"] if e["id"] == "mpfb")
if entry["version"] != sys.argv[2]:
    sys.exit(f"the index lists MPFB {entry['version']}, not {sys.argv[2]}")
print(entry["archive_url"], entry["archive_hash"].removeprefix("sha256:"))
EOF
)
[ "$published" = "$mpfb_sha256" ] || { echo "published MPFB hash $published is not the pinned $mpfb_sha256"; exit 1; }
mpfb_zip="add-on-mpfb-v$mpfb_version.zip"
[ -f "$mpfb_zip" ] || fetch "$mpfb_url" "$mpfb_zip"
echo "$published  $mpfb_zip" | sha256sum -c -

pack_zip=makehuman_system_assets_cc0.zip
if [ ! -f "$pack_zip" ]; then
  for url in "${pack_urls[@]}"; do
    fetch "$url" "$pack_zip" && echo "$url" > "$pack_zip.url" && break
  done
fi
echo "$pack_sha256  $pack_zip" | sha256sum -c -

if [ ! -d "$BLENDER_USER_RESOURCES/extensions/user_default/mpfb" ]; then
  "$blender" --factory-startup --command extension install-file -r user_default -e "$mpfb_zip"
fi

# MPFB reads assets from <extension user path>/data, the folder its own "load pack" operator unpacks into.
data_dir="$("$blender" -b --factory-startup --python-expr \
  'import bpy; print("MPFB_DATA", bpy.utils.extension_path_user("bl_ext.user_default.mpfb", create=True) + "/data")' \
  2>/dev/null | sed -n 's/^MPFB_DATA //p')"
[ -n "$data_dir" ] || { echo "could not find MPFB's user data folder"; exit 1; }
python3 -I - "$pack_zip" "$data_dir" <<'EOF'
import os, sys, zipfile
src, dst = sys.argv[1], os.path.realpath(sys.argv[2])
keep = ("eyes/", "eyebrows/", "eyelashes/", "skins/", "packs/")
with zipfile.ZipFile(src) as z:
    members = [m for m in z.infolist() if m.filename.startswith(keep)]
    for m in members:
        path = os.path.realpath(os.path.join(dst, m.filename))
        if not path.startswith(dst + os.sep):
            sys.exit(f"refusing member {m.filename!r}: it leaves {dst}")
    for m in members:
        z.extract(m, dst)
print(f"unpacked {len(members)} members of {src} into {dst}")
EOF

{
  printf 'url\tsha256\tbytes\tchecked against\tlicense line\n'
  printf '%s\t%s\t%s\t%s\t%s\n' "$mpfb_url" "$(sha256sum "$mpfb_zip" | cut -d' ' -f1)" "$(stat -c %s "$mpfb_zip")" \
    "SHA-256 published in $index_url" \
    'code: blender_manifest.toml license = ["SPDX:GPL-3.0-or-later"]; bundled assets: base.obj "This asset was explicitly released as CC0 in september 2020."'
  printf '%s\t%s\t%s\t%s\t%s\n' "$(cat "$pack_zip.url")" "$(sha256sum "$pack_zip" | cut -d' ' -f1)" "$(stat -c %s "$pack_zip")" \
    "none published; pinned to the first download (equal to the 2026-12-02 copy of the eye-assets slice)" \
    'each used .mhclo and .mhmat: "This asset was explicitly released as CC0 in september 2020." (checked per file by scripts/render_mpfb.py)'
} > ../downloads.tsv

"$blender" --version | head -1
echo "MPFB $mpfb_version in $BLENDER_USER_RESOURCES, assets in $data_dir"
