#!/bin/bash
# usage: fetch-trees.sh <work dir> <version or Firefox install dir>...
# A version is the full release number (160.0.1, or 153.9.0esr for an ESR build) or a major
# number (160, meaning 160.0). An install dir (one holding application.ini) stands for the
# Version it was built as, with "esr" added when it was built from an ESR repository
# (SourceRepository .../mozilla-esr<N>), so the tree matches the Firefox that is checked on screen.
# Fetches FIREFOX_<v with dots as _>_RELEASE (FIREFOX_153_9_0esr_RELEASE) from mozilla-firefox/firefox as a shallow,
# blob-less clone and exports, per version, <work dir>/trees/<v>/ containing
#  - the paths in sparse-checkout.txt (all file types, tests excluded), and
#  - every non-test .css/.mjs/.js/.xhtml/.inc/.html/.xml file under browser/ and toolkit/
#    (Firefox keeps moving UI code into new directories, e.g. browser/components/controlcenter/).
# Blobs are fetched in one batch first; letting checkout fetch them lazily took
# ~10 minutes per version instead of seconds.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$1"; W=$(cd "$1" && pwd); shift
vers=()
for a in "$@"; do
  if [ -f "$a/application.ini" ]; then
    v=$(sed -n 's/^Version=//p' "$a/application.ini" | tr -d '
')
    [ -n "$v" ] || { echo "no Version in $a/application.ini" >&2; exit 1; }
    ! grep -q '^SourceRepository=.*/mozilla-esr[0-9]' "$a/application.ini" || v=${v}esr
  else v=$a; fi
  n=${v%esr}
  case $n in *[!0-9.]*|.*|*.|*..*|"") echo "not a release version: $v" >&2; exit 1;; esac
  case $n in *.*) ;; *) v=$n.0${v#"$n"};; esac
  vers+=("$v")
done
set -- "${vers[@]}"
for v in "$@"; do [ ! -e "$W/trees/$v" ] || { echo "$W/trees/$v exists; move it away first" >&2; exit 1; }; done
tag() { echo "FIREFOX_$(echo "$1" | tr . _)_RELEASE"; }
cd "$W"
[ -d ff ] || { git init -q ff; git -C ff remote add origin https://github.com/mozilla-firefox/firefox;
  git -C ff config remote.origin.promisor true; git -C ff config remote.origin.partialclonefilter blob:none; }
cd ff
git fetch -q --depth 1 --filter=blob:none origin $(for v in "$@"; do t=$(tag "$v"); echo +refs/tags/$t:refs/tags/$t; done)
[ -s "$HERE/sparse-checkout.txt" ] || { echo "sparse-checkout.txt missing" >&2; exit 1; }
inc=$(grep -v '^!' "$HERE/sparse-checkout.txt" | sed 's#^/##' | paste -sd'|')
for v in "$@"; do
  git ls-tree -r "$(tag "$v")" | awk -F'\t' -v inc="^($inc)" '
    $2 ~ /\/tests?\// {next}
    $2 ~ inc || ($2 ~ /^(browser|toolkit)\// && $2 ~ /\.(css|mjs|js|xhtml|inc|html|xml)$/) {split($1,a," "); print a[3]"\t"$2}' > "$W"/list.$v
done
for v in "$@"; do cut -f1 "$W"/list.$v; done | sort -u > "$W"/oids.txt
git cat-file --batch-check='%(objectname) %(objecttype)' --batch-all-objects 2>/dev/null | awk '$2=="blob"{print $1}' | sort > "$W"/have.txt
comm -23 "$W"/oids.txt "$W"/have.txt | git -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin
for v in "$@"; do
  mkdir -p "$W"/trees/$v; cut -f2 "$W"/list.$v > "$W"/paths.$v
  GIT_INDEX_FILE="$W"/idx.$v git --work-tree="$W"/trees/$v checkout "$(tag "$v")" --pathspec-from-file="$W"/paths.$v >/dev/null
  rm -f "$W"/idx.$v
done
