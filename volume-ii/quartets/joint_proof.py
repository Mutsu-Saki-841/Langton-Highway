"""Full equality of two four-simplex mixtures and the high corner law.
The transform of each simplex is a product of five reciprocal linear forms.
No floating point, numerical sampling or interpolation.
"""
from collections import Counter,defaultdict
from math import lcm
from fractions import Fraction as Q
from pathlib import Path
from hashlib import sha256
from volume import load,query,require

ROOT=Path(__file__).resolve().parent
A=Q(2427,5)
B=Q(618,5)
HIGH=Q(833,9)
MASS=Q(5,8412921)

def numerator(law,den,s,w):
    # Polynomial in two formal variables. The inputs are scaled by s and
    # probabilities by w so that all intermediate coefficients are integers.
    tab=defaultdict(int)
    forms={(a,b):(int(a*s),int(b*s)) for a,b in den}
    for vs,p in law:
        c=Counter(vs)
        require(w*p==int(w*p) and c<=den)
        f={(0,0):int(w*p)}
        for v in sorted((den-c).elements()):
            x,y=forms[v]
            if not (x or y):continue
            # Reverse degree order permits multiplication in place.
            for i,j in sorted(f,key=lambda ij:sum(ij),reverse=True):
                if x:f[i+1,j]=f.get((i+1,j),0)-x*f[i,j]
                if y:f[i,j+1]=f.get((i,j+1),0)-y*f[i,j]
        for key,a in f.items():tab[key]+=a
    return {k:v for k,v in tab.items() if v}

def compare(law,other):
    both=law+other
    den=Counter()
    for z,p in both:
        require(len(z)==5 and p>0 and all(x>=0 and y>=0 for x,y in z))
        den|=Counter(z)
    s=lcm(*(x.denominator for v in den for x in v))
    w=lcm(*(p.denominator for z,p in both))
    p=numerator(law,den,s,w)
    require(p==numerator(other,den,s,w) and p[0,0]==w)
    raw=''.join(f'{i} {j} {p[i,j]}\n' for i,j in sorted(p)).encode('ascii')
    print('mixture sizes',len(law),len(other),'knots',len(den),'common degree',sum(den.values())-den[0,0])
    print('coordinate scale',s,'weight scale',w,'monomials',len(p),'max degree',max(i+j for i,j in p))
    print('identical cleared numerator SHA256',sha256(raw).hexdigest())

def high(law):
    highrows=[(z,w) for z,w in law if any(x>468 or y>HIGH for x,y in z)]
    expected=((0,0),(104,0),(104,0),(208,0),(A,B))
    require(highrows==[(expected,MASS)])
    # The exact closed support follows by including a maximal base in
    # each positive class and checking containment of all other bases.
    support={};segments=[];pos=Q();sx=Q();sy=Q()
    for z,p in law:
        zeros=[x for x,y in z if not y]
        tip=set((x,y) for x,y in z if y)
        if not tip:
            segments.append((min(zeros),max(zeros)))
            require(max(zeros)<=468)
            continue
        pos+=p
        sx+=p*sum(x for x,y in z)/5
        sy+=p*sum(y for x,y in z)/5
        require(len(tip)==1 and zeros)
        v=tip.pop()
        if 0 in zeros:support[v]=max(support.get(v,0),max(zeros))
    for z,p in law:
        for v in z:
            if v[1]:
                require(max(x for x,y in z if not y)<=support[v])
    axis=0
    for a,b in sorted(segments):
        require(a<=axis)
        axis=max(axis,b)
    require(axis==468 and len(support)==4 and pos==Q(1391,8412921))
    print('axis [0,468], nonzero mass',pos,'positive component means',sx/pos,sy/pos)
    for (x,y),d in sorted(support.items()):print('triangle tip',x,y,'base [0,',d,']')
    print('top knot',A,B,'weight',MASS)
    for z in [Q(100),Q(118),Q(123)]:
        tail=MASS*(1-z/B)**4
        require(query(law,0,z)==tail)
        lower=A*z/B
        upper=A*z/B+208*(1-z/B)
        require(query(law,lower,z)==tail)
        print('Y >=',z,'tail',tail,'X minimum',lower,'section maximum',upper)
    for z in [469,475,480]:
        p=MASS*(A-z)**4/(A*(A-104)**2*(A-208))
        require(query(law,z,0)==p)
        print('X >=',z,'tail',p)

if __name__=='__main__':
    law=load(ROOT/'joint.txt')
    compare(law,load(ROOT/'pulling.txt'))
    high(law)
    print('OK')
