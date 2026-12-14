"""Gap compression for the classical Langton ant. Python 3.10+, no packages.

The input is a finite list of absolute black sites, with the ant at (0,0)
facing north. See NORMAL.md for the proof and the meaning of the budget.
The capped problem is decidable. The worst-case running time can be large.
"""
from __future__ import annotations
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import pairwise
import argparse
import json
import sys

W = ('1011000011011000011000011010000101111000010010000111'
     '1010000100001111010000101100111100110000110010110110')
MOTION = ((0,1),(1,0),(0,-1),(-1,0))

def phase(p, r):
    return (W*(2+r//104))[p:p+r]

@cache
def starts(r):
    return {phase(p, r):p for p in range(104)}

def actual(w):
    x=y=h=0
    for t,c in enumerate(w):
        yield (x,y),h,t
        h=(h+1-2*int(c))%4
        u,v=MOTION[h]
        x+=u
        y+=v
    yield (x,y),h,len(w)

# An analytic infinite continuation test. In a residue class, order the
# contacts with a fixed cell by descending strand origin, then by time.
@cache
def highway(p,h):
    x=y=0
    col=[]
    for t,c in enumerate(phase(p,104)):
        col.append((x,y,t,c))
        h=(h+1-2*int(c))%4
        u,v=MOTION[h]
        x+=u
        y+=v
    assert abs(x)==abs(y)==2
    dx,dy=x,y
    rays={}
    for a,b,i,c in col:
        j=(a if dx>0 else -a)//2
        key=a-j*dx,b-j*dy
        rays.setdefault(key,[]).append((j,i,c))
    need={}
    for (x,y),items in rays.items():
        items.sort(key=lambda z:(-z[0],z[1]))
        assert items[0][2]=='0'
        assert all(a[2]!=b[2] for a,b in pairwise(items))
        for j in range(items[-1][0],items[0][0]):
            k,i,c=next(t for t in items if t[0]<=j)
            if c=='1':
                need[x+dx*j,y+dy*j]=104*(j-k)+i
    return (dx,dy),rays,need

def next_break(p,h,x,y,board):
    """First disagreement with the hypothesized continuation, or None."""
    (dx,dy),rays,need=highway(p,h)
    t0=min((i for (a,b),i in need.items() if (a+x,b+y) not in board),default=None)
    for u,v in board:
        a,b=u-x,v-y
        if (a,b) in need:
            continue
        j=(a if dx>0 else -a)//2
        items=rays.get((a-j*dx,b-j*dy))
        if items is None or j<items[-1][0]:
            continue
        k,i,c=next(t for t in items if t[0]<=j)
        assert c=='0'
        t=104*(j-k)+i
        if t0 is None or t<t0:
            t0=t
    return t0

class Excess(Exception):
    pass

def trace(seed,screen=21,budget=None,limit=None):
    """Returns exactly the E-letter prefix and the tail phase.

    Once a screen defect has been seen it cannot be removed. With a finite
    screen budget, either this happens B+1 times or eventual entry follows
    from the nine-letter theorem. A user-set limit can interrupt this test.
    """
    assert 9<=screen<=21
    x=y=h=0
    tape=set(seed)
    w=bytearray()
    t=bad=0
    next_test=104
    short={s.encode() for s in starts(screen)}
    periods={s.encode():p for s,p in starts(104).items()}
    while limit is None or t<limit:
        z=x,y
        b=z in tape
        if b:
            tape.remove(z)
        else:
            tape.add(z)
        w.append(48+b)
        h=(h+1-2*b)%4
        dx,dy=MOTION[h]
        x+=dx
        y+=dy
        t+=1
        if budget is not None and t>=screen and bytes(w[-screen:]) not in short:
            bad+=1
            if bad>budget:
                raise Excess()
        if t>=next_test:
            p=periods.get(bytes(w[-104:]))
            if p is None:
                continue
            miss=next_break(p,h,x,y,tape)
            if miss is not None:
                next_test=t+miss+1
                continue
            e=t-104
            while e and w[e-1]==w[e+103]:
                e-=1
            return w[:e].decode(),(p+e-t)%104
    raise TimeoutError(f'step limit {limit} reached without a certificate')

def analyze(prefix,p):
    e=len(prefix)
    w=prefix+phase(p,104)
    assert e==0 or w[e-1]!=w[e+103]
    short=[0]*20
    for r in range(5,20):
        legal=starts(r)
        short[r]=sum(w[i:i+r] not in legal for i in range(e))
    marks=[0]
    runs=[]
    prev=a=None
    good=starts(20)
    for i in range(e):
        f=good.get(w[i:i+20])
        cont=f is not None and prev is not None and f==(prev+1)%104
        if not cont:
            if a is not None:
                runs.append((a,i+19))
            a=i if f is not None else None
        prev=f
        if w[i:i+21] not in starts(21):
            marks.append(i+2)
    if a is not None:
        assert (prev+1)%104!=p
        runs.append((a,e+19))
    assert not e or marks[-1]==e+1
    assert e-sum(b-a-20 for a,b in runs)==len(marks)-1
    loc=[]
    j=0
    for z,_,t in actual(w[:e+1]):
        if j<len(marks) and t==marks[j]:
            loc.append(z)
            j+=1
    assert j==len(marks)
    return marks,loc,runs,short

@dataclass(frozen=True)
class Gap:
    axis:int   # x + axis*y
    sign:int   # positive direction points away from the origin
    a:int
    b:int
    extra:int  # size in original seed = b-a+4*extra
    def h(self,z):
        return self.sign*(z[0]+self.axis*z[1])

def reduce_seed(seed,cutoff):
    """Cap every sufficiently large gap in both diagonal coordinates."""
    gaps=[]
    out={}
    for axis in (1,-1):
        m={0:0}
        levels={x+axis*y for x,y in seed}
        for sign in (1,-1):
            last=0
            for b in sorted(sign*v for v in levels if sign*v>0):
                a=sign*m[sign*last]
                q=max(0,(b-last-cutoff)//4)
                small=a+b-last-4*q
                if q:
                    gaps.append(Gap(axis,sign,a,small,q))
                m[sign*b]=sign*small
                last=b
        out[axis]=m
    result=[]
    for x,y in seed:
        u,v=out[1][x+y],out[-1][x-y]
        assert (u-v)%2==0
        result.append(((u+v)//2,(u-v)//2))
    assert len(set(result))==len(seed)
    return result,gaps

def clear_cut(gap,heights):
    c=gap.a+11
    for x in sorted(heights):
        if c<x-13:
            break
        c=max(c,x+11)
    return c if c<=gap.b-4 else None

@dataclass
class Formula:
    base:list
    phase:int
    e:int
    short:list
    matches:list
    shifts:Counter
    cuts:list

    @property
    def entry(self):
        return self.e+sum(self.shifts.values())

    def count(self,r):
        if r<1:
            raise ValueError('length must be positive')
        if r<20:
            return self.short[r]
        return self.entry-sum(max(0,b-a+self.shifts[i]-r+1)
                              for i,(a,b) in enumerate(self.matches))

    def summary(self,lengths):
        return dict(entry=self.entry,phase=self.phase,
                    counts={str(r):self.count(r) for r in lengths},
                    base=self.base,base_entry=self.e,cuts=self.cuts,
                    extended_matches=[dict(start=self.matches[i][0],
                        base_length=self.matches[i][1]-self.matches[i][0],
                        extra=v) for i,v in sorted(self.shifts.items())])

def lift(base,gaps,prefix,p):
    marks,loc,runs,short=analyze(prefix,p)
    pos=[a for a,_ in runs]
    shifts=Counter()
    cuts=[]
    for g in gaps:
        hs=list(map(g.h,loc))
        c=clear_cut(g,hs)
        if c is None:
            return None
        crossing=[]
        for i,(left,right) in enumerate(pairwise(hs)):
            if (left<c)==(right<c):
                continue
            a,b=marks[i],marks[i+1]
            assert abs(right-left)>=25 and b-a>=125
            j=bisect_right(pos,a)-1
            assert j>=0 and runs[j][0]<=a and b<=runs[j][1]
            shifts[j]+=104*g.extra
            crossing.append(j)
        assert len(set(crossing))==len(crossing)
        cuts.append(dict(axis="x+y" if g.axis==1 else "x-y", sign=g.sign,
                         interval=[g.a,g.b],cut=c,periods=g.extra,
                         finite_crossings=len(crossing)))
    return Formula(base,p,len(prefix),short,runs,shifts,cuts)

def threshold(m,k,b):
    if not (m>=0 and k>=9 and b>=0):
        raise ValueError('require m>=0, k>=9 and B>=0')
    if k>=21:
        cost=31*b//8
    elif k>=14:
        cost=31*b
    elif b==0:
        cost=0 if k>=13 else 31*max(0,12*m-97)//8
    else:
        cost=31*(217*m+351020*(b+1))//8
    return 15+cost

def solve(seed,k,b,limit=None):
    """Return Formula iff N_k <= b. None is a certified rejection."""
    seed=list(map(tuple,seed))
    if any(len(p)!=2 or not all(type(t)==int for t in p) for p in seed):
        raise ValueError('expected a list of pairs of integers')
    if len(set(seed))!=len(seed):
        raise ValueError('the list must contain distinct points')
    cap=threshold(len(seed),k,b)
    screen=min(k,21)
    # A smaller cap can often be certified by actual clear cuts.
    # Its failure alone never rejects an input.
    prev=None
    for small in (64,256,1024,4096,16384):
        if small>=cap:
            break
        base,gaps=reduce_seed(seed,small)
        if not gaps:
            break
        if base==prev:
            continue
        prev=base
        try:
            prefix,p=trace(base,limit=400000 if limit is None else min(limit,400000))
        except TimeoutError:
            continue
        out=lift(base,gaps,prefix,p)
        if out is not None:
            return out if out.count(k)<=b else None
    base,gaps=reduce_seed(seed,cap)
    try:
        prefix,p=trace(base,screen,b,limit)
    except Excess:
        return None
    out=lift(base,gaps,prefix,p)
    if out is None:
        raise AssertionError('gap theorem failed')
    return out if out.count(k)<=b else None

def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    if hasattr(sys,'set_int_max_str_digits'):
        sys.set_int_max_str_digits(0)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('seed',help='JSON list of pairs, or @filename')
    cli.add_argument('k',type=int)
    cli.add_argument('budget',type=int)
    cli.add_argument('lengths',nargs='*',type=int)
    cli.add_argument('--limit',type=int,help='stop inconclusively at this many simulated steps per representative')
    args=cli.parse_args()
    raw=args.seed
    if raw.startswith('@'):
        with open(raw[1:],encoding='utf-8') as source:
            raw=source.read()
    seed=json.loads(raw)
    res=solve(seed,args.k,args.budget,args.limit)
    out=dict(feasible=res is not None,threshold=threshold(len(seed),args.k,args.budget))
    if res is not None:
        out.update(res.summary(args.lengths or [5,9,14,21,104,1000]))
    print(json.dumps(out,indent=2))

if __name__=='__main__':
    main()
