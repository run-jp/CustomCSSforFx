#!/bin/bash
# usage: check-step.sh <old Firefox tree> <new Firefox tree> <CCSS current/> <out dir> <ledger.tsv>
# The one command to run for each step N -> N+1:
#  1. check-release.sh: what release users get (pref defaults resolved), plus prefdiff
#     and JS-hidden elements
#  1b. cssdiff.py: Firefox's CSS changes with reformatting removed, for reading (procedure: ソースの差分を読む)
#  2. prefledger.py: phase of every ledger pref, and new candidates for the ledger
#  3. check-pref.sh for every ledger pref in phase nightly-on or release-flip;
#     pref/<name>/only-{on,off,off-to-on}.txt keep only what the release comparison lacks
#  4. prefscope.py for every ledger pref that exists in the new tree
#  4b. refcheck.py: @import / url() paths in CCSS that point to no file
#  5. triage.py --template: the table of every item, for the step memo (procedure: 記録する)
# Then read the outputs as described in docs/agent-procedure.ja.md. Update the ledger first if
# step 2 shows a candidate that switches UI, and run this again.
[ $# -eq 5 ] || { echo "usage: $0 <old tree> <new tree> <CCSS current/> <out dir> <ledger.tsv>" >&2; exit 2; }
H=$(cd "$(dirname "$0")" && pwd); . "$H/checklib.sh"; a=$1; b=$2; c=$3; o=$4; l=$5
# check-step.done is written last, only when every step succeeded; triage.py refuses an
# out dir without it. Remove an old one before anything can fail (review, 2026-12-04: a run
# that failed the input checks left the previous mark, and triage.py passed).
rm -f "$o/check-step.done"
# check-step.started marks the folder as a run from the start, so triage.py also finds a
# rerun (e.g. on-master/) that failed before writing release-checks.txt (review, 2026-12-04)
mkdir -p "$o"; date -u +%Y-%m-%dT%H:%M:%SZ > "$o/check-step.started"
need_tree "$a" "$b"; need_ccss "$c"
[ -f "$l" ] || { echo "error: no ledger at $l" >&2; exit 2; }
# Stop when master has CSS changes that work lacks (procedure: 準備; at 149, two master-only
# fixes were missing from work because the merge at the end of 3.7 had been skipped).
# --cherry-pick drops master commits whose patch is already in work, so a step's own
# cherry-picks do not count. Set CCSS_ALLOW_DRIFT=1 only to run on purpose against old CSS.
R=$(cd "$H/.." && pwd)
if [ -z "$CCSS_ALLOW_DRIFT" ] && git -C "$R" rev-parse -q --verify master >/dev/null && git -C "$R" rev-parse -q --verify work >/dev/null; then
  drift=$(git -C "$R" log --oneline --cherry-pick --right-only --no-merges work...master -- current)
  if [ -n "$drift" ]; then
    echo "error: master has CSS commits that work does not (procedure: 準備). Merge or cherry-pick them into work first:" >&2
    echo "$drift" >&2; exit 3
  fi
fi
mkdir -p "$o"
# Remove what an earlier run wrote here, so nothing of it is read with this run (review,
# 2026-12-04: pref/<name>/only-on.txt of a pref no longer in the ledger reached the new
# triage table). Only this script's own outputs; reruns kept in subfolders (on-master/) stay.
rm -rf "$o"/{prefdiff,jshidden,release-checks,release-vardiff,resolve-old,resolve-new,cssdiff,prefledger,prefscope,refcheck}.txt   "$o"/release.json "$o"/triage-template.md "$o"/pref "$o"/old-release "$o"/new-release
bash "$H/check-release.sh" "$a" "$b" "$c" "$o" >/dev/null
rm -rf "$o"/old-release "$o"/new-release
python3 -I "$H/cssdiff.py" "$a" "$b" > "$o/cssdiff.txt"
python3 -I "$H/prefledger.py" "$a" "$b" "$l" > "$o/prefledger.txt"
for p in $(awk '/^## ledger/{s=1;next} /^##/{s=0} s&&/=> (nightly-on|release-flip)/{print $1}' "$o/prefledger.txt"); do
  bash "$H/check-pref.sh" "$a" "$b" "$c" "$o/pref" "$p" >/dev/null
  for m in on off off-to-on; do python3 -I "$H/onlyin.py" "$o/pref/$p/$m-checks.txt" "$o/release-checks.txt" > "$o/pref/$p/only-$m.txt"; done
done
ps=$(awk '/^## ledger/{s=1;next} /^##/{s=0} s&&/=>/&&!/=> (absent|old-gone)/{print $1}' "$o/prefledger.txt")
[ -n "$ps" ] && python3 -I "$H/prefscope.py" "$b" "$c" $ps > "$o/prefscope.txt"
# refcheck.py exits 1 both when it lists missing files and when it crashes; only the
# first (its last line is "(N missing)") is a result to triage
rc=0; python3 -I "$H/refcheck.py" "$c" > "$o/refcheck.txt" || rc=$?
[ $rc -eq 0 ] || tail -n 1 "$o/refcheck.txt" | grep -q ' missing)$' || { echo "error: refcheck.py failed (exit $rc)" >&2; exit 1; }
python3 -I "$H/triage.py" --template "$o" > "$o/triage-template.md"
printf '%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$a" "$b" "$c" "$l" > "$o/check-step.done"
echo "wrote $o: prefdiff jshidden release-checks release-vardiff prefledger prefscope refcheck triage-template check-step.done, pref/<name>/"
cat "$o/prefledger.txt"
