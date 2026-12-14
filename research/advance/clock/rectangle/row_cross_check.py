"""Extra column checks for ROW-CROSS.md. Python standard library."""

from fractions import Fraction as Q
from itertools import product
from math import prod

from line_check import Y, all_hits, interval, plateau, require, signed, tile, two_arms


def baseline(m):
    w,h = 2*m+12,2*m+11
    T = {}
    for (x,y),g in signed([(-1,2)]+tile(1,w)+[(w,2)]).items():
        T[x,y] = g
        T[x,h+4-y] = -g
    for d in range(3,m+2,2):
        total = sum(prod(T.get((x,(y+i)%(2*h)),0) for i in range(d)) for x,y in T)
        require(total==0)
        block = set(interval((0,3),Y,d)[1:])
        found = []
        for j in range(3,m+2,2):
            for y in range(4-j,5):
                I = {(0,(y+i)%(2*h)) for i in range(j)}
                if {p for p in I if p not in T}==block:
                    found.append((y,j))
        require(found==[(3,d)])


def geometry(k):
    N = k+20
    path = plateau(k)
    left,right = two_arms(path,N)
    T = signed([(-N-1,-N)]+left[::-1]+path+right+[(right[-1][0],right[-1][1]-1)])
    full = {(p,d):g for (p,e,d),g in all_hits(T,17).items() if e==Y}
    require(full=={((k-1,-k-2),3):-1,((k-1,-k-1),3):1})
    if k==1:
        require({p:g for p,g in T.items() if p[0]==1}=={(1,-1):-1,(1,-2):1})
        require(not any(y>0 for x,y in T))
        return
    effects = {}
    l = 1-k
    for c in range(-N-3,k+2):
        pair = {(c,l),(c,l+1)}
        if pair.intersection(T):
            continue
        for d in range(3,18,2):
            for a in range(l+2-d,l+1):
                I = interval((c,a),Y,d)
                if {p for p in I if p not in T}==pair:
                    effects[c,a,d] = prod(T[p] for p in I if p in T)
    require(effects=={(-k-1,-k,3):1,(k,-k,3):-1,(3-k,1-k,3):1,(k-4,1-k,3):-1},
            k,effects)


def widths(a,b):
    x,y = 1/a,1/b
    t,q = a/b,x*y
    goal = q*(1-y)
    def mu(i):
        return t**i/sum(t**j for j in range(i+1))
    def linear(i):
        d = y*(1-mu(i))
        return (x+y+3*q-1-(3+x+y-q)*d)/(1-q)
    require(linear(1)>0)
    for k in range(4,300):
        f = linear(k)
        if f>=0:
            continue
        theta = -f/(linear(1)-f)
        if a<=b:
            tau = (theta*mu(1)+(1-theta)*mu(k))/(theta*mu(1))*goal
            if tau>=1:
                continue
            require(theta*mu(1)*(goal-tau)+(1-theta)*mu(k)*goal==0)
        else:
            if 1-a**(-2*k-1)-b*a**(3-2*k)-b*a**(-4)<=goal:
                continue
            for r,s,u in product((-1,1),repeat=3):
                beta = 1-a**(-2*k-1)*r-b*a**(3-2*k)*s+b*a**(-4)*u
                tau = goal/beta
                require(0<tau<1)
                direct = (a**(-k-1)*b**(-k)*r - a**k*b**(-k)
                          +a**(3-k)*b**(1-k)*s-a**(k-4)*b**(1-k)*u)
                require(t**k*goal+tau*direct==0)
        return k
    raise ArithmeticError((a,b))


if __name__=="__main__":
    for m in (2,3,5,11,19):
        baseline(m)
    print("Reversed reflected periods",5)
    for k in [1]+list(range(4,36)):
        geometry(k)
    print("Column geometries",33)
    pairs = [(Q(i,10),Q(j,10)) for i,j in product(range(11,31),repeat=2)
             if (i-10)*(j-10)*(i+j+30)<4000]
    choices = [widths(a,b) for a,b in pairs]
    print("Subcritical rational pairs",len(pairs),"largest chosen width",max(choices))
    print("PASS")
