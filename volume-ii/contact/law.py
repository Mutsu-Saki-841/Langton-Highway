"""Exact critical-scale law for the number of black sites ever contacted.
No simulation here. Rebuild from meter.py records, or evaluate the small
mixture table only. Parameter l is m/(4R), not m/R.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import prod, factorial, comb
from decimal import Decimal,localcontext
from functools import lru_cache
import argparse,hashlib
import meter
from meter import ROOT,need
import area,run

def check_masks(shape,end,groups):
    axes=[a for a,m in shape]
    def verify(M):
        V={a for i,a in enumerate(axes) if M>>i&1}
        need(not any(-a in V for a in V))
    verify(end)
    for i,m,x,y in groups:
        verify(m|(1<<i))
        need(0<=y<=x and not (m>>i&1))

def knots(cell,end,q,tab):
    # All clipped positive parts must be affine on the entire simplex.
    # It suffices to check the signs on all its vertices.
    masks={end}
    for j,m,x,y in tab:masks.update((m,m|(1<<j)))
    for m in masks:
        u=[sum(a for j,a in enumerate(pt) if m>>j&1) for pt in cell]
        need(min(u)>=1 or max(u)<=1,'mixed cell',cell,m)
    total=[];earlier=[]
    for v in cell:
        active=sum(t<<j for j,t in enumerate(v))
        a=F(0 if end&active else 11)
        b=F()
        for j,m,x,y in tab:
            if v[j] and not m&active:
                a+=F(x,2*q[j]);b+=F(y,2*q[j])
        need(a>=b>=0)
        total.append(a);earlier.append(b)
    return tuple(sorted(total)),tuple(sorted(earlier))

def single():
    # See ONE.md and one.py. Degree zero is the empty board.
    p=[Counter() for _ in range(5)]
    b=[Counter() for _ in range(5)]
    p[0][(F(11),)]=F(1)
    p[1][(F(11),F(11))]=F(21,2)
    p[1][(F(11),F(33))]=F(1,2)
    b[1][(F(),F(11))]=F(11)
    return p,b

def inventory(folder,stop=run.B+1):
    packets=Counter();counts=Counter()
    dig=hashlib.sha256()
    for i in range(-1,stop):
        vals,h=meter.piece(i,folder)
        dig.update(h)
        for z,end,tab in vals:
            d=len(z.hits)
            cuts=tuple((a,m) for a,m,q,l in z.cuts)
            q=tuple(t[2] for t in z.cuts)
            need(all(a%b==0 for a,b in zip(z.strides,q,strict=True)))
            packets[cuts,q,z.strides,end,tab]+=1
            counts[d]+=1
    print('counts',sorted(counts.items()),'packets',len(packets),'source',dig.hexdigest())
    law,pre=single()
    for (shape,q,h,end,tab),mult in packets.items():
        d=len(shape)
        check_masks(shape,end,tab)
        price=F(mult,2**d*factorial(d)*prod(h))
        for simplex in area.cells(shape):
            a,b=knots(simplex,end,q,tab)
            law[d][a]+=price
            pre[d][b]+=price
    return law,pre

def add(a,k,w):
    a[k]+=w
    if not a[k]:del a[k]

@lru_cache(None)
def dd(t):
    # Divided differences of exp(-l*x), allowing repeated nodes.
    if t[0]==t[-1]:
        r=len(t)-1
        return {(t[0],r):F((-1)**r,factorial(r))}
    out=Counter()
    for x,sign in ((t[1:],1),(t[:-1],-1)):
        for k,v in dd(x).items():add(out,k,sign*v/(t[-1]-t[0]))
    return out

def series(law):
    ans=Counter()
    for z,w in law.items():
        d=len(z)-1
        for k,v in dd(z).items():add(ans,k,(-1)**d*factorial(d)*w*v)
    return ans
def subtract(a,b):
    res=a.copy()
    for k,v in b.items():add(res,k,-v)
    return res
def coef(tab,j):
    return sum((w*(-x)**(j-r)/factorial(j-r) for (x,r),w in tab.items() if r<=j),F())
def expectation(law,p):
    # Integral over simplex, computed independently of the exponential.
    t=F()
    for z,w in law.items():
        h=[1]+[0]*p
        for x in z:
            for k in range(1,p+1):h[k]+=x*h[k-1]
        t+=w*h[p]/comb(len(z)-1+p,p)
    return t

def rows(tab):
    return ''.join(' '.join(map(str,(d,*z,w)))+'\n'
           for d,q in enumerate(tab) for z,w in sorted(q.items())).encode()
def load(path):
    tab=[Counter() for _ in range(5)]
    for row in path.read_bytes().splitlines():
        r,*t=row.decode().split()
        d=int(r);z=tuple(map(F,t[:-1]));w=F(t[-1])
        need(0<=d<=4 and len(z)==d+1 and tuple(sorted(z))==z and z[0]>=0 and w>0)
        need(z not in tab[d]);tab[d][z]=w
    return tab
def formulas(law,pre=None):
    rem=Counter({(F(0),0):F(1)})
    vals=[]
    for d,p in enumerate(law):
        s=series(p)
        need(sum(p.values())==[1,11,66,F(4411,12),F(2804307,1280)][d])
        need(all(coef(s,j)==0 for j in range(d)))
        need(all(coef(s,d+j)==(-1)**j*expectation(p,j)/factorial(j) for j in range(8)))
        print('d',d,'mixtures',len(p),'terms',len(s),'volume',sum(p.values()),
              'visit range',min(k[0] for k in p),max(k[-1] for k in p))
        if pre is not None and d:
            eq=rem==series(pre[d])
            print('prefix transform equal',d,eq)
            need(eq,d,'prefix check')
        vals.append(s);rem=subtract(rem,s)
        need(all(coef(rem,j)==0 for j in range(d+1)))
    c5=coef(rem,5)
    print('fifth coefficient',c5,'at m/R',c5/4**5,'limits',float(c5/4**5))
    parts=[(-1)**(4-d)*expectation(p,5-d)/factorial(5-d) for d,p in enumerate(law)]
    print('first five costs',*parts)
    need(sum(parts)==c5==F(2597085287,192000))
    return vals+[rem]
def evaluate(forms,x):
    x=F(x);need(x>=0)
    with localcontext() as c:
        c.prec=max(48,50+6*len(str(x.denominator)))
        def num(v):return Decimal(v.numerator)/v.denominator
        ans=[]
        for p in forms:
            y=(sum((num(w*x**j)*(-num(x*a)).exp() for (a,j),w in p.items()),Decimal(0))
               if x else num(F(coef(p,0))))
            need(-Decimal('1e-40')<=y<=1+Decimal('1e-40'))
            ans.append(y)
        need(abs(sum(ans)-1)<Decimal('1e-40'))
        print('m/R',4*x,'P(0..4, >=5)',*(f'{max(Decimal(0),v):.12g}' for v in ans))
        # The rational upper bound on c is certified in monotone.py.
        # Thus this is a slightly conservative numerical evaluation.
        a=num(x)
        c_up=Decimal('3.0484975873')
        z=(11-c_up)*a
        t=1 if not z else sum(z**i/factorial(i) for i in range(5))
        extra=(-c_up*a).exp()*(1-(-z).exp()*t)
        print('success lower estimate',f'{1-ans[5]+extra:.12g}')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--records',type=meter.Path)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('ratios',nargs='*',type=F,help='m/R as a rational number')
    a=parser.parse_args()
    target=ROOT/'volumes.txt'
    if a.records:
        law,pre=inventory(a.records)
        if a.write:target.write_bytes(rows(law))
        else:need(rows(law)==target.read_bytes().replace(b'\r\n',b'\n'))
    else:law=load(target);pre=None
    ans=formulas(law,pre)
    raw=rows(ans)
    if a.write:(ROOT/'rates.txt').write_bytes(raw)
    else:need(raw==(ROOT/'rates.txt').read_bytes().replace(b'\r\n',b'\n'))
    for x in a.ratios or [F(0),F(1,10),F(1,2),F(1),F(2),F(4)]:
        evaluate(ans,x/4)
    print('OK')
