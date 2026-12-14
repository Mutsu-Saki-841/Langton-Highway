"""Direct numerical checks of side.py, without slope elimination.

At each selected (R,r), evaluate every entry of the diagonal catalogue,
every individual affordable growth index and all low-cost cohorts.
"""
from __future__ import annotations

import csv
from side import (TABLE,SWITCHES,load,answer,merge,check,menu,late)
from side_basis import SPECIAL,WITNESSES


def cases():
    points=set()
    with TABLE.open(encoding='ascii') as f:
        for u,e,z,_ in csv.reader(f):
            points.add((bool(int(u)),978+int(e),int(z)))
    with WITNESSES.open(encoding='ascii') as f:
        for u,R,r,z,*_ in csv.reader(f):
            points.add((bool(int(u)),int(R),int(z)))
    for (u,e),(a,b) in SWITCHES.items():
        for cut in (a,b,5511):points.add((u,978+e,cut))
    for u in (False,True):
        for k,d,a,b in SPECIAL:
            for e in (0,1):
                points.add((u,2*k+e,864+52*e+d))
                if not d:points.add((u,2*k+e,0))
        for k in (7,9):
            for e in (0,1):points.add((u,28+288*k+e,932+52*e))
    return sorted({(u,R,z+step) for u,R,z in points for step in (-1,0,1)})


def scan(data,score,cohorts,R,r):
    exact={}
    def offer(cost,v,n):
        if cost not in exact or exact[cost][0]<v:exact[cost]=[v,n]
        elif exact[cost][0]==v:exact[cost][1]+=n
    for b,m,x,y,a,p,*t in data:
        n=(R-max(-x,-y))//2
        v=a+p*r-sum(max(r-u-104*n,0) for u in t[:p])-sum(max(u-r,0) for u in t[p:])
        first=max(0,(r-t[0]+103)//104)
        offer(b,v,max(1,n-first+1))
    for g in menu.positive():
        for n in range(1+(R-max(-g.x,-g.y))//(2*g.k)):
            offer(g.raw[0]+g.inc[0]*n,g.score(r,n),1)
    counts=[(b,b,len(w)) for b,w in enumerate(cohorts[:199])]
    best=-1
    keys=sorted(exact)
    for i,b in enumerate(keys):
        v,n=exact[b]
        if v>best:
            best=v
            total=0
        if v==best:total+=n
        # At higher fees even an overestimate by the onset does not win.
        hi=(keys[i+1]-1) if i+1<len(keys) else None
        check(best>score[min(hi if hi is not None else len(score)-1,len(score)-1)],
              'fixed upper bound',b)
        counts.append((b,hi,total))
    top=max(t[-1] for t in counts)
    check(counts[-1][-1]<top,'unbounded budget plateau')
    return top,merge((l,h) for l,h,n in counts if n==top)


def main():
    todo=cases()
    catalog=load()
    for union in (False,True):
        data=[t for t in catalog if union or t[1]<65536]
        score,cohorts=late.fixed(union,cohorts=True)
        for u,R,z in todo:
            if union!=u:continue
            r=52*R-z
            got=scan(data,score,cohorts,R,r)
            ref=answer(R,r,u)
            check(got==(ref['maximum'],ref['budget_intervals']),u,R,r,got,ref)
    print('PASS.',len(todo),'independent boundary samples.')


if __name__=='__main__':main()
