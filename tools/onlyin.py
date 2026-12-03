# usage: onlyin.py <checks.txt> <baseline checks.txt>
# Prints the lines of a check.sh output that the baseline output does not have,
# under their section headers. check-step.sh uses it to show what a ledger pref adds
# on top of the release comparison (pref/<name>/only-*.txt).
import sys
def load(p):
    sec='';out=[]
    for l in open(p,encoding='utf-8',errors='ignore'):
        l=l.rstrip('\n')
        if l.startswith('## '): sec=l; continue
        out.append((sec,l))
    return out
base=set(load(sys.argv[2])); last=None
for sec,l in load(sys.argv[1]):
    if (sec,l) in base or not l.strip(): continue
    if sec!=last: print(sec); last=sec
    print(l)
