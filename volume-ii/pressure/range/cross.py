"""Compare a scalar per-cut search with both compact searches.
Usage: python -B cross.py DIRECT PEAK BOTH
The first executable is direct.cpp, the other two are peak.cpp and
../extremes/both.cpp. For smoke tests use --small.
"""
import argparse, hashlib, re, subprocess, os
from pathlib import Path

def out(exe,*args):
    flags=(subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW) if os.name=='nt' else 0
    return subprocess.check_output([exe.resolve(),*map(str,args)],encoding='ascii',creationflags=flags).splitlines()

def run(ex,limit,q,mode):
    d,word=out(ex.direct,limit,q,mode)
    x=out(ex.peak,limit,1,0,1) if mode<0 else out(ex.both,limit,1,0,1,q,mode)
    f=re.search(r'nodes=(\d+) tips=(\d+) longest=(\d+) multiplicity=(\d+) unresolved=0$',x[-1])
    if not f or d!=' '.join(f.groups()) or x[0]!='word '+word:raise ValueError(d,word,x)
    print(limit,q,mode,d,hashlib.sha256(word.encode('ascii')).hexdigest(),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('direct','peak','both'):p.add_argument(k,type=Path)
    p.add_argument('--small',action='store_true')
    a=p.parse_args()
    print('M q mode nodes tips longest multiplicity sha256(first longest word)')
    for m in range(5,8 if a.small else 10):
        run(a,m,m,-1)
        for q in [m-4,m-3]:
            for k in range(3):run(a,m,q,k)
    if not a.small:
        for q,k in [(6,1),(7,1),(4,2),(6,2),(4,0)]:run(a,11,q,k)
    print('All counts, maxima, multiplicities and lexicographic witnesses agree.')
if __name__=='__main__':main()
