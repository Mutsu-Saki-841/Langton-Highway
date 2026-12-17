"""A lower bound including transverse crossings. Does not sample paths.
The input count tables come from the original and -DTRANSVERSE builds of
bends.cpp. All integrations and rounding checks use rational arithmetic.
"""
import argparse
from collections import Counter
from itertools import product
from fractions import Fraction as F
from pathlib import Path
from bends import ROOT,inventory,total,need,value,add
from routes import data,plus,rot,phase,phase_bounds

def reduction(show=True):
    phase_bounds(show)
    # Distribution in Z^2/Lambda expressed in canonical representatives.
    _,_,turns,end,_=data()
    def dist(ops):
        z=Counter({(0,0):1})
        for op,h in ops:
            nxt=Counter()
            for (x,j),w in z.items():
                for i in turns[op]:
                    nxt[phase(plus((x,x+j),rot(end[i][:2],h)))]+=w
            z=nxt
        return z
    bound=F(36,125)
    for s in (1,-1):
        tri=[(s,s*k) for k in range(3)]
        z=dist(tri)
        key=phase(rot((-1,-4),3*s))
        need(z[key]==(78 if s==1 else 36))
        if show:print('three',s,'loss without straight labels',z[key],z.total())
        if s==1:
            need(F(max(z.values()),z.total())<bound)
            continue
        # The largest atom of a sum cannot increase with another
        # independent label. For a single extra right turn, use rearrangement.
        need(F(3*39+3*36+26,7*125)<bound)
        five=dist([(s,s*k) for k in range(5)])
        need(F(max(five.values()),five.total())<bound)
        for a,b in product(range(2),repeat=2):
            p=dist(tri+[(0,a)])
            q=dist(tri+[(0,a),(0,b)])
            need(F(p[key],p.total())<bound and F(max(q.values()),q.total())<bound)
    return 1-bound

def increment(file,factor,show=True):
    ref=list(inventory(ROOT/'bends.txt'))
    out=Counter()
    for n,(u,v),z in inventory(file,True):
        base=Counter()
        for w in ref[n][1]:
            for k,a in w.items():add(base,k,a)
        need(dict(u)==dict(base) and z[0]==sum(ref[n][2]),'no-crossing mismatch',n)
        if n<3:need(not z[1] and not v)
        total(out,{k:t*factor for k,t in v.items()},n)
        if show:print('turns',n,'simple',z[0],'crossing',z[1],
                      'cumulative mass at m/R=1',float(value(out,F(1,4))[0]))
    return out

def load_table(file):
    tab=Counter()
    for line in file.read_text(encoding='ascii').splitlines():
        a,b,c=line.split()
        add(tab,(F(a),int(b)),F(c))
    return tab

def combine(out,ratios,save=None):
    terms=load_table(ROOT/'simple.txt')
    for k,w in out.items():add(terms,k,w)
    if save:
        save.write_bytes(''.join(f'{l} {i} {w}\n' for (l,i),w in sorted(terms.items())).encode('ascii'))
    for t in ratios:
        x=F(t)/4;need(x>=0)
        lo,hi=value(terms,x);y,z=value(out,x)
        need(0<=lo<=hi<=1+F(1,10**25) and y>=-F(1,10**25))
        print('m/R',t,'crossings',float(y),'lower (floor to 12 digits)',int(lo*10**12))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--table',type=Path,default=ROOT/'transverse.txt')
    p.add_argument('--save',type=Path)
    p.add_argument('ratios',nargs='*')
    a=p.parse_args()
    combine(increment(a.table,reduction()),a.ratios or ['1/10','1/2','1','2','4'],a.save)
    print('OK')
