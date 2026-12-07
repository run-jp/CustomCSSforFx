# usage: samepattern.py <rev range> [<CCSS current/>] [--all]   e.g. samepattern.py firefox-153-2026-12-07..HEAD
# For the release check "same way of writing, same cause" (procedure 3): takes the names in the
# lines a fix changed in current/ (#id, .class, --variable, [attribute]) and lists every CCSS
# module that names them, marked "on" when userChrome.css / userContent.css import it by default.
# The modules listed are the ones to check in Firefox; the names come from the diff only, so a
# cause that is not a name (a property, a value, a selector shape) still needs a grep of its own.
import os,re,subprocess,sys
ALL='--all' in sys.argv
sys.argv=[x for x in sys.argv if x!='--all']
if len(sys.argv) not in (2,3): sys.exit('usage: samepattern.py <rev range> [<CCSS current/>] [--all]')
rng=sys.argv[1]; ccss=sys.argv[2] if len(sys.argv)==3 else 'current'
root=subprocess.run(['git','-C',ccss,'rev-parse','--show-toplevel'],capture_output=True,text=True,check=True).stdout.strip()
def git(*a): return subprocess.run(['git','-C',root]+list(a),capture_output=True,text=True,check=True).stdout
r1,_,r2=rng.partition('..'); r2=r2 or 'HEAD'
TOK=re.compile(r'(?<![\w-])([#.][A-Za-z_][\w-]*|--[\w-]+|\[[A-Za-z_][\w-]*)')
HEX=re.compile(r'#[0-9a-fA-F]{3,8}$')
def toks(s):
    s=re.sub(r'/\*.*?\*/|url\([^)]*\)|"[^"\n]*"|\'[^\'\n]*\'','',s)
    return {t for t in TOK.findall(s) if not HEX.match(t)}
def selectors_by_line(text):
    # for each line (1-based), the selector texts of the rules it is inside (nested rules too),
    # so a change to a declaration also names the selector of its rule
    text=re.sub(r'/\*.*?\*/',lambda m:re.sub(r'[^\n]',' ',m.group(0)),text,flags=re.S)
    out={}; stack=[]; start=0; line=1; cur=set()
    for i,ch in enumerate(text):
        if ch=='{': stack.append(text[start:i].split(';')[-1]); start=i+1
        elif ch=='}':
            if stack: stack.pop()
            start=i+1
        elif ch==';': start=i+1
        cur.update(stack)
        if ch=='\n': out[line]=cur; line+=1; cur=set(stack)
    out[line]=cur
    return out
def show(rev,path):
    try: return git('show','%s:%s'%(rev,path))
    except subprocess.CalledProcessError: return ''
names={}; sign={}
for row in git('diff','--name-status','--no-renames',r1,r2,'--','current').splitlines():
    st,path=row.split('\t',1)
    if not path.endswith('.css'): continue
    short=path[len('current/'):] if path.startswith('current/') else path
    old,new=show(r1,path),show(r2,path)
    sides={'-':(old,selectors_by_line(old),set()),'+':(new,selectors_by_line(new),set())}
    if st=='D': sides['-'][2].update(range(1,old.count('\n')+2))
    elif st=='A': sides['+'][2].update(range(1,new.count('\n')+2))
    else:
        for h in re.finditer(r'(?m)^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',git('diff','-U0',r1,r2,'--',path)):
            os_,oc,ns,nc=int(h.group(1)),int(h.group(2) or 1),int(h.group(3)),int(h.group(4) or 1)
            sides['-'][2].update(range(os_,os_+oc)); sides['+'][2].update(range(ns,ns+nc))
    for sg,(text,sel,lines) in sides.items():
        tl=text.split('\n')
        for n in lines:
            if n>len(tl): continue
            found=toks(tl[n-1])|{x for s in sel.get(n,[]) for x in toks(s)}
            for x in found:
                names.setdefault(x,set()).add(short); sign.setdefault(x,set()).add(sg)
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
MANY=10**9 if ALL else 15
gone=sorted(t for t in names if sign[t]=={'-'})
print('# %d names in the CSS lines changed by %s'%(len(names),rng))
print('# "on" = imported by default'+('' if ALL else '; a name in more than %d modules shows only its count and the "on" ones (--all: every module)'%MANY))
print('\n## names only in removed lines (an old name: a module still naming it is the same cause)')
for t in gone:
    us=sorted(use.get(t,())); print('%s  %s'%(t,'named nowhere now' if not us else 'STILL IN: '+', '.join(us)))
print('\n## names in changed lines, fewest modules first')
for t in sorted((x for x in names if x not in gone),key=lambda x:(len(use.get(x,())),x)):
    us=sorted(use.get(t,()))
    print('%s  %d modules  (changed in: %s)'%(t,len(us),', '.join(sorted(names[t]))))
    show=us if len(us)<=MANY else [u for u in us if u in on]
    for u in show: print('    %s%s'%('on  ' if u in on else '    ',u))
