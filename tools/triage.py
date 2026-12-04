# usage: triage.py <check-step out dir> <notes/firefox-NNN.ja.md>
#        triage.py --template <check-step out dir>
# Every item the machine checks print must get a recorded decision in the step memo
# (procedure 3.6), so that no item is skipped silently (150: --input-border-color was in
# release-vardiff.txt, in the redo's raw data too, and was read past twice).
#
# The memo holds a section "## 機械チェックの仕分け" with one table row per item:
#   | `<item>` | <source> | <decision> | <note> |
# <source> is the label --template prints (checks, vardiff, jshidden, refs, pref:<name>:on, ...).
# <decision> is one of DECISIONS. --template prints the rows to paste and fill in.
# Without --template, lists items that have no row (exit 1) and rows whose decision is
# not one of DECISIONS.
import os,re,sys,glob
DECISIONS=('パッチ','誤検出','影響なし','実機で確認','判断が要る')
HEAD='## 機械チェックの仕分け'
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
        lab=label if label!='vardiff' else 'vardiff:'+sec.split()[0] if sec else 'vardiff'
        if (key,lab) not in out: out.append((key,lab))
    return out
def collect(o):
    r=items(os.path.join(o,'release-checks.txt'),'checks')
    r+=items(os.path.join(o,'release-vardiff.txt'),'vardiff')
    r+=items(os.path.join(o,'jshidden.txt'),'jshidden')
    r+=items(os.path.join(o,'refcheck.txt'),'refs')
    for f in sorted(glob.glob(os.path.join(o,'pref','*','only-*.txt'))):
        p=os.path.basename(os.path.dirname(f)); m=os.path.basename(f)[5:-4]
        r+=items(f,'pref:%s:%s'%(p,m))
    return r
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
if sys.argv[1]=='--template':
    print(HEAD+'\n\n| 項目 | 出どころ | 扱い | メモ |\n| --- | --- | --- | --- |')
    for k,l in collect(sys.argv[2]): print('| `%s` | %s |  |  |'%(k,l))
    sys.exit(0)
it=collect(sys.argv[1]); rs=rows(sys.argv[2])
if rs is None: print('no "%s" section in %s'%(HEAD,sys.argv[2])); sys.exit(1)
have={(k,l):d for k,l,d in rs}
miss=[(k,l) for k,l in it if (k,l) not in have]
bad=[(k,l,d) for k,l,d in rs if not any(d.startswith(x) for x in DECISIONS)]
for k,l in miss: print('no decision: `%s` (%s)'%(k,l))
for k,l,d in bad: print('unknown decision "%s" for `%s` (%s); use one of %s'%(d,k,l,' / '.join(DECISIONS)))
print('%d items, %d without a decision, %d with an unknown decision'%(len(it),len(miss),len(bad)))
sys.exit(1 if miss or bad else 0)
