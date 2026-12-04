import os,re,sys
# usage: deadcheck.py <CCSS current/> <Firefox tree> [--all]
# Lists selectors / var() names in CCSS modules that do not appear anywhere in the Firefox tree.
ccss,ff=sys.argv[1:3]
ALL='--all' in sys.argv[3:]
words=set()
for d,_,fs in os.walk(ff):
    if '.git' in d: continue
    for f in fs:
        try: words.update(re.findall(r'--[\w-]+|[A-Za-z_][\w-]*',open(os.path.join(d,f),encoding='utf-8',errors='ignore').read()))
        except: pass
def imports(path):
    t=re.sub(r'/\*.*?\*/','',open(path,encoding='utf-8').read(),flags=re.S)
    return [os.path.normpath(os.path.join(os.path.dirname(path),m)) for m in re.findall(r'@import\s+(?:url\()?"([^"]+)"',t)]
seen=[]
def rec(p):
    for q in imports(p):
        if q not in seen and os.path.exists(q): seen.append(q); rec(q)
if ALL:
    for d,_,fs in os.walk(ccss):
        seen.extend(sorted(os.path.join(d,f) for f in fs if f.endswith('.css')))
else:
    rec(os.path.join(ccss,'userChrome.css')); rec(os.path.join(ccss,'userContent.css'))
for p in seen:
    t=re.sub(r'/\*.*?\*/','',open(p,encoding='utf-8').read(),flags=re.S)
    toks=set()
    for blk in re.findall(r'([^{}]+)\{',t):
        if ':' in blk and ';' in blk: blk=blk.split(';')[-1]
        toks.update(m for m in re.findall(r'#([A-Za-z_][\w-]*)',blk) if not re.fullmatch(r'[0-9a-fA-F]{3,8}',m))
        toks.update(re.findall(r'(?<![\w-])\.([A-Za-z_][\w-]*)',blk))
    toks.update(v for v in re.findall(r'var\((--[\w-]+)',t))
    defined=set(re.findall(r'(--[\w-]+)\s*:',t))
    missing=sorted(x for x in toks if x not in words and x not in defined)
    if missing: print(os.path.relpath(p,ccss).replace(os.sep,"/")+':', ' '.join(missing))
