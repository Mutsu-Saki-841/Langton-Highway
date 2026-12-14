"""Classify every shortest one-cell test list, including infinite third-index ranges."""
from __future__ import annotations

from collections import Counter, defaultdict
from functools import reduce
from itertools import combinations
from math import inf
from pathlib import Path
import gzip

from atlas import ALL, HERE, ONE, TOP, check, members

ROOTS=HERE/'one-atlas.txt.gz'
TRIPLES=HERE/'one-triples.txt'


def pair_bounds(one):
    cols=one[5:ONE+1]
    check(not reduce(int.__and__,cols))
    low={}
    for i,j in combinations(range(5,ONE+1),2):
        v=one[i]&one[j]
        if v.bit_count()<=5:
            low[i,j]=list(members(v))
    check(low=={(5,50):[310,406,442,566,945],(5,96):[310,406,442,481,945]})
    check(one[ONE].bit_count()>5)
    common=ALL
    first=ONE+1
    for k in range(ONE,4,-1):
        q=common&one[k]
        if not all(c&q for c in cols):
            break
        common=q
        first=k
    check(first==46)
    print('Minimum pair intersection 5, exact cases:',low)
    print('One-cell clipped common tail from 46 has',common.bit_count(),
          'values and meets every column.')
    return first


def read_one(filename=None,write=False):
    if filename:
        raw=Path(filename).read_bytes()
        if write:
            ROOTS.write_bytes(gzip.compress(raw,mtime=0))
        check(raw==gzip.decompress(ROOTS.read_bytes()),'one-cell image')
    else:
        raw=gzip.decompress(ROOTS.read_bytes())
    lines=raw.splitlines()
    check(len(lines)==2059)
    for j,line in enumerate(lines):
        m,x,y,E,*tail=map(int,line.split())
        fixed=[w for w in tail[15:] if w>0]
        moving=sorted(-w for w in tail[15:] if w<0)
        check(m==(j>0) and (len(moving)>0)==(j>2036))
        check(all(w>=20 for w in fixed) and all(w>=125 for w in moving))
        yield E,tail[:15],fixed,moving


def one_atlas(one,filename,write):
    """Exact columns up to 106 and closed descriptions above that length."""
    cols=[set() for _ in range(ONE+1)]
    fixed_points=defaultdict(set)
    tails={}
    rays=[]
    for E,small,fixed,mobile in read_one(filename,write):
        if mobile:
            check(max(fixed,default=0)<=ONE)
            rays.append((E,[t+1 for t in mobile]))
        else:
            end=max(fixed,default=0)+1
            tails[E]=min(tails.get(E,inf),max(ONE+1,end))
        for r,n in enumerate(small,5):
            cols[r].add(n)
        lengths=fixed+mobile
        value=E-sum(w-19 for w in lengths)
        slope=len(lengths)
        freq=Counter(lengths)
        stop=ONE if mobile else max(ONE,max(lengths,default=0))
        for r in range(20,stop+1):
            if r<=ONE:
                cols[r].add(value)
            else:
                fixed_points[value].add(r)
            value+=slope
            slope-=freq[r]
        if not mobile:
            check(value==E and slope==0)
    check(Counter(len(v) for _,v in rays)=={1:21,2:1})
    check(next((E,v) for E,v in rays if len(v)==2)==(75309,[3106,3193]))
    for r in range(5,ONE+1):
        check({n for n in cols[r] if n<=TOP}==set(members(one[r])),('one-cell short column',r))
    check(max(cols[5])==2850)
    return cols,fixed_points,tails,rays


def long_solutions(n,points,tails,rays):
    """All lengths >106 yielding n. Return finite points and a tail onset."""
    out=set(points.get(n,()))
    begin=tails.get(n,inf)
    for E,a in rays:
        d=len(a)
        # N_r(k)=C+sum min(r,a_j+104k), once all fixed intervals end.
        C=E-sum(a)
        r,rem=divmod(n-C,d)
        if not rem and r>ONE:
            out.add(r)
        k,rem=divmod(n-E,d*104)
        if k>=0 and not rem:
            begin=min(begin,a[-1]+104*k)
        if d==2:
            # a_1+104k <= r <= a_2+104k. Here a_2-a_1=87<208.
            j,rem=divmod(n-C-2*a[0],208)
            if j>=0 and rem<=a[1]-a[0]:
                out.add(a[0]+104*j+rem)
    return {r for r in out if r<begin},begin


def holes(lo,points,tail):
    for x in sorted(points):
        if x>=tail:
            break
        if x<lo:
            continue
        if x>lo:
            yield lo,x-1
        lo=x+1
    if lo<tail:
        yield lo,(-1 if tail==inf else tail-1)


def prefix_caps(one,cols):
    """All possible first two members of a successful list, in increasing order."""
    exact=set.intersection(*cols[41:])
    check(exact=={760,1384,1557,3135})
    check(set(members(reduce(int.__and__,one[41:])))==exact)
    check(not set.intersection(*cols[40:]))
    caps={}
    for i in range(5,41):
        # A positive certificate comes from the clipped table, whose
        # final column covers all r>=106. A negative uses full prices.
        q=next(j for j in range(i+1,47) if reduce(int.__and__,one[j:],one[i]))
        check(q>i+1 and not set.intersection(cols[i],*cols[q-1:]))
        caps[i]=q-1
    examples=[(35,45,46,55),(38,44,45,72),(40,41,42,66)]
    frontier=[(i,q) for i,q in caps.items() if all(q>t for j,t in caps.items() if j>i)]
    check(frontier==[v[:2] for v in examples])
    for v in examples:
        check(not set.intersection(*(cols[i] for i in v)))
        check(all(set.intersection(*(cols[i] for i in t)) for t in combinations(v,3)))
    print('First-pair upper limits for i=5..40:',*caps.values())
    print('Maximal first pairs in both coordinates, with minimal extensions:',examples)


def triples(one,filename=None,write=False):
    bound=pair_bounds(one)
    cols,points,tails,rays=one_atlas(one,filename,write)
    prefix_caps(one,cols)
    # Any empty triple needs at least two lengths <bound.
    pairs={(i,j):cols[i]&cols[j] for i,j in combinations(range(5,bound),2)}
    common=set.union(*pairs.values())
    high={}
    for n in common:
        high[n]=long_solutions(n,points,tails,rays)
        if n<=TOP:
            hit,tail=high[n]
            if (one[ONE]>>n)&1:
                check(not list(holes(ONE+1,hit,tail)))
            else:
                check(not hit and tail==inf)
    results=[]
    for (i,j),values in pairs.items():
        check(values)
        early={k for k in range(j+1,ONE+1) if not values.isdisjoint(cols[k])}
        begin=min(high[n][1] for n in values)
        if begin>ONE+1:
            for n in values:
                early.update(high[n][0])
        results.extend((i,j,a,b) for a,b in holes(j+1,early,begin))
    raw=''.join(' '.join(map(str,v))+'\n' for v in results).encode('ascii')
    if write:
        TRIPLES.write_bytes(raw)
    check(TRIPLES.read_bytes()==raw,'complete one-cell triples')
    print('One-cell short pairs:',len(pairs),'different candidate prices:',len(common))
    print('All empty triples: pairs with any completion',len({(i,j) for i,j,_,_ in results}),
          'maximal intervals',len(results),'infinite tails',sum(b<0 for i,j,a,b in results))
    print('Infinite intervals:',[(i,j,a) for i,j,a,b in results if b<0])
    count=lambda R:sum(max(0,(R if b<0 else min(R,b))-a+1) for _,_,a,b in results)
    finite_end=max((b for _,_,a,b in results if b>0),default=0)
    tail_start=max((a-1 for _,_,a,b in results if b<0),default=0)
    cutoff=max(finite_end,tail_start)
    slope=count(cutoff+1)-count(cutoff)
    while cutoff>0 and count(cutoff)-count(cutoff-1)==slope:
        cutoff-=1
    print('Triple count at 125:',count(125),'affine from',cutoff,'constant',count(cutoff),'slope',slope)
    early=[(i,j,a) for i,j,a,b in results if a<=13]
    check(early==[(5,11,13)] and count(13)==1)
    def absent(k,r):
        return [q for q in combinations(range(5,r+1),k) if not set.intersection(*(cols[j] for j in q))]
    check(absent(4,10)==[(5,7,9,10),(5,8,9,10)])
    check(absent(5,9)==[(5,6,7,8,9)])
    check([len(set.intersection(*cols[5:k+5])) for k in range(1,6)]==[569,251,58,11,0])
    print('One-cell Pareto optima (size,maximum): (3,13), (4,10), (5,9).')
