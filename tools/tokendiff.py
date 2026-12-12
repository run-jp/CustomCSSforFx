# usage: tokendiff.py <old Firefox tree> <new Firefox tree>
# Lists the design tokens (toolkit/themes/shared/design-system/dist/tokens-*.css and the token
# files of components and areas, *.tokens.css under browser/ and toolkit/) whose value changed, keyed by file, enclosing @layer/@media/selector blocks and name. A token whose value
# changes outside the Nova blocks (-moz-pref("browser.nova.enabled")) changes the look with Nova
# off too, so the Nova modules do not restore it: decide in Firefox whether a default module must
# keep the old value. Changes inside the Nova blocks are listed apart (the Nova modules follow them).
import os,re,sys
if len(sys.argv)!=3: sys.exit('usage: tokendiff.py <old tree> <new tree>')
D='toolkit/themes/shared/design-system/dist'
def parse(path):
    s=re.sub(r'/\*.*?\*/','',open(path,encoding='utf-8').read(),flags=re.S)
    out={}; stack=[]; buf=''
    for ch in s:
        if ch=='{':
            stack.append(' '.join(buf.split())); buf=''
        elif ch=='}':
            if stack: stack.pop()
            buf=''
        elif ch==';':
            m=re.fullmatch(r'\s*(--[\w-]+)\s*:\s*(.*?)\s*',buf,flags=re.S)
            if m:
                key=(' > '.join(x for x in stack if x),m[1])
                out[key]=' '.join(m[2].split())
            buf=''
        else:
            buf+=ch
    return out
def files(tree):
    d=os.path.join(tree,D)
    out=[D+'/'+f for f in os.listdir(d) if f.startswith('tokens-') and f.endswith('.css')] if os.path.isdir(d) else []
    for top in ('browser','toolkit'):
        for dp,dn,fn in os.walk(os.path.join(tree,top)):
            out+=[os.path.relpath(os.path.join(dp,f),tree).replace(os.sep,'/') for f in fn if f.endswith('.tokens.css')]
    return sorted(set(out))
old,new=sys.argv[1],sys.argv[2]
rows=[]
for f in sorted(set(files(old))|set(files(new))):
    a=parse(os.path.join(old,f)) if os.path.exists(os.path.join(old,f)) else {}
    b=parse(os.path.join(new,f)) if os.path.exists(os.path.join(new,f)) else {}
    for k in sorted(set(a)&set(b)):
        if a[k]!=b[k]:
            rows.append(('browser.nova.enabled' in k[0],f,k[0],k[1],a[k],b[k]))
for nova,title in ((False,'changed outside the Nova blocks (Nova off too)'),(True,'changed inside the Nova blocks')):
    sel=[r for r in rows if r[0]==nova]
    print(f'## {title}: {len(sel)}')
    for _,f,ctx,name,va,vb in sel:
        print(f'{f} :: {ctx or "(top)"} :: {name}\n    {va}\n -> {vb}')
