"""All inclusion-minimal one-cell test sets via ordered private-price search.

The final column represents every possible larger length, one at a time.
A terminal bit set stores *all* possible final tests for this prefix.
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache,reduce
from itertools import combinations
from math import inf
import gzip

from atlas import HERE, ONE, check, members
from onecell import long_solutions,one_atlas

COUNTS=HERE/'one-counts.csv.gz'
LONGEST=HERE/'one-eight.txt'


def incidence(rows,limit):
    cols=[0]*(limit+1)
    permanent=[0]*(limit+1)
    for i,(_,finite,tail) in enumerate(rows):
        bit=1<<i
        for r in finite:
            cols[r]|=bit
        if tail<=limit:
            permanent[tail]|=bit
    for r in range(1,limit+1):
        permanent[r]|=permanent[r-1]
        cols[r]|=permanent[r]
    return cols,permanent


def boundary(rows):
    return max(max(max(h,default=0)+1,t if t!=inf else 0) for _,h,t in rows)


def facets(one):
    cols,points,tails,rays=one_atlas(one,None,False)
    # Sets with at most one length <46 have a witness from the common
    # tail core. Otherwise a witness must occur in a pairwise intersection.
    core=reduce(int.__and__,one[46:])
    check(core.bit_count()==67 and all(core&v for v in one[5:]))
    candidates=set(members(core))
    for i,j in combinations(range(5,46),2):
        candidates.update(cols[i]&cols[j])
    rows=[]
    for n in sorted(candidates):
        h,t=long_solutions(n,points,tails,rays)
        h.update(r for r in range(5,ONE+1) if n in cols[r])
        # Canonicalize the start of the uninterrupted suffix.
        while t!=inf and t-1 in h:
            h.remove(t-1)
            t-=1
        rows.append((n,h,t))
    limit=boundary(rows)
    check((len(rows),limit)==(13308,62867))
    # After truncation at the common tail marker, a strict superset
    # has strictly greater cardinality. Keep one copy of each maximum.
    rows.sort(key=lambda p:len(p[1])+max(0,limit-p[2]+1),reverse=True)
    cols,stable=incidence(rows,limit)
    kept=[]
    for i,(n,h,t) in enumerate(rows):
        prior=(1<<i)-1
        if t<=limit:
            prior&=stable[t]
        for r in h:
            prior&=cols[r]
            if not prior:
                break
        if not prior:
            kept.append((n,h,t))
    cutoff=boundary(kept)
    check((len(kept),cutoff)==(7894,21282))
    print('One-cell rows before and after dominance:',len(rows),len(kept),
          'terminal columns:',limit,cutoff,flush=True)
    return kept,cutoff


def bump(planes,x):
    """Add 1 in parallel at the positions selected by x, with binary carries."""
    i=0
    while x:
        if i==len(planes):
            planes.append(x)
            break
        planes[i],x=planes[i]^x,planes[i]&x
        i+=1


def tally(planes,limit):
    counts=[0]*(limit+1)
    for i,p in enumerate(planes):
        for v in members(p):
            counts[v]+=1<<i
    return counts


def intervals(bits,limit):
    ends=bits&~(bits>>1)
    starts=bits&~(bits<<1)
    for a,b in zip(members(starts),members(ends),strict=True):
        yield a,-1 if b==limit else b


def enumerate_lists(rows,limit):
    col,_=incidence(rows,limit)
    all_lengths=(1<<(limit+1))-1
    support=[sum(1<<r for r in h)+(all_lengths^((1<<t)-1) if t<=limit else 0)
             for _,h,t in rows]
    by_size={}
    calls=Counter()
    largest=[]

    @lru_cache(maxsize=25000)
    def union(q):
        if not q&(q-1):
            return support[q.bit_length()-1]
        return reduce(int.__or__,(support[i] for i in members(q)))

    @lru_cache(maxsize=16000)
    def options(C):
        any_hit=0
        first=limit+1
        for i in members(C):
            any_hit|=support[i]
            first=min(first,rows[i][2])
        return any_hit,first

    def visit(prefix,C,private):
        # All selected lengths are necessary already. C is the set of
        # surviving prices. Every private set is nonempty by induction.
        calls[len(prefix)]+=1
        available=all_lengths^((1<<(prefix[-1]+1))-1)
        for q in private:
            available&=union(q)
            if not available:
                return
        if not C&(C-1):
            hit,first=support[C.bit_length()-1],0
        else:
            hit,first=options(C)
        stop=available&~hit
        if stop:
            size=len(prefix)+1
            bump(by_size.setdefault(size,[]),stop)
            if size>=8:
                largest.extend(prefix+(a,b) for a,b in intervals(stop,limit))
        if not first:
            return
        # A later completion is impossible once a remaining price has
        # become available at *every* subsequent length.
        candidates=available&hit&((1<<first)-1)
        for r in members(candidates):
            new=C&col[r]
            if new!=C:
                visit(prefix+(r,),new,tuple(w&col[r] for w in private)+(C^new,))

    for i,j in combinations(range(5,46),2):
        a,b=col[i],col[j]
        c=a&b
        if c and c!=a and c!=b:
            visit((i,j),c,(b^c,a^c))
    print('Ordered private-price nodes:',sum(calls.values()),dict(sorted(calls.items())))
    check(set(by_size)==set(range(3,9)))
    return {k:tally(planes,limit) for k,planes in by_size.items()},largest


def prove(one,write=False):
    rows,limit=facets(one)
    counts,largest=enumerate_lists(rows,limit)
    # Compare every maximum for triples, with no reference to the search.
    triples=[0]*(limit+2)
    for line in (HERE/'one-triples.txt').read_bytes().splitlines():
        i,j,a,b=map(int,line.split())
        check(i<j<a and (a<=b<=limit or b<0))
        triples[a]+=1
        triples[b+1 if b>0 else limit+1]-=1
    for r in range(1,limit+1):
        triples[r]+=triples[r-1]
        check(triples[r]==counts[3][r])
    series='maximum,3,4,5,6,7,8\n'+''.join(
        f'{r},'+','.join(str(counts[k][r]) for k in range(3,9))+'\n' for r in range(5,limit+1))
    raw=series.encode('ascii')
    extreme=''.join(' '.join(map(str,t))+'\n' for t in sorted(largest)).encode('ascii')
    if write:
        COUNTS.write_bytes(gzip.compress(raw,mtime=0))
        LONGEST.write_bytes(extreme)
    check(gzip.decompress(COUNTS.read_bytes())==raw)
    check(LONGEST.read_bytes()==extreme)
    print('One-cell inclusion-minimal sets by size. Columns: size, count through 21282, slope, '
          'last exceptional maximum, least maximum, count at that maximum.')
    for k,q in sorted(counts.items()):
        last=max(i for i in range(limit) if q[i]!=q[-1])
        first=next(i for i,v in enumerate(q) if v)
        print(k,sum(q),q[-1],last,first,q[first])
    cards=[sum(v) for v in zip(*counts.values())]
    check((sum(cards[:-1]),cards[-2],cards[-1])==(1589473146,76057,76058))
    print('One-cell totals through 21281',sum(cards[:-1]),'last two increments',*cards[-2:])
    print('Infinite eight-test blocks:',[t for t in largest if t[-1]<0])
