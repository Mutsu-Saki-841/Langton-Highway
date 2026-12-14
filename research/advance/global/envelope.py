"""Exact upper envelopes on integer lengths r >= 20, using only integers.

An interval is represented by a record (lower end inclusive, intercept, slope,
owner id). The next lower end is the excluded upper end. None of the code
relies on an a priori bound on query integers.
"""
from __future__ import annotations
import bisect
from collections import Counter
from dataclasses import dataclass
from typing import Iterable

START=20
Key=tuple[int,int,int,int]
Segment=tuple[int,int,int,int]

@dataclass(frozen=True)
class Profile:
    f:int
    key:Key                 # mask, base x, base y, shift. -1 means a plateau
    a:int
    p:int
    knots:tuple[int,...]    # alternating match length and multiplicity

    def eval(self,r:int)->int:
        assert r>=START
        return self.a+self.p*r-sum(c*(t-r+1) for t,c in
                                   zip(self.knots[::2],self.knots[1::2]) if t>=r)

    def lines(self,uid:int)->list[Segment]:
        assert (len(self.knots)%2==0 and self.p in range(7) and
                (self.p>0)==(self.key[3]<0))
        a,p=self.a,self.p
        out=[]
        for i in range(len(self.knots)-2,-1,-2):
            t,c=self.knots[i:i+2]
            assert c>0 and t>=START and (not out or out[-1][0]>t+1)
            out.append((t+1,a,p,uid))
            a-=c*(t+1)
            p+=c
        assert 0<=a+p*START
        out.append((START,a,p,uid))
        out.reverse()
        return out

    @classmethod
    def parse(cls,row:Iterable[int])->Profile:
        f,m,x,y,n,a,p,*k=row
        return cls(f,(m,x,y,n),a,p,tuple(k))

    def as_row(self)->tuple[int,...]:
        return (self.f,*self.key,self.a,self.p,*self.knots)

def union(old:list[Segment],new:list[Segment])->list[Segment]:
    """Integer max with the old owner breaking ties. Owners need not be ordered."""
    if not old: return new
    if not new: return old
    assert old[0][0]==new[0][0]==START
    ans=[]
    def emit(r,a,p,u):
        if not ans or ans[-1][1:]!=(a,p,u):
            ans.append((r,a,p,u))
    i=j=0
    r=START
    while True:
        _,a,p,u=old[i]
        _,b,q,v=new[j]
        x=old[i+1][0] if i+1<len(old) else None
        y=new[j+1][0] if j+1<len(new) else None
        end=y if x is None else x if y is None else min(x,y)
        if a+p*r>=b+q*r:
            emit(r,a,p,u)
            if q>p:
                t=(a-b)//(q-p)+1 # first strict win of the new function
                if end is None or t<end:emit(t,b,q,v)
        else:
            emit(r,b,q,v)
            if p>q:
                t=-( (a-b)//(p-q) ) # first tie or win of the old function
                if end is None or t<end:emit(t,a,p,u)
        if end is None:return ans
        i+=int(x==end)
        j+=int(y==end)
        r=end

def value(pieces:list[Segment],r:int)->tuple[int,int]:
    _,a,p,uid=pieces[bisect.bisect_left(pieces,(r+1,))-1]
    return a+p*r,uid

def owners(pieces:list[Segment])->list[tuple[int,int]]:
    out=[]
    for r,_,_,u in pieces:
        if not out or out[-1][1]!=u:out.append((r,u))
    return out

def check():
    import random
    rng=random.Random(104)
    pool=[]
    env=[]
    for i in range(140):
        ls=sorted(Counter(rng.randrange(20,140) for _ in range(rng.randrange(12))).items())
        p=rng.randrange(7)
        c=Profile(i,(1,2,3,0 if not p else -1),rng.randrange(1500,1800),
                  p,tuple(t for item in ls for t in item))
        pool.append(c)
        env=union(env,c.lines(i))
        test=set(range(20,166))|{10**51}
        for r,*_ in env:
            test.add(r)
            if r>20:test.add(r-1)
        for r in test:
            z,u=max((q.eval(r),-j) for j,q in enumerate(pool))
            assert value(env,r)==(z,-u),(r,env,value(env,r),(z,-u))
    print("integer envelope checks passed")

if __name__=="__main__":check()
