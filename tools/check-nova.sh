#!/bin/bash
# usage: check-nova.sh <old Firefox tree> <new Firefox tree> <CCSS current/> <out dir>
# For versions whose CSS branches on -moz-pref("browser.nova.enabled"), run check.sh
# on Nova-off vs Nova-off and Nova-on vs Nova-on, whatever the pref's default is.
# Users can enable Nova early (Nightly/Beta, about:config, Nimbus rollouts).
# When the default flips, also compare old Nova-off to new Nova-on.
[ $# -eq 4 ] || { echo "usage: $0 <old tree> <new tree> <CCSS current/> <out dir>" >&2; exit 2; }
H=$(cd "$(dirname "$0")" && pwd); a=$1; b=$2; c=$3; o=$4; mkdir -p "$o"
for m in off on; do
  for t in "$a" "$b"; do [ -d "$t-nova$m" ] || python3 -I "$H/nova_resolve.py" "$t" "$t-nova$m" $m >/dev/null; done
  bash "$H/check.sh" "$a-nova$m" "$b-nova$m" "$c" "$o/nova$m.json" > "$o/nova$m-checks.txt" 2>&1
  python3 -I "$H/vardiff.py" "$a-nova$m" "$b-nova$m" "$c" > "$o/nova$m-vardiff.txt" 2>&1
done
bash "$H/check.sh" "$a-novaoff" "$b-novaon" "$c" "$o/novaoff-to-on.json" > "$o/novaoff-to-on-checks.txt" 2>&1
echo "wrote $o/{novaoff,novaon,novaoff-to-on}-checks.txt"
