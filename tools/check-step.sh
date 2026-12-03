#!/bin/bash
# usage: check-step.sh <old Firefox tree> <new Firefox tree> <CCSS current/> <out dir> <ledger.tsv>
# The one command to run for each step N -> N+1:
#  1. check-release.sh: what release users get (pref defaults resolved), plus prefdiff
#     and JS-hidden elements
#  1b. cssdiff.py: Firefox's CSS changes with reformatting removed, for reading (3.3)
#  2. prefledger.py: phase of every ledger pref, and new candidates for the ledger
#  3. check-pref.sh for every ledger pref in phase nightly-on or release-flip;
#     pref/<name>/only-{on,off-to-on}.txt keep only what the release comparison lacks
#  4. prefscope.py for every ledger pref that exists in the new tree
# Then read the outputs as described in procedure.ja.md. Update the ledger first if
# step 2 shows a candidate that switches UI, and run this again.
[ $# -eq 5 ] || { echo "usage: $0 <old tree> <new tree> <CCSS current/> <out dir> <ledger.tsv>" >&2; exit 2; }
H=$(cd "$(dirname "$0")" && pwd); a=$1; b=$2; c=$3; o=$4; l=$5; mkdir -p "$o"
bash "$H/check-release.sh" "$a" "$b" "$c" "$o" >/dev/null
rm -rf "$o"/old-release "$o"/new-release
python3 -I "$H/cssdiff.py" "$a" "$b" > "$o/cssdiff.txt"
python3 -I "$H/prefledger.py" "$a" "$b" "$l" > "$o/prefledger.txt"
for p in $(awk '/^## ledger/{s=1;next} /^##/{s=0} s&&/=> (nightly-on|release-flip)/{print $1}' "$o/prefledger.txt"); do
  bash "$H/check-pref.sh" "$a" "$b" "$c" "$o/pref" "$p" >/dev/null
  for m in on off-to-on; do python3 -I "$H/onlyin.py" "$o/pref/$p/$m-checks.txt" "$o/release-checks.txt" > "$o/pref/$p/only-$m.txt"; done
done
ps=$(awk '/^## ledger/{s=1;next} /^##/{s=0} s&&/=>/&&!/=> (absent|old-gone)/{print $1}' "$o/prefledger.txt")
[ -n "$ps" ] && python3 -I "$H/prefscope.py" "$b" "$c" $ps > "$o/prefscope.txt"
echo "wrote $o: prefdiff jshidden release-checks release-vardiff prefledger prefscope, pref/<name>/"
cat "$o/prefledger.txt"
