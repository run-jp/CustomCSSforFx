# usage: remtokens.py <old Firefox tree> <new Firefox tree> [<dir> ...]
# Lists declarations where the new tree replaced a px length with a design token that is in rem
# (--space-*, and tokens defined from them), so the value changes where the root font is not 16px.
# The browser window's root font is 12px on Windows: 2px -> var(--space-xxsmall) is 1.5px there.
# Each line shows the file, the old and new declaration and the new value at a 12px root.
# Default dirs: browser/themes, browser/base/content, browser/components, toolkit/themes, toolkit/content.
# A changed value is a candidate only: decide in Firefox whether a default module shows it.
import os,re,sys,difflib
if len(sys.argv)<3: sys.exit('usage: remtokens.py <old tree> <new tree> [<dir> ...]')
old,new=sys.argv[1],sys.argv[2]
dirs=sys.argv[3:] or ['browser/themes','browser/base/content','browser/components','toolkit/themes','toolkit/content']
ROOT=12.0
def tokens(tree):
    t={}
    p=os.path.join(tree,'toolkit/themes/shared/design-system/dist/tokens-shared.css')
    for m in re.finditer(r'(--[\w-]+):\s*([^;{}]+);',open(p,encoding='utf-8').read()):
        t.setdefault(m[1],m[2].strip())
    return t
TOK=tokens(new)
def px(v,depth=0):
    v=v.strip()
    m=re.fullmatch(r'(-?[\d.]+)px',v)
    if m: return float(m[1])
    m=re.fullmatch(r'(-?[\d.]+)rem',v)
    if m: return float(m[1])*ROOT
    m=re.fullmatch(r'var\((--[\w-]+)\)',v)
    if m and depth<8 and m[1] in TOK: return px(TOK[m[1]],depth+1)
    return None
def uses_rem(v,depth=0):
    for name in re.findall(r'var\((--[\w-]+)',v):
        d=TOK.get(name)
        if d is None or depth>8: continue
        if 'rem' in d or uses_rem(d,depth+1): return True
    return False
def vals(s): return s.split()
DECL=re.compile(r'^\s*([\w-]+)\s*:\s*([^;]+);')
for d in dirs:
    for base,_,files in os.walk(os.path.join(new,d)):
        for f in files:
            if not f.endswith('.css'): continue
            np=os.path.join(base,f); rel=os.path.relpath(np,new).replace(os.sep,'/')
            op=os.path.join(old,rel)
            if not os.path.exists(op): continue
            a=open(op,encoding='utf-8',errors='replace').read().splitlines()
            b=open(np,encoding='utf-8',errors='replace').read().splitlines()
            for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
                if tag!='replace': continue
                olds={}
                for l in a[i1:i2]:
                    m=DECL.match(l)
                    if m: olds.setdefault(m[1],m[2].strip())
                for l in b[j1:j2]:
                    m=DECL.match(l)
                    if not m or m[1] not in olds or not uses_rem(m[2]): continue
                    ov,nv=vals(olds[m[1]]),vals(m[2].strip())
                    if len(ov)!=len(nv):
                        if re.search(r'[\d.]px',olds[m[1]]):
                            print(f'{rel}: {m[1]}: {olds[m[1]]} -> {m[2].strip()}  (check by hand)')
                        continue
                    changed=[(x,px(y)) for x,y in zip(ov,nv) if x!=y and re.fullmatch(r'-?[\d.]+px',x)]
                    changed=[(x,q) for x,q in changed if q is None or abs(px(x)-q)>0.01]
                    if changed:
                        at=', '.join(f'{x} -> {q:g}px' if q is not None else f'{x} -> ?' for x,q in changed)
                        print(f'{rel}: {m[1]}: {olds[m[1]]} -> {m[2].strip()}  [{at} at a {ROOT:g}px root]')
