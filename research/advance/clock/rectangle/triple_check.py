"""Exact polynomial positivity and geometric counts for TRIPLES.md. Standard library."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import prod

from plaquette_check import formula, plateau, require, signed, tile, two_arms


class Polynomial(dict):
    """Sparse integer polynomial in two commuting variables."""
    def __init__(self, value=0):
        if isinstance(value,int):
            value = {(0,0):value} if value else {}
        super().__init__((key,c) for key,c in value.items() if c)

    def __add__(self, other):
        t = Counter(self)
        t.update(Polynomial(other))
        return Polynomial(t)

    __radd__ = __add__

    def __neg__(self):
        return Polynomial({a:-b for a,b in self.items()})

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, other):
        t = Counter()
        other = Polynomial(other)
        for (i,j),v in self.items():
            for (k,l),w in other.items():
                t[i+k,j+l] += v*w
        return Polynomial(t)

    __rmul__ = __mul__

    def __pow__(self,n):
        require(n>=0)
        y = Polynomial(1)
        for _ in range(n):
            y *= self
        return y

    def degrees(self):
        return max(i for i,j in self),max(j for i,j in self)


# The same arithmetic accepts exact fractions or polynomials.

def numerators(U,V):
 X=U+1;Y=V+1;h=X*Y;J=3*U*V+4*U+4*V+4;W=4-U*V;Q=h-1
 L=V*(X+1)**2;R=U*(Y+1)**2
 la=L*Y**2;ra=R*X**2;Z=la+ra
 A=J*(3*h-X-Y)+W*((X+Y)**2-(2*(X+Y)+1)*h)
 v=-W*h**2-(L+R)*h+A
 PB=L*U*X*h*Z-X*(la-ra)*A
 PC=R*V*Y*h*Z+Y*(la-ra)*A
 b=(R-L)*Q*h-R*X*U*h+L*X*V
 c=(L-R)*Q*h-L*Y*V*h+R*Y*U
 db=PB*Q-b*h*Z; dc=PC*Q-c*h*Z
 capr=(h*Z-A*Q)*ra*h
 capl=(h*Z-A*Q)*la*h
 pos=(J*h**2+v)*h**2*Z*W-J*Y*PB
 return {'db':db,'dc':dc,'cap':2*capr-db,'v':-v,'bh':PB,
  'top1':pos-J*X*PC,'top2':pos+J*X*PC,'last':R*Q*pos-J*h*W*(dc-capl)}

def inspect(x,y):
 s=x+y;q=x*y
 d=(s+3*q-1)/(3+s-q)
 f,A,b,c,v,L,R=formula(x,y,d)
 v+=A
 rho=-A/(L+R)
 la=1-d/x;mu=1-d/y
 pb=la*y*y*(1-x)+y*(L-R)*rho
 pc=mu*x*x*(1-y)+x*(R-L)*rho
 bh=pb*x/d
 cv=pc*y/d
 db=pb-b;dc=pc-c
 U=1/x-1;V=1/y-1;X=U+1;Y=V+1;h=X*Y;J=3*U*V+4*U+4*V+4;W=4-U*V;Q=h-1
 Z=(L+R)*J*Q*h
 D=J*Q*h**3*Z
 E=J*h**4*Z*W
 return {'db':db*D,'dc':dc*D,'cap':(2*(1+rho)*R-db)*D,'v':-v*J*h**2,'bh':bh*h**3*Z*X*W,
 'top1':(1+v-bh-cv)*E,'top2':(1+v-bh+cv)*E,'last':(mu*(1+v-bh)-dc+(1+rho)*L)*J*Q*E}


def transform(poly,region):
    s = Polynomial({(1,0):1})
    t = Polynomial({(0,1):1})
    m,n = poly.degrees()
    if region==1:
        a,b = 4*s,5*(1+s)
        c,d = 4*s*t,5*(1+s)*(1+t)
    else:
        a,b = 4+5*s,5
        c,d = 100*t,(4+5*s)*(29+5*s)*(1+t)
    f = [a**i*b**(m-i) for i in range(m+1)]
    g = [c**j*d**(n-j) for j in range(n+1)]
    p = sum(v*f[i]*g[j] for (i,j),v in poly.items())
    require(p and min(p.values())>0, region, p)
    if region==1:
        # s>0, t>=0, also the t->infinity limit for V=U.
        require({0,n}.issubset({j for i,j in p}))
    else:
        # s,t>=0, including U=4/5 and V=0.
        require(p.get((0,0),0)>0)
    return len(p)


def check_polynomials():
    for i,j in product(range(1,17),range(16)):
        u,v = Q(i,15),Q(j,20)
        require(numerators(u,v)==inspect(1/(1+u),1/(1+v)),i,j)
    print("Common-denominator cross-checks",256)
    u = Polynomial({(1,0):1})
    v = Polynomial({(0,1):1})
    for key,p in numerators(u,v).items():
        a,b = transform(p,1),transform(p,2)
        print(key,p.degrees(),"positive monomials",a,b)


def axial(T, anchors, wrap=lambda x,y:(x,y)):
    for x,y in anchors:
        for axis in range(2):
            I = [wrap(x+i*(1-axis),y+i*axis) for i in range(3)]
            free = tuple(sorted(p for p in I if p not in T))
            if len(free) in (0,2):
                yield (x,y),axis,prod(T[p] for p in I if p in T),free


def check_period():
    T = {}
    for (x,y),g in signed([(-1,2)]+tile(1,24)+[(24,2)]).items():
        T[x,y],T[23-x,y+9] = g,-g
    terms = {}
    for p,axis,g,free in axial(T,product(range(24),range(18)),
                                lambda x,y:(x%24,y%18)):
        terms.setdefault(free,[]).append((p,axis,g))
    require(all(sum(g for p,a,g in terms[()] if a==i)==0 for i in (0,1)))
    for x in range(6,15,2):
        for y in (2,17):
            require(((x,y),(x+1,y)) not in terms)
    require(((0,5),(1,5)) not in terms and ((2,5),(3,5)) not in terms)
    require(terms[((3,4),(4,4))]==[((2,4),0,-1)])
    require(terms[((0,4),(0,5))]==[((0,3),1,1)])
    print("Axial baseline zero, two isolated axial gains")


def check_geometry(k,N):
    path = plateau(k)
    left,right = two_arms(path,N)
    reads = left[::-1]+path+right
    T = signed([(-N-1,-N)]+reads+[(right[-1][0],right[-1][1]-1)])
    def refl(p):
        return k+p[1],p[0]-k
    def v(j):
        return j,1-j
    def w(j):
        return j+1,1-j
    def f(n):
        return -1-n,1-n
    def h(n):
        return -2-n,1-n
    top = {v(k+1)}
    for j in range(k+1):
        top.update((v(j),w(j)))
    for n in range(N+2):
        top.update([f(n),h(n),refl(f(n)),refl(h(n))])
    # Each interior chain has at most one site in a given row or column.
    def keep(p):
        return min(p)>=-N+4
    anchors = {(x-i*(1-a),y-i*a) for x,y in T for a in (0,1) for i in range(3)
               if keep((x-i*(1-a),y-i*a))}
    actual = Counter()
    for p,a,g,free in axial(T,anchors):
        if set(free).issubset(top):
            actual[p,a,g,free] += 1
    expected = Counter()
    def both(p,g,*pairs):
        if keep(p):
            expected[p,0,g,tuple(sorted(pairs))] += 1
        if keep(refl(p)):
            expected[refl(p),1,g,tuple(sorted(refl(t) for t in pairs))] += 1
    both((-2,-1),-1)
    both((-1,-1),1)
    for j in range(1,k+1):
        both((j-1,1-j),-1,v(j),w(j))
    for n in range(N):
        both((-3-n,-n),1,f(n+1),h(n+1))
        both((k-n-1,-k-n-2),1,refl(f(n+1)),refl(h(n)))
    require(actual==expected,k,N,actual-expected,expected-actual)
    return sum(actual.values())


if __name__=="__main__":
    check_period()
    n = sum(check_geometry(k,k+18) for k in range(1,43))
    print("Two-arm geometries",42,"retained axial occurrences",n)
    check_polynomials()
    print("PASS")
