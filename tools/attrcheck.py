# usage: attrcheck.py <old Firefox tree> <new Firefox tree> <CCSS current/>
# Boolean-ish attributes CCSS matches by value ([x="true"], [x="false"]) whose value form
# Firefox stopped using (CSS [x="true"] / JS setAttribute("x", "true") gone, toggleAttribute("x") added).
import os,re,sys
def scan(root):
    val,tog={},{}
    for d,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith(('.css','.js','.mjs','.xhtml','.inc','.html')): continue
            t=open(os.path.join(d,f),encoding='utf-8',errors='ignore').read()
            for a in re.findall(r'\[([\w-]+)="?(?:true|false)"?\]',t): val[a]=val.get(a,0)+1
            for a in re.findall(r'setAttribute\(\s*"([\w-]+)",\s*"?(?:true|false)"?\s*\)',t): val[a]=val.get(a,0)+1
            for a in re.findall(r'toggleAttribute\(\s*"([\w-]+)"',t): tog[a]=tog.get(a,0)+1
    return val,tog
(ov,ot),(nv,nt)=scan(sys.argv[1]),scan(sys.argv[2])
cc={}
for d,_,fs in os.walk(sys.argv[3]):
    for f in fs:
        if f.endswith('.css'):
            for a in re.findall(r'\[([\w-]+)="?(?:true|false)"?\]',open(os.path.join(d,f),encoding='utf-8',errors='ignore').read()):
                cc.setdefault(a,set()).add(f)
for a in sorted(cc):
    o,n=ov.get(a,0),nv.get(a,0)
    if o>n or nt.get(a,0)>ot.get(a,0):
        print('%s value-uses %d->%d toggleAttribute %d->%d  CCSS files %d'%(a,o,n,ot.get(a,0),nt.get(a,0),len(cc[a])))
