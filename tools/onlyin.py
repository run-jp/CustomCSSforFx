# usage: onlyin.py <checks.txt> <baseline checks.txt>
# Prints the entries of a check.sh output that the baseline output does not have, under
# their section headers. check-step.sh uses it to show what a ledger pref adds on top of
# the release comparison (pref/<name>/only-{on,off,off-to-on}.txt).
# An entry is a line that starts in column 0 (the selector or variable) with the indented
# lines under it (what changed). An entry is left out only when the baseline has the same
# entry in the same section with the same lines under it; otherwise it is printed whole.
# Before 2026-12-05 lines were compared one by one, so when the release output had the
# same selector, only the extra indented lines were printed, and triage.py, which reads
# the column-0 lines, saw nothing (review: a position change only with the pref on).
import sys
def load(p):
    sec='';out=[];cur=None
    for l in open(p,encoding='utf-8',errors='ignore'):
        l=l.rstrip('\n')
        if l.startswith('## '): sec=l; cur=None; continue
        if not l.strip(): continue
        if l[0] in ' \t' and cur is not None: cur[2].append(l); continue
        cur=(sec,l,[]); out.append(cur)
    return [(s,h,tuple(d)) for s,h,d in out]
base=set(load(sys.argv[2])); last=None
for sec,head,det in load(sys.argv[1]):
    if (sec,head,det) in base: continue
    if sec!=last: print(sec); last=sec
    print(head)
    for l in det: print(l)
