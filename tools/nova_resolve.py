# usage: nova_resolve.py <Firefox tree> <out tree> on|off
# Copies the tree, resolving CSS that depends on the browser.nova.enabled pref.
# Same as `pref_resolve.py <tree> <out> browser.nova.enabled=on|off` (kept for check-nova.sh):
# only the -moz-pref("browser.nova.enabled") test in a condition is replaced, the rest of
# the condition stays (mediaq.py). Only CSS is resolved; JS that reads the pref is left as is.
import os
import subprocess
import sys

if len(sys.argv) != 4 or sys.argv[3] not in ('on', 'off'):
    sys.exit('usage: nova_resolve.py <Firefox tree> <out tree> on|off')
here = os.path.dirname(os.path.abspath(__file__))
sys.exit(subprocess.call([sys.executable, '-I', os.path.join(here, 'pref_resolve.py'),
                          sys.argv[1], sys.argv[2], 'browser.nova.enabled=' + sys.argv[3]]))
