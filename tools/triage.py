# usage: triage.py <check-step out dir> [<more out dirs>...] <analysis/firefox-NNN.ja.md>
#        triage.py --template <check-step out dir> [<more out dirs>...]
# Every item the machine checks print must get a recorded decision in the step memo
# (procedure: 記録する), so that no item is skipped silently (150: --input-border-color was in
# release-vardiff.txt, in the redo's raw data too, and was read past twice).
#
# The memo holds a section "## 機械チェックの仕分け" with one table row per item:
#   | `<item>` | <source> | <decision> | <note> |
# <source> is the label --template prints (checks, vardiff, jshidden, refs, pref:<name>:on, ...).
# <decision> is one of DECISIONS. --template prints the rows to paste and fill in.
# Without --template, lists items that have no row (exit 1) and rows whose decision is
# not one of DECISIONS.
# Every out dir is read together with its direct subdirectories (one level only) that hold a check-step run of
# their own (release-checks.txt), such as on-master/ from the rerun on the fixed CSS, so an
# item that only the rerun prints needs a row too (a review on 2026-12-04: 150's
# on-master/ printed --border-color-interactive, which the first run did not). Give a rerun
# kept elsewhere or deeper (e.g. .work/out/firefox-NNN-on-master) as one more out dir. An item that
# several runs print needs one row.
import os,re,sys,glob
DECISIONS=('パッチ','誤検出','影響なし','実機で確認','判断が要る')
HEAD='## 機械チェックの仕分け'
# check.sh sections, by the start of their header: the same selector found by two checks
# is two items (review, 2026-12-04: 149's #searchbar was both newly hidden and a layout
# change, and one row covered both)
KINDS=(('identifiers that vanished','gone'),('#id / .class gone as that kind','kind'),
       ('variables CCSS overrides','varuse'),('var','vardef'),  # header cut at '(': 'var'
       ('[attr=','attr'),('#id/.class newly hidden','hidden'),('layout declarations','layout'))
def kind(sec):
    for start,k in KINDS:
        if sec.startswith(start): return k
    return re.sub(r'\W+','-',sec).strip('-')[:20] or 'other'
def items(path,label):
    out=[]; sec=''
    if not os.path.exists(path): return out
    for line in open(path,encoding='utf-8',errors='ignore'):
        line=line.rstrip('\n')
        if line.startswith('## '): sec=line[3:].split('(')[0].strip(); continue
        if not line.strip() or line.startswith('   ') or line.startswith('wrote '): continue
        s=line.strip()
        if s[:2] in ('- ','+ ') or s[0]=='(' or s.startswith('resolved') or s.startswith('hidden by'): continue
        key=s.split()[0]
        if label=='vardiff': lab='vardiff:'+sec.split()[0] if sec else 'vardiff'
        elif label=='checks' or label.startswith('pref:'): lab=label+(':'+kind(sec) if sec else '')
        else: lab=label
        if (key,lab) not in out: out.append((key,lab))
    return out
DONE='check-step.done'; STARTED='check-step.started'
def runs(dirs,need_done):
    # need_done: every run must hold check-step.done, which check-step.sh writes only after
    # every step succeeded (a review on 2026-12-04: a run stopped at cssdiff.py passed as
    # "0 items"). --template skips this, as check-step.sh itself runs it before the mark.
    out=[]
    for o in dirs:
        if not os.path.isdir(o): print('not a directory: %s'%o,file=sys.stderr); sys.exit(2)
        out.append(o)
        for s in sorted(os.listdir(o)):
            if any(os.path.isfile(os.path.join(o,s,f)) for f in ('release-checks.txt',DONE,STARTED)): out.append(os.path.join(o,s))
    if not any(os.path.isfile(os.path.join(o,'release-checks.txt')) for o in out):
        print('no release-checks.txt in %s: not check-step.sh output'%' '.join(dirs),file=sys.stderr); sys.exit(2)
    if need_done:
        bad=[o for o in out if not os.path.isfile(os.path.join(o,DONE))]
        if bad:
            print('no %s in %s: check-step.sh did not finish there; run it again'%(DONE,', '.join(bad)),file=sys.stderr); sys.exit(2)
        # the outputs the table is built from must all be there too: a missing one would read
        # as "no items" (review, 2026-12-05: without release-vardiff.txt its items vanished and
        # the check passed, e.g. in a copy under analysis/raw/)
        lost=[os.path.join(o,f) for o in out for f in need(o) if not os.path.isfile(os.path.join(o,f))]
        if lost:
            print('missing check-step.sh outputs (copy them too, or run it again):\n  '+'\n  '.join(lost),file=sys.stderr); sys.exit(2)
    return out
BASE=('release-checks.txt','release-vardiff.txt','jshidden.txt','refcheck.txt','prefledger.txt')
def need(o):
    # files of one run that collect1() reads. The ledger prefs check-step.sh ran check-pref.sh
    # for are read from prefledger.txt, as check-step.sh picks them (=> nightly-on or
    # release-flip), not from the pref/ folders that are there (review, 2026-12-05: removing a
    # pref's folder, or its on outputs, passed); check-pref.sh writes every mode
    r=list(BASE)
    lp=os.path.join(o,'prefledger.txt')
    for p in ledger_prefs(lp) if os.path.isfile(lp) else []:
        r.append(os.path.join('pref',p,'jshidden.txt'))
        for m in ('on','off','off-to-on'):
            r+=[os.path.join('pref',p,'only-%s.txt'%m),os.path.join('pref',p,m+'-vardiff.txt')]
    return r
def ledger_prefs(path):
    # the awk of check-step.sh: lines of the '## ledger' section with '=> nightly-on' or '=> release-flip'
    out=[]; s=False
    for line in open(path,encoding='utf-8',errors='ignore'):
        if line.startswith('## ledger'): s=True; continue
        if line.startswith('##'): s=False
        if s and re.search(r'=> (nightly-on|release-flip)',line): out.append(line.split()[0])
    return out
def collect(dirs,need_done=True):
    r=[]
    for o in runs(dirs,need_done):
        for x in collect1(o):
            if x not in r: r.append(x)
    return r
def collect1(o):
    r=items(os.path.join(o,'release-checks.txt'),'checks')
    r+=items(os.path.join(o,'release-vardiff.txt'),'vardiff')
    r+=items(os.path.join(o,'jshidden.txt'),'jshidden')
    r+=items(os.path.join(o,'refcheck.txt'),'refs')
    # ledger prefs prefledger.py could not place (no default read): decide by hand
    lp=os.path.join(o,'prefledger.txt')
    if os.path.exists(lp):
        for line in open(lp,encoding='utf-8',errors='ignore'):
            if '=> unresolved' in line and (line.split()[0],'ledger:unresolved') not in r: r.append((line.split()[0],'ledger:unresolved'))
    for f in sorted(glob.glob(os.path.join(o,'pref','*','only-*.txt'))):
        p=os.path.basename(os.path.dirname(f)); m=os.path.basename(f)[5:-4]
        r+=items(f,'pref:%s:%s'%(p,m))
    # elements that JS reading a ledger pref hides (check-pref.sh): every line that the
    # release jshidden.txt does not have (review, 2026-12-05: a Nightly-on pref hiding a
    # button showed in pref/<name>/jshidden.txt only, and the table stayed empty)
    rel=set(lines(os.path.join(o,'jshidden.txt')))
    for f in sorted(glob.glob(os.path.join(o,'pref','*','jshidden.txt'))):
        lab='pref:%s:jshidden'%os.path.basename(os.path.dirname(f))
        for line in lines(f):
            if line not in rel and (line.split()[0],lab) not in r: r.append((line.split()[0],lab))
    # variables that change differently with a ledger pref on (Nightly-only UI, early opt-in):
    # every variable of pref/<name>/{on,off,off-to-on}-vardiff.txt whose entry is not the same
    # in release-vardiff.txt (review, 2026-12-04: a change only in on-vardiff.txt passed)
    base=blocks(os.path.join(o,'release-vardiff.txt'))
    for p in sorted(os.listdir(os.path.join(o,'pref'))) if os.path.isdir(os.path.join(o,'pref')) else []:
        for m in ('on','off','off-to-on'):
            for k,b in blocks(os.path.join(o,'pref',p,m+'-vardiff.txt')).items():
                lab='pref:%s:%s-vardiff'%(p,m)
                if base.get(k)!=b and (k,lab) not in r: r.append((k,lab))
    return r
def lines(path):
    # the item lines of a jshiddencheck.py output ('## ' headers and blank lines left out)
    if not os.path.exists(path): return []
    return [l.rstrip('\n') for l in open(path,encoding='utf-8',errors='ignore') if l.strip() and not l.startswith(('## ','wrote ','   '))]
def blocks(path):
    # vardiff.py output: an unindented "--name  [...]" line, then its indented value lines
    out={}; key=None
    if not os.path.exists(path): return out
    for line in open(path,encoding='utf-8',errors='ignore'):
        line=line.rstrip('\n')
        if not line.strip() or line.startswith('## '): continue
        if not line.startswith(' '): key=line.split()[0]; out[key]=[line]
        elif key: out[key].append(line)
    return {k:'\n'.join(v) for k,v in out.items()}
def rows(md):
    t=open(md,encoding='utf-8').read()
    i=t.find(HEAD)
    if i<0: return None
    body=t[i+len(HEAD):]; j=body.find('\n## ')
    if j>=0: body=body[:j]
    out=[]
    for line in body.splitlines():
        if line.startswith('|') and '`' in line:
            c=[x.strip() for x in line.strip().strip('|').split('|')]
            if len(c)>=3: out.append((c[0].strip('`'),c[1],c[2]))
    return out
if len(sys.argv)<3: sys.exit('usage: triage.py [--template] <out dir> [<more out dirs>...] [<memo.md>]')
if sys.argv[1]=='--template':
    it=collect(sys.argv[2:],need_done=False)
    print(HEAD+'\n\n| 項目 | 出どころ | 扱い | メモ |\n| --- | --- | --- | --- |')
    for k,l in it: print('| `%s` | %s |  |  |'%(k,l))
    sys.exit(0)
it=collect(sys.argv[1:-1]); rs=rows(sys.argv[-1])
if rs is None: print('no "%s" section in %s'%(HEAD,sys.argv[-1])); sys.exit(1)
have={(k,l):d for k,l,d in rs}
miss=[(k,l) for k,l in it if (k,l) not in have]
bad=[(k,l,d) for k,l,d in rs if not any(d.startswith(x) for x in DECISIONS)]
for k,l in miss: print('no decision: `%s` (%s)'%(k,l))
for k,l,d in bad: print('unknown decision "%s" for `%s` (%s); use one of %s'%(d,k,l,' / '.join(DECISIONS)))
print('%d items, %d without a decision, %d with an unknown decision'%(len(it),len(miss),len(bad)))
sys.exit(1 if miss or bad else 0)
