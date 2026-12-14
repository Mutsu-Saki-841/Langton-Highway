"""Independent check of all winning intervals by line inequalities.

A concave integer profile is a minimum of affine lines. A competitor
strictly beats one such line on the intersection of finitely many
half-lines. Subtract all these intersections to retain exactly ties
and strict wins. No incremental upper envelope is used.
"""
from __future__ import annotations

from collections import Counter,defaultdict
from itertools import groupby
from multiplicity import load,active,schedule
from remote import check,menu


def forms(p,a,thresholds,start):
    out=[(p,a)]
    for v in sorted(thresholds,reverse=True):
        if v<=start:break
        p+=1
        a-=v
        out.append((p,a))
    return tuple(out)


def higher(p,a,lines,start):
    lo=start
    hi=None
    for q,b in lines:
        if q==p:
            if b<=a:return None
        elif q>p:
            lo=max(lo,(a-b)//(q-p)+1)
        else:
            k=(b-a-1)//(p-q)+1
            if hi is None or hi>k:hi=k
        if hi is not None and lo>=hi:return None
    return lo,hi


def subtract(live,x,y):
    for a,b in live:
        if (b is not None and b<=x) or (y is not None and y<=a):
            yield a,b
        else:
            if a<x:yield a,x
            if y is not None and (b is None or y<b):yield y,b


def direct(elites,union):
    start=663 if union else 701
    rivals=[]
    for group in ([True,False] if union else [True]):
        for c in menu.ceiling_group(group)[20]:
            lines=forms(c.p,c.base,(l+1 for l,n in zip(c.terms[::2],c.terms[1::2])
                                    if l>=start for _ in range(n)),start)
            rivals.append((c.f,lines))
    rivals.sort()
    top=0
    allowed=[]
    result={}
    for f,items in groupby(elites,key=lambda t:t[0]):
        while top<len(rivals) and rivals[top][0]<=f:
            allowed.append(rivals[top][1])
            top+=1
        # Keep earlier endpoints. They are all real competitors.
        for g in menu.positive():
            k=g.end(f,None)
            if k>=0:
                terms=[l+1 for l in g.fixed]+[l+1+104*g.k*k for l in g.mobile]
                allowed.append(forms(0,g.e+k*g.delay,terms,start))
        for _,m,x,y,a,p,*z in items:
            if not union and m>=65536:continue
            live=[(start,None)]
            for q,b in forms(p,a,z[p:],start):
                for profile in reversed(allowed):
                    hit=higher(q,b,profile,start)
                    if hit is not None:
                        live=list(subtract(live,*hit))
                        if not live:break
                if not live:break
            if live:result[(f,m,x,y)]=live
    return result


def applications(rows):
    by=defaultdict(list)
    for x,y,p,c,b,m,i,j,t in sorted(rows,key=lambda t:t[0]):
        old=by[(b,m,i,j)]
        if old and x==old[-1][1]:old[-1]=(old[-1][0],y)
        else:
            if old:check(old[-1][1] is not None and old[-1][1]<x,'overlap')
            old.append((x,y))
    return dict(by)


def sweep(rows):
    # For each active piece count every contemporaneous piece with the
    # same value on the common domain. Then take the largest degree.
    changes=defaultdict(Counter)
    changes[6]
    for i,(x,y,p,c,*_) in enumerate(rows):
        for a,b,q,d,*_ in rows:
            lo=max(x,a)
            hi=y if b is None else b if y is None else min(b,y)
            if hi is not None and hi<=lo:continue
            if q!=p:
                if (c-d)%(q-p):continue
                r=(c-d)//(q-p)
                if r<lo or (hi is not None and r>=hi):continue
                lo,hi=r,r+1
            elif c!=d:continue
            changes[lo][i]+=1
            if hi is not None:changes[hi][i]-=1
    scores=Counter()
    out=[]
    for x in sorted(changes):
        scores.update(changes[x])
        n=max(scores.values(),default=0)
        if not out or out[-1][1]!=n:out.append((x,n))
    return out


def main():
    elites=load()
    for union in [False,True]:
        rows=active(union,elites)
        grant=direct(elites,union)
        check(grant==applications(rows),'intervals',union)
        check(sweep(rows)==schedule(rows),'sweep',union)
        print('union' if union else 'square','PASS',len(grant),'roots,',
              len(rows),'affine pieces,',len(schedule(rows)),'updates',flush=True)


if __name__=='__main__':main()
