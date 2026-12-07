# usage: samepattern.py <rev range> [<CCSS current/>]   e.g. samepattern.py firefox-153-2026-12-07..HEAD
# For the release check "same way of writing, same cause" (procedure 3): takes the names in the
# lines a fix changed in current/ (#id, .class, --variable, [attribute]) and lists every CCSS
# module that names them, marked "on" when userChrome.css / userContent.css import it by default.
# The modules listed are the ones to check in Firefox; the names come from the diff only, so a
# cause that is not a name (a property, a value, a selector shape) still needs a grep of its own.
import os,re,subprocess,sys
if len(sys.argv) not in (2,3): sys.exit('usage: samepattern.py <rev range> [<CCSS current/>]')
rng=sys.argv[1]; ccss=sys.argv[2] if len(sys.argv)==3 else 'current'
root=subprocess.run(['git','-C',ccss,'rev-parse','--show-toplevel'],capture_output=True,text=True,check=True).stdout.strip()
diff=subprocess.run(['git','-C',root,'diff','-U0',rng,'--','current'],capture_output=True,text=True,check=True).stdout
TOK=re.compile(r'(?<![\w-])([#.][A-Za-z_][\w-]*|--[\w-]+|\[[A-Za-z_][\w-]*)')
HEX=re.compile(r'#[0-9a-fA-F]{3,8}$')
def toks(s):
    s=re.sub(r'/\*.*?\*/|url\([^)]*\)|"[^"\n]*"|\'[^\'\n]*\'','',s)
    return {t for t in TOK.findall(s) if not HEX.match(t)}
names={}; sign={}; f=None
for line in diff.splitlines():
    if line.startswith('+++ '): f=line[6:] if line[4:6]=='b/' else None; continue
    if line.startswith('--- ') or not f or not f.endswith('.css'): continue
    if line[:1] in '+-':
        for t in toks(line[1:]):
            names.setdefault(t,set()).add(f[len('current/'):] if f.startswith('current/') else f); sign.setdefault(t,set()).add(line[0])
if not names: print('no names in the CSS lines changed by %s'%rng); sys.exit(0)
on=set()
for top in ('userChrome.css','userContent.css'):
    p=os.path.join(ccss,top)
    if os.path.exists(p):
        on.update(m.lstrip('./') for m in re.findall(r'(?m)^@import\s+"([^"]+)"',open(p,encoding='utf-8').read()))
use={}
for d,_,fs in os.walk(ccss):
    for fn in fs:
        if not fn.endswith('.css'): continue
        p=os.path.join(d,fn); rel=os.path.relpath(p,ccss).replace(os.sep,'/')
        for t in toks(open(p,encoding='utf-8',errors='ignore').read()):
            if t in names: use.setdefault(t,set()).add(rel)
MANY=15
gone=sorted(t for t in names if sign[t]=={'-'})
print('# %d names in the CSS lines changed by %s'%(len(names),rng))
print('# "on" = imported by default; a name in more than %d modules shows only its count and the "on" ones'%MANY)
print('\n## names only in removed lines (an old name: a module still naming it is the same cause)')
for t in gone:
    us=sorted(use.get(t,())); print('%s  %s'%(t,'named nowhere now' if not us else 'STILL IN: '+', '.join(us)))
print('\n## names in changed lines, fewest modules first')
for t in sorted((x for x in names if x not in gone),key=lambda x:(len(use.get(x,())),x)):
    us=sorted(use.get(t,()))
    print('%s  %d modules  (changed in: %s)'%(t,len(us),', '.join(sorted(names[t]))))
    show=us if len(us)<=MANY else [u for u in us if u in on]
    for u in show: print('    %s%s'%('on  ' if u in on else '    ',u))
