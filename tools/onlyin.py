# usage: onlyin.py <checks.txt> <baseline checks.txt>
# Prints the entries of a check.sh output that the baseline output does not have, under
# their section headers. check-step.sh uses it to show what a ledger pref adds on top of
# the release comparison (pref/<name>/only-{on,off,off-to-on}.txt).
# An entry is an item line (the selector or variable, in column 0 or indented two spaces)
# with the lines indented three spaces or more under it (what changed). An entry is left out only when the baseline has the same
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
        # details are indented three spaces or more (as triage.py reads them); the items of
        # some sections are indented two spaces and stand on their own (review, 2026-12-05:
        # they were merged into one entry, so one new identifier printed the whole section)
        if (l.startswith('   ') or l[0]=='\t') and cur is not None: cur[2].append(l); continue
        cur=(sec,l,[]); out.append(cur)
    return [(s,h,tuple(d)) for s,h,d in out]
base=set(load(sys.argv[2])); last=None
for sec,head,det in load(sys.argv[1]):
    if (sec,head,det) in base: continue
    if sec!=last: print(sec); last=sec
    print(head)
    for l in det: print(l)
