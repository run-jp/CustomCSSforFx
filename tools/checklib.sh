# Sourced by check-step.sh, check-release.sh, check-pref.sh, check-nova.sh and check.sh.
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
