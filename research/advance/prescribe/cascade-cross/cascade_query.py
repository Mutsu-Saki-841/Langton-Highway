"""Exact queries in the selected 5,701-root bank for two successive waves.

Requires only bank.txt.gz and Python 3.10+ with the standard library.
A missing result means no witness in this bank.
"""
from bisect import bisect_left
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple
import gzip

HERE=Path(__file__).resolve().parent
BANK=HERE/'bank.txt.gz'
DIRECTION=((-1,-1),(-1,1),(1,1),(1,-1))
RATES=(0,0,0,0,0,
       159,729,1516,2439,3266,3974,4552,5061,5510,5866,6141,6347,6504,6643,6755,
       6855,6943,7009,7075,7137,7193,7246,7296,7338,7373,7404,7430,7455,7480,7505,
       7529,7543,7557,7570,7583,7596,7603,7609,7614,7619,7624,7626,7628,7630,7632,
       7634,7636,7638,7640,7642,7644,7646,7648,7650,7652,7654,7656,7658,7660,7662,
       7663,7664)


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def expand(row,q):
    """Translate precisely the high seeds and return a full strict certificate."""
    require(type(q) is int and q>=0,'q must be a nonnegative integer')
    E,angle,c,m=row[6:10]
    a,b=DIRECTION[angle]
    out=[]
    for x,y in zip(row[:6:2],row[1:6:2],strict=True):
        if a*x+b*y>=c+72:
            x+=36*a*q
            y+=36*b*q
        out.extend((x,y))
    out.extend((E+q*(7664+1872*(m-2)),angle,c,m))
    delay=0
    for s,t,p in zip(row[10::3],row[11::3],row[12::3],strict=True):
        out.append(s+delay)
        delay+=p*q
        out.extend((t+delay,p))
    return tuple(out)


class Root(NamedTuple):
    source: int
    row: tuple[int,...]
    phase: int
    prices: tuple[int,...]
    X: tuple[int,...]            # descending moving lengths plus one
    fixed: tuple[int,...]        # other maximal finite lengths >= 66
    prefix: tuple[int,...]       # prefix sums, including 0
    constant: int                # E - sum(X)

    def loss(self,r):
        i=bisect_left(self.fixed,r)
        return self.prefix[-1]-self.prefix[i]-(len(self.fixed)-i)*(r-1)

    def cost(self,r,q=0):
        require(type(r) is int and r>0,'r must be a positive integer')
        require(type(q) is int and q>=0,'q must be a nonnegative integer')
        if r<=66:
            return 0 if r<5 else self.prices[r-5]+q*RATES[r]
        if r<=self.X[-1]+1872*q:
            return self.constant+len(self.X)*r-self.loss(r)+7664*q
        return (self.row[6]+(7664+1872*len(self.X))*q-self.loss(r)
                -sum(max(0,x+1872*q-r) for x in self.X))

    def invert(self,r,n):
        if r<5:
            return 0 if n==0 else None
        if r<=self.X[-1]:
            q,d=divmod(n-self.cost(r),RATES[min(r,66)])
            return q if q>=0 and not d else None
        c=self.row[6]-self.loss(r)
        b=7664+1872*len(self.X)
        for j in range(len(self.X)+1):
            q,d=divmod(n-c,b)
            if (q>=0 and not d and
                    (j==0 or self.X[j-1]+1872*q>=r) and
                    (j==len(self.X) or self.X[j]+1872*q<=r)):
                return q
            if j<len(self.X):
                c+=r-self.X[j]
                b-=1872
        return None


def decode(v):
    m=v[10]
    stop=11+3*m
    row=v[1:stop]
    phase=v[stop]
    prices=v[stop+1:stop+63]
    count=v[stop+63]
    fixed=v[stop+64:]
    require(len(fixed)==count and 0<=phase<104 and all(l>=66 for l in fixed)
            and tuple(sorted(fixed))==fixed,'invalid row')
    X=tuple(sorted((t-s+1 for s,t,p in zip(row[10::3],row[11::3],row[12::3],
                                          strict=True) if p==1872),reverse=True))
    require(len(X)==m-2 and X and X[-1]>=1412 and len(prices)==62,'invalid passes')
    root=Root(v[0],row,phase,prices,X,fixed,tuple(accumulate(fixed,initial=0)),row[6]-sum(X))
    require(root.constant+66*len(X)-root.loss(66)==prices[-1],'66-letter checksum')
    return root


@lru_cache(maxsize=1)
def bank():
    with gzip.open(BANK,'rb') as f:
        roots=tuple(decode(tuple(map(int,t.split()))) for t in f)
    require(len(roots)==5701 and all(a.source<b.source for a,b in zip(roots,roots[1:])),
            'unexpected bank')
    return roots


@lru_cache(maxsize=1)
def _affine_limit():
    return min(v.X[-1] for v in bank())


@lru_cache(maxsize=8)
def _classes(r):
    b=RATES[min(r,66)]
    result=[None]*b
    for i,v in enumerate(bank()):
        if r<=66:
            n=v.prices[r-5]
        else:
            n=v.constant+len(v.X)*r-v.loss(r)
        e=n%b
        if result[e] is None or n<result[e][0]:
            result[e]=(n,i)
    return result


def locate(r,n):
    require(type(r) is int and r>0,'r must be a positive integer')
    require(type(n) is int and n>=0,'n must be a nonnegative integer')
    if r<5:
        return (0,0) if n==0 else None
    if r<=_affine_limit():
        b=RATES[min(r,66)]
        candidate=_classes(r)[n%b]
        if candidate is None or n<candidate[0]:
            return None
        return candidate[1],(n-candidate[0])//b
    for i,v in enumerate(bank()):
        q=v.invert(r,n)
        if q is not None:
            return i,q
    return None


def witness(r,n):
    """One realized query, or None. root is the zero-based selected row index."""
    t=locate(r,n)
    if t is None:
        return None
    i,q=t
    p=bank()[i]
    require(p.cost(r,q)==n,'inversion')
    v=expand(p.row,q)
    sites=list(zip(v[:6:2],v[1:6:2],strict=True))
    return dict(r=r,n=n,sites=sites,phase=p.phase,entry=v[6],mass=3,
                radius=max(map(abs,v[:6])),root=i,q=q,source=p.source,
                certificate=v)


if __name__=='__main__':
    import argparse
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('r',type=int)
    parser.add_argument('n',type=int)
    args=parser.parse_args()
    print(json.dumps(witness(args.r,args.n),separators=(',',':')))
