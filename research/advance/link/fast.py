"""All window lengths on the two-patch construction in fittings.py.

After the small reference checks, each query uses a bounded number of
integer operations even when h, n, r have hundreds of digits.
"""
from functools import cache
import argparse
import fittings as p
from fittings import W,A,Z,P,Q,R,L,X,windows,cyclic,need
from compact_counts import step

def numbers(h,n,t):
    need(h>=1 and n>=0 and 0<=t<=3*h+2)
    return (36*h+77-t,3*h+17+t+(h+18)*n,
            17*h+57+3*t+(92+10*h)*n,115*h+261+6*t+(447+65*h)*n)

@cache
def plus(w,r):
    return windows(W+w+W,r)

@cache
def post(h,r):
    return plus(p.post(h,0),r)

def short(h,n,t,r):
    if r<=4:return 0
    hooks=2*plus(A,r)+plus(Z,r)+h*plus(P,r)+(3*h+2-t)*plus(Q,r)+t*plus(R,r)
    # Post includes a partial lap of the compact return and X^(h-1).
    # From h=2 the effect of adding one X is cyclic; h=1 is separate.
    gate=post(1,r) if h==1 else post(2,r)+(h-2)*(post(3,r)-post(2,r))
    return hooks+windows(L+W,r)+gate+n*step(h,r)

def arm(h,n,i):
    """Finite matching length around main W run i=1..2h+5."""
    k=2*h+5
    need(1<=i<=k)
    def outside(j):
        if j==0:return 1,0
        if j==k:return -27-2*(h%2),0
        span=j if j<=2*h+1 else (1,2,1)[j-2*h-2]
        z=1+2*(((j-1)//2)%2)
        if j==k-2:z=1+2*(h%2)
        if j==k-1:z=3-2*(h%2)
        pos=32*span+(z if j%2==0 else -z)
        delta=(4 if j in (1,k-1) else 0 if j==k-3 else
               4 if j<=2*h+1 and j%2 else 6)
        return pos,delta
    b=10*h+56+2*(h%2)+16*n+sum(outside(i-1))+outside(i)[0]
    left=0 if i==1 else 88 if i==k-2 else 104
    right=(89 if i in (1,k-1) else 15 if i in (k,k-3) else
           75 if i<=2*h+1 and i%2 else 47)
    return 26*b+left+right

def runs(h,n):
    for i in range(1,2*h+6):yield arm(h,n,i)
    for m in [3,3,5]:yield m*104+151
    for j in range(h-1):
        for m in (11+6*j,13+6*j):yield m*104+151

def prog(a,d,k):
    if k<=0:return 0
    l=min(k,max(0,(-a)//d+1))
    return (k-l)*(2*a+(l+k-1)*d)//2

def full(h,n,t,r):
    need(h>=1 and n>=0 and r>=1 and 0<=t<=3*h+2)
    if r<=44:return short(h,n,t,r)
    a=1-r
    k=2*h+5
    total=sum(max(0,a+arm(h,n,i)) for i in [1,k-3,k-2,k-1,k])
    for i in range(2,6):
        if i<=2*h+1:
            total+=prog(a+arm(h,n,i),26*256,1+(2*h+1-i)//4)
    total+=sum(max(0,a+151+104*m)for m in [3,3,5])
    total+=sum(prog(a+151+104*m,624,h-1)for m in [11,13])
    return p.Etime(h,n)-total

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('h',type=int)
    parser.add_argument('n',type=int)
    parser.add_argument('t',type=int)
    parser.add_argument('r',type=int,nargs='+')
    a=parser.parse_args()
    print('M N5 N6 N10',*numbers(a.h,a.n,a.t),'radius',p.radius(a.h,a.n),'E',p.Etime(a.h,a.n))
    for r in a.r:print('N_'+str(r),full(a.h,a.n,a.t,r))

