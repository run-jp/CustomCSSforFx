#!/bin/bash
# usage: check-pref.sh <old Firefox tree> <new Firefox tree> <CCSS current/> <out dir> <pref>
# Generalised check-nova.sh for one UI pref from the ledger (prefledger.py). Both trees
# are resolved to their release defaults with only <pref> forced (pref_resolve.py
# --release <pref>=on|off), then check.sh / vardiff.py compare
#   on  -> on   what users with the new UI see change in this step (Nightly users,
#               early opt-in, Nimbus rollouts), long before the release default flips
#   off -> off  what users who keep the old UI see change
#   off -> on   old release UI to new UI: the full list of what the switch breaks
# jshiddencheck.py --prefs <pref> lists elements that JS reading the pref hides
# (CSS resolution cannot see these, e.g. #sidebar-header under sidebar.revamp).
# prefscope.py on the new tree lists the files and CCSS rules around the switch.
[ $# -eq 5 ] || { echo "usage: $0 <old tree> <new tree> <CCSS current/> <out dir> <pref>" >&2; exit 2; }
H=$(cd "$(dirname "$0")" && pwd); . "$H/checklib.sh"; a=$1; b=$2; c=$3; o=$4/$5; p=$5
need_tree "$a" "$b"; need_ccss "$c"; mkdir -p "$o"
for m in on off; do
  python3 -I "$H/pref_resolve.py" "$a" "$o/old-$m" --release "$p=$m" > "$o/resolve-old-$m.txt"
  python3 -I "$H/pref_resolve.py" "$b" "$o/new-$m" --release "$p=$m" > "$o/resolve-new-$m.txt"
  run_into "$o/$m-checks.txt" bash "$H/check.sh" "$o/old-$m" "$o/new-$m" "$c" "$o/$m.json"
  run_into "$o/$m-vardiff.txt" python3 -I "$H/vardiff.py" "$o/old-$m" "$o/new-$m" "$c"
done
run_into "$o/off-to-on-checks.txt" bash "$H/check.sh" "$o/old-off" "$o/new-on" "$c" "$o/off-to-on.json"
run_into "$o/off-to-on-vardiff.txt" python3 -I "$H/vardiff.py" "$o/old-off" "$o/new-on" "$c"
python3 -I "$H/prefscope.py" "$b" "$c" "$p" > "$o/prefscope.txt"
python3 -I "$H/jshiddencheck.py" "$a" "$b" "$c" --prefs "$p" > "$o/jshidden.txt"
rm -rf "$o"/old-on "$o"/old-off "$o"/new-on "$o"/new-off
echo "wrote $o/{on,off,off-to-on}-{checks,vardiff}.txt $o/{prefscope,jshidden}.txt"
