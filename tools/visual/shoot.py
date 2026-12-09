# Captures every case for one Firefox version and one CCSS revision (procedure: 画面の比較).
#   python3 -I tools/visual/shoot.py --fx 150 --rev master
#   python3 -I tools/visual/shoot.py --fx 150 --rev 14e12f0 --label upstream --cases default,dark
# Output: <work>\visual\fx<fx>-<label>\<case>\<scene>.png + case.json (never inside the repository).
# Each case runs in its own process (a hung Marionette call cannot stall the whole run).
# One output folder per run: an existing, non-empty folder is refused unless --replace,
# which deletes it only when shoot.py made it (.shoot-run), so no image from an earlier run
# is left to be compared.
# A case counts as captured only when its case.json exists and lists no failed scene;
# otherwise it is retried once, and the run ends with exit code 1 and the list of failures.
import argparse
import os
import json
import re
import shutil
import subprocess
import sys
import tempfile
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
ap.add_argument('--replace', action='store_true', help='delete an existing output folder first')
ap.add_argument('--no-template', action='store_true',
                help='start every case from an empty profile (two starts a case) instead of a copy of a prepared one')
ap.add_argument('--pref', action='append', default=[], metavar='NAME=VALUE',
                help='a pref for every case of this run (repeat the flag); written to planned.json')
a = ap.parse_args()
for pv in a.pref:
    V.pref_line(pv)  # stop on a malformed pref before anything starts
PREF_ARGS = [x for pv in a.pref for x in ('--pref', pv)]

label = a.label or re.sub(r'[^\w.-]', '_', a.rev)
out = a.out or os.path.join(V.WORK, 'visual', f'fx{a.fx}-{label}')
V.assert_outside_repo(out)
todo = [c for c in a.cases.split(',') if c] or cases.NAMES
for c in todo:
    cases.get(c)
# .shoot-run marks a folder shoot.py made for a run; --replace deletes only such a folder,
# never one given by mistake (a saved set's parent, a folder of other files).
MARK = '.shoot-run'
if os.path.isdir(out) and os.listdir(out):
    if not a.replace:
        raise SystemExit(f'{out} exists and is not empty: give another --label / --out, or --replace to delete it')
    if not os.path.isfile(os.path.join(out, MARK)):
        raise SystemExit(f'{out} was not made by shoot.py (no {MARK}); not deleting it')
    shutil.rmtree(out)
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, MARK), 'w', encoding='utf-8') as f:
    f.write(f'{a.fx} {a.rev}\n')
# the cases this run is to shoot, written before the first one: compare.py tells a case left
# out on purpose (--cases) from one the run never reached (review, 2026-12-05: a run stopped
# after one of two cases compared as "one side only" with exit code 0)
with open(os.path.join(out, V.PLANNED + '.tmp'), 'w', encoding='utf-8') as f:
    json.dump({'cases': todo, 'fx': a.fx, 'rev': a.rev, 'prefs': a.pref}, f, ensure_ascii=False, indent=2)
os.replace(os.path.join(out, V.PLANNED + '.tmp'), os.path.join(out, V.PLANNED))
start = time.time()
env = dict(os.environ, PYTHONIOENCODING='utf-8')


def result(c):
    # None when the case was captured completely, else what went wrong
    p = os.path.join(out, c, 'case.json')
    if not os.path.exists(p):
        return 'no case.json'
    # a case.json that cannot be read, or has a field of the wrong type, is this case's
    # failure, not the end of the whole run (vislib.read_case)
    m, bad = V.read_case(p)
    if bad:
        return f'case.json {bad}'
    return f'failed scenes: {",".join(m["failed"])}' if m.get('failed') else None


# One prepared profile per theme and case prefs (the 1st start: user.js, theme, test data), made at the start of
# this run and copied for each case, so a case starts Firefox once instead of twice.
templates = {}
tkey = lambda c: (cases.get(c).get('theme', ''), tuple(cases.get(c).get('prefs', [])))
if not a.no_template:
    for c in todo:
        th = cases.get(c).get('theme', '')
        if tkey(c) in templates:
            continue
        # a new empty folder per run, so a template never replaces anything (shoot_case.py refuses
        # a non-empty folder that is not a template)
        os.makedirs(os.path.join(V.WORK, 'profiles'), exist_ok=True)
        tp = tempfile.mkdtemp(prefix=f'vis-template-fx{a.fx}-', dir=os.path.join(V.WORK, 'profiles'))
        tlog = os.path.join(out, f'template-{len(templates)}.log')
        with tempfile.TemporaryDirectory(prefix='ccss-tpl-') as tmp, open(tlog, 'w', encoding='utf-8') as lo:
            rc = subprocess.run([sys.executable, '-I', '-u', os.path.join(V.HERE, 'shoot_case.py'),
                                 '--case', c, '--rev', a.rev, '--fx', a.fx, '--out-dir', os.path.join(tmp, 'o'),
                                 '--make-template', tp] + PREF_ARGS, stdout=lo, stderr=subprocess.STDOUT, env=env,
                                creationflags=subprocess.CREATE_NO_WINDOW, timeout=a.timeout).returncode
        if rc:
            V.stop_fx()
            for x in list(templates.values()) + [tp]:
                shutil.rmtree(x, ignore_errors=True)
            raise SystemExit(f'could not make the profile template for theme "{th or "default"}" (exit {rc}); see {tlog}')
        templates[tkey(c)] = tp
        print(f'[template] theme {th or "default"} -> {tp}', flush=True)

bad = {}
for c in todo:
    # the last attempt decides, from its exit code, whether it timed out and case.json
    # together: a child that wrote case.json and then exited non-zero, or timed out, is not a
    # success (review, 2026-12-05: two exits with code 7 after case.json returned 0)
    status = 'not run'
    for attempt in (1, 2):
        logp = os.path.join(out, f'{c}.log')
        cd = os.path.join(out, c)
        if os.path.exists(cd):  # this run's own case folder, from the failed attempt
            shutil.rmtree(cd)
        with open(logp, 'w', encoding='utf-8') as lo, open(logp + '.err', 'w', encoding='utf-8') as le:
            p = subprocess.Popen([sys.executable, '-I', '-u', os.path.join(V.HERE, 'shoot_case.py'),
                                  '--case', c, '--rev', a.rev, '--fx', a.fx, '--out-dir', cd] + PREF_ARGS
                                 + (['--template', templates[tkey(c)]] if templates else []),
                                 stdout=lo, stderr=le, env=env, creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                rc = p.wait(a.timeout)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
                V.stop_fx()
                print(f'[{c}] timed out (try {attempt})', flush=True)
                status = f'timed out after {a.timeout} s'
                continue
        lines = open(logp, encoding='utf-8', errors='replace').read().splitlines()
        last = lines[-1] if lines else ''
        print(f'[{c}] {last}', flush=True)
        status = result(c) or (f'shoot_case.py exit code {rc}' if rc else None)
        if not rc and re.match(r'case .* done', last) and status is None:
            break
        if status is None:
            status = 'no "case ... done" line in the log'
        print('\n'.join(open(logp + '.err', encoding='utf-8', errors='replace').read().splitlines()[-5:]), flush=True)
    if status:
        bad[c] = status
        # a case.json that looks complete from a run that failed must not pass compare.py
        cj = os.path.join(out, c, 'case.json')
        if os.path.exists(cj) and result(c) is None:
            os.replace(cj, cj + '.rejected')
V.stop_fx()
for tp in templates.values():
    shutil.rmtree(tp, ignore_errors=True)
print(f'done in {int(time.time() - start)} s -> {out}'
      + ('' if templates else ' (no template: two starts a case)'))
if bad:
    print('NOT captured completely (compare.py marks these as failed):')
    for c, r in bad.items():
        print(f'  {c}: {r}')
    sys.exit(1)
