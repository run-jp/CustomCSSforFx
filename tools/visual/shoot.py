# Captures every case for one Firefox version and one CCSS revision (procedure 3.5.1).
#   python3 -I tools/visual/shoot.py --fx 150 --rev master
#   python3 -I tools/visual/shoot.py --fx 150 --rev 14e12f0 --label upstream --cases default,dark
# Output: <work>\visual\fx<fx>-<label>\<case>\<scene>.png + case.json (never inside the repository).
# Each case runs in its own process (a hung Marionette call cannot stall the whole run).
import argparse
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves the script folder off sys.path
import cases  # noqa: E402
import vislib as V  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--fx', required=True, help='142 -> <work>\\fx142\\firefox.exe')
ap.add_argument('--rev', required=True, help='any git rev: master, a tag, 14e12f0 (upstream)')
ap.add_argument('--label', default='', help='folder name part; default: the rev')
ap.add_argument('--cases', default='', help='comma-separated; default: every case in cases.py')
ap.add_argument('--out', default='')
ap.add_argument('--timeout', type=int, default=300, help='seconds per case')
a = ap.parse_args()

label = a.label or re.sub(r'[^\w.-]', '_', a.rev)
out = a.out or os.path.join(V.WORK, 'visual', f'fx{a.fx}-{label}')
V.assert_outside_repo(out)
todo = [c for c in a.cases.split(',') if c] or cases.NAMES
for c in todo:
    cases.get(c)
os.makedirs(out, exist_ok=True)
start = time.time()
env = dict(os.environ, PYTHONIOENCODING='utf-8')
for c in todo:
    for attempt in (1, 2):
        logp = os.path.join(out, f'{c}.log')
        with open(logp, 'w', encoding='utf-8') as lo, open(logp + '.err', 'w', encoding='utf-8') as le:
            p = subprocess.Popen([sys.executable, '-I', '-u', os.path.join(V.HERE, 'shoot_case.py'),
                                  '--case', c, '--rev', a.rev, '--fx', a.fx, '--out-dir', os.path.join(out, c)],
                                 stdout=lo, stderr=le, env=env, creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                p.wait(a.timeout)
            except subprocess.TimeoutExpired:
                p.kill()
                V.stop_fx()
                print(f'[{c}] timed out (try {attempt})', flush=True)
                continue
        lines = open(logp, encoding='utf-8', errors='replace').read().splitlines()
        last = lines[-1] if lines else ''
        print(f'[{c}] {last}', flush=True)
        if re.match(r'case .* done', last):
            break
        print('\n'.join(open(logp + '.err', encoding='utf-8', errors='replace').read().splitlines()[-5:]), flush=True)
V.stop_fx()
print(f'done in {int(time.time() - start)} s -> {out}')
