import os,re,sys
# usage: deadcheck.py <CCSS current/> <Firefox tree> [--all] [--markup | --kind]
# Lists selectors / var() names in CCSS modules that do not appear anywhere in the Firefox tree.
# --markup: an id or class counts only when a file other than CSS names it (markup or script);
# a name left only in Firefox's own CSS, or only in CustomizableUI.sys.mjs (which also lists removed
# widgets to drop them from saved toolbars; widgets that DevTools adds, such as developer-button, show
# up too when the tree has no devtools/), belongs to no element. It also lists the custom
# properties a module sets that neither Firefox nor CCSS reads.
# --kind: instead, lists the .class selectors whose name the markup and scripts of the tree use, but
# never as a class (class="...", className, classList, classMap, ".name" in a selector string): a
# name that is only an id, a part or an attribute value there (.scrollbutton-up, when scrollbutton-up
# is only an id and a part). Classes built at run time ("tab-" + kind) show up too: look for those
# in the DOM of the real Firefox.
ccss,ff=sys.argv[1:3]
ALL='--all' in sys.argv[3:]
MARKUP='--markup' in sys.argv[3:]
KIND='--kind' in sys.argv[3:]
words=set(); markup=set(); classes=set()
NAME=r'[A-Za-z_][\w-]*'
STR=r'"([^"\n]*)"|' + r"'([^'\n]*)'|`([^`]*)`"
# class="a b", class: "a b", className = c ? "a b" : "a", classList: ["a"], containerClasses = ["a"],
# setAttribute("class", "a b"): every string up to the end of the statement or of the list
CLASS_ATTR=re.compile(r'''(?:(?<![\w-])(?:class|className|classes|classList|\w*Class(?:es|Names?)?)\s*(?:=|\+=|:)|setAttribute\(\s*["']class["']\s*,)\s*(\[[^\]]*\]|[^;\n]*)''')
CLASS_CALL=re.compile(r'classList\.\w+\(([^)]*)\)|classMap\(\{([^}]*)\}')
STRINGS=re.compile(STR)
def text(m): return ''.join(g for g in m.groups() if g)
def class_names(s):
    out=set()
    for m in CLASS_ATTR.finditer(s):
        for q in STRINGS.finditer(m.group(1)): out.update(re.findall(NAME,text(q)))
    for m in CLASS_CALL.finditer(s):  # classList.add("a", "b"), classMap({ a: ..., "b-c": ... })
        args=m.group(1) if m.group(1) is not None else m.group(2)
        for q in STRINGS.finditer(args): out.update(re.findall(NAME,text(q)))
        if m.group(2) is not None: out.update(re.findall(r'(?:^|[,{\s])('+NAME+r')\s*:',args))
    for m in STRINGS.finditer(s):  # ".a > .b" in selector strings (querySelector, matches, closest)
        out.update(re.findall(r'(?<![\w/.:-])\.('+NAME+')',text(m)))
    return out
for d,_,fs in os.walk(ff):
    if '.git' in d: continue
    for f in fs:
        try: s=open(os.path.join(d,f),encoding='utf-8',errors='ignore').read()
        except: continue
        w=re.findall(r'--[\w-]+|[A-Za-z_][\w-]*',s)
        words.update(w)
        # CustomizableUI.sys.mjs also names removed widgets, to drop them from saved toolbars
        if not f.endswith('.css') and f!='CustomizableUI.sys.mjs': markup.update(w)
        if KIND and not f.endswith('.css'): classes.update(class_names(s))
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
    toks=set(); cls=set()
    if MARKUP:  # a custom property CCSS sets for Firefox that Firefox no longer reads
        toks.update(n for n in re.findall(r'(--[\w-]+)\s*:',t) if n not in words and n not in read)
    for blk in re.findall(r'([^{}]+)\{',t):
        if ':' in blk and ';' in blk: blk=blk.split(';')[-1]
        toks.update(m for m in re.findall(r'#([A-Za-z_][\w-]*)',blk) if not re.fullmatch(r'[0-9a-fA-F]{3,8}',m))
        cls.update(re.findall(r'(?<![\w-])\.([A-Za-z_][\w-]*)',blk))
    if KIND:
        odd=sorted(x for x in cls if x in markup and x not in classes)
        if odd: print(os.path.relpath(p,ccss).replace(os.sep,"/")+':', ' '.join('.'+x for x in odd))
        continue
    toks.update(cls)
    toks.update(v for v in re.findall(r'var\((--[\w-]+)',t))
    defined=set(re.findall(r'(--[\w-]+)\s*:',t))
    missing=sorted(x for x in toks if (x not in defined or (MARKUP and x not in read and x not in words)) and (x not in words or (MARKUP and not x.startswith('--') and x not in markup)))
    if missing: print(os.path.relpath(p,ccss).replace(os.sep,"/")+':', ' '.join(missing))
