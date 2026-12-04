# usage: prefledger.py <old Firefox tree> <new Firefox tree> <ledger.tsv>
# Tracks the UI prefs that switch between an old and a new UI ("ledger" prefs), so
# that CCSS can follow a new UI while it is still off by default.
# ledger.tsv: one pref per line, "<pref>\t<note>" ('#' lines are comments).
# Prints
#  1. for every ledger pref: its release / Nightly default in both trees, how many
#     CSS blocks branch on it (on / off side) and how many UI files mention it, and the
#     phase this step puts it in:
#       nightly-on   new UI is the default on Nightly only: write additive rules now
#       release-flip the release default became true in this step: check, nothing new
#       release-on   already on everywhere
#       old-gone     no UI file mentions the pref any more: clean up old-UI rules
#       unresolved   no default could be read but UI files still mention it: check by hand
#       off          not on anywhere yet
#       absent       not in this version yet
#  2. candidates to add to the ledger: boolean prefs that turned true (release or
#     Nightly) in this step, and prefs newly used in CSS -moz-pref(), that UI files
#     mention. Decide by reading prefscope.py output; not every candidate is UI.
import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from prefdiff_parse import parse
from prefscope import blocks
from hiddencheck import strip_comments
UI=('browser/base/','browser/themes/','toolkit/themes/','browser/components/','toolkit/content/')
def load(tree):
    rel,ngt=parse(os.path.join(tree,'browser/app/profile/firefox.js'))
    # browser.urlbar.* prefs not in firefox.js take their default from UrlbarPrefs.sys.mjs
    up=os.path.join(tree,'browser/components/urlbar/UrlbarPrefs.sys.mjs')
    if os.path.exists(up):
        for k,v in re.findall(r'\[\s*"([\w.-]+)",\s*(true|false)\s*\]',open(up,encoding='utf-8').read()):
            rel.setdefault('browser.urlbar.'+k,v); ngt.setdefault('browser.urlbar.'+k,v)
    css={};text={}
    for d,_,fs in os.walk(tree):
        if re.search(r'/tests?(/|$)',d): continue
        for f in fs:
            if not f.endswith(('.css','.js','.mjs','.xhtml','.inc','.html')): continue
            p=os.path.join(d,f); r=os.path.relpath(p,tree).replace(os.sep,"/")
            if not r.startswith(UI): continue
            t=open(p,encoding='utf-8',errors='ignore').read(); text[r]=t
            if f.endswith('.css'): css[r]=strip_comments(t)
    mozpref=set()
    for t in css.values(): mozpref|=set(re.findall(r'-moz-pref\("([^"$]+)"\)',t))
    return rel,ngt,css,text,mozpref
def b(v):
    if v is None: return None
    v=v.split(',')[0].strip()
    return {'true':True,'false':False}.get(v,v)
def info(pref,T):
    rel,ngt,css,text,_=T
    on=off=0
    for t in css.values():
        if pref in t:
            for o,_ in blocks(t,pref):
                if o: on+=1
                else: off+=1
    return b(rel.get(pref)),b(ngt.get(pref)),on,off,sum(pref in t for t in text.values())
def main():
    A=load(sys.argv[1]); B=load(sys.argv[2])
    led=[l.rstrip('\n').split('\t') for l in open(sys.argv[3],encoding='utf-8') if l.strip() and not l.startswith('#')]
    print('## ledger prefs (release old->new, Nightly old->new, CSS on/off blocks, UI files)')
    names={x[0] for x in led}
    for row in led:
        p=row[0]; ra,na,_,_,fa=info(p,A); rb,nb,on,off,fb=info(p,B)
        if fa==0 and fb==0: ph='absent'
        elif fb==0: ph='old-gone'
        # no default could be read for either build (no firefox.js line, an unparsable #if,
        # a non-boolean value) while UI files still mention the pref: unknown, not gone
        # (review, 2026-12-04: it said old-gone, which the procedure takes as "remove old-UI
        # rules"), whether or not CSS branches on it (review, 2026-12-05: a CSS branch made it 'off')
        elif not isinstance(rb,bool) and not isinstance(nb,bool): ph='unresolved (no default read; check by hand)'
        elif rb is True and ra is not True: ph='release-flip'
        elif rb is True: ph='release-on' + (' (no off branch left in CSS)' if off==0 and on==0 else '')
        elif nb is True: ph='nightly-on'
        else: ph='off'
        print(f'  {p:45} rel {ra}->{rb}  ngt {na}->{nb}  css {on}/{off}  files {fa}->{fb}  => {ph}')
        if len(row)>1 and row[1]: print('     ',row[1])
    print('## candidates (not in the ledger)')
    cand=set()
    for k in set(B[0])|set(B[1]):
        for old,new in ((A[0].get(k),B[0].get(k)),(A[1].get(k),B[1].get(k))):
            if b(new) is True and b(old) is not True: cand.add(k)
    cand|=B[4]-A[4]
    for p in sorted(cand-names):
        rb,nb,on,off,fb=info(p,B)
        if fb==0: continue
        ra,na,_,_,_=info(p,A)
        print(f'  {p:45} rel {ra}->{rb}  ngt {na}->{nb}  css {on}/{off}  UI files {fb}')
if __name__=='__main__': main()
