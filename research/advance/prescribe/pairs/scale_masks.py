"""Residue patterns away from the five boundaries n=jr, derived directly from motion tags."""
from functools import lru_cache
from fractions import Fraction
from collections import Counter
from pair_query import motions,require
from math import gcd

PERIOD=6240
ALL=(1<<PERIOD)-1
H=267794

@lru_cache(maxsize=None)
def pattern(modulus,remainder):
    delta=104*modulus
    require(PERIOD%delta==0 and 0<=remainder<delta)
    return (ALL//((1<<delta)-1))<<remainder

def mask(p,e):
    return pattern(p,e%(104*p))

def partial(a,r):
    # Values of one axis beyond its last completely unclipped parameter.
    for x in range((r-max(a))//104+1,(r-min(a)+103)//104+1):
        yield sum(min(104*x,r-u)for u in a)

def patterns(budget=2):
    u=[0]*5
    mixed=[]
    for m in range(1,budget+1):
        for _,e,_,_,_,w,_ in motions(m):
            a,b,c=[[x for t,x in w if t==j]for j in (1,2,3)]
            k,h=len(a),len(w)
            require(k>0 and 1<=h<=5 and h*(max(x for t,x in w)+104)<e<H)
            if b or c:mixed.append((e,a,b,c))
            else:
                # The entire contribution in the interior comes from the initial, free piece.
                q=mask(k,e)
                for j in range(k):u[j]|=q
    out=[]
    for s in range(208):
        r=312000+s
        v=u.copy()
        for e,a,b,c in mixed:
            k,l,h=len(a),len(b),len(c)
            require(l<=2 and k<=2 and h<=1 and (not c or (k,l)in [(1,0),(1,1),(2,1)]))
            f=e
            if c:
                require(c[0]-max(a+b)>208)
                # The joint term is free, then clipped. Its free range has
                # coefficients (2,1), (2,2) or (3,2) before the factor of 104.
                for j in range(k+1):v[j]|=mask(gcd(k+1,l+1),e)
                f+=r-c[0]
            # Long plus long. In the coupled case two active separate axes
            # exclude the first two sections, the lone free axis only the first.
            for j in range(h+int(h==1 and l>0),k+l+h):v[j]|=mask(gcd(k,l),f)
            # One partial axis, the other variable.
            if l:
                for t in partial(a,r):
                    for j in range(k+h,k+l+h):v[j]|=mask(l,f+t)
                for t in partial(b,r):
                    for j in range(l+h,k+l+h):v[j]|=mask(k,f+t)
        out.append(tuple(v))
    return tuple(out)

def divisors(p):
    return [q for q in range(1,p+1)if p%q==0]

def least(x):
    return next(d for d in divisors(len(x))if all(u==v for u,v in zip(x[d:],x)))

def cycle(mask):
    return next(d for d in divisors(PERIOD)if mask==((mask>>d)|(mask<<(PERIOD-d))&ALL))

def compare(v,w):
    positive=negative=0
    for a,b in zip(v,w):
        positive+=(b&~a).bit_count()
        negative+=(a&~b).bit_count()
    return positive,negative

def inspect(m):
    p=patterns(m)
    print('mass at most',m,'distinct patterns',len(set(p)),'least width period',least(p))
    for j in range(5):
        a=[z[j]for z in p];d=[z.bit_count()for z in a]
        print('layer',j,'patterns',len(set(a)),'target periods',sorted(Counter(map(cycle,a)).items()),
              'width period',least(a),'density period',least(d),'range',min(d),max(d))
    if m==1:return
    pairs=[compare(a,b)for i,a in enumerate(p)for b in p[i+1:]]
    print('distinct pairs',len(pairs),'minimum symmetric difference',min(map(sum,pairs)),
          'one-sided',min(min(u)for u in pairs),'inclusion pairs',sum(min(u)==0 for u in pairs))
    nexts=[compare(a,b)for a,b in zip(p,p[1:]+p[:1])]
    for word,d in [('leave',[v for u,v in nexts]),('enter',[u for u,v in nexts]),
                   ('symmetric',list(map(sum,nexts))),('increase',[u-v for u,v in nexts])]:
        print(word,min(d),d.index(min(d)),max(d),d.index(max(d)),
              'average',Fraction(sum(d),len(d)*PERIOD))
    print('differences of adjacent slopes',Counter((a>b)-(a<b)for a,b in nexts))

if __name__=='__main__':
    inspect(1);inspect(2)

