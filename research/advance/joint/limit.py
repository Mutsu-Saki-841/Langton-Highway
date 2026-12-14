"""Compare the two extended tables for every integer budget and length.

First send the radius to infinity in the output of joint.cpp. Independently
reconstruct the residual function from query.Table. Account for the sixty
early X_b, which are not in the surface.cpp residual calculation. We build
our own integer piecewise-linear maximum here, with bisection for crossings.
Comparison is between functions, without requiring the same tie breaking.
No source replay is needed. See also verify.py.
"""
from __future__ import annotations
from bisect import bisect_right
from collections import defaultdict
from itertools import groupby
from pathlib import Path
import sys
from solve import Joint,HERE
sys.path.insert(0,str(HERE.parent/'global'))
from query import Table,A
L=20

def eval_at(l,r):
    return l[0]+r*l[1]

def breaks(seq):
    for i,(u,l) in enumerate(seq):
        yield u,l,seq[i+1][0] if i+1<len(seq) else None

def partition(a,b):
    # Sorted union of sweep boundaries.
    i=j=0
    assert a[0][0]==b[0][0]==L
    for k in sorted({u for u,_ in a}|{u for u,_ in b}):
        if i+1<len(a) and a[i+1][0]<=k:i+=1
        if j+1<len(b) and b[j+1][0]<=k:j+=1
        yield k,(a[i][1],b[j][1])

def join(a,b):
    if not a or not b:return a or b
    ans=[]
    def put(k,s):
        if not ans or ans[-1][1]!=s:ans.append((k,s))
    for u,(x,y),v in breaks(list(partition(a,b))):
        if eval_at(x,u)<eval_at(y,u):x,y=y,x
        put(u,x)
        if x[1]>=y[1]:continue
        high=v-1 if v else u+1
        def beats(t):return eval_at(y,t)>eval_at(x,t)
        if v is None:
            while not beats(high):high=u+2*(high-u)
        if not beats(high):continue
        low=u
        while high-low>1:
            mid=(low+high)//2
            if beats(mid):high=mid
            else:low=mid
        put(high,y)
    return ans

def same(a,b,B):
    checks=0
    for u,(x,y),v in breaks(list(partition(a,b))):
        assert eval_at(x,u)==eval_at(y,u),(B,u,v,x,y)
        if v is None:assert x==y,(B,u,x,y)
        else:assert eval_at(x,v-1)==eval_at(y,v-1),(B,u,v,x,y)
        checks+=1
    return checks

def as_lines(c):
    a=c.base
    p=c.p
    q=[]
    for j in range(0,len(c.terms),2):
        t,h=c.terms[j:j+2]
        q.append((t+1,(a,p)))
        a-=h*(t+1)
        p+=h
    q.append((L,(a,p)))
    return q[::-1]

def global_curve(t,B):
    i=bisect_right(t.levels,B)-1
    assert i>=0
    q=[]
    ids=t.ids[i]
    for j,(u,index) in enumerate(ids):
        end=ids[j+1][0] if j+1<len(ids) else None
        c=t.items[index]
        assert c.f<=B
        starts=[u]+[n+1 for n in c.knots[::2] if u<=n and (end is None or n+1<end)]
        for v in starts:
            w=c.eval(v)
            d=c.eval(v+1)-w
            q.append((v,(w-v*d,d)))
    return q

def early(b):
    assert 225<=b<=284
    z=[]
    for r in range(L,105):
        v=A(b,r)
        p=A(b,r+1)-v
        l=(v-r*p,p)
        if not z or z[-1][1]!=l:z.append((r,l))
    z.append((104*b-23164,(220*b-37653,0)))
    return z

def small(t,j):
    checks=0
    for r in range(6,20):
        q=j.short[r]
        assert q==sorted(q,key=lambda v:v[0])
        i=0
        top=-1
        for f in sorted({x[0] for x in t.short[r]}|{x[0] for x in q}|set(range(225,285))):
            while i<len(q) and q[i][0]<=f:
                top=max(top,q[i][2]);i+=1
            h=t.residual(f,r)[0]
            if f>=225:h=max(h,A(min(284,f),r))
            assert h==top,(r,f,h,top)
            checks+=1
    assert {x[0] for x in j.short[5]}.issuperset(range(285))
    assert any(g.raw[0]==285 and g.inc[0]==1 for g in j.growth)
    return checks

def main():
    if not __debug__:raise RuntimeError('assertions must be enabled')
    t=Table();j=Joint()
    print('short checks',small(t,j),flush=True)
    bins=defaultdict(list)
    for c in j.long:bins[c.f].append(c)
    changes=sorted(set(bins)|set(t.levels)|set(range(225,285)))
    assert changes[0]==0
    q=[];checks=0
    updates=set(t.levels)
    for f in changes:
        for c in bins[f]:
            if c.p==0 and q and c.base<=eval_at(q[0][1],L):continue
            q=join(q,as_lines(c))
        if f in updates:h=global_curve(t,f)
        if 225<=f<=284:added=early(f)
        target=join(h,added) if f>=225 else h
        checks+=same(q,target,f)
    print('PASS all B>=0 and all r>=20 on both residual domains, including the 60 X')
    print('budget intervals',len(changes),'linear intervals',checks,'terminal line',q[-1])
if __name__=='__main__':main()

