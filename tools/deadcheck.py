import os,re,sys
# usage: deadcheck.py <CCSS current/> <Firefox tree> [--all] [--markup]
# Lists selectors / var() names in CCSS modules that do not appear anywhere in the Firefox tree.
# --markup: an id or class counts only when a file other than CSS names it (markup or script);
# a name left only in Firefox's own CSS, or only in CustomizableUI.sys.mjs (which also lists removed
# widgets to drop them from saved toolbars; widgets that DevTools adds, such as developer-button, show
# up too when the tree has no devtools/), belongs to no element. It also lists the custom
# properties a module sets that neither Firefox nor CCSS reads.
ccss,ff=sys.argv[1:3]
ALL='--all' in sys.argv[3:]
MARKUP='--markup' in sys.argv[3:]
words=set(); markup=set()
for d,_,fs in os.walk(ff):
    if '.git' in d: continue
    for f in fs:
        try: w=re.findall(r'--[\w-]+|[A-Za-z_][\w-]*',open(os.path.join(d,f),encoding='utf-8',errors='ignore').read())
        except: continue
        words.update(w)
        # CustomizableUI.sys.mjs also names removed widgets, to drop them from saved toolbars
        if not f.endswith('.css') and f!='CustomizableUI.sys.mjs': markup.update(w)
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
read=set()  # --markup: custom properties some CCSS file reads with var(), also in commented-out code (user settings)
for p in seen:
    read.update(re.findall(r'var\(\s*(--[\w-]+)',open(p,encoding='utf-8').read()))
for p in seen:
    t=re.sub(r'/\*.*?\*/','',open(p,encoding='utf-8').read(),flags=re.S)
    toks=set()
    if MARKUP:  # a custom property CCSS sets for Firefox that Firefox no longer reads
        toks.update(n for n in re.findall(r'(--[\w-]+)\s*:',t) if n not in words and n not in read)
    for blk in re.findall(r'([^{}]+)\{',t):
        if ':' in blk and ';' in blk: blk=blk.split(';')[-1]
        toks.update(m for m in re.findall(r'#([A-Za-z_][\w-]*)',blk) if not re.fullmatch(r'[0-9a-fA-F]{3,8}',m))
        toks.update(re.findall(r'(?<![\w-])\.([A-Za-z_][\w-]*)',blk))
    toks.update(v for v in re.findall(r'var\((--[\w-]+)',t))
    defined=set(re.findall(r'(--[\w-]+)\s*:',t))
    missing=sorted(x for x in toks if (x not in defined or (MARKUP and x not in read and x not in words)) and (x not in words or (MARKUP and not x.startswith('--') and x not in markup)))
    if missing: print(os.path.relpath(p,ccss).replace(os.sep,"/")+':', ' '.join(missing))
