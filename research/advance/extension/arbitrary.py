"""Invert (N5, Nr) or (N5, Nr, E) for b>=3795 and arbitrary r>=6.
A returned ray is the set of all anchors (x-2i,y-2i) for i>=0.
Example: python -B arbitrary.py 5297 937172 1125503 1125503
"""
from __future__ import annotations
from menu import *
from solve import Growth
from invert import records,first_meeting
from costs import saving
from itertools import combinations
from collections import Counter
from functools import cache

@cache
def directory():
    d=records()
    v={}
    for g in positive():v[g.m,g.x,g.y]=g
    with gzip.open(DATA/'inverse_curves.csv.gz','rt') as h:
        for row in csv.reader(h):
            a=Curve.parse(tuple(map(int,row)))
            v[a.m,a.x,a.y]=a
    assert len(v)==8148
    return d,v

def eligible(b,square):
    d,v=directory()
    for z,n in d.eligible(b):
        if square and z.mask>=65536:continue
        yield z,n,v[z.kxy]

def starts(c,n):
    if isinstance(c,Growth):
        return {20,104,*range(21,104),*(1+104*c.k*n+x for x in c.mobile),*(x+1 for x in c.fixed)}
    return {20,*(t+1 for t in c.terms[::2]),*(t+104*n for t in c.mobile)}

def count(z,c,n,r):
    return z.score(r,n) if r<20 else c.score(r,n)

def solve(b,r,t,e=None,square=False):
    if b<3795 or r<6:raise ValueError('require b>=3795 and r>=6')
    single=set()
    rays=set()
    for z,n,c in eligible(b,square):
        ray=False
        if z.ordinary:
            if e!=None:
                n,u=divmod(e-z.e,z.delay)
                if n<0 or u:continue
            elif r<20:ray=True
            else:
                j=c.end(None,r)
                plateau=c.score(r,j)
                if t>plateau:continue
                if t==plateau:n=j;ray=True
                else:
                    left=0;right=j
                    while left<right:
                        mid=(left+right)//2
                        if t>c.score(r,mid):left=mid+1
                        else:right=mid
                    n=left
        m,x,y,q=z.placed(n)
        if e!=None and q!=e:continue
        if count(z,c,n,r)!=t:continue
        (rays if ray else single).add((m,x,y))
    ans=[]
    def output(kind,m,x,y):
        box,id=meta(m)
        ans.append(dict(kind=kind,group=box,mask=f'0x{id:04X}',x=x,y=y))
    for m,x,y in sorted(rays):
        while (m,x+2,y+2) in single:
            x+=2;y+=2
            single.remove((m,x,y))
        output('ray',m,x,y)
    for m,x,y in sorted(single):output('point',m,x,y)
    return ans

def equality_intervals(a,i,c,d,j,k):
    # Two fixed indices with equal onset. All breakpoints are integers.
    points=sorted(set(range(6,21))|starts(c,i)|starts(k,j))
    def gap(r):return count(a,c,i,r)-count(d,k,j,r)
    hits=[]
    def add(l,h):
        if hits and hits[-1][1]==l-1:hits[-1][1]=h
        else:hits.append([l,h])
    for l,h in zip(points,points[1:]):
        v=gap(l)
        if h==l+1:
            if not v:add(l,l)
            continue
        s=gap(l+1)-v
        assert gap(h-1)==v+s*(h-1-l)
        if s==0:
            if v==0:add(l,h-1)
        else:
            t,m=divmod(-v,s)
            if not m and 0<=t<h-l:add(l+t,l+t)
    assert gap(points[-1])==0
    add(points[-1],None)
    return hits

def certificate(write):
    if not __debug__:raise RuntimeError('enable assertions')
    event=[]
    for b in range(3795,8631):
        for (a,i,c),(d,j,k) in combinations(eligible(b,False),2):
            m,x,y,e=a.placed(i)
            n,u,v,f=d.placed(j)
            e0=first_meeting(e,a.delay if a.ordinary else 0,f,d.delay if d.ordinary else 0)
            if e0 is None:continue
            assert not (a.ordinary and d.ordinary)
            if a.ordinary:i=(e0-e)//a.delay
            if d.ordinary:j=(e0-f)//d.delay
            assert a.placed(i)[3]==d.placed(j)[3]==e0
            hits=equality_intervals(a,i,c,d,j,k)
            event.append([b,e0,list(a.placed(i)[:3]),list(d.placed(j)[:3]),hits])
            for l,h in hits:
                t=count(a,c,i,l)
                assert len(solve(b,l,t,e0))>=2
    assert len(event)==20
    out={'events':event}
    for square in (True,False):
        use=[(b,l,h) for b,e,u,v,intervals in event if not square or max(u[0],v[0])<65536 for l,h in intervals]
        changes=sorted({l for _,l,h in use}|{h+1 for _,l,h in use if h})
        table=[]
        for r in changes:
            threshold=1+max(b for b,l,h in use if r>=l and (h is None or r<=h))
            if not table or table[-1][1]!=threshold:table.append([r,threshold])
        name='square' if square else 'union'
        print(name,table)
        out[name]=table
    saving('all_lengths.json',json.dumps(out,indent=2)+'\n',write)
    print('PASS all onset collisions')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('values',nargs='*',type=int,metavar='INT',help='b r N_r [onset]')
    p.add_argument('--square',action='store_true')
    p.add_argument('--check',action='store_true')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    if a.check or a.write:certificate(a.write)
    else:
        if len(a.values) not in (3,4):p.error('supply b r N_r [onset]')
        print(json.dumps(solve(*a.values,square=a.square),indent=2))
