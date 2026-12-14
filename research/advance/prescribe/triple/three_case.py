"""Three-site coverage above the small rectangle, including the exceptional progressions."""
from pathlib import Path
from collections import Counter
from math import gcd
from fractions import Fraction
from itertools import combinations
from functools import lru_cache
from itertools import chain
import argparse, gzip,sys
import fronts
import positive
HERE=Path(__file__).resolve().parent
CASCADE=HERE.parent/'cascade-cross'
sys.path.insert(0,str(CASCADE))
import cascade_query as double
from fronts import check
GAPS=HERE/'gaps.txt'
FIRST=119166


def witness(r,n):
    """Return a witness covered by these certificates, or None."""
    if r>=201 and n<FIRST:return positive.witness(r,n)
    if r<201:
        a=fronts.basepoint(r,n)
        if a is None:
            v=positive.witness(r,n)
            if v is not None:return v
    v=fronts.witness(r,n)
    if v is not None:return v
    if r>=201:
        v=positive.witness(r,n)
        if v is not None:return v
    if 46<=r<=1412:
        v=double.witness(r,n)
        if v is not None:
            return dict(r=r,n=n,sites=v['sites'],mass=3,entry=v['entry'],phase=v['phase'],
                        method='double',row=v['root'],copies=v['q'])
    return None


@lru_cache(maxsize=1)
def open_progressions():
    by_r={};by_n={}
    for r,n,p in fronts.rows(GAPS):
        by_r.setdefault(r,[]).append((n,p))
        by_n.setdefault(p,{}).setdefault(n%p,[]).append((r,n))
    return by_r,by_n


def uncertain(r,n):
    return any(n>=a and (n-a)%p==0 for a,p in open_progressions()[0].get(r,()))


def windows(n):
    return sorted(r for p,d in open_progressions()[1].items()
                  for r,a in d.get(n%p,()) if n>=a)


def summarize(write=False):
    dct=positive.directory()[1]
    def static(r,n):return n in dct[min(r,201)]
    seen=Counter()
    classes=[]
    for r in range(11,201):
        step=fronts.step(r)
        row=fronts.PAIR.iter_unpack(fronts.slab()[r])
        for j,(a,i)in enumerate(row):
            if a==fronts.INF:
                classes.append((r,j))
                b=j+((FIRST-1-j)//step)*step
            else:
                check(a%step==j)
                b=a-step
            for n in range(b,fronts.lower(r)-1,-step):
                if static(r,n):seen['short stationary']+=1
                else:
                    check(46<=r<=200 and double.locate(r,n)is not None,'short',r,n)
                    seen['short double']+=1
    for n in range(50000,FIRST):
        check(static(201,n),'high',n)
        seen['all r from 201']+=1
    for r in range(201,1413):
        classes.extend((r,k)for k in fronts.bank.conditions(r)[1])
    check(len(classes)==313)
    # The proof of these lists, including the absence of entire missing
    # residues above 1412, is checked separately in wave-cross/.
    with gzip.open(fronts.WAVES/'holes.txt.gz','rb')as f:
        for v in f:
            r,n=map(int,v.split())
            if static(r,n):seen['long stationary']+=1
            else:
                check(r<=1412 and double.locate(r,n)is not None,'nonempty class',r,n)
                seen['long double']+=1
    seeds,extra=fronts.extras()
    check(set(extra)<=set(classes))
    holes=[]
    check(min(p.X[-1]for p in double.bank())>=1412)
    for r,t in classes:
        d=double.RATES[min(r,66)]
        g=gcd(1780,d);m=d//g;period=1780*m
        check(46<=r<=1412 and d==(7626 if r==46 else 7664))
        # Each compatible class of the longer wave supplies one progression.
        table=double._classes(r)
        for u in range(t%g,d,g):
            seen['CRT classes']+=1
            a=t+1780*((u-t)//g*pow(1780//g,-1,m)%m)
            check(0<=a<period and a%1780==t and a%d==u)
            while a<FIRST:a+=period
            limits=[]
            if (r,t)in extra:limits.append(extra[r,t][0])
            if table[u]is not None:limits.append(table[u][0])
            if limits:
                while a<min(limits):
                    check(static(r,a),'below both starts',r,a)
                    seen['early CRT']+=1
                    a+=period
            else:
                while static(r,a):
                    seen['early in open classes']+=1
                    a+=period
                holes.append((r,a,period))
    holes.sort()
    print('checked',dict(seen))
    print('absent primary classes',len(classes),'additional single classes',len(extra))
    print('remaining',len(holes),'widths',len(set(r for r,n,p in holes)),
          'period counts',sorted(Counter(p for r,n,p in holes).items()))
    print('first not covered',min((n,r)for r,n,p in holes))
    out=''.join(f'{r} {n} {p}\n'for r,n,p in holes).encode()
    if write:GAPS.write_bytes(out)
    check(GAPS.read_bytes().replace(b'\r\n',b'\n')==out)
    for r,a,p in holes:
        check(uncertain(r,a) and not uncertain(r,a-p) and r in windows(a+p*10**22))
        check(a>267793)
    for (_,a,p),(_,b,q) in combinations(holes,2):
        check((a-b)%gcd(p,q)!=0,'overlapping target classes',a,p,b,q)
    rho=sum(Fraction(1,p)for r,a,p in holes)
    check(rho==Fraction(1128667,13004160240))
    print('pairwise disjoint on n, density',rho)
    print('PASS')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    summarize(p.parse_args().write)
