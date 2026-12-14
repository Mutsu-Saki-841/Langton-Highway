"""Three-site witnesses from a late contact on transverse line -96 or -98.

Python 3.10+, standard library. Uses alt/alt_query.py for the uniform
proof format, the pricing formula and its inversion.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'alt'))
from alt_query import check,decode,expand


def rows(path):
    return tuple(tuple(map(int,t.split())) for t in path.read_bytes().splitlines())


@lru_cache(maxsize=1)
def bank():
    return tuple(map(decode,rows(HERE/'roots.txt')))


@lru_cache(maxsize=1)
def closed():
    return frozenset(rows(HERE/'closed.txt'))


def witness(r,n):
    """One solution from these rows, or None, including for r < 46."""
    check(type(r) is int and r>=1 and type(n) is int and n>=0,'expected positive r, nonnegative n')
    if r<46:
        return None
    for i,v in enumerate(bank()):
        q=v.invert(r,n)
        if q is None:
            continue
        row=expand(v.row,q)
        check(v.cost(r,q)==n,'price')
        return dict(r=r,n=n,mass=3,sites=list(zip(row[:6:2],row[1:6:2],strict=True)),
                    phase=row[10],entry=row[6],radius=max(map(abs,row[:6])),
                    root=i,q=q,proof=v.row,certificate=row)
    return None


def contacts(w,words):
    """Independent replay for the ordering and the transverse lines."""
    sites=list(map(complex,w[:6:2],w[1:6:2]))
    ink=set(sites)
    unseen=ink.copy()
    first=[]
    z=0j
    d=1j
    readings=bytearray()
    path=[]
    for t in range(w[6]):
        if z in unseen:
            unseen.remove(z)
            first.append((z,t))
        path.append((z,d))
        b=z in ink
        readings.append(b)
        d*=1j if b else -1j
        ink.symmetric_difference_update((z,))
        z+=d
    check([s for s,t in first]==sites,'order of contacts')
    check(first[0][1]==w[13] and first[1][1]<w[16] and first[2][1]==w[17],'first contacts')
    k=w[4]-w[5]
    check(k in (-96,-98),'third site line')
    W=readings[9977:10081]
    for j,m in enumerate((-25,k+5,k-11)):
        t=w[12+4*j]
        u=readings.find(W,t,t+208)
        check(u>=t,'phase zero')
        z,d=path[u]
        check(z.real-z.imag==m and d==(-1 if j!=1 else 1),'standard lines')
    for t,p in zip(w[24::4],w[27::4],strict=True):
        word=readings[t:t+p]
        old=words.setdefault(p,word)
        check(word in old+old,'inconsistent rotations')
    return k


def verify(executable):
    raw=rows(HERE/'roots.txt')
    cases=[expand(v.row,q) for v in bank() for q in (0,1)]
    data=''.join(' '.join(map(str,w))+'\n' for w in cases).encode('ascii')
    p=subprocess.run([str(Path(executable).resolve())],input=data,capture_output=True)
    check(p.returncode==0,p.stderr.decode(errors='replace'))
    for j,(w,line) in enumerate(zip(cases,p.stdout.splitlines(),strict=True)):
        i,q=divmod(j,2)
        y=tuple(map(int,line.split()))
        check(y[:3]==(j,w[6],w[10]),'index, entry or phase')
        v=decode(w+y[3:])
        if not q:
            check(w+y[3:]==raw[i],'base metadata')
        check(w[7]==0 and w[9] in (24,72),'cut')
        one=w[9]==24
        check(w[15::4]==((104,104,104,1780) if one else (104,104,104,1780,2324)),
              'period order')
        check(v.full==(1780 if one else 7664) and v.delay==(3652 if one else 13280),
              'entry increment')
        check(v.X==tuple(t+q*v.cycle for t in bank()[i].X),'marked lengths')
        for r in (46,66,1412):
            check(v.cost(r)==bank()[i].cost(r,q),'price after expansion')
    print('physical replay passed',len(cases),'rows')
    words={}
    print('third site lines',dict(Counter(contacts(v.row,words) for v in bank())))
    print('cut heights',dict(Counter(v.row[9] for v in bank())))
    goals=rows(HERE.parent.parent/'triple'/'gaps.txt')
    result=set()
    for r,a,p in goals:
        for v in bank():
            check(46<=r<=1412 and v.cost(r)<=a and p%v.step(r)==0,'no delay')
            check(v.step(r)==(1780 if v.row[9]==24 else 7626 if r==46 else 7664),
                  'uniform increment')
        t=witness(r,a)
        if t is None:
            continue
        i=t['root']
        q=t['q']
        v=bank()[i]
        b=v.step(r)
        check(v.cost(r,q+p//b)==a+p,'stride')
        print(r,a,p,i,q,p//b)
        result.add((r,a,p))
    prior=set(rows(HERE.parent/'late'/'closed.txt'))
    check(len(goals)==297 and len(result)==20 and result==closed(),'closed progressions')
    check(len(prior)==15 and not prior&result,'overlap')
    print('closed',len(result),'remaining after late and west',len(goals)-len(prior|result))
    print('PASS')


if __name__=='__main__':
    import argparse
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',metavar='EXE',help='replay with alt/verify.cpp')
    parser.add_argument('r',type=int,nargs='?')
    parser.add_argument('n',type=int,nargs='?')
    opts=parser.parse_args()
    if opts.check:
        verify(opts.check)
    else:
        print(json.dumps(witness(opts.r,opts.n),separators=(',',':')))
