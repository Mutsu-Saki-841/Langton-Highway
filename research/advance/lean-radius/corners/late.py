"""Exact number of placements on a sufficiently large two-parameter region.

With no arguments, check the finite inequalities and residue comparisons.
With R r, return the maximum over all budgets and all maximizing budgets.
"""
from __future__ import annotations

import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json

from remote import HOME,CEILING,check,menu,prefix
from multiplicity import load

START=6966
EXCESS=106
PAIRS={
    199:(10418,1,146,6478,(0xC1FE,0xE19E)),
    225:(11511,2,139,6093,(0x109BF,0x10B3F)),
    227:(11552,2,147,6066,(0x104D3,0x104DB)),
    376:(18672,3,140,5886,(0x10D7B,0x10F7B)),
}


def fixed(union,cohorts=False):
    """E cohorts for every exact fee, with extra ordinary roots allowed."""
    known=[]
    with gzip.open(HOME/'budget/data/onset-bins.csv.gz','rt',encoding='ascii') as f:
        rows=csv.reader(f)
        next(rows)
        for role,b,e,m,x,y in rows:
            if role=='E':known.append(tuple(map(int,(b,e,m,x,y))))
    if union:
        with gzip.open(HOME/'extension/data/extra_finalists.csv.gz','rt',encoding='ascii') as f:
            for row in csv.reader(f):
                m,x,y,e,p,b,*_=map(int,row)
                known.append((b,e,m,x,y))
    check(len(set(known))==len(known),'duplicate finite cohorts')
    score=[0]*(CEILING+1)
    winners=[[] for _ in score]
    for b,e,m,x,y in known:
        if score[b]<e:
            score[b]=e
            winners[b]=[]
        if score[b]==e:winners[b].append((m,x,y))
    for b in range(1,len(score)):
        if score[b]<score[b-1]:
            score[b]=score[b-1]
            winners[b]=[]
        if score[b]==score[b-1]:winners[b].extend(winners[b-1])
    check(max(map(len,winners))==8,'fixed multiplicity')
    hist=Counter(map(len,winners[:199]))
    check(hist==({1:196,2:3} if union else {1:194,2:5}),'cheap winners',hist)
    check(max(max(abs(x),abs(y)) for w in winners[:199] for m,x,y in w)==21,
          'cheap radius')
    feasible=[0]*len(score)
    for group in ([True,False] if union else [True]):
        for c in menu.ceiling_group(group)[20]:
            j=c.end(None,START)
            if c.rho+2*j<=238:
                feasible[c.f]=max(feasible[c.f],c.score(START,j))
    prefix(feasible)
    check(all(f<=v for f,v in zip(score,feasible)),'E domination')
    check(score[199]>9977,'inactive')
    return (score,winners) if cohorts else score


def residues():
    for k,pattern in [(1,[3,2]),(10,[1,1,1,1,1])]:
        group=[g for g in menu.positive() if g.k==k]
        check(all(max(g.fixed,default=0)<START and len(g.mobile)+1==len(pattern)
                  for g in group),'positive terms')
        for n,limit in enumerate(pattern):
            residues=Counter()
            for g in group:
                mod=g.delay-104*k*n
                score=g.e-sum(sorted((l+1 for l in g.mobile),reverse=True)[:n])
                check(mod>0,'positive increment')
                residues[mod,score%mod]+=1
            check(len({m for m,c in residues})==1 and max(residues.values())==limit,
                  'multiplicity of one residue',k,n)
    check(min(g.raw[0] for g in menu.positive())>=285,'positive costs')
    offers=[(g,n) for g in menu.positive() if (n:=g.end(376,None))>=0]
    check(all(g.k==1 for g,n in offers) and
          max(g.score(START,n) for g,n in offers)==36093,'growth at 376')


def contenders(data):
    """A ray is eligible if it wins among ordinary rays at its own fee."""
    for f,m,x,y,a,p,*v in data:
        check(max(v[p:],default=0)<=2335,'non-affine tail')
        lo,hi=START,None
        for b,u,i,j,c,q,*z in data:
            if b>f:break
            if q==p and c>a:
                hi=0
                break
            if q<p:
                lo=max(lo,-((a-c)//(p-q)))
            if q>p:
                cut=(a-c)//(q-p)
                hi=cut if hi is None else min(hi,cut)
        if hi is None or lo<=hi:
            rho=max(-x,-y)
            d=52*rho-v[0]
            check(v[0]<=6834 and 761<=d<=5392,'placement bound')
            yield (lo,hi,f,m,a,p,rho,v[0],d)


def meeting(left,right):
    x,y,_,_,a,p,*_=left
    u,v,_,_,b,q,*_=right
    lo=max(x,u)
    hi=v if y is None else y if v is None else min(y,v)
    if hi is not None and lo>hi:return None
    if p==q:return (lo,hi) if a==b else None
    if (b-a)%(p-q):return None
    r=(b-a)//(p-q)
    return (r,r) if r>=lo and (hi is None or r<=hi) else None


def pairs(data,score,union):
    alive=list(contenders(data))
    low=PAIRS if union else {199:PAIRS[199]}
    same=set()
    others=[]
    events=defaultdict(Counter)
    for i,w in enumerate(alive):
        for j,z in enumerate(alive[:i]):
            hit=meeting(w,z)
            if not hit:continue
            r,t=hit
            for index in (i,j):
                events[index][r]+=1
                if t is not None:events[index][t+1]-=1
            b=w[2]
            if b in low:
                a,p,rho,v,ids=low[b]
                check(w[2]==z[2] and w[4:8]==z[4:8]==(a,p,rho,v) and
                      tuple(sorted([z[3],w[3]]))==ids and hit==(START,None),'pair',w,z)
                same.add(b)
            else:
                others.append(w[-1]+z[-1])
    for table in events.values():
        degree=0
        for r,n in sorted(table.items()):
            degree+=n
            check(0<=degree<=1,'triple ordinary tie',r)
    check(same==set(low) and len(others)==(30 if union else 28) and min(others)==4437,
          'other pairs')
    for b,(a,p,rho,v,codes) in low.items():
        end={199:199,225:226,227:227,376:376}[b]
        check(score[end]<a+p*START,'fixed points below the pair',b)
        if end==376:check(36093<a+p*START and p>1,'growth below the pair')
        check(all(q<=p and c+q*START<=a+p*START
                  for f,m,x,y,c,q,*z in data if f<=end),'pair attainment',b)
        check(any(f==end+1 and q>=p and c+q*START>a+p*START
                  for f,m,x,y,c,q,*z in data),'strict successor',b)
    print('union' if union else 'square',len(alive),'eligible ordinary roots,',
          len(same),'permanent pairs,',len(others),'other ties.')


def pair_count(R,r,b):
    a,p,rho,v,masks=PAIRS[b]
    return 2*(1+(R-rho)//2-(r-v+103)//104)


def answer(R,r,union):
    check(r>=START and 52*(R-EXCESS)>=r,'outside proven region')
    t=pair_count(R,r,199)
    u=pair_count(R,r,225) if union else 0
    return dict(domain='union' if union else 'square',R=R,r=r,
                maximum=max(t,u),budgets=([199] if t>=u else [])+([225,226] if u>=t else []))


def verify():
    data=load()
    residues()
    for union in (False,True):
        score=fixed(union)
        cards=[t for t in data if union or t[1]<65536]
        pairs(cards,score,union)
    for r in range(START,START+104):
        for R in range(240,245):
            if 52*(R-EXCESS)<r:continue
            t,u,v,w=[pair_count(R,r,b) for b in PAIRS]
            check(t>v and t>w,'alternative pair')
            check(u-t==2*(int(R%2==1)-int(not 1<=(r-6478)%104<=31)),'residue')
            check(52*(R-t)-r<=1165,'lower estimate')
    check(104*(2+8+10)-4437 < -2*1165,'pair gap')
    check(104*(1+8+10)-761+2*1165 < 52*EXCESS,'single gap')
    print('PASS. Long-window maximum and complete maximizing budgets.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('R',nargs='?',type=int)
    parser.add_argument('r',nargs='?',type=int)
    parser.add_argument('--union',action='store_true')
    args=parser.parse_args()
    if args.R is None:verify()
    elif args.r is None:parser.error('Give R r together.')
    else:print(json.dumps(answer(args.R,args.r,args.union),indent=2))
