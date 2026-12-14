"""Twenty-one translated three-site seeds with a 116-letter return."""
from pathlib import Path
from collections import Counter
from functools import cache
from math import gcd
from fractions import Fraction
import argparse,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from ribbons import Certificate,check,reconstruct,step,replay,profile
FILE=HERE/'compact.txt'
SCORES=HERE/'compact-scores.txt'
GAPS=HERE/'gaps.txt'

def lines(file):
    return [tuple(map(int,z.split())) for z in file.read_bytes().splitlines()]

@cache
def bank():
    roots=[]
    for e,b,*p in lines(FILE):
        check(len(p)==6 and b>35000)
        sites=tuple(zip(p[::2],p[1::2]))
        roots.append(Certificate(e,9977,b,e-14008,e-2988,100,1,sites))
    check(len(roots)==21)
    return roots

@cache
def scores():return lines(SCORES)


def probe(i):
    a=bank()[i]
    data=reconstruct(a)
    w,p,d,h,drift,first=replay(a.sites,a.E)
    v,ls=profile(w)
    check(ls[0]==(a.s,a.t) and h==99)
    lengths=tuple(b-u for u,b in ls[1:])
    check(all(v[r]==data[r-5]for r in range(5,105)))
    tab=tuple(data[:100])+lengths
    check(all(a.E+r-a.L-1-sum(max(0,b+1-r)for b in lengths)==data[r-5] for r in range(105,201)))
    return tab


def price(i,r,tab=None):
    data=scores()[i]if tab is None else tab
    if r<=104:return data[r-5]
    a=bank()[i]
    return a.E-max(0,a.L+1-r)-sum(max(0,t+1-r)for t in data[100:])


def witness(r,n):
    if not 5<=r<=1412:return None
    for i,a in enumerate(bank()):
        q,t=divmod(n-price(i,r),step(r))
        if q>=0 and t==0:
            return dict(r=r,n=n,sites=list(a.moved(q)),mass=3,entry=a.E+220*q,phase=99,
                        method='compact',row=i,copies=q)
    return None


def reductions(r,n,p):
    """Classes of k modulo 29 hit on this parent n+p*k."""
    check(46<=r<=1412 and gcd(116,p)==4)
    classes=set()
    for i,a in enumerate(bank()):
        b=price(i,r)
        check(b<n)
        if (b-n)%4==0:
            k=(b-n)//4*pow(p//4,-1,29)%29
            check((n+p*k-b)%116==0)
            classes.add(k)
    return frozenset(classes)


def verify(write=False):
    tab=tuple(probe(i)for i in range(len(bank())))
    if write:SCORES.write_bytes(''.join(' '.join(map(str,v))+'\n' for v in tab).encode('ascii'))
    check(list(tab)==scores())
    print('roots',len(tab),'entry sum',sum(a.E for a in bank()),'min W length',min(a.L for a in bank()))
    hist=Counter()
    left=[];first=[];rho=Fraction()
    for r,n,p in lines(GAPS):
        ks=reductions(r,n,p)
        check(ks=={j for j in range(29)if witness(r,n+p*j)is not None})
        hist[len(ks)]+=1
        if 0 in ks:first.append((n,r))
        for j in range(29):
            if j not in ks:left.append((n+p*j,r,29*p))
        rho+=Fraction(29-len(ks),29*p)
    print('covered k classes',sorted(hist.items()),'gains at k=0',len(first),'first',sorted(first)[:3])
    print('remaining',len(left),'first',min(left),'density',rho)
    for r,n in [(297,381637),(798,382639)]:
        v=witness(r,n)
        e=v['entry']
        w,_,_,h,_,first=replay(v['sites'],e)
        s,ls=profile(w)
        check(h==99 and all(complex(*x)in first for x in v['sites']))
        check(e-sum(max(0,h-l+1-r)for l,h in ls)==n)
        print('replay',v)
    print('PASS')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    verify(p.parse_args().write)
