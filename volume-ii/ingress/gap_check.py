"""Exact small checks for the strict-gap proof. Python 3.10+, no packages."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product

STEP=((0,1),(1,0),(0,-1),(-1,0))

def check(ok, *info):
    if not ok:
        raise AssertionError(info)

def highway():
    x=y=h=0
    cells=set()
    a=[]
    for _ in range(9977+3*104):
        z=x,y
        bit=int(z in cells)
        cells.symmetric_difference_update((z,))
        a.append(bit)
        h=(h+1-2*bit)%4
        u,v=STEP[h]
        x+=u
        y+=v
    w=tuple(a[9977:9977+104])
    check(tuple(a[9977:])==3*w)
    factors=[len({(2*w)[i:i+n] for i in range(104)}) for n in range(18,22)]
    check(factors==[102,103,104,104])
    print("cyclic factors of lengths 18..21",*factors)
    return w

def column(w,h0,slope):
    h=h0
    x=y=0
    col=defaultdict(list)
    # One row in col is the complete list for one fixed parity of absolute
    # x and one transverse coordinate. If x of a representative increases
    # by two, its copy on that fixed column appears 104 steps earlier.
    err=[]
    for j,bit in enumerate(w):
        err.append(52*x-j)
        col[x%2,y-slope*x].append((j-104*(x//2),bit))
        h=(h+1-2*bit)%4
        u,v=STEP[h]
        x+=u
        y+=v
    check((h,x,y)==(h0,2,2*slope))
    check(set(col)==set(product(range(2),range(-3,8))))
    lag=[]
    for data in col.values():
        data.sort()
        check([b for _,b in data]==[i%2 for i in range(len(data))])
        lag.extend(t-data[i-1][0] for i,(t,b) in enumerate(data) if b)
    check(max(lag)==116)
    spread=max(err)-min(err)
    check(spread<8*52)
    for parity in (0,1):
        ts=[t for z in range(-3,8) for t,_ in col[parity,z]]
        check(len(ts)==52 and len(set(ts))==52)
        print("slope",slope,"parity",parity,"reads",len(ts),"time span",max(ts)-min(ts))
    print("slope",slope,"max black lag",max(lag),"max |dx - dt/52|",F(spread,52))

def energy():
    # Integer regression cases for the edge identities. Their general
    # proofs are by the inequalities in gap.md, sections 4 and 6.
    def pos(x):
        return max(x,0)
    def V(a,b):
        return pos(abs(a-b)-1)
    n=0
    for a,b,c in product(range(-6,7),repeat=3):
        h=max(b,c)
        check(V(a,h)-V(a,b)<=pos(h-b))
        if c<=a:
            for r in range(-6,7):
                check(V(a,h)+V(h,r)-V(a,b)-V(b,r)<=1)
        check(pos(b-a)-pos(max(b,c)-max(a,c))==pos(min(b,c)-min(a,c)))
        for x in (c-1,c,c+1):
            check(V(max(a,c),max(b,x))<=V(a,b))
        n+=1
    m=0
    for f,b,a in product(range(16),range(16),range(2)):
        for d in range(1-2*a-b,2+b):
            nf=pos(f-d)
            lost=int(d<=f or a==1)
            check(lost+nf<=f+2*a+b)
            m+=1
    print("finite edge regression triples",n,"record transitions",m)

def constants():
    # Exact fractions for the final expense.
    e=F(8,5)
    q=4*e
    z=6*F(162,100)
    mark0=1+54*3*e
    unit=(25*q+2)/54+6*e
    u=mark0+54*(3*z+2*unit)
    check(u==F(319564,100) and u<=3200)
    c=3200+54*(18*2*e+F(89,2)*3200)
    check(c==F(76959104,10) and c<8*10**6)
    print("dirty coefficient",u,"final coefficient",c)
    print("all checks passed")

if __name__=="__main__":
    W=highway()
    column(W,1,1)
    column(W,2,-1)
    energy()
    constants()
