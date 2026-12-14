"""Certificate for all Pareto-minimal uniform cutoffs in CORNERS.md.

Requires the small representatives table in ../budget/data (or --reps PATH).
The main joint verifier supplies all trajectory and aggregate prerequisites.
"""
from __future__ import annotations
import argparse
import csv
import gzip
from pathlib import Path

import check_joint as cj
import check_six as six
import check_strips as cs
require=cs.require
CAP=(21826,42522,69122,91844,109665)
X=(26175,59497,89544,133787,174218)
W=(34715,77985,117828,174761,226462)
WPLUS=(34722,78001,117852,174797,226509)

def reps(path):
    cap=[0]*5
    global_max=[0]*6
    sixth=[]
    with gzip.open(path,'rt',encoding='ascii') as f:
        rows=csv.DictReader(f)
        for i,row in enumerate(rows,1):
            z=[int(row[f'N{r}']) for r in range(5,11)]
            global_max=list(map(max,global_max,z))
            if z[0]<=5348:
                cap=list(map(max,cap,z[1:]))
            if z[1]==34715:
                sixth.append(tuple(int(row[key]) for key in ('mask','x','y','N5','k')))
    require(i==27032,"representative count")
    require(tuple(cap)==CAP,"low-cost caps")
    require(tuple(global_max)==(8630,)+cj.PEAKS[:5],"global caps")
    require(sixth==[(0xB2F3,-92,-75,8605,0)],"fixed six-letter equality")
    require(all(4542<v for v in CAP),"inactive orbit")
    print(f'PASS. {i:,} representatives, caps at N5<=5348 and full-range fixed maxima.')

def fixed_witnesses():
    for m,x,y,e,f,s in ((0xB2F3,-92,-75,320197,8605,34715),
                       (0x0CA3,20,-5,300655,8630,None)):
        N,_=cs.measure(cs.run(m,x,y,e).word)
        require(N[5]==f and (s is None or N[6]==s),"finite obstruction")
        require(m not in {a[0] for a in cs.SHORT}|{0x4238,0x597F},"endpoint identity")
    print('PASS. Both obstructing finite placements, including permanent-tail checks.')

def sufficiency(branches):
    by_name={b.name:b for b in branches}
    x=by_name['S453A'].endpoint(3823,7221)
    w=by_name['S6E3E'].endpoint(5348,8885)
    wp=by_name['S6E3E'].endpoint(5349,8887)
    require((x.n,w.n,wp.n)==(3538,4372,4373),"low rectangle placements")
    for z,tab in [(x,X),(w,W),(wp,WPLUS)]:
        require(tuple(z.score(r) for r in range(6,11))==tab,"low rectangle scores")
    require(all(x>c for x,c in zip(X,CAP)),"budget-limited")
    require(W[0]==cj.PEAKS[0] and all(w>p for w,p in zip(W[1:],cj.PEAKS[1:5])),
            "radius-limited equality")
    require(all(w>p for w,p in zip(WPLUS,cj.PEAKS[:5])),"radius-limited strict")
    require(by_name['S6E3E'].endpoint(8630,15449).score(5)==8630,"fill to 8630")
    require(by_name['L2'].endpoint(8631,1930).score(5)==8631,"beat 8630")
    high=by_name['L9'].endpoint(8717,1664)
    require(high.n==75 and high.score(5)==8717,"high rectangle")
    require(all(high.score(r)>p for r,p in enumerate((8630,)+cj.PEAKS,5)),"through 21")
    require(high.score(22)==324017 and max(U+p*(1456+103) for p,U in enumerate(six.E0))
            ==320197<high.score(22),"lengths 22..103")
    require(high.corners()[0]>72588 and high.score(104)==359452+4*104,"high line")
    for p,U in enumerate(six.E0[:6]):
        for r in (104,72588):
            require(359452+4*r>U+p*(1456+r),"large windows")
            require(high.score(r)==359452+4*r,"high line value")
    require(52*1664>72588,"late ordinary")
    require(max(U+1456*p-130164-(6-p)*72589 for p,U in enumerate(six.E0[:6]))<0,
            "late ordinary margin")
    print('PASS. Simultaneous dominance in every listed rectangle.')

def necessity(branches):
    # The ordinary endpoint has a constant N5 and N6 here. Larger budgets
    # at R=1663 no longer increase any feasible endpoint index.
    for B,R,r,score,label in (
        (8716,8884,6,34714,'L9@74'),
        (8716,8886,6,34715,'S6E3E@4372'),
        (8630,15448,5,8629,'S6E3E@7653'),
        (10**6,1663,6,34714,'L9@74'),
    ):
        menu=cj.value_menu(branches,B,R)
        require(len(menu)==28,("menu",B,R))
        require(cj.leaders(menu,r)==(score,(label,)),("obstruction",B,R,r))
        if R==1663:
            require(all(z.n==(R-z.branch.radius)//z.branch.step for z in menu),
                    "unrestricted radius 1663")
    require(cj.MINIMUM[5]<=3822<cj.MINIMUM[6],"ordinary lower boundary")
    print('PASS. All boundary obstructions and the 3822 ordinary competitor.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reps',type=Path,default=cs.HERE.parent/'budget/data/representatives.csv.gz')
    args=p.parse_args()
    reps(args.reps)
    cs.reference()
    fixed_witnesses()
    branches=cj.get_branches()
    sufficiency(branches)
    necessity(branches)

if __name__=='__main__':
    main()

