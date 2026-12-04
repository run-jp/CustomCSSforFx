# usage: jshiddencheck.py <old Firefox tree> <new Firefox tree> <CCSS current/> [--prefs p1,p2,...]
# Lists ids that Firefox JS newly hides (`getElementById("x").hidden = ...`,
# `.toggleAttribute("hidden"...)`, `.setAttribute("hidden"...)` on getElementById("x"))
# and which CCSS styles. CSS-side checks miss these, e.g. Fx157 hiding
# #sidebar-header from browser-sidebar.js once sidebar.revamp became the default.
# The hits are lines of code, not proof: read the surrounding condition.
# The code that hides an element often exists long before its pref default flips
# (the #sidebar-header line is already in Fx156). With --prefs (the UI prefs that
# prefdiff.py shows as flipped in this step), also list every hide on a CCSS id in
# the new tree's JS files that mention one of those prefs, changed or not.
import os,re,sys
PAT=re.compile(r'getElementById\(\s*["\']([\w-]+)["\']\s*\)\s*(?:\.hidden\s*=\s*([^;\n]+)|\.(?:toggleAttribute|setAttribute)\(\s*["\']hidden["\']\s*([^)]*)\))')
def collect(root):
    res={}
    for d,_,fs in os.walk(root):
        if '/test' in d: continue
        for f in fs:
            if not f.endswith(('.js','.mjs')): continue
            p=os.path.join(d,f)
            for m in PAT.finditer(open(p,encoding='utf-8',errors='ignore').read()):
                v=(m.group(2) or m.group(3) or '').strip()
                if v in ('false',', false'): continue
                res.setdefault('#'+m.group(1),set()).add(os.path.relpath(p,root).replace(os.sep,"/")+': '+re.sub(r'\s+',' ',m.group(0))[:110])
    return res
if __name__=='__main__':
    a=collect(sys.argv[1]); b=collect(sys.argv[2])
    prefs=sys.argv[sys.argv.index('--prefs')+1].split(',') if '--prefs' in sys.argv else []
    used={}
    for d,_,fs in os.walk(sys.argv[3]):
        for f in fs:
            if f.endswith('.css'):
                p=os.path.join(d,f); t=re.sub(r'/\*.*?\*/','',open(p,encoding='utf-8',errors='ignore').read(),flags=re.S)
                for m in set(re.findall(r'#[A-Za-z_][\w-]*',t)): used.setdefault(m,set()).add(os.path.relpath(p,sys.argv[3]).replace(os.sep,"/"))
    for k in sorted(b):
        new=b[k]-a.get(k,set())
        if k in used and new:
            print(k,len(used[k]),sorted(used[k])[:4])
            for x in sorted(new)[:3]: print('    ',x)
    if prefs:
        print('## hides in JS files that mention:',' '.join(prefs))
        for d,_,fs in os.walk(sys.argv[2]):
            if '/test' in d: continue
            for f in fs:
                if not f.endswith(('.js','.mjs')): continue
                p=os.path.join(d,f); src=open(p,encoding='utf-8',errors='ignore').read()
                hit=[x for x in prefs if x in src]
                if not hit: continue
                for m in PAT.finditer(src):
                    k='#'+m.group(1)
                    if k in used:
                        print(k,len(used[k]),sorted(used[k])[:3],'<-',os.path.relpath(p,sys.argv[2]).replace(os.sep,"/"),'('+','.join(hit)+'):',re.sub(r'\s+',' ',m.group(0))[:80])
