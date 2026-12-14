"""Exact peak multiplicity over all N5 budgets in the long-window regime.

No arguments checks both domains and all cutoffs. With R r, list all
maximizing budgets as disjoint closed integer intervals.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from itertools import groupby
import json
from pathlib import Path

import late
from remote import HERE,CEILING,check,menu
from side_catalog import load

R0=978
START=late.START
MIN=-890
STOP=52*late.EXCESS
SWITCHES={(False,0):(1441,1530),(False,1):(1493,1582),
          (True,0):(1426,1590),(True,1):(1538,1551)}
TABLE=HERE/'side.csv'
CHEAP={False:[7,61,97,98,102],True:[7,61,120]}
SIX=(3823,0x597F,-140,-123,149078,6,1888,3079,3793,4950,4952,6416)


def shifts(t,parity):
    _,_,x,y,_,p,*u=t
    rho=max(-x,-y)
    a=52*(rho+(rho-parity)%2)
    return tuple(a-i for i in u[:p])


def line(t,parity,z):
    return t[4]-sum(max(z,i) for i in shifts(t,parity))


def positions(top,z):
    return 1+max(0,(z-top)//104)


def ranges(union):
    return [199,225 if union else 227,333,522,1419,3823]


def compare(a,b,parity):
    """Largest constant difference on z <= STOP-1. Slopes are separate."""
    pair=shifts(a,parity)+shifts(b,parity)
    samples={MIN,STOP-1}|{t for t in pair if t<STOP}
    return max(line(a,parity,z)-line(b,parity,z) for z in samples)


def layers(data,union):
    """Verify separation at R=978 and monotonicity afterwards."""
    score,cohorts=late.fixed(union,cohorts=True)
    check(score[198]<52*R0-STOP and
          [b for b in range(199) if len(cohorts[b])==2]==CHEAP[union],'cheap')
    check([min(t[0] for t in data if t[5]==p) for p in range(1,7)]==ranges(union),
          'first costs')
    check([t[:12] for t in data if t[5]==6]==[SIX],'sixfold ray')
    starts=ranges(union)[:-1]+[2378,3695,3823,CEILING+1]
    bounds=[]
    for left,right in zip(starts,starts[1:]):
        p=sum(c<=left for c in ranges(union))
        offers=[t for t in data if t[0]<=left and t[5]==p]
        ref=max(offers,key=lambda t:t[4])
        cost=right-1
        low=min(line(ref,i,STOP-1) for i in range(2))
        # Finite points, including any inactive placement.
        needed=(max(score[cost],9977)-low)//(52*p)+1
        for t in data:
            if t[0]>cost:break
            if t[5]>=p:continue
            gap=max(compare(t,ref,i) for i in range(2))
            needed=max(needed,gap//(52*(p-t[5]))+1)
        for g in menu.positive():
            # The final band extends indefinitely. Its long rays
            # are compared separately. Every short root is affordable.
            if g.raw[0]>cost:continue
            if g.k==10 and p==6:continue
            if g.k==1 and p>=3:
                check(g.delay==220,'short increment')
                h=g.e-110*max(-g.x,-g.y)
                threshold=(h-low)//(52*p-110)+1
                if p<6:
                    threshold=min(threshold,(g.e+g.delay*g.end(cost,None)-low)//(52*p)+1)
            else:
                threshold=(g.e+g.delay*g.end(cost,None)-low)//(52*p)+1
            needed=max(needed,threshold)
        check(needed<=R0,'layer gap',p,left,ref,needed)
        bounds.append((left,ref[0],ref[1],needed))
    print('union' if union else 'square','(start,witness fee,code,sufficient R)',bounds)


def long_rays():
    """Certified multiplicity among the ten long positive branches."""
    rays=[g for g in menu.positive() if g.k==10]
    check(len(rays)==10 and len({g.e%6912 for g in rays})==10,'residues')
    check(all(g.delay==6912 and g.inc[0]==63 and 40<=g.raw[0]//63 and
              (g.raw[0]+62)//63<=64 and max(g.fixed,default=0)<START and
              max(g.mobile)+1<=8334 and 52*max(-g.x,-g.y)-max(g.mobile)-1>=1026
              for g in rays),'long branch ranges')
    check(R0//20+26>=64 and 14*1040-8334>=STOP,'long layer cuts')
    cases=set()
    for s in range(20):
        for t in range(63):
            # R=20K+s, B=63L+t, q=K-L, j=K-n at the last feasible index.
            pre=[]
            for g in rays:
                alpha=(g.raw[0]-t+62)//63
                beta=(max(-g.x,-g.y)-s+19)//20
                check(40<=alpha<=64 and 7<=beta<=9,'offset')
                pre.append((g,alpha,beta))
            for q in range(-61,-26):
                rows=[]
                for g,alpha,beta in pre:
                    j=max(q+alpha,beta)
                    check(j<=R0//20,'feasibility')
                    a=g.e-6912*j
                    cuts=tuple(52*s+1040*j-l-1 for l in g.mobile)
                    rows.append((a-sum(max(STOP-1-v,0) for v in cuts),a,cuts))
                floor=max(rows)[0]
                band=tuple(sorted((a,u) for low,a,u in rows if a>=floor))
                if len(band)>1:cases.add(band)
    hits=[]
    for band in cases:
        ends=sorted({MIN,STOP-1}|{v for a,u in band for v in u if MIN<v<STOP-1})
        for l,h in zip(ends,ends[1:]):
            # Values are a-p*(z-l) on this closed interval.
            terms=[(a-sum(max(l-v,0) for v in d),sum(v<=l for v in d)) for a,d in band]
            samples={l,h}
            for i,(a,p) in enumerate(terms):
                for b,q in terms[:i]:
                    if p==q:continue
                    # Include the adjacent integers even at a non-integral
                    # intersection. Identical lines can tie between cuts.
                    floor=l+(a-b)//(p-q)
                    for x in (floor-1,floor,floor+1):
                        if l<=x<=h:samples.add(x)
            for z in samples:
                count=Counter(a-p*(z-l) for a,p in terms)
                n=count[max(count)]
                check(n<=2,'triple growth tie')
                if n==2:hits.append(z)
    check(min(hits)==1359 and len(cases)==650,'long ties')
    # At z<=1020 all endpoints have score E. At large B, at least
    # one branch eventually beats the ordinary sixfold champion.
    g=next(g for g in rays if g.e==180588)
    check(max(-g.x,-g.y)==164 and
          g.e*20+6912*(R0-183)>20*(312*R0+130476) and 6912>20*312,
          'last crossing')
    print('Long branches:',len(cases),'nontrivial bands, first tie at',min(hits))


def merge(intervals):
    out=[]
    for l,h in sorted(intervals):
        if out and l<=out[-1][1]+1:out[-1][1]=max(out[-1][1],h)
        else:out.append([l,h])
    return out


def plateau(R,r,union):
    t=late.pair_count(R,r,199)
    u=late.pair_count(R,r,225) if union else -10**6
    return max(t,u),([[199,199]] if t>=u else [])+([[225,226]] if u>=t else [])


def menu_bands(data,union,parity):
    starts=ranges(union)
    under=[]
    for t in data:
        f,m,x,y,a,p,*u=t
        if p>=6 or f>=starts[p]:continue
        under.append((f,p,a,shifts(t,parity)))
    old=None
    prev=0
    for fee,group in groupby(under,key=lambda t:t[0]):
        if old is not None:yield prev,fee-1,p,old
        old=list(group)
        p=old[0][1]
        prev=fee
    yield prev,3822,p,old


def short_winners(bands,z):
    """All budgets from 199 through 3822 maximizing multiplicity."""
    top=0
    intervals=[]
    slope=0
    for l,h,p,rows in bands:
        if p!=slope:
            slope=p
            best=None
        for f,_,a,d in rows:
            score=a
            for t in d:score-=max(t,z)
            if best is None or score>best:
                best=score
                n=0
            if best==score:n+=positions(d[0],z)
        if n>=top:
            if n>top:
                intervals=[]
                top=n
            intervals.append((l,h))
    return top,merge(intervals)


def large_budget(R,z):
    """Additional ties at B>=3823 if the overall maximum is two."""
    check(z<=1020,'unexpected two-point regime')
    target=312*R+line(SIX,R%2,z)
    def first(level):
        ans=[]
        for g in menu.positive():
            if g.k!=10:continue
            j=max(0,(level-g.e+6911)//6912)
            if max(-g.x,-g.y)+20*j<=R:
                ans.append(max(3823,g.raw[0]+63*j))
        check(ans,'missing crossing')
        return min(ans)
    a,b=first(target),first(target+1)
    return [[a,b-1]] if a<b else []


def peak(bands,R,z,union):
    top,where=short_winners(bands,z)
    check(top>=2 and (top>2 or z<=1020),'short winning count')
    others=positions(shifts(SIX,R%2)[0],z)+1+int(z>=1359)
    check(others<=top and (others<top or top==2),'higher budget tie',R,z)
    if top==2:
        where=merge(where+[[b,b] for b in CHEAP[union]]+large_budget(R,z))
    return top,where


def answer(R,r,union):
    z=52*R-r
    check(r>=START and (R>=R0 or z>=STOP),'outside proven region')
    if z>=STOP:
        top,where=plateau(R,r,union)
    else:
        data=[t for t in load() if union or t[1]<65536]
        top,where=peak(list(menu_bands(data,union,R%2)),R,z,union)
    return dict(domain='union' if union else 'square',R=R,r=r,z=z,
                maximum=top,budget_intervals=where)


def verify():
    all_data=load()
    long_rays()
    rows=[]
    for union in (False,True):
        data=[t for t in all_data if union or t[1]<65536]
        layers(data,union)
        for parity in (0,1):
            bands=list(menu_bands(data,union,parity))
            value_cut,budget_cut=SWITCHES[union,parity]
            last=None
            diff=[]
            wrong=[]
            small=[]
            R=R0+parity
            for z in range(MIN,STOP):
                top,where=peak(bands,R,z,union)
                guide,w=plateau(R,52*R-z,union)
                if top<=2:small.append(z)
                if guide!=top:diff.append(z)
                if (guide,w)!=(top,where):wrong.append(z)
                if z<value_cut and top!=last:
                    rows.append((int(union),parity,z,top))
                    last=top
            check(max(diff)+1==value_cut and max(wrong)+1==budget_cut,'threshold')
            check(max(small)==968+52*parity,'last small')
            print('union' if union else 'square','R%2',parity,
                  'value cutoff',value_cut,'budget cutoff',budget_cut)
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('R',type=int,nargs='?')
    p.add_argument('r',type=int,nargs='?')
    p.add_argument('--union',action='store_true')
    p.add_argument('--new',type=Path,help='write a fresh table instead of comparing')
    args=p.parse_args()
    if args.R is None:
        rows=verify()
        if args.new:
            with args.new.open('x',encoding='ascii',newline='') as f:
                csv.writer(f,lineterminator='\n').writerows(rows)
        else:
            with TABLE.open(encoding='ascii') as f:
                check(rows==[tuple(map(int,t)) for t in csv.reader(f)],'change points')
        print('PASS.',len(rows),'diagonal change points.')
    elif args.r is None or args.new:p.error('Use R r, without --new.')
    else:print(json.dumps(answer(args.R,args.r,args.union),indent=2))


if __name__=='__main__':main()
