"""Independent enumerations and exact checks for PLAQUETTE.md. Standard library only."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import prod

from line_check import PORTS, plateau, require, signed, tile, two_arms

A, B, C, D = range(4)
CORNERS = ((0,0),(1,0),(0,1),(1,1))


def records(T, anchors, wrap=lambda x,y:(x,y)):
    """List all odd products touching an odd number of read sites."""
    for x,y in anchors:
        for skip in range(4):
            I = [wrap(x+i,y+j) for idx,(i,j) in enumerate(CORNERS) if idx!=skip]
            free = tuple(sorted(p for p in I if p not in T))
            if len(free) in (0,2):
                yield (x,y), skip, prod(T[p] for p in I if p in T), free


def periodic():
    w,h = 24,9
    pts = tile(1,w)
    require(PORTS[1][1]=="111100011")
    row = signed([(-1,2)]+pts+[(w,2)])
    T = {}
    for (x,y),g in row.items():
        T[x,y] = g
        T[w-1-x,h+y] = -g
    require(sum(T.values()) == 0)
    R = {}
    item = {}
    for p,i,g,free in records(T,product(range(w),range(2*h)),
                              lambda x,y:(x%w,y%(2*h))):
        R.setdefault(free,[0]*4)[i] += g
        item.setdefault(free,[]).append((p,i,g))
    base = R[()]
    require(base==[-5,5,5,-5],base)
    total = base.copy()
    for x in range(6,15,2):
        for y,v,tau in [(2,[-1,1,0,0],-1),(17,[0,0,-1,1],1)]:
            pair = ((x,y),(x+1,y))
            require(R[pair] == v,pair,R[pair])
            total = [a+tau*b for a,b in zip(total,v)]
    require(total==[0]*4)
    for pair,want in [
        (((0,5),(1,5)),((0,4),A,1)),
        (((2,5),(3,5)),((2,4),B,-1)),
        (((0,4),(1,5)),((0,4),C,1)),
        (((2,5),(3,4)),((2,4),D,-1)),
    ]:
        require(item[pair] == [want],pair,item[pair])
    print("Signed period",base,"after paired free spins",total,"single gains",4)


def check_geometry(k,N):
    path = plateau(k)
    left,right = two_arms(path,N)
    reads = left[::-1]+path+right
    require(len(reads)==len(set(reads)))
    T = signed([(-N-1,-N)]+reads+[(right[-1][0],right[-1][1]-1)])
    def refl(p):
        return k+p[1],p[0]-k
    def v(i):
        return i,1-i
    def w(i):
        return i+1,1-i
    def f(n):
        return -1-n,1-n
    def h(n):
        return -2-n,1-n
    def l(n):
        return -1-n,-2-n
    def m(j):
        return j,-2-j
    outer = set([v(k+1)])
    for j in range(k+1):
        outer.update([v(j),w(j)])
    for n in range(N+2):
        outer.update([f(n),h(n),refl(f(n)),refl(h(n))])
    inside = {l(n) for n in range(N+2)}
    reflect_inside = {refl(p) for p in inside}
    require((inside==reflect_inside) if k==1 else not inside.intersection(reflect_inside))
    groups = [outer,inside,{m(j) for j in range(k-1)}]
    if k>1:
        groups.append(reflect_inside)
    ids = {p:i for i,G in enumerate(groups) for p in G}
    require(len(ids)==sum(map(len,groups)))
    require(not set(ids).intersection(T))
    def keep(p):
        # Leave a margin around the two artificial ends.
        return min(p)>=-N+4
    anchors = {(x-i,y-j) for x,y in T for i,j in CORNERS if keep((x-i,y-j))}
    actual = Counter()
    for p,c,g,free in records(T,anchors):
        if free and not (free[0] in ids and ids.get(free[1])==ids[free[0]]):
            continue
        actual[p,c,g,free] += 1
    expected = Counter()
    def add(p,c,g,*pairs):
        if keep(p):
            expected[p,c,g,tuple(sorted(pairs))] += 1
    def both(p,c,g,*pairs):
        add(p,c,g,*pairs)
        add(refl(p),(A,C,B,D)[c],g,*(refl(z) for z in pairs))
    # Full triples
    for c,g in enumerate((1,-1,1,-1)):
        both((-1,-1),c,g)
    for j in range(k):
        add((j,-j-1),D,-1)
    for j in range(k-1):
        add((j,-j-2),A,-1)
    if k==1:
        add((-1,-2),A,-1)
    for n in range(N+1):
        both((-2-n,-2-n),B,1)
        both((k-1-n,-k-2-n),B,1)
    # Exterior graph
    for j in range(k+1):
        add((j,-j),B,-1,v(j),w(j))
        add((j,-j),C,-1,w(j),v(j+1))
        add((j,-j),D,-1,v(j),v(j+1))
    both((-1,0),A,-1,f(0),v(0))
    both((-1,0),B,1,f(0),v(0))
    for n in range(N+1):
        z = (-2-n,-n)
        both(z,A,1,f(n),h(n))
        both(z,C,1,f(n),f(n+1))
        both(z,D,1,h(n),f(n+1))
    # Interior chains
    for j in range(k-2):
        add((j,-j-3),A,-1,m(j),m(j+1))
    for n in range(N+1):
        both((-2-n,-3-n),B,1,l(n),l(n+1))
    require(actual==expected,k,N,"extra",actual-expected,"missing",expected-actual)
    return sum(actual.values())


def formula(x,y,d):
    s,q = x+y,x*y
    la,mu = 1-d/x,1-d/y
    L,R = la*x*x/(1-q),mu*y*y/(1-q)
    F = (s+3*q-1-(3+s-q)*d)/(1-q)
    A0 = q*(3-s)+d*(s*s-2*s-q)
    b = q*(mu-la)+(mu*y*q+la*q*q-la*q*q*y)/(1-q)-R
    c = q*(la-mu)+(la*x*q+mu*q*q-mu*q*q*x)/(1-q)-L
    D0 = -d-q*(la+mu)
    return F,A0,b,c,D0,L,R


def check_table(x,y,k):
    # Reconstruct the symbols directly from finite sums and geometric tails.
    t,q = y/x,x*y
    T = sum(t**i for i in range(k+1))
    d = y*(T-t**k)/T
    F = ((1+1/y)+(1+1/x)*t**k)*q/(1-q)-T-y*(T-t**k)
    a = q*(1+t**k)-y*y*sum(t**i for i in range(k-1))-(q*y if k==1 else 0)
    a += y**3*sum(t**i for i in range(k-2))
    b = q*(t**k-1)+(t**k*y*q+q*q-q*q*y-t**k*y*y)/(1-q)
    c = q*(1-t**k)+(x*q+t**k*q*q-t**k*q*q*x-x*x)/(1-q)
    v = -y*(T-t**k)-q*(1+t**k)
    L,R = x*x/(1-q),t**k*y*y/(1-q)
    require(tuple(r/T for r in (F,a,b,c,v,L,R))==formula(x,y,d),x,y,k)


def check_identities(u,w):
    x,y = 1/(1+u),1/(1+w)
    s,q = x+y,x*y
    d = (s+3*q-1)/(3+s-q)
    F,a,b,c,v,L,R = formula(x,y,d)
    require(F==0)
    v += a
    H = (1+u)**2*(1+w)**2*(4+4*u+4*w+3*u*w)
    def P(i,j):
        return i*i*(j**3+2*j*j+2*j)+i*(4*j**3+11*j*j+19*j+8)+4*j**3+8*j*j+12*j+4
    require(H*a==2*u*u*w*w*(u+w)+u*w*(u*u+w*w)+16*u*u*w*w+
            13*u*w*(u+w)+4*(u*u+u*w+w*w))
    require(H*(1+v+b+c)==4*u*w*(u+2)*(w+2)*(1+u)*(1+w))
    require(H*(1+v-b-c)==2*(u+2)*(w+2)*(2*u*u*w*w+3*u*w*(u+w)+2*(u*u+w*w)))
    require(H*(1-v+b-c)==2*(1+u)*P(u,w))
    require(H*(1-v-b+c)==2*(1+w)*P(w,u))
    if d>q/s:
        require(d<=min(x,y) and 0<a<L+R)
    if w==0:
        _,a,b,c,v,L,R = formula(x,y,q/s)
        require(v+a==-x and a==x/(1+x) and 0<a<L+R)
        require(b==(-x*x+x-1)/(1+x) and c==x*(2*x-1)/(1+x))


if __name__=="__main__":
    periodic()
    n = sum(check_geometry(k,k+18) for k in range(1,43))
    print("Two-arm geometries",42,"retained triple occurrences",n)
    S = [Q(i,5) for i in range(15)]
    count = 0
    for u,w in product(S,repeat=2):
        if u==w==0:
            continue
        check_identities(u,w)
        for k in (1,2,3,5,8,21):
            check_table(1/(1+u),1/(1+w),k)
        count += 1
    print("Exact rational parameter pairs",count,"symbol comparisons",6*count)
    print("PASS")
