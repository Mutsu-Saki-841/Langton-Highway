"""Exact masses for flights that use at most three of the four directions.

The square parameter is a=m/(4R); the polynomial variable s is 11a.
All terms are rational multiples of s^i z^j exp(b*s+c*z).
This script needs no stored simulations. The integer weights are the counts
of turns from monotone.py. Each event has 22 possible first contacts.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import factorial
from pathlib import Path
import argparse
from law import need
A=((9,7,5),(5,9,0),(7,0,9))

def add(tab,k,v):
    if not v:return
    tab[k]+=v
    if not tab[k]:del tab[k]

@lru_cache(None)
def primitive(d,r):
    # exp(r*x) times the indicated polynomial differentiates to x^d exp(r*x).
    if not r:return ((d+1,F(1,d+1)),)
    return tuple((d-h,F((-1)**h*factorial(d),factorial(d-h)*r**(h+1))) for h in range(d+1))

def project(tab,k,w,axis,end):
    # axis 0,1: integrate in s or z. end None keeps the variable;
    # end -1/0/1 sets the variable to -other / 0 / other.
    if end is None:
        add(tab,k,w);return
    b,c,i,j=k
    if not axis:add(tab,(0,c+b*end,0,j+i),w*end**i)
    else:add(tab,(b+c*end,0,i+j,0),w*end**j)

def integrate(out,src,move,lo,hi):
    # U: e^-s int e^x F(x,z) dx. V: e^z int e^-x F(s,x) dx.
    # D: e^-z int e^x F(s,x) dx.
    axis=int(move!=0);rate=-1 if move==1 else 1
    tmp=Counter()
    for (b,c,i,j),w in src.items():
        r=(c if axis else b)+rate
        for d,v in primitive(j if axis else i,r):
            key=(b,r,i,d) if axis else (r,c,d,j)
            project(tmp,key,w*v,axis,hi)
            project(tmp,key,-w*v,axis,lo)
    for (b,c,i,j),w in tmp.items():
        add(out,(b,c-rate,i,j) if axis else (b-rate,c,i,j),w)

def advance(v,mat=A):
    nxt={}
    for m,row in enumerate(mat):
        f={}
        for sign in (-1,1):
            z=f[sign]=Counter()
            for h,n in enumerate(row):
                if n:
                    for key,w in v[h,sign].items():add(z,key,n*w)
        for sign in (-1,1):
            out=nxt[m,sign]=Counter()
            if m==0:integrate(out,f[sign],m,sign,None)
            if m==1:
                if sign<0:integrate(out,f[-1],m,None,0)
                integrate(out,f[1],m,None if sign>0 else 0,1)
            if m==2:
                integrate(out,f[-1],m,-1,None if sign<0 else 0)
                if sign>0:integrate(out,f[1],m,0,None)
    return nxt

def at_center(v,h):
    def side(sign):
        tab=Counter()
        for (b,c,i,j),w in v[h,sign].items():
            if not j:add(tab,(-b,i),w)
        return tab
    y=side(1);need(y==side(-1))
    return y

def certify(v,prev,mat=A):
    # Check the transport equations without using any integration routine.
    # Initial data and outflow traces determine the solution along rays.
    for (m,sign),terms in v.items():
        residual=Counter()
        boundary=Counter()
        for (b,c,i,j),w in terms.items():
            if m==0:
                add(residual,(b,c,i,j),w*(1+b))
                if i:add(residual,(b,c,i-1,j),w*i)
            else:
                d=1 if m==2 else -1
                add(residual,(b,c,i,j),w*(1+d*c))
                if j:add(residual,(b,c,i,j-1),w*j*d)
            if m==0 or (m==1 and sign==1) or (m==2 and sign==-1):
                add(boundary,(b+sign*c,i+j),w*sign**j)
        for h,n in enumerate(mat[m]):
            for k,w in prev[h,sign].items():add(residual,k,-n*w)
        need(not residual and not boundary,m,sign,'transport certificate')

def coefficients(N,straight=9):
    # With straight=0 only genuine turns occur. Keep the same 22^n scaling.
    mat=tuple(tuple(v if i!=j else straight for j,v in enumerate(row)) for i,row in enumerate(A))
    # v is 22^n times the mass at exactly n events.
    v={(m,b):Counter({(-1,(b,1,-1)[m],0,0):F(1)}) for m in range(3) for b in (-1,1)}
    pairs=[(1,0),(1,0)]
    for n in range(N+1):
        mass=Counter()
        for h in range(3):
            for k,w in at_center(v,h).items():add(mass,k,w)
        P=sum(sum(v0) for v0 in pairs)
        add(mass,(1,n),-F(P,factorial(n)))
        result=Counter({k:w/22**n for k,w in mass.items()})
        need(all(b>=1 and 0<=i<=n for b,i in result))
        need(n==0 or sum(w for (b,i),w in result.items() if not i)==0)
        yield n,result,P-straight**n
        if n==N:break
        pairs=[(straight*u+a*v0,b*u+straight*v0) for (u,v0),(a,b) in zip(pairs,[(5,7),(7,5)])]
        nxt=advance(v,mat)
        certify(nxt,v,mat)
        v=nxt

def exponential(x,digits):
    # Positive rational interval for exp(-x). Reduce to [0,1] and square.
    need(x>=0)
    n=0
    while x>1:n+=1;x/=2
    scale=10**(digits+6+n)
    z=t=F(1);r=0
    while True:
        r+=1
        t*=(-x/r)
        z+=t
        if r%2==1 and -t*scale<=1:break
    a=z.numerator*scale//z.denominator
    v=z-t;b=-(-v.numerator*scale//v.denominator)
    for _ in range(n):a=a*a//scale;b=-(-b*b//scale)
    return F(a,scale),F(b,scale)

def value(tab,x):
    y=Counter()
    for (a,r),w in tab.items():add(y,a,w*x**r)
    lo=hi=F()
    for a,w in y.items():
        u,v=exponential(a*x,48)
        if w<0:u,v=v,u
        lo+=u*w;hi+=v*w
    need(hi-lo<F(1,10**25))
    return lo,hi

def report(N,ratios,path=None):
    agg=Counter()
    raw=[]
    for n,q,mono in coefficients(N):
        print('degree',n,'terms',len(q),'two-direction labels',mono)
        if n<=4:need(mono==[1,21,367,5955,93143][n])
        if n<=4:
            need(q[1,n]==F(mono,22**n*factorial(n)))
        if n>=5:
            for k,w in q.items():add(agg,k,w)
        for (a,r),v in sorted(q.items()):
            raw.append(f'{n} {a} {r} {v}\n')
    if path:path.write_bytes(''.join(raw).encode())
    tail=Counter()
    for line in (Path(__file__).parent/'rates.txt').read_text(encoding='ascii').splitlines():
        d,a,r,b=line.split()
        if int(d)<5:add(tail,(F(a),int(r)),F(b))
    for y in ratios:
        x=F(y)/4
        need(x>=0)
        lo,hi=value(agg,11*x)
        base,_=value(tail,x)
        print('m/R',y,'extra',float(lo),'lower (floor to 12 digits)',int((lo+base)*10**12))
    print('OK')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--last',type=int,default=24)
    a.add_argument('--save',type=Path)
    a.add_argument('ratio',nargs='*')
    p=a.parse_args()
    report(p.last,p.ratio or ['1/10','1/2','1','2','4'],p.save)
