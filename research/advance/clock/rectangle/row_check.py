"""Exact finite examples of the row transport in ROWS.md. Standard library."""

from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import prod

from line_check import require, signed, tile


def shapes(m):
    for d in range(1,m+1):
        for r in range(1,d,2):
            for J in combinations(range(1,d),r):
                yield (0,)+J+(d,)


def visited(event):
    op,j = event
    if op=='P':
        return {0},{1}
    if op=='Q':
        return {0,1},{2*j,2*j+1}
    return {0,1,2*j+1,2*j+2},set()


def row_score(S,event,plus,a):
    source,target = visited(event)
    T = source|target
    score = Q(0)
    for anchor in {p-i for i in S for p in T}:
        sites = {anchor+i for i in S}
        if len(sites.intersection(T))%2:
            score += a**anchor * prod(1 if p in plus else -1 for p in sites)
    return score


P = ('P',0)


class Law:
    """Mass of an event with each relevant configuration of other plus sites."""
    def __init__(self,a,m):
        self.a,self.m = a,m
        self.mass = defaultdict(Q)

    def record(self,event,anchor,plus,weight):
        source,target = visited(event)
        rel = {p-anchor for p in plus}
        require(source.issubset(rel) and not target.intersection(rel))
        K = max(source|target)
        pattern = frozenset(x for x in rel if -self.m<=x<=K+self.m)
        self.mass[event,pattern] += weight

    def single_fill(self,K,z):
        # Move a single plus from minus infinity to z, with K fixed to its right.
        p = z-1
        while K and min(K)-(p+1)<=self.m:
            self.record(P,p,K|{p},self.a**p)
            p -= 1
        self.record(P,0,{0},self.a**(p+1)/(self.a-1))

    def support_cycle(self,extra):
        want = set(extra)|{0}
        while len(want)%4:
            want.add(max(want)+self.m+2)
        K = set()
        for z in sorted(want,reverse=True):
            self.single_fill(K,z)
            K.add(z)
        self.record(P,0,K,1)
        K.remove(0)
        K.add(1)
        start = max(K)+2
        anchors = list(range(start,start+5*len(K)//4,5))
        targets = [z+t for z in anchors for t in (0,1,3,4)]
        for x,y in zip(sorted(K,reverse=True),reversed(targets)):
            for p in range(x,y):
                self.record(P,p,K,self.a**p)
                K.remove(p)
                K.add(p+1)
        for z in anchors:
            self.record(('R',1),z,K,self.a**z)
            K.difference_update([z,z+1,z+3,z+4])
        require(not K)

    def pair_step(self,p,l,K,weight):
        if l==1:
            self.record(P,p+1,K|{p,p+1},weight*self.a)
            self.record(P,p,K|{p,p+2},weight)
        else:
            self.record(('Q',l//2),p,K|{p,p+1},weight)

    def transport(self,p,qs,rs):
        a = self.a
        c = {2*j:w for j,w in qs.items()}
        c[1] = p/(1+a)
        B = sum(w*(1+a**(2*k+1)) for k,w in rs.items())
        require(B==sum(w*(a**l-1) for l,w in c.items()))
        require(min(c.values())>0 and min(rs.values())>0)
        D = sum(w*a**l for l,w in c.items())
        pi = {l:w*a**l/D for l,w in c.items()}
        for k,w in rs.items():
            end = 2*k+1
            self.record(('R',k),0,{0,1,end,end+1},w)
            # First build the right pair, then the left pair with the right fixed.
            for z,K in [(end,set()),(0,{end,end+1})]:
                todo = {z:w}
                while todo:
                    h = max(todo)
                    r = todo.pop(h)
                    if not K or min(K)-(h+1)>self.m:
                        # Exact geometric tail, with no more interaction with K.
                        for l,v in c.items():
                            self.pair_step(0,l,set(),r*a**h*v/B)
                    else:
                        for l,t in pi.items():
                            self.pair_step(h-l,l,K,r*t*a**(h-l))
                            todo[h-l] = todo.get(h-l,0)+r*t

    def totals(self):
        ret = defaultdict(Q)
        for (e,_),w in self.mass.items():
            ret[e] += w
        return ret

    def check(self):
        # Global free-spin negation leaves every odd-shape score unchanged.
        for S in [(0,)]+list(shapes(self.m)):
            value = Q(0)
            for (e,K),w in self.mass.items():
                value += w*row_score(S,e,K,self.a)
            require(value==0,S,value)


def example(a,b,m):
    x,y = 1/a,1/b
    q,t = x*y,a/b
    d0 = (x+y+3*q-1)/(3+x+y-q)
    def T(k):
        return sum(t**j for j in range(k+1))
    def d(k):
        return x*(1-1/T(k))
    k = next(j for j in range(2,100) if d(j)>d0)
    theta = (d(k)-d0)/(d(k)-d(1))
    require(0<theta<1)
    mix = {1:theta*x/T(1),k:(1-theta)*x/T(k)}
    p = sum(mix.values())
    qs = {j:q**j*sum(w for i,w in mix.items() if i>=j) for j in range(1,k+1)}
    rs = {j:q**(j+1)*w/(1-q) for j,w in mix.items()}
    law = Law(a,m)
    law.transport(p,qs,rs)
    law.check()
    want = {P:p,**{('Q',j):w for j,w in qs.items()},**{('R',j):w for j,w in rs.items()}}
    require(law.totals()==want)
    print("Ratios",a,b,"widths",1,k,"span",m,"odd shapes including singleton",
          1+len(list(shapes(m))),"event contexts",len(law.mass))
    if m!=3:
        return
    extra = Law(a,m)
    U = list(range(-m,0))+list(range(2,m+2))
    for bits in product((0,1),repeat=len(U)):
        extra.support_cycle([x for x,t in zip(U,bits) if t])
    extra.check()
    s = extra.totals()
    epsilon = min(p/s[P],rs[1]/s['R',1])/2
    final = Law(a,m)
    final.transport(p-epsilon*s[P],qs,{**rs,1:rs[1]-epsilon*s['R',1]})
    for key,w in extra.mass.items():
        final.mass[key] += w*epsilon
    require(final.totals()==want)
    final.check()
    count = len([1 for (e,_),w in final.mass.items() if e==P and w>0])
    require(count==2**len(U))
    print("Positive P contexts",count,"exact support cycles",2**len(U))


def check_snake(m,cols,rows):
    w,h = 2*m+12,2*m+11
    width = w*cols
    east = tile(1,w)
    west = [(x,4-y) for x,y in reversed(east)]
    points = [(-1,2)]
    for r in range(rows):
        y = 2+r*h
        for j in range(cols):
            left = w*(j if r%2==0 else cols-1-j)
            points.extend((left+x,r*h+b) for x,b in (east if r%2==0 else west))
        if r+1<rows:
            for i in range(h):
                x = width+i%2 if r%2==0 else -1-i%2
                points.extend([(x,y+i),(x,y+i+1)])
    points.extend([(-1,y),(-1,y-1),(-2,y-1),(-2,y-2)])
    for i in range(y-4):
        x = -3-i%2
        points.extend([(x,y-2-i),(x,y-3-i)])
    require(len(points[1:-1])==len(set(points[1:-1])))
    T = signed(points)
    for x,y in east:
        require(T[x,y]==-T[x,h+4-y])
    for S in shapes(m):
        J = {1+i for i in S[1:]}
        pairs = {(tuple(sorted(A-min(B) for A in B)), min(B))
                 for B in [J|{r} for r in (0,1)] if max(B)-min(B)<=m}
        require((S,1) in pairs and
                all(a==1 or T2[-1]==S[-1]+1 for T2,a in pairs))


if __name__=="__main__":
    for m in (2,3,5,8):
        for c,r in [(1,2),(2,4),(7,6)]:
            check_snake(m,c,r)
    print("Reversed reflected snakes",12)
    example(Q(3,2),Q(4,3),3)
    example(Q(4),Q(9,8),6)
    example(Q(9,8),Q(4),6)
    example(Q(7,4),Q(7,4),7)
    print("PASS")
