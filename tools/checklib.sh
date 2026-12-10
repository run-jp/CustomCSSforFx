# Sourced by check-step.sh, check-release.sh, check-pref.sh and check.sh.
# Any failing command stops the script with a non-zero exit, so a broken run never ends
# in "wrote ..." with empty or partial outputs (a review on 2026-12-04 found check-step.sh
# exiting 0 with an empty triage table when given a tree that did not exist).
set -eo pipefail
trap 'rc=$?; echo "error: $(basename "$0") stopped at line $LINENO (exit $rc)" >&2' ERR

# need_tree <dir>...: each must be a tree written by fetch-trees.sh (or a resolved copy of one)
need_tree() {
  for t; do
    [ -f "$t/browser/app/profile/firefox.js" ] && [ -d "$t/toolkit" ] || {
      echo "error: $t is not a Firefox tree (no browser/app/profile/firefox.js or toolkit/; see fetch-trees.sh)" >&2; exit 2; }
  done
}

# need_ccss <dir>: the CCSS current/ directory
need_ccss() {
  [ -f "$1/userChrome.css" ] || { echo "error: $1 has no userChrome.css (give the CCSS current/ directory)" >&2; exit 2; }
}

# run_into <file> <command>...: runs a sub-check with stdout and stderr into <file>; on failure
# shows the end of <file> on stderr and stops
run_into() {
  local f=$1; shift
  "$@" > "$f" 2>&1 || { local rc=$?; echo "error: '$*' failed (exit $rc); end of $f:" >&2; tail -n 5 "$f" >&2; exit $rc; }
}

# cache_key <file or dir>...: a short hash of the contents (every file under a dir, by path)
cache_key() {
  local p
  for p; do
    if [ -d "$p" ]; then (cd "$p" && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum)
    else sha256sum < "$p"; fi
  done | sha256sum | cut -c1-16
}

# tick <name>: appends the seconds since the last tick to $TIMING (when set)
tick() { [ -n "$TIMING" ] || return 0; echo "$1 $((SECONDS-${_tick:-0}))s" >> "$TIMING"; _tick=$SECONDS; }

# tools_key: the Python tools in tools/ as one key part. Every one counts, not only the one a
# step calls, so a module it loads indirectly (pref_resolve.py loads prefdiff_parse.py through
# __import__) cannot leave an old result in the cache.
tools_key() { cache_key "$H"/*.py; }

# cache_put <tmp> <dest>: moves a finished <tmp> to <dest> unless another run got there first
# (then <tmp> is dropped). <tmp> is per run (mktemp), so runs side by side never share one.
cache_put() { mv -T "$1" "$2" 2>/dev/null || rm -rf "$1"; }

# resolve_tree <tree> <dest> <log> [pref=value]: pref_resolve.py --release, from the cache in
# $CCSS_CACHE when the tree, the pref and the tools are the same as an earlier run
resolve_tree() {
  local t=$1 d=$2 log=$3; shift 3
  if [ -z "$CCSS_CACHE" ]; then python3 -I "$H/pref_resolve.py" "$t" "$d" --release "$@" > "$log"; return; fi
  local k; k=$(tools_key; cache_key "$t"; echo "$*")
  k=$(echo "$k" | sha256sum | cut -c1-16); local c="$CCSS_CACHE/resolved-$k"
  if [ ! -f "$c/done" ]; then
    rm -rf "$c"; local tmp; tmp=$(mktemp -d "$CCSS_CACHE/tmp.XXXXXX")
    python3 -I "$H/pref_resolve.py" "$t" "$tmp/tree" --release "$@" > "$tmp/log"
    touch "$tmp/done"; cache_put "$tmp" "$c"
  fi
  rm -rf "$d"; cp -a "$c/tree" "$d"; cp "$c/log" "$log"
  cache_used "$c"
}

# cache_used <entry>: notes a cache entry this check-step.sh run read or wrote (the list is in
# $CCSS_CACHE_USED, which check-step.sh sets); cache_prune removes the entries it did not note
cache_used() { [ -z "$CCSS_CACHE_USED" ] || basename "$1" >> "$CCSS_CACHE_USED"; }

# cache_prune: removes the cache entries (resolved-*, cssdiff-*, about 60 MB per resolved tree)
# that this run did not use: they belong to trees, prefs or tools of earlier runs. Also the
# tmp.* of runs that stopped. Run only after every step succeeded.
cache_prune() {
  [ -n "$CCSS_CACHE" ] && [ -f "$CCSS_CACHE_USED" ] || return 0
  local e n=0
  for e in "$CCSS_CACHE"/resolved-* "$CCSS_CACHE"/cssdiff-* "$CCSS_CACHE"/tmp.*; do
    [ -e "$e" ] || continue
    grep -qxF "$(basename "$e")" "$CCSS_CACHE_USED" && continue
    rm -rf "$e"; n=$((n+1))
  done
  rm -f "$CCSS_CACHE_USED"
  echo "cache: removed $n entries not used by this run" >&2
}
