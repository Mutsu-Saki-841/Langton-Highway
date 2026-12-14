"""Three-site witnesses with late activation on the fourth standard crossing.

Python 3.10+, standard library. Uses the neighbouring alt/alt_query.py.
"""
from functools import lru_cache
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'alt'))
from alt_query import check,decode,expand


def rows(file):
    return tuple(tuple(map(int,s.split())) for s in file.read_bytes().splitlines())


@lru_cache(maxsize=1)
def bank():
    return tuple(map(decode,rows(HERE/'roots.txt')))


@lru_cache(maxsize=1)
def closed():
    return frozenset(rows(HERE/'closed.txt'))


def witness(r,n):
    """A certified seed, or None if r < 46 or if no seed in this list works."""
    check(type(r) is int and r>=1 and type(n) is int and n>=0,'r or n')
    if r<46:
        return None
    for i,v in enumerate(bank()):
        q=v.invert(r,n)
        if q is None:
            continue
        row=expand(v.row,q)
        check(v.cost(r,q)==n,'inverted value')
        return dict(r=r,n=n,mass=3,sites=list(zip(row[:6:2],row[1:6:2],strict=True)),
                    phase=row[10],entry=row[6],radius=max(map(abs,row[:6])),
                    root=i,q=q,proof=v.row,certificate=row)
    return None


def contacts(row):
    """First-contact order and transverse positions in an independent replay."""
    seeds=[complex(x,y) for x,y in zip(row[:6:2],row[1:6:2],strict=True)]
    ink=set(seeds)
    unseen=ink.copy()
    first=[]
    z=0j
    d=1j
    path=[]
    bits=bytearray()
    for t in range(row[6]+104):
        if z in unseen:
            first.append((z,t))
            unseen.remove(z)
        path.append((z,d))
        b=z in ink
        bits.append(b)
        d*=1j if b else -1j
        ink.symmetric_difference_update((z,))
        z+=d
    check([x for x,t in first]==seeds,'site order')
    check(first[0][1]==row[13] and first[1][1]==row[13]+4739,'high pair')
    check(row[25]<=first[2][1]<row[28],'late site')
    W=bits[-104:]  # phase zero here, already verified by verify.cpp
    for j,c in enumerate((-25,23,35,-9)):
        a=row[12+4*j]
        start=bits.find(W,a,a+208)
        check(start>=a,'phase zero')
        x,d=path[start]
        check(x.real-x.imag==c and d==(-1 if j%2==0 else 1),'passage',j)
    return first[2][1]-row[25]


def verify(executable):
    raw=rows(HERE/'roots.txt')
    records=[]
    for v in bank():
        for q in (0,1):
            records.append(expand(v.row,q))
    data=''.join(' '.join(map(str,s))+'\n' for s in records).encode('ascii')
    p=subprocess.run([str(Path(executable).resolve())],input=data,capture_output=True)
    check(p.returncode==0,p.stderr.decode(errors='replace'))
    check(len(p.stdout.splitlines())==len(records),'verification output')
    for j,s in enumerate(p.stdout.splitlines()):
        i,q=divmod(j,2)
        w=records[j]
        out=tuple(map(int,s.split()))
        check(out[:3]==(j,w[6],w[10]),'index, entry or phase')
        t=decode(w+out[3:])
        if not q:
            check(w+out[3:]==raw[i],'base prices')
        v=bank()[i]
        check(t.X==tuple(x+624*q for x in v.X) and t.fixed==v.fixed,'all lengths')
        check(w[7]==0 and w[9:12]==(24,0,5) and w[15::4]==(104,104,104,104,1780),
              'crossing data')
        check(t.full==1780 and t.delay==4276 and not t.extra,'uniform price step')
    print('physical replay passed',len(records),'rows')
    print('low activation delays',[contacts(v.row) for v in bank()])
    goals=rows(HERE.parent.parent/'triple'/'gaps.txt')
    found=set()
    for r,a,p in goals:
        check(46<=r<=1412 and p%1780==0,'parent')
        for v in bank():
            check(v.cost(r,1)-v.cost(r)==1780 and v.cost(r)<=a,'no finite correction')
        hit=witness(r,a)
        if hit is None:
            continue
        i=hit['root']
        q=hit['q']
        check(bank()[i].cost(r,q+p//1780)==a+p,'parent stride')
        found.add((r,a,p))
        print(r,a,p,i,q,p//1780)
    check(len(goals)==297 and len(found)==15 and found==closed(),'closed classes')
    print('closed',len(found),'remaining',len(goals)-len(found))
    print('PASS')


if __name__=='__main__':
    import argparse
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',metavar='EXE',help='replay with the C++17 checker in alt/')
    parser.add_argument('r',type=int,nargs='?')
    parser.add_argument('n',type=int,nargs='?')
    opts=parser.parse_args()
    if opts.check:
        verify(opts.check)
    else:
        print(json.dumps(witness(opts.r,opts.n),separators=(',',':')))
