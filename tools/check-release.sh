#!/bin/bash
# usage: check-release.sh <old Firefox tree> <new Firefox tree> <CCSS current/> <out dir>
# The default way to check one step. Firefox ships new UI behind prefs and flips
# the default later (Nova, the new search bar, the trust panel, the sidebar revamp).
# The raw source keeps both branches, so compare what release users actually get:
#  1. prefdiff.py: prefs whose default changed in firefox.js, and jshiddencheck.py
#     for elements hidden by JS files that read those prefs (e.g. #sidebar-header
#     when sidebar.revamp became the default in Fx157)
#  2. pref_resolve.py --release on both trees, then check.sh on the resolved trees
# For prefs flipped on Nightly first, check-step.sh also runs check-pref.sh with the
# pref on, for users who enable it early.
[ $# -eq 4 ] || { echo "usage: $0 <old tree> <new tree> <CCSS current/> <out dir>" >&2; exit 2; }
H=$(cd "$(dirname "$0")" && pwd); . "$H/checklib.sh"; a=$1; b=$2; c=$3; o=$4
need_tree "$a" "$b"; need_ccss "$c"; mkdir -p "$o"
python3 -I "$H/prefdiff.py" "$a" "$b" > "$o/prefdiff.txt"
flipped=$(awk '/^## release/{s=1;next} /^##/{s=0} s&&/^  /{sub(/^  /,"");sub(/:.*/,"");print}' "$o/prefdiff.txt" | paste -sd, -)
python3 -I "$H/jshiddencheck.py" "$a" "$b" "$c" ${flipped:+--prefs "$flipped"} > "$o/jshidden.txt"; tick prefdiff-jshidden
resolve_tree "$a" "$o/old-release" "$o/resolve-old.txt"
resolve_tree "$b" "$o/new-release" "$o/resolve-new.txt"; tick release-resolve
run_into "$o/release-checks.txt" bash "$H/check.sh" "$o/old-release" "$o/new-release" "$c" "$o/release.json"; tick release-checks
run_into "$o/release-vardiff.txt" python3 -I "$H/vardiff.py" "$o/old-release" "$o/new-release" "$c"; tick release-vardiff
echo "wrote $o/{prefdiff,jshidden,release-checks,release-vardiff}.txt"
