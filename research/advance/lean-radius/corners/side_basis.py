"""Minimal universal budget lists and all exceptional large budgets.

Use --replay to rerun the two distinct physical witnesses for each
exceptional row and at several points on the unbounded progression.
"""
from __future__ import annotations

import argparse
import csv
import sys

from side import (HERE,SIX,R0,MIN,STOP,CHEAP,menu,check,load,menu_bands,
                  short_winners,large_budget,line,answer)

# k=floor(R/2), d=max(0,z-864-52*(R mod 2)), closed budget interval.
SPECIAL=[
    (562,76,6207,6763), (754,92,7082,7093), (765,44,7145,7156),
    (767,96,7157,7281), (778,48,7220,7344), (789,0,7283,7333),
    (806,68,7236,7396), (834,99,7387,7585), (845,51,7450,7648),
    (878,68,7572,7638)
]
SQUARE=[199,200,201,203,204,205,208,209,218,226,309,315]
UNION=[199,200,201,203,204,205,208,209,218,224,227,230,261,262,309,315,376]
CHOICES=[(206,207),(225,226),(310,314)]
WITNESSES=HERE/'side-basis.csv'


def requirements(domain):
    base=[SQUARE,UNION,sorted(set(SQUARE+UNION))][domain]
    groups=[CHOICES[:1],CHOICES,CHOICES[::2]][domain]
    return {frozenset([b]) for b in base}|{frozenset(range(a,b+1)) for a,b in groups}


def least(observed):
    return {s for s in observed if not any(t<s for t in observed)}


def forced():
    records=[]
    all_seen=[]
    two={}
    rows=load()
    for union in (False,True):
        samples={}
        for parity in (0,1):
            bands=list(menu_bands([t for t in rows if union or t[1]<65536],union,parity))
            high=0
            first=0
            # Beyond this last cut only 199 and/or 225,226 remain.
            for z in range(MIN,1591):
                top,ranges=short_winners(bands,z)
                where={i for lo,hi in ranges for i in range(lo,hi+1)}
                if top==2:
                    where.update(CHEAP[union])
                    d=max(0,z-864-52*parity)
                    check(d<=104,'small loss')
                    two.setdefault((parity,d),z)
                high=max(high,max(where))
                first=max(first,min(where))
                R=R0+parity
                samples.setdefault(frozenset(where),(int(union),R,52*R-z,z,top))
            check((high,first)==[[(1368,315),(1398,315)],[(1188,315),(1343,376)]][union][parity],
                  'low budget endpoints')
        req=least(samples)
        check(req==requirements(union),'minimal alternatives',req)
        all_seen.extend(samples)
        for t in sorted(req,key=min):
            u,R,r,z,top=samples[t]
            row=answer(R,r,union)
            check(row['maximum']==top and row['budget_intervals']==[[min(t),max(t)]],
                  'witness',t)
            records.append((u,R,r,z,top,min(t),max(t)))
    check(least(set(all_seen))==requirements(2),'shared lists')
    for domain in range(3):
        groups=requirements(domain)
        used=set()
        count=1
        for group in groups:
            check(used.isdisjoint(group),'overlap')
            used.update(group)
            count*=len(group)
        print(['square','union','both'][domain],len(groups),'budgets,',count,'minimum lists')
    return records,two


def sparse(two):
    rays=[g for g in menu.positive() if g.k==10]
    for g in rays:
        overhead=g.raw[0]-2532-63*((g.e-125320+6911)//6912)
        check(overhead>0 or (g.raw[0],g.e,max(-g.x,-g.y))==(2532,125320,154),
              'cheapest branch')
    check(20*125320+6912*(2044-173)>20*(312*2044+130476),'radius')
    for parity in (0,1):
        for d in range(105):
            z=864+52*parity+d
            check(line(SIX,parity,z)==130476-312*parity-d,'loss')
        check((parity,20) not in two and (parity,68) in two,'coincidence gate')
    check([(k,d) for k in range(144) for d in range(105)
           if (624*k+5156-d)%6912==0]==[(14,68),(25,20)],'residue')
    hits={}
    for R in range(R0,2044):
        e=R%2
        for (parity,d),z in two.items():
            if e!=parity:continue
            pair=large_budget(R,z)
            if pair:
                a,b=pair[0]
                hits.setdefault((R//2,d,a,b),(R,z))
    check(sorted(hits)==SPECIAL,'small-radius crossings',sorted(hits))
    # Every listed row, including d=0, is conditional on P=2.
    for k,d,a,b in SPECIAL:
        for parity in (0,1):
            R=2*k+parity
            z=864+52*parity+d
            check(large_budget(R,z)==[[a,b]],'special pair')
    for j in (7,8,10**20):
        for parity in (0,1):
            R=28+288*j+parity
            z=932+52*parity
            k=2+13*j
            check(52*R-z==524+14976*j and
                  312*R+line(SIX,parity,z)==125320+6912*k and
                  large_budget(R,z)==[[2658+819*j,2720+819*j]],'periodic pair')
    print('Large budgets:',len(hits),'exceptional rows and a progression of period 288.')
    return hits


def replay(hits):
    sys.path.insert(0,str(HERE.parents[2]/'tools'))
    import placement
    n=0
    examples=[(R,z,a) for (_,_,a,b),(R,z) in hits.items()]
    examples.extend((28+288*j,932,2658+819*j) for j in [7,8,37])
    for R,z,B in examples:
        r=52*R-z
        value=312*R+line(SIX,R%2,z)
        where=[]
        k=(R-140)//2
        where.append((SIX[1],-140-2*k,-123-2*k,3823))
        for g in menu.positive():
            if g.k!=10:continue
            j=g.end(B,R)
            if j>=0 and g.score(r,j)==value:
                where.append((g.m,g.x-20*j,g.y-20*j,g.raw[0]+63*j))
        check(len(where)==2,'two witnesses',R,z,B)
        for m,x,y,b in where:
            q=placement.query(m,x,y,lengths=[r])
            check(q['N5']==b<=B and q['N'+str(r)]==value and max(-x,-y)<=R,
                  'physical witness',R,z,B,m,x,y)
            n+=1
    print(n,'physical witness positions replayed.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--replay',action='store_true')
    p.add_argument('--show',action='store_true',help='print the 33 necessity examples')
    args=p.parse_args()
    records,two=forced()
    hits=sparse(two)
    if args.show:
        for row in records:print(','.join(map(str,row)))
    else:
        with WITNESSES.open(encoding='ascii') as f:
            check(records==[tuple(map(int,t)) for t in csv.reader(f)],'necessity witnesses')
    if args.replay:replay(hits)
    print('PASS.')


if __name__=='__main__':main()
