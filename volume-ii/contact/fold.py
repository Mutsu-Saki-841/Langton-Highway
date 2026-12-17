"""Integrate fold.cpp count tables over the simplexes of SIMPLE.md.
We leave the length along a spur free up to its first obstruction. All
polynomial coefficients and exponents are computed as rational numbers.
"""
import argparse,gzip
from pathlib import Path
from collections import Counter
from itertools import product
from math import factorial,prod
from fractions import Fraction as F
from transverse import ROOT,need,value,add,load_table

def reference():
    ct=Counter()
    for l in (ROOT/'bends.txt').read_text(encoding='ascii').splitlines():
        if l.startswith('B '):
            d,g,n,w,*f=map(int,l.split()[1:])
            ct[d,tuple(f),0]+=n;ct[d,tuple(f),1]+=w
    return ct

def rows(path):
    old=reference()
    d=0;basic=Counter();extras={}
    with (gzip.open(path,'rt',encoding='ascii') if path.suffix=='.gz' else path.open(encoding='ascii')) as data:
        for line in data:
            tag,*s=line.split()
            nums=list(map(int,s))
            need(nums[0]==d)
            if tag=='end':
                need(len(nums)==1 and basic=={(k,b):w for (j,k,b),w in old.items() if j==d})
                n=sum(v for (k,b),v in basic.items() if not b)
                need(sum(t for t,w in extras.values())==(2*d+1)*n)
                yield d,n,extras
                d+=1;basic=Counter();extras={}
                continue
            _,n,w,*a=nums
            need(len(a)==d+1 and n>0 and 5**d*n<=w<=7**d*n)
            k=tuple(a)
            if tag=='S':
                need(sum(a)==d+1 and (k,0) not in basic)
                basic[k,0]=n;basic[k,1]=w
            else:
                need(tag=='E' and k not in extras and a==sorted(a) and a[0]>=0 and a[-1]<=3*d+2)
                need(sum(i%3 for i in a)>0)
                extras[k]=n,w
    need(not basic and not extras and d>=4)

def marked(tab,w,t,g,b,c,i=0,j=0):
    # Knots are multiplied by two. Integrate (T^i/i!)(g^j/j!)
    # by adding duplicate factors in the Laplace transform.
    k=tuple(b*u+c*v for u,v in zip(t,g))
    if not (i+j):
        add(tab,tuple(sorted(k)),w)
        return
    for ids in product(range(len(t)),repeat=i+j):
        f=prod(t[z] for z in ids[:i])*prod(g[z] for z in ids[i:])
        if not f:continue
        f*=prod(factorial(n) for n in Counter(ids).values())
        new=tuple(sorted(k+tuple(k[z] for z in ids)))
        add(tab,new,w*F(f,factorial(i)*factorial(j)))

def reduce_knots(tab):
    # Collect the coefficients BEFORE applying each difference. Remove
    # one largest or one smallest knot and use shorter lists recursively.
    raw=Counter(tab)
    out=Counter()
    while raw:
        nxt=Counter()
        for k,w in raw.items():
            if k[-1]==k[0]:
                add(out,(F(k[0],2),len(k)-1),F(w,factorial(len(k)-1)))
            else:
                q=F(2*w,k[-1]-k[0])
                add(nxt,k[:-1],q);add(nxt,k[1:],-q)
        raw=nxt
    return out

def layer(d,extras,straight=4):
    tab=Counter()
    b=22-straight
    for k,(n,w) in extras.items():
        t=tuple(2*(a//3)+1 for a in k)
        g=tuple(a%3 for a in k)
        w=F(w,2**(d+1))
        marked(tab,w/b,t,g,13,0)
        marked(tab,-w/b,t,g,13,2*b)
        # Remove the J<=4 terms. i straight events on the main route,
        # j in the two directions on the spur. Integrate the latter first.
        for i in range(4-d):
            for j in range(4-d-i):
                v=w*F(9,2)**i*F(straight,22)**j/22
                marked(tab,-v,t,g,22,0,i)
                for h in range(j+1):marked(tab,v*22**h,t,g,22,44,i,h)
    return reduce_knots(tab)

def run(file,straight=4,show=True):
    tab=Counter()
    for d,n,ex in rows(file):
        chunk=layer(d,ex,straight)
        for k,w in chunk.items():add(tab,k,w)
        if show:
            z=value(chunk,F(1,4))[0]
            need(z>=0)
            print('turns',d,'paths',n,'with one spur',n*(2*d+1),'profiles',len(ex),
                  'layer',float(z),'cumulative',float(value(tab,F(1,4))[0]),flush=True)
    return tab

def report(extra,ratios,save=None):
    out=load_table(ROOT/'crossing.txt')
    for k,w in extra.items():add(out,k,w)
    if save:
        save.write_bytes(''.join(f'{l} {i} {w}\n' for (l,i),w in sorted(out.items())).encode('ascii'))
    for t in ratios:
        x=F(t)/4;need(x>=0)
        lo,hi=value(out,x);y,z=value(extra,x)
        need(0<=lo<=hi<=1+F(1,10**25) and y>=-F(1,10**25))
        print('m/R',t,'one spur',float(y),'lower (floor to 12 digits)',int(lo*10**12))
    print('OK')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--table',type=Path,default=ROOT/'fold.txt.gz')
    p.add_argument('--bare',action='store_true',help='disallow straight events on the two spur segments')
    p.add_argument('--save',type=Path)
    p.add_argument('ratios',nargs='*')
    a=p.parse_args()
    report(run(a.table,0 if a.bare else 4),a.ratios or ['1/10','1/2','1','2','4'],a.save)
