"""Exact finite certificates for SWITCHES.md. Python 3.10+ standard library.

This script uses branch parameters established by check_strips.py,
check_six.py and check_joint.py. It performs no trajectory replay.
"""
from __future__ import annotations
import argparse
import csv
from collections import Counter
from fractions import Fraction as F
from itertools import product

import check_joint as cj
import check_strips as cs
require=cs.require
R0=7221
B0=3823
STAIRS=(
    (425,'453A'),(434,'1437'),(442,'1CE8'),(470,'9606'),
    (478,'9602'),(516,'738C'),(558,'639C'),(752,'A3C8'),
    (880,'1176'),(1019,'E8C1'),(1423,'7DEF'),(1710,'6E3E'),
)
GAPS=(3284,1343,2413,-1120,0,1384,2136,4776,1772,10108)
BASE_Q=75

def short_staircase():
    with (cs.HERE/'short-roots.csv').open(encoding='ascii') as f:
        source={row['mask']:row for row in csv.DictReader(f)}
    short=[]
    for m,x,y,e in cs.SHORT:
        row=source[f'{m:04X}']
        require(int(row['E'])==e and x<y<0,"base")
        short.append((row['mask'],-x,e,int(row['N5']),int(row['L'])))
    require(len(short)==len(source)==17,"short roots")
    require(max(t[1] for t in short)==147 and max(t[2] for t in short)==49799,"short upper")
    require(max(t[3] for t in short)==976 and min(t[4] for t in short)==6389,"short lower")
    cuts=[2*f-rho for _,rho,_,f,_ in short]
    require(min(cuts)==425 and max(cuts)==1811,"staircase boundaries")
    require(('6E3E',141,49799,976,6405) in short and 49799-6405-1==43393,"last stair")
    path=[]
    margin=10**6
    for d in range(min(cuts),max(cuts)+2):
        vals=sorted((e-L-1-116*max(f,(d+rho+1)//2),tag)
                    for tag,rho,e,f,L in short)
        require(vals[-1][0]>vals[-2][0],("short tie",d))
        margin=min(margin,vals[-1][0]-vals[-2][0])
        if not path or path[-1][1]!=vals[-1][1]:
            path.append((d,vals[-1][1]))
    require(tuple(path)==STAIRS,("short staircase",path))
    print(f"PASS. 12 short steps, 1,388 differences checked, minimum lead {margin}.")

def bounds():
    a=min(B0,F(R0,2))
    require(a==F(7221,2) and 116*a-69823-149078>5*105,"crossing lower bound")
    require(116*a+49799-149078<5*(104*a-95115) and 116<5*104,"upper crossing")
    require(104*976-6389-1<95115 and 52*141-1888==5444,"corners")
    require(130164-6*5444>49799 and 624>220,"ordinary after first kink")
    require(6912<63*116 and -9606024<-63*69823,"long exclusion in low d")
    require(220*B0-164921>116*B0-69823 and 220>116,"low d saturation")
    require((1664-154)//20==BASE_Q and (B0-2532)//63==20,"index floors")
    require((154+19)<12*20 and 5444+6982<12*1040,"12-block slack")
    require(125320-sum(i+417 for i in cs.LONG_L)==99864,"residue 4 intercept")
    C=99864-12*6912
    require(C==16920 and (F(2752,20)-110)*R0+C>49799,"radius short")
    require((F(2752,20)-104)*R0+C>174156,"radius ordinary")
    require((125320-174156)%48!=0 and 6912%48==624%48==0,"terminal tie")
    print("PASS. All threshold, radius and ordinary plateau estimates.")

def high_budget():
    """Extend the exact order theorem to the second Pareto rectangle."""
    margin=10**9
    for R in range(1664,2114):
        best=-10**9
        for j,e in enumerate(cs.LONG_E):
            q=min((8717-cj.LONG_COSTS[j])//63,(R-146-2*j)//20)
            cap=e+6912*q
            last=1040*q+6566+104*j
            n104=cap-sum(a+1040*q+104*j+1-104 for a in cs.LONG_L)-138*(j==2)
            best=max(best,min(n104-49799-110*R,cap-149078-6*last,
                              cap-174156-624*((R-140)//2)))
        margin=min(margin,best)
    require(margin==2270,"early high-budget margins")
    require((8717-2532)//63==(2114-154)//20==(2133-154)//20==98,"radius floor")
    require(125320+6912*98-149078-6*(1040*98+6982)==206 and 6912>6*1040,
            "long before saturation")
    require(125320+F(6912,20)*(2114-173)>174156+312*(2114-140) and
            F(6912,20)>312,"long above terminal ordinary")
    require(99864+F(2752,20)*(2114-173)+416>49799+110*2114 and
            F(2752,20)>110,"long above short")
    require(2*8717-7220>1811 and
            43393+116*((2134-141)//2)>149078+5*105,"early crossing")
    require(116*1067+49799-149078<5*(104*1067-95115),"early crossing upper")
    print("PASS. High-budget rectangle from radius 1664, including all 450 early radii.")

def budget_only():
    h_by_j=[set() for _ in range(10)]
    for u in range(63):
        v=[(f-u+62)//63 for f in cj.LONG_COSTS]
        h=[x-v[4] for x in v]
        require(h[3]==(2 if 12<=u<=53 else 1),"budget classes")
        for j,k in enumerate(h):
            h_by_j[j].add(k)
            if j!=4:
                require(k>=1 and 104*j-1040*k<416 and 146+2*j-20*k<=154,"dominance")
    mins=[]
    for j,W in enumerate(h_by_j):
        gap=[125320-cs.LONG_E[j]+2752*k+416*(j-4) for k in W]
        mins.append(min(gap))
        if j==3:
            require(sorted(gap)==[-1120,1632],"residue 3")
        elif j!=4:
            require(min(gap)>0,"budget strict")
    require(tuple(mins)==GAPS,"budget gaps")
    e3,e4=cs.LONG_E[3]-6912,cs.LONG_E[4]
    c3=tuple(a-727 for a in cs.LONG_L)
    c4=tuple(a+417 for a in cs.LONG_L)
    require((e3,e4)==(121864,125320),"budget intercepts")
    require(c3==(4502,5262,5278,5838) and c4==(5646,6406,6422,6982),"corners")
    require(e3-e4-c3[-1]+sum(c4)==16162 and
            c3[2]<5387<F(16162,3)<5388<c4[0]<c3[-1],"residue jump")
    require((149078-43393)%4==1 and 5%4==1,"triple tie phase")
    require(all(a%8==6 for a in c3+c4),"corner congruences")
    require(e3%8==e4%8==6912%8==0 and (149078+6*3)%8==0,"count congruences")
    require(e3%3==e4%3==1 and 6912%3==0 and 149078%3==2,"onset congruences")
    print("PASS. All 63 budget residues, the unique 3-to-4 switch, no triple tie.")

def normalized():
    """Distinct offset vectors with a concrete witness for each."""
    classes={}
    for l,eta in product(range(63),range(20)):
        h=[(f-l+62)//63 for f in cj.LONG_COSTS]
        k=[(146+2*j-eta+19)//20 for j in range(10)]
        require(min(k)>=7 and max(k)<=9 and max(h)<=64,"offset caps")
        require(32<=h[4]-k[4]<=34,"radius threshold")
        for D in range(h[4]-k[4],58):
            raw=[max(a,D+b) for a,b in zip(h,k)]
            offset=tuple(t-min(raw) for t in raw)
            require(0<=min(offset)<=max(offset)<=24,"offset range")
            classes.setdefault(offset,(l,eta,D))
    require(len(classes)==320,"number of normalized classes")
    return classes

def long_menu(off,Q):
    menu=[]
    for j,(e,k) in enumerate(zip(cs.LONG_E,off)):
        b=cj.Branch(f'L{j}',e,cj.LONG_COSTS[j],146+2*j,6912,20,63,
                    tuple(t+104*j for t in cs.LONG_L),
                    (241,) if j==2 else (),{}, {})
        menu.append(cj.Endpoint(b,Q-k))
    return menu

def formal_profile(off):
    """All possible radii sharing these offsets follow by translation."""
    menu=long_menu(off,BASE_Q)
    require(all(242<min(a+1+1040*z.n for a in z.branch.L) for z in menu),"early kinks")
    p=cj.upper_profile(menu)
    require(p[0][0]==104 and (p[0][1] is None or p[0][1]>242),"prefix")
    order=[]
    ties=0
    for i,(a,b,names) in enumerate(p):
        if len(names)==1:
            order.append(names[0])
        else:
            require(len(names)==2 and a==b and 0<i<len(p)-1,"tie interval")
            require(set(names)==set(p[i-1][2])|set(p[i+1][2]),"tie ownership")
            ties+=1
    require(len(order)==len(set(order))<=3 and ties<len(order),"residue order")
    return p,len(order),ties

def radius_only(write):
    classes=normalized()
    hist=Counter()
    rows=[]
    for off,(l,eta,D) in sorted(classes.items()):
        p,n,ties=formal_profile(off)
        hist[n,ties]+=1
        for a,b,names in p:
            start='' if a==104 else a-1040*BASE_Q
            end='' if b is None else b-1040*BASE_Q
            tags=' '.join(name[1] for name in names)
            rows.append([*off,l,eta,D,start,end,tags])
    by_count=[sum(v for (m,t),v in hist.items() if n==m) for n in (1,2,3)]
    require(by_count==[146,138,36],("radius histogram",hist))
    cs.persist('long-regimes.csv','u0 u1 u2 u3 u4 u5 u6 u7 u8 u9 '
               'sample_lambda sample_eta sample_D lower_z upper_z residues',rows,write)
    print(f"PASS. 320 normalized radius classes, number of winners {dict(sorted(hist.items()))}.")
    print("Histogram keys are (distinct leaders, isolated ties).")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='regenerate long-regimes.csv')
    args=parser.parse_args()
    short_staircase()
    bounds()
    high_budget()
    budget_only()
    radius_only(args.write)

if __name__=='__main__':
    main()

