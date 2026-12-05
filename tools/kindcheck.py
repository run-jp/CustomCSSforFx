# usage: kindcheck.py <uidiff out.json> <CCSS current/> [<new Firefox tree>]
# With the new tree given, #ids still assigned there (id="x", id: "x", .id = "x") are dropped.
# CCSS selectors whose #id / .class vanished as that kind in Firefox, even if the word survives
# (e.g. id turned into a class: #urlbar-background -> .urlbar-background).
import json,os,re,sys
d=json.load(open(sys.argv[1]))
ids=set(d['ids_removed'])|set(d['cssids_removed']); ids-=set(d['ids_added'])|set(d['cssids_added'])
cls=set(d['classes_removed'])
gone=set(d['words_gone'])
hits={}
for r,_,fs in os.walk(sys.argv[2]):
    for f in fs:
        if not f.endswith('.css'): continue
        p=os.path.join(r,f); t=re.sub(r'/\*.*?\*/','',open(p,encoding='utf-8',errors='ignore').read(),flags=re.S)
        for blk in re.findall(r'([^{}]+)\{',t):
            if ':' in blk and ';' in blk: blk=blk.split(';')[-1]
            for m in re.findall(r'#([A-Za-z_][\w-]*)',blk):
                if m in ids and m not in gone: hits.setdefault('#'+m,set()).add(os.path.relpath(p,sys.argv[2]).replace(os.sep,"/"))
            for m in re.findall(r'(?<![\w-])\.([A-Za-z_][\w-]*)',blk):
                if m in cls and m not in gone: hits.setdefault('.'+m,set()).add(os.path.relpath(p,sys.argv[2]).replace(os.sep,"/"))
if len(sys.argv)>3:
    cand={k[1:] for k in hits if k[0]=='#'}; alive=set()
    for d,_,fs in os.walk(sys.argv[3]):
        for f in fs:
            if f.endswith(('.xhtml','.inc','.js','.mjs','.html','.xml')):
                s=open(os.path.join(d,f),encoding='utf-8',errors='ignore').read()
                for x in cand-alive:
                    if re.search(r'''(?<![\w-])id\s*(=|:)\s*["']%s["']|\.id\s*=\s*["']%s["']|Id\s*=\s*["']%s["']'''%(re.escape(x),re.escape(x),re.escape(x)),s): alive.add(x)
    for x in alive: hits.pop('#'+x,None)
for k in sorted(hits): print(k, len(hits[k]), sorted(hits[k])[:5])
