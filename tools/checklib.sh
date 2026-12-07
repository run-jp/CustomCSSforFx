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

# resolve_tree <tree> <dest> <log> [pref=value]: pref_resolve.py --release, from the cache in
# $CCSS_CACHE when the tree, the pref and the resolver are the same as an earlier run
resolve_tree() {
  local t=$1 d=$2 log=$3; shift 3
  if [ -z "$CCSS_CACHE" ]; then python3 -I "$H/pref_resolve.py" "$t" "$d" --release "$@" > "$log"; return; fi
  local k; k=$(cache_key "$H/pref_resolve.py" "$H/mediaq.py" "$t"; echo "$*")
  k=$(echo "$k" | sha256sum | cut -c1-16); local c="$CCSS_CACHE/resolved-$k"
  if [ ! -f "$c/done" ]; then
    rm -rf "$c" "$c.tmp"; mkdir -p "$c.tmp"
    python3 -I "$H/pref_resolve.py" "$t" "$c.tmp/tree" --release "$@" > "$c.tmp/log"
    touch "$c.tmp/done"; mv "$c.tmp" "$c"
  fi
  rm -rf "$d"; cp -a "$c/tree" "$d"; cp "$c/log" "$log"
}
