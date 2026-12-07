# usage: cssdiff_index.py <cssdiff.txt> <CCSS current/> [--detail] [<path substring>...]
# The entry point for reading cssdiff.txt (procedure 5.3) without reading all of it.
# Lists, per Firefox file, the line range in cssdiff.txt and the -/+ counts, and splits the
# files in two:
#  1. files whose changed selectors or declarations name an #id, .class or --variable that
#     CCSS also names (in a selector, var() or a declaration), with those names
#  2. the other files, one line each (path, lines, -/+)
# By default a file of group 1 is one line with up to 8 shared names. --detail, or a path
# substring to pick files, lists every shared name with the CCSS files that use it.
# Read a file's part with: sed -n '<first>,<last>p' cssdiff.txt
import os,re,sys
args=[a for a in sys.argv[1:] if not a.startswith('--')]
if len(args)<2: sys.exit('usage: cssdiff_index.py <cssdiff.txt> <CCSS current/> [--detail] [<path substring>...]')
diff,ccss,pick=args[0],args[1],args[2:]
DETAIL='--detail' in sys.argv or bool(pick)
TOK=re.compile(r'(?<![\w-])([#.][A-Za-z_][\w-]*|--[\w-]+)')
HEX=re.compile(r'#[0-9a-fA-F]{3,8}$')
def toks(s): return {t for t in TOK.findall(s) if not HEX.match(t)}
cc={}
for d,_,fs in os.walk(ccss):
    for f in fs:
        if not f.endswith('.css'): continue
        p=os.path.join(d,f); rel=os.path.relpath(p,ccss).replace(os.sep,'/')
        t=re.sub(r'/\*.*?\*/','',open(p,encoding='utf-8',errors='ignore').read(),flags=re.S)
        t=re.sub(r'url\([^)]*\)|"[^"\n]*"|\'[^\'\n]*\'','',t)  # file names in url() and strings are not names
        for x in toks(t): cc.setdefault(x,set()).add(rel)
files=[]; cur=None
for n,line in enumerate(open(diff,encoding='utf-8'),1):
    if line.startswith('=== '):
        m=re.match(r'=== (.*?)\s+-(\d+) \+(\d+)\s*$',line.rstrip('\n'))
        cur={'head':line[4:].rstrip('\n'),'path':m.group(1) if m else line[4:].strip(),
             'minus':int(m.group(2)) if m else 0,'plus':int(m.group(3)) if m else 0,
             'first':n,'last':n,'toks':set(),'sels':0}
        files.append(cur); continue
    if cur is None: continue
    cur['last']=n
    if line.startswith('  ') and not line.startswith('   '): cur['sels']+=1
    cur['toks']|=toks(line)
hit=[(f,sorted(f['toks']&set(cc))) for f in files]
a=[(f,h) for f,h in hit if h]; b=[f for f,h in hit if not h]
total=files[-1]['last'] if files else 0
print('# cssdiff.txt: %d files, %d lines. %d files name something CCSS names; %d do not.'%(len(files),total,len(a),len(b)))
print('# read a part: sed -n \'<first>,<last>p\' %s'%diff)
print('\n## 1. files that name something CCSS names (lines, -/+, selectors; the shared names and the CCSS files that use them)')
for f,h in sorted(a,key=lambda x:-len(x[1])):
    if pick and not any(s in f['path'] for s in pick): continue
    print('%s  lines %d-%d  -%d +%d  %d selectors  %d names'%(f['path'],f['first'],f['last'],f['minus'],f['plus'],f['sels'],len(h)))
    if not DETAIL:
        print('    '+' '.join(h[:8])+(' …' if len(h)>8 else '')); continue
    for x in h:
        us=sorted(cc[x]); print('    %s  (%s%s)'%(x,', '.join(us[:3]),' +%d'%(len(us)-3) if len(us)>3 else ''))
if pick: sys.exit(0)
print('\n## 2. other files (lines, -/+)')
for f in b:
    print('%s  lines %d-%d  -%d +%d'%(f['path'],f['first'],f['last'],f['minus'],f['plus']))
