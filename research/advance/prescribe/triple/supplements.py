"""Extra, independent period families used on the parent progressions."""
from fractions import Fraction
from math import gcd
from functools import lru_cache
from pathlib import Path
import sys
from three_case import GAPS,windows
from compact import witness as short_wave, reductions,check,lines
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'cascade-cross'/'alt'))
import alt_query
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'cascade-cross'/'late'))
import late_query
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'cascade-cross'/'west'))
import west_query
FULL=(late_query,west_query)

def witness(r,n):
    """Only used on the baseline gaps. The two-site lower bound holds there."""
    a=short_wave(r,n)
    b=alt_query.witness(r,n)
    candidates=[] if a is None else [a]
    for label,s in (('alternative',b),('late',late_query.witness(r,n)),('west',west_query.witness(r,n))):
        if s is not None:
            candidates.append(dict(r=r,n=n,sites=s['sites'],mass=3,entry=s['entry'],
                phase=s['phase'],method=label,row=s['root'],copies=s['q']))
    return min(candidates,key=lambda z:z['entry'],default=None)

def remaining(n):
    return [r for r in windows(n) if witness(r,n) is None]

def verify():
    first=None
    rho=Fraction()
    extra=alt_query.remaining()
    check(set(extra)==set(lines(GAPS)))
    methods={};choices=set()
    closure=late_query.closed()|west_query.closed()
    check(len(closure)==35 and closure<=set(extra))
    active=[]
    for r,a,p in lines(GAPS):
        for b,t in alt_query.classes(r).items():
            if any((a-u)%gcd(b,p)==0 for u in t):
                check(gcd(29,b//gcd(b,p))==1)
                choices.add(b)
        removed=reductions(r,a,p)
        hits=[]
        for z in late_query.bank()+west_query.bank():
            d=z.step(r)
            if (a-z.cost(r))%gcd(p,d)==0:hits.append((d,z.cost(r)))
        check(bool(hits)==((r,a,p) in closure))
        if hits:check(any(p%d==0 and a>=q and (a-q)%d==0 for d,q in hits))
        if (r,a,p)not in closure:
            rho+=Fraction(29-len(removed),29*p)*extra[r,a,p]
            active.append((r,a,p))
        else:check(any(f.witness(r,a) is not None for f in FULL))
        for j in range(29):
            n=a+p*j
            s=witness(r,n)
            if not j:
                key='open' if s is None else s['method']
                methods[key]=methods.get(key,0)+1
            if s is None:
                check(j not in removed)
                if first is None or n<first[0]:first=n,r
            else:
                check(s['mass']==3 and s['r']==r and s['n']==n)
    check(first is not None and first[0]<min(a+29*p for r,a,p in lines(GAPS)))
    print('remaining parents',len(active),'widths',len(set(r for r,a,p in active)), 'max width',max(r for r,a,p in active))
    print('active additional slopes',len(choices),'first terms',methods)
    print('first unsettled total, width',first)
    print('density',rho,format(float(rho),'.12g'))
    print('PASS')

if __name__=='__main__':verify()
