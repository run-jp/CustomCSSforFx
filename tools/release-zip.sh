#!/bin/bash
# usage: release-zip.sh <tag> [out dir]
# Builds the release asset custom_css_for_fx_<version>-<date>.zip: the contents of current/ at <tag>,
# at the top level of the zip (no current/ folder), like the upstream release zips
# (custom_css_for_fx_v4.7.5.zip). Users unpack it into <profile>/chrome/.
set -e
t=$1; o=${2:-.work/release}
[ -n "$t" ] || { echo "usage: release-zip.sh <tag> [out dir]" >&2; exit 1; }
git rev-parse -q --verify "refs/tags/$t" >/dev/null || { echo "no tag $t" >&2; exit 1; }
mkdir -p "$o"
# firefox-145-2026-12-04 -> custom_css_for_fx_145-2026-12-04.zip
f="$o/custom_css_for_fx_${t#firefox-}.zip"
# core.autocrlf=false keeps LF line endings on Windows too (the upstream zips use LF)
git -c core.autocrlf=false archive --format=zip -9 -o "$f" "$t:current"
echo "$f"
