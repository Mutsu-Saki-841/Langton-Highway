"""Long odd axial intervals with arbitrary connected triples. See MIXED.md."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import prod

from line_check import X, Y, interval
from plaquette_check import formula, plateau, records, require, signed, tile, two_arms
from triple_check import Polynomial, transform


def slack(U,V):
    X,Y = U+1,V+1
    h = X*Y
    J = 4+4*U+4*V+3*U*V
    W = 4-U*V
    Q = h-1
    l,r = V*(X+1)**2,U*(Y+1)**2
    Z = l*Y**2+r*X**2
    A = J*(3*h-X-Y)+W*((X+Y)**2-(2*(X+Y)+1)*h)
    v = -W*h**2-(l+r)*h+A
    return (J*h**3-J*h**2-v)*Z-J*h*A*Q


def check_slack():
    for i,j in product(range(1,17),range(16)):
        u,v = Fraction(i,15),Fraction(j,20)
        x,y = 1/(1+u),1/(1+v)
        q,s = x*y,x+y
        d = (s+3*q-1)/(3+s-q)
        _,A,_,_,D,L,R = formula(x,y,d)
        rho = -A/(L+R)
        h = 1/q
        J = 4+4*u+4*v+3*u*v
        Z = J*h*(h-1)*(L+R)
        want = 1-q*(-rho+1+D+A)
        require(slack(u,v)==want*J*h**3*Z)
    p = slack(Polynomial({(1,0):1}),Polynomial({(0,1):1}))
    print("Slack polynomial",p.degrees(),"positive monomials",transform(p,1),transform(p,2))


def check_period(L):
    w,h = 2*L+24,2*L+9
    T = {}
    for (x,y),g in signed([(-1,2)]+tile(1,w)+[(w,2)]).items():
        T[x,y],T[w-1-x,y+h] = g,-g
    R = {}
    for p,i,g,free in records(T,product(range(w),range(2*h)),lambda x,y:(x%w,y%(2*h))):
        R.setdefault(free,[0]*4)[i] += g
    require(R[()]==[-5,5,5,-5])
    paired = set()
    for x in range(6,15,2):
        for y,a in [(2,[-1,1,0,0]),(2*h-1,[0,0,-1,1])]:
            pair = (x,y),(x+1,y)
            require(R[pair]==a)
            paired.update(pair)
    added = [[(0,5),(1,5)],[(2,5),(3,5)],[(0,4),(1,5)],[(2,5),(3,4)]]
    for block,want in zip(added,[(1,0,0,0),(0,-1,0,0),(0,0,1,0),(0,0,0,-1)]):
        require(R[tuple(block)]==list(want))
    hits = {}
    for e,d in product([X,Y],range(3,L+1,2)):
        total = 0
        for x,y in product(range(w),range(2*h)):
            I = [((x+i*e[0])%w,(y+i*e[1])%(2*h)) for i in range(d)]
            free = tuple(p for p in I if p not in T)
            if len(free)%2:
                continue
            if free:
                # Any interval reaching both a correcting pair and a read
                # has an additional independent free spin.
                if set(free).intersection(paired):
                    require(not set(free).issubset(paired),x,y,e,d)
                hits.setdefault(free,[]).append(((x,y),e,d))
            else:
                total += prod(T[p] for p in I)
        require(total==0)
    for pair in added:
        require(tuple(pair) not in hits)
    for p,e in [((2,4),X),((0,3),Y)]:
        for d in range(3,L+1,2):
            block = interval(p,e,d)[1:]
            require(not set(block).intersection(paired))
            require(hits[block]==[(p,e,d)])
    print("Period",w,2*h,"max odd interval",L)


def check_geometry(k,L):
    N = k+2*L+5
    path = plateau(k)
    left,right = two_arms(path,N)
    reads = left[::-1]+path+right
    T = signed([(-N-1,-N)]+reads+[(right[-1][0],right[-1][1]-1)])
    def refl(p):
        return k+p[1],p[0]-k
    outer = {(k+1,-k)}
    for j in range(k+1):
        outer.update([(j,1-j),(j+1,1-j)])
    for n in range(N+2):
        for p in [(-1-n,1-n),(-2-n,1-n)]:
            outer.update([p,refl(p)])
    # Horizontal tests suffice after reflection. Omit rows near the
    # truncation so every occupied run in the tested rows is complete.
    terms = Counter()
    for d in range(5,L+1,2):
        anchors = {(x-i,y) for x,y in T if y>=-N+4 for i in range(d)}
        for p in anchors:
            I = interval(p,X,d)
            free = tuple(q for q in I if q not in T)
            if len(free)%2 or not set(free).issubset(outer):
                continue
            terms[p,d,prod(T[t] for t in I if t in T),free] += 1
    want = Counter({((-4,-1),5,-1,((-4,-1),(-3,-1))):1})
    if k>=2:
        want[(-1,-1),5,1,((2,-1),(3,-1))] = 1
    require(terms==want,k,terms-want,want-terms)
    # The two new tails are above the diagonal band of the old graph.
    for tail in [interval((0,0),X,L)[3:],interval((k,-k),Y,L)[3:]]:
        require(all(sum(p)>=3 for p in tail))
        require(not set(tail).intersection(outer))
    return sum(terms.values())


def check_tail(L):
    tests = 0
    for k in range(3,L):
        for signs in product([-1,1],repeat=L-1):
            constraints = []
            for a,(p,e) in enumerate([((0,0),X),((k,-k),Y)]):
                row = interval(p,e,L)
                bits = signs[a::2]
                for j in range(1,len(bits)):
                    constraints.append((row[2*j+1],row[2*j+2],bits[j]*bits[j-1]))
            # Every prescribed product sequence is consistent. The only
            # possible overlap between pairs is one crossing vertex.
            sites = sorted({t for i,j,_ in constraints for t in [i,j]})
            require(len(sites)==2*len(constraints)-1)
            possible = []
            for state in product([-1,1],repeat=len(sites)):
                r = dict(zip(sites,state))
                if all(r[i]*r[j]==v for i,j,v in constraints):
                    possible.append(r)
            require(len(possible)==2**(len(constraints)-1))
            require(all(sum(r[t] for r in possible)==0 for t in sites))
            for a,(p,e) in enumerate([((0,0),X),((k,-k),Y)]):
                row = interval(p,e,L)
                for j,bit in enumerate(signs[a::2]):
                    require(all(signs[a]*prod(r[t] for t in row[3:2*j+3])==bit
                                for r in possible))
            tests += 1
    print("Tail prescriptions at crossings",tests)


if __name__=="__main__":
    check_slack()
    for L in (5,7,11,15):
        check_period(L)
    count = sum(check_geometry(k,15) for k in range(1,33))
    print("Horizontal two-arm counts",count,"in",32,"widths")
    check_tail(7)
    print("PASS")
