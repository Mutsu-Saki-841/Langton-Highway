"""Integrate the simple paths in bends.cpp. All identities are over Q.
Leg coordinates in u and v have speed 1. Every row represents a simplex
of side a=m/(4R). Time at its vertices is l*a for odd l >= 1.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import comb,factorial
from pathlib import Path
import argparse
import flight
from flight import need,add,value

ROOT=Path(__file__).resolve().parent
@lru_cache(None)
def simplex(knots):
    # Inverse Laplace transform w.r.t. a of product (s+l)^-1.
    if knots[0]==knots[-1]:
        n=len(knots)-1
        return {(knots[0],n):F(1,factorial(n))}
    ans=Counter()
    for v,sign in ((knots[:-1],1),(knots[1:],-1)):
        for t,w in simplex(v).items():add(ans,t,sign*w/(knots[-1]-knots[0]))
    return dict(ans)

def inventory(path,transverse=False):
    vals=[Counter(),Counter()]
    size=[0,0]
    d=0;visited=set()
    for line in path.read_text(encoding='ascii').splitlines():
        k,*q=line.split()
        y=list(map(int,q))
        need(y[0]==d)
        if k=='end':
            need(y[1]==sum(size))
            yield d,vals,size
            vals=[Counter(),Counter()];size=[0,0];visited.clear()
            d+=1
        else:
            need(k=='B')
            _,flag,n,w,*b=y
            need(flag in (0,1) and len(b)==sum(b)==d+1 and min(b)>=0 and n>=1 and n*(2 if transverse and flag else 5)**d<=w<=n*7**d)
            need((flag,tuple(b)) not in visited)
            visited.add((flag,tuple(b)))
            size[flag]+=n
            knots=tuple(2*i+1 for i,r in enumerate(b) for _ in range(r))
            for key,t in simplex(knots).items():add(vals[flag],key,t*w/2**d)
    need(not visited and d>=5)

def mass(tab,d,beta,j=0):
    # Integral exp(-beta*T)*(9T/2)^j/j! = (9/2)^j/j! * (-d/dbeta)^j.
    beta=F(beta)
    for (l,i),w in tab.items():
        need(0<=i<=d)
        for h in range(j+1):
            q=j-h
            if q and d==i:continue
            prod=comb(d-i+q-1,q) if q else 1
            yield (l*beta,i+h),w*F(9,2)**j*beta**(i-d-q)*prod*l**h/factorial(h)

def total(agg,tab,d):
    for k,w in mass(tab,d,F(13,2)):add(agg,k,w)
    for j in range(max(0,5-d)):
        for k,w in mass(tab,d,11,j):add(agg,k,-w)

def exact(path,K):
    p=list(inventory(path))
    L=len(p)-1;need(K>=L)
    agg=[Counter(),Counter()]
    checks=[Counter() for _ in p]
    for d,f,_ in flight.coefficients(K,straight=0):
        # The velocity-transport recurrence independently checks the entire
        # three-direction component, without a polygon arrangement.
        turn={t:w*11**d for t,w in f.items()}
        total(agg[0],turn,d)
        if d<=L:
            i,vals,size=p[d]
            need(i==d and dict(vals[0])==turn,d,'three-direction integral')
            for j in range(L+1-d):
                for (l,h),w in mass(vals[0],d,11,j):
                    add(checks[d+j],(int(l/11),h),w/11**h)
            total(agg[1],vals[1],d)
            print('turns',d,'simplices',*size,'four-way terms',len(vals[1]),'cum. increment',float(value(agg[1],F(1,4))[0]))
    for n,q,_ in flight.coefficients(L):
        need(dict(checks[n])==dict(q),n,'Poisson resummation')
    print('three-way turn cutoff',K,'four-way turn cutoff',L)
    print('transport and degree checks OK')
    return agg

def probabilities(agg,ratios,save=None):
    terms=Counter()
    for line in (ROOT/'rates.txt').read_text(encoding='ascii').splitlines():
        d,a,r,b=line.split()
        if int(d)<5:add(terms,(F(a),int(r)),F(b))
    for tab in agg:
        for key,w in tab.items():add(terms,key,w)
    if save:
        save.write_bytes(''.join(f'{l} {i} {w}\n' for (l,i),w in sorted(terms.items())).encode('ascii'))
    for t in ratios:
        x=F(t)/4;need(x>=0)
        lo,hi=value(terms,x)
        v=[value(g,x)[0] for g in agg]
        need(0<=lo<=hi and hi<=1+F(1,10**25))
        print('m/R',t,'three',float(v[0]),'four',float(v[1]),'lower (floor to 12 digits)',int(lo*10**12))
    print('OK')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--table',type=Path,default=ROOT/'bends.txt')
    p.add_argument('--turns',type=int,default=24)
    p.add_argument('--save',type=Path)
    p.add_argument('ratios',nargs='*')
    a=p.parse_args()
    probabilities(exact(a.table,a.turns),a.ratios or ['1/10','1/2','1','2','4'],a.save)
