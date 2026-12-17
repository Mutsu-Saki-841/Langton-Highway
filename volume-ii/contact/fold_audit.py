"""Independent checks for the fold integrals.
For the geometry use a lattice walk along each candidate spur and
finite differences to recover vertex values. For the analysis, split
the integral into simplexes of dimension d+1 BEFORE integrating.
"""
from collections import Counter
from itertools import permutations,product,combinations_with_replacement
from math import prod
import argparse
from fold import F, ROOT, rows, layer, need, add
from bends import simplex

def simple(q):
    sites=set()
    for p,z in zip(q,q[1:]):
        d=(z-p)/abs(z-p)
        for k in range(int(abs(z-p))):
            a=p+d*k
            if a in sites:return None
            sites.add(a)
    if q[-1] in sites:return None
    sites.add(q[-1])
    return sites

def geometry(n):
    # Evaluate on rank coordinates doubled, and on their sum with
    # each individual vertex. All orders remain strict.
    L=n+1
    ct=Counter();tot=Counter()
    for order in permutations(range(1,L)):
        if any((u<v)!=(i%2==0) for i,(u,v) in enumerate(zip(order,order[1:]))):continue
        for signs in product([1,-1],repeat=n):
            def make(t):
                width=2*L+int(t>=0)
                q=[0j];z=0j
                for i,r in enumerate(order):
                    b=2*r+int(0<=t<r)
                    s=signs[i-1] if i else 1
                    z=complex(b*s,z.imag) if i%2==0 else complex(z.real,(width-b)*s)
                    q.append(z)
                u=signs[-1] if n else 1
                q.append(complex(z.real,u*(width-abs(z.real))) if n%2 else
                         complex(u*(width-abs(z.imag)),z.imag))
                return q,width
            orig,_=make(-1)
            if not simple(orig):continue
            d=[(q-p)/abs(q-p) for p,q in zip(orig,orig[1:])]
            turn=[7 if w/u==1j else 5 for u,w in zip(d,d[1:])]
            W=prod(turn)
            choices=[(0,-1j,W)]
            for i,c in enumerate(turn,1):
                choices.extend([(i,d[i-1],7*W//c),(i,-d[i],(12-c)*W//c)])
            vals=[]
            for t in range(-1,L):
                q,size=make(t)
                sites=simple(q);need(sites)
                vals.append([])
                for j,s,w in choices:
                    z=q[j];k=0
                    while True:
                        z+=s;k+=1
                        if z in sites or abs(z.real)+abs(z.imag)>=size:break
                    vals[-1].append((len(sites)-1,k))
            for a,(_,_,w) in enumerate(choices):
                T,g=vals[0][a];cells=[]
                for v in vals[1:]:
                    t,k=v[a];t-=T;k-=g
                    need(t%2==1 and 0<=k<=2)
                    cells.append(3*(t//2)+k)
                key=tuple(sorted(cells))
                ct[key]+=1;tot[key]+=w
    return {k:(n,tot[k]) for k,n in ct.items()}

def evaluate(ex,d):
    # k belongs to one of the consecutive intervals of length g_i*t_i.
    table=Counter()
    for row,(_,w) in ex.items():
        l=tuple(1+2*(p//3) for p in row)
        g=tuple(p%3 for p in row)
        for i,r in enumerate(g):
            if r==0:continue
            x=l[:i+1]+l[i:]
            y=g[:i+1]+tuple(0 for _ in g[i:])
            c=F(w*r,2**(d+1))
            full=tuple(sorted(F(13*t,2)+18*h for t,h in zip(x,y)))
            add(table,full,c)
            knots=tuple(F(11*t+22*h) for t,h in zip(x,y))
            weights=[F(9*t,2)+4*h for t,h in zip(x,y)]
            for j in range(4-d):
                for m in combinations_with_replacement(range(len(x)),j):
                    key=tuple(sorted(knots+tuple(knots[p] for p in m)))
                    add(table,key,-c*prod(weights[p] for p in m))
    result=Counter()
    for k,w in table.items():
        for key,q in simplex(k).items():add(result,key,w*q)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--last',type=int,default=6)
    a=p.parse_args()
    for d,n,ex in rows(ROOT/'fold.txt.gz'):
        if d>a.last:break
        need(ex==geometry(d),d,'geometry')
        need(dict(evaluate(ex,d))==dict(layer(d,ex)),d,'integral')
        print(d,n,len(ex),'all counts and rational coefficients agree',flush=True)
    print('OK')
