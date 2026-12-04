# usage: pinned_tabs_container.py <CCSS current/>
# Fx141 moved horizontal pinned tabs into #pinned-tabs-container, a sibling of
# #tabbrowser-arrowscrollbox. Rewrites "> #tabbrowser-arrowscrollbox > .tabbrowser-tab"
# and "> #tabbrowser-arrowscrollbox .tabbrowser-tab" (and the same followed by more
# compounds) to ":is(#tabbrowser-arrowscrollbox, #pinned-tabs-container)" so that the
# rules match pinned tabs again (upstream issue #771). Lines that also test
# [haspinnedtabs]/[positionpinnedtabs] are left alone: those attributes are gone in
# Fx141 and the rules only applied to unpinned tabs anyway.
import os,re,sys
PAT=re.compile(r'#tabbrowser-arrowscrollbox(?=( >)? \.tabbrowser-tab)')
n=0
for d,_,fs in os.walk(sys.argv[1]):
    for f in fs:
        if not f.endswith('.css'): continue
        p=os.path.join(d,f); L=open(p,encoding='utf-8').read().split('\n'); c=0
        for i,l in enumerate(L):
            if 'pinnedtabs' in l or ':is(#tabbrowser-arrowscrollbox' in l: continue
            new=PAT.sub(':is(#tabbrowser-arrowscrollbox, #pinned-tabs-container)',l)
            if new!=l: L[i]=new; c+=1
        if c: open(p,'w',encoding='utf-8').write('\n'.join(L)); print(c,os.path.relpath(p,sys.argv[1]).replace(os.sep,"/")); n+=c
print('total',n)
