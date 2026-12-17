"""Finite-box law of J, the number of distinct initial black sites ever read.
J=0,1 for every m and the full distribution for 0 <= m <= 3.
"""
from pathlib import Path
from math import comb
from fractions import Fraction
from functools import lru_cache
from collections import Counter
import argparse,gzip,hashlib,sys
from query import D,load,direct

def need(c,*why):
    if not c:raise ValueError(why)

@lru_cache(maxsize=1)
def tables():
    raw=gzip.decompress((D/'one_table.txt.gz').read_bytes())
    need(hashlib.sha256(raw).hexdigest()=='5e5ccf17400d9953656e377949bb48160cc2614dedc2d0e4fef752e113ad680e')
    lines=iter(raw.decode('ascii').splitlines())
    small=[];large=[]
    for r in range(140):
        t,*z=map(int,next(lines).split())
        need(t==r and len(z)%2==0)
        small.append(tuple(zip(z[::2],z[1::2])))
    for e in (0,1):
        j,b,*z=map(int,next(lines).split())
        need(e==j and sum(z[1::2])==21)
        F=[]
        for line in lines:
            if line=='end':break
            F.append(tuple(map(int,line.split())))
        large.append((b,tuple(zip(z[::2],z[1::2])),tuple(F)))
    need(next(lines,None) is None)
    return small,large,load()

def pieces(R):
    """Multiset of V. Return terms (first, step, length, multiplicity)."""
    need(type(R)==int and R>=0)
    small,large,_=tables()
    if R<140:return [(v,0,1,n) for v,n in small[R]]
    K,e=divmod(R-140,2)
    b,B,F=large[e]
    A=Counter()
    for a,h,n in F:A[a*R+h]+=n
    for h,n in B:A[11*R+h]+=(K+1)*n
    return [(v,0,1,n) for v,n in A.items()]+[(11*R+b,44,K+1,1)]

def choose_sum(first,step,length,d):
    """Sum choose(first+k*step,d). Nonnegative arguments on the full interval."""
    if d<0 or not length:return 0
    if step<0:first+=(length-1)*step;step=-step
    need(first>=0)
    if first+(length-1)*step<d:return 0
    if step==0:return length*comb(first,d)
    if step==1:return comb(first+length,d+1)-comb(first,d+1)
    # When the degree is large, clipping and direct evaluation are cheaper.
    if length<=(d+1)**2:
        start=max(0,(d-first+step-1)//step)
        return sum(comb(first+k*step,d) for k in range(start,length))
    y=[comb(first+k*step,d) for k in range(d+1)]
    total=0
    for i in range(d+1):
        total+=comb(length,i+1)*y[0]
        y=[b-a for a,b in zip(y,y[1:])]
    return total

def moments(R):
    """C[0..3], sum of V on active singles, sum of the squares of V, sum on pairs."""
    C=direct(R,tables()[2]);_,a,b,c=C
    A=pieces(R)
    need(sum(n*u for v,h,u,n in A)==a)
    F=sum(n*choose_sum(v-1,h,u,1) for v,h,u,n in A)
    H=sum(n*choose_sum(v-1,h,u,2) for v,h,u,n in A)
    need(F==b+comb(a,2),R,b,F,a)
    G=c+H-comb(a,3)
    return C,F+a,2*H+3*F+a,G+2*b

def law(R,m):
    """Counts: exact entries for 0..m if m<=3. For m>3 return 0,1,>=2."""
    need(type(R)==int and R>=0 and type(m)==int and 0<=m<=(2*R+1)**2)
    if not m:return [1]
    C=direct(R,tables()[2])
    N=(2*R+1)**2
    q=comb(N-C[1],m)
    h=sum(n*choose_sum(N-v,-l,u,m-1) for v,l,u,n in pieces(R))
    counts=[q,h]
    rest=comb(N,m)-q-h
    need(rest>=0)
    if m==1:need(rest==0)
    elif m==3:
        need(rest>=C[3])
        counts.extend([rest-C[3],C[3]])
    else:
        if m==2:need(rest==C[2])
        counts.append(rest)
    return counts

if __name__=='__main__':
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('radius',type=int,nargs='+')
    p.add_argument('-m',type=int,nargs='+',default=[1,2,3])
    p.add_argument('--decimal',action='store_true',help='print normalized probabilities instead of counts')
    args=p.parse_args()
    for R in args.radius:
        if R<0:p.error('radius must be nonnegative')
        N=(2*R+1)**2
        C,u,v,w=moments(R)
        print('R',R,'board',N,'mean V active one',Fraction(u,C[1]),
              'mean V active two',Fraction(w,C[2]) if C[2] else '-')
        for m in args.m:
            if not 0<=m<=N:
                print('m',m,'no such sets')
                continue
            y=law(R,m)
            divisor=sum(y)
            if args.decimal:y=[format(x/divisor,'.12g') for x in y]
            print('m',m,('J=0..%d'%m if m<=3 else 'J=0,1,>=2'),*y)
