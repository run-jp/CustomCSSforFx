#!/bin/bash
# usage: check.sh <old Firefox tree> <new Firefox tree> <CCSS current/> <out.json>
# Runs all machine checks for one step. For Fx157+ also compare Nova-resolved trees
# (nova_resolve.py) as well as the raw trees.
H=$(cd "$(dirname "$0")" && pwd); . "$H/checklib.sh"; a=$1; b=$2; c=$3; o=$4
[ $# -eq 4 ] || { echo "usage: $0 <old tree> <new tree> <CCSS current/> <out.json>" >&2; exit 2; }
need_tree "$a" "$b"; need_ccss "$c"
python3 -I "$H/uidiff.py" "$a" "$b" "$c" "$o" >/dev/null
echo "## identifiers that vanished entirely (ccss_hits)"; python3 -I -c "
import json,sys;d=json.load(open(sys.argv[1]))
for k,x in d['ccss_hits'].items(): print(' ',k,len(x),x[:4])" "$o"
echo "## #id / .class gone as that kind (word may survive)"; python3 -I "$H/kindcheck.py" "$o" "$c" "$b"
echo "## var() used by CCSS whose definition is gone"; python3 -I "$H/vardefcheck.py" "$o" "$c"
echo "## variables CCSS overrides that Firefox stopped reading"; python3 -I "$H/varusecheck.py" "$a" "$b" "$c"
echo "## [attr=\"true\"] selectors vs toggleAttribute"; python3 -I "$H/attrcheck.py" "$a" "$b" "$c"
echo "## #id/.class newly hidden by Firefox's own CSS (display: none)"; python3 -I "$H/hiddencheck.py" "$a" "$b" "$c"
echo "## layout declarations (position/overflow/display/contain/box-sizing) changed for #id/.class CCSS uses"; python3 -I "$H/propdiff.py" "$a" "$b" "$c"
