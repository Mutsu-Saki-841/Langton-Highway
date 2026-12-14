"""Exact inverse within the 530 strip families, excluding all grid seeds."""
from __future__ import annotations

from functools import lru_cache
import argparse
import gzip
import json

from ledger import RATES, SRC, require, strips


@lru_cache(maxsize=1)
def cached():
    rows=strips()
    values=[tuple(map(int,line.split())) for line in
            gzip.decompress((SRC/'ribbon-scores.txt.gz').read_bytes()).splitlines()]
    require(len(rows)==len(values)==530 and all(len(y)==197 for y in values))
    return tuple(zip(rows,values))


def solve(r,n):
    """Return the lexicographically first (E, row, copies) minimizing E."""
    require(r>=5 and n>=0)
    best=None
    for i,(a,y) in enumerate(cached()):
        if r<135:
            d=RATES[min(20,r-5)]
            k,rem=divmod(n-y[r-5],d)
            if rem or k<0:
                continue
        else:
            # The largest SECOND extra match over all rows has length 134.
            # Restore the one possible long fixed match before inverting.
            target=n+max(0,y[-1]-r+1)
            A=a.E-a.length-1
            if 26*target-55*r<=26*a.E-55*(a.length+1):
                k,rem=divmod(target-a.E,220)
            else:
                k,rem=divmod(target-r-A,116)
            if rem or k<0:
                continue
            require(target==min(a.E+220*k,A+r+116*k))
        p=(a.E+220*k,i,k)
        if best is None or p<best:
            best=p
    return best


def long_min(r,n,rows):
    require(n>=50000 and r>=200)
    H=26*n-55*r
    B=max(x.plane for x in rows if (x.a.E-n)%220==0)
    if H<=B:
        return n
    candidates=[]
    for x in rows:
        C=max(0,x.longest-r+1)
        Z=x.plane-55*C
        if (x.offset-C+r-n)%116==0 and Z<=H:
            candidates.append(Z)
    slack=H-max(candidates)
    require(slack>0 and slack%29==0)
    return n+slack//29


def geometry(rows,step,T):
    R=[max(abs(z) for p in x.a.sites for z in p) for x in rows]
    require(min(x.a.E-110*z for x,z in zip(rows,R))==6166)
    require(min(x.offset-58*z for x,z in zip(rows,R))==9012)
    size=[(220*x.base[r-5]-step[r]*x.a.E,2*x.base[r-5]-step[r]*z)
          for r in range(5,26) for x,z in zip(rows,R)]
    require((min(a for a,b in size),min(b for a,b in size))==(30689,354))
    print('Strip minimum slacks 220n-dE, 2n-dR, E-110R:',30689,354,6166)
    sat=[max(x.plane for x in rows if x.a.E%220==j) for j in range(220)]
    require((min(sat),max(sat))==(540915,904609))
    require(min(x.plane for x in rows)==270846)
    require(min(x.a.length for x in rows)>max(x.longest for x in rows))
    require(min(sat)+54==540969)
    require(26*50185-55*13888==540970 and sat[50185%220]==540915)
    require(long_min(13888,50185,rows)>50185)
    require(long_min(13889,50185,rows)==50185)
    print('Sharp common saturation cutoff 26n-55r <=',min(sat)+54)
    print('Next level: E_min(13888,50185) =',long_min(13888,50185,rows),
          'and E_min(13889,50185) =',long_min(13889,50185,rows))
    tests=set(range(200,17889,139))
    tests.update((200,201,3146,3147,3244,3245,13888,13889,17887,17888,10**60))
    for r in tests:
        for n in (50000,50185,10**60+7):
            best=solve(r,n)
            require(best is not None and best[0]==long_min(r,n,rows),('minimum E',r,n,best))
            E,i,k=best
            require(rows[i].value(r,k,step)==n and E==rows[i].a.E+220*k)
            require(E<=n or 29*E<=55*(n-r)-270846)
    for r in set(range(5,17889,317))|{5,6,24,25,134,135,200,201,3146,3147,17887,17888}:
        n=T[r]
        require(solve(r,n-1) is None,('smaller threshold',r,n))
        choice=solve(r,n)
        require(choice is not None,('threshold hole',r,n))
        E,i,k=choice
        require(E==rows[i].a.E+220*k and rows[i].value(r,k,step)==n)
    print('Independent inversion probes including integers of size 10^60: PASS')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('r',type=int)
    parser.add_argument('n',type=int)
    a=parser.parse_args()
    if a.r<5 or a.n<0:
        parser.error('expected r>=5, n>=0')
    x=solve(a.r,a.n)
    if x is None:
        print('No solution in the 530 strip families. The finite grid is a separate bank.')
    else:
        E,i,k=x
        print(json.dumps(dict(r=a.r,n=a.n,E=E,row=i,copies=k,sites=cached()[i][0].seed(k))))


if __name__=='__main__':
    main()
