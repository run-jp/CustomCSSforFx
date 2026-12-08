#!/bin/bash
# usage: release-zip.sh <tag> [out dir]
# Builds the release asset custom_css_for_fx_<version>-<date>.zip: the contents of current/ at <tag>,
# at the top level of the zip (no current/ folder), like the upstream release zips
# (custom_css_for_fx_v4.7.5.zip), with CRLF line endings in the .css files. Users unpack it into <profile>/chrome/.
set -e
t=$1; o=${2:-.work/release}
[ -n "$t" ] || { echo "usage: release-zip.sh <tag> [out dir]" >&2; exit 1; }
git rev-parse -q --verify "refs/tags/$t" >/dev/null || { echo "no tag $t" >&2; exit 1; }
# the shipped files must name this release in their header and carry no URL of the original project
c=$(mktemp -d); trap 'rm -rf "$c"' EXIT
git archive "$t" current | tar -x -C "$c"
python3 -I "$(dirname "$0")/fork_header.py" "$t" "$c/current" --check || { echo "$t: header or URLs not updated (tools/fork_header.py $t)" >&2; exit 1; }
mkdir -p "$o"
# firefox-145-2026-12-04 -> custom_css_for_fx_145-2026-12-04.zip
f="$o/custom_css_for_fx_${t#firefox-}.zip"
# the repository stores LF; the zip carries the .css files with CRLF, like the upstream zips
git -c core.autocrlf=false archive --format=zip -9 -o "$f" "$t:current"
python3 -I "$(dirname "$0")/zip_css_crlf.py" "$f" >/dev/null
echo "$f"
