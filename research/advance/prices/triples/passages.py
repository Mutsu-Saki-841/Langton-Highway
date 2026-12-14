"""Periodic passes in the three-site traces.

The only inputs are waves.dat, waves.py and ../three.py. Run from here
with Python 3.10+. The finite verification of all translation families
is in waves.py. No graph from the exploratory search is an input.
"""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from math import gcd, lcm
import sys

from waves import PERIODS, W, canonical, check, data, replay
from three import V

# Every charged displacement divides 360. Its largest divisor coprime
# to three divides 40. Retaining the 3-part up to 3 gives 120.
M = 360
FREE = 40
SHALLOW = 120
U = 1780
ROOTS = (U,)
FIRST = (532,1204,2324,2508,2524,3276,3596,4144,5060,21456)
SECOND = (1624,3032,5212,5428,5432,5492,13692)
THIRD = (1516,5664)
LEVELS = (ROOTS,FIRST,SECOND,THIRD)


@dataclass(frozen=True)
class Pass:
    p: int
    m: int
    word: str
    visits: dict
    initial: dict
    toggle: frozenset
    entered: int
    left: int
    demand: int


def passage(w):
    """The canonical start has the least cyclic rotation and drift (m,m)."""
    z = 0j
    d = 1j
    path = []
    for b in w:
        path.append(z)
        d *= 1j if b == '1' else -1j
        z += d
    check(d == 1j and abs(z.real) == abs(z.imag) > 0)
    m = abs(int(z.real))
    rot = (m+m*1j)/z
    blocks = defaultdict(list)
    for t,u in enumerate(path):
        r = rot*u
        x,y = int(r.real),int(r.imag)
        a,b = divmod(x,m)
        blocks[x-y,b].append(t-a*len(w))
    initial = {}
    toggle = set()
    for point,times in blocks.items():
        times.sort()
        colors = [int(w[t%len(w)]) for t in times]
        check(all(a != b for a,b in zip(colors,colors[1:])),"alternation",len(w))
        initial[point] = colors[0]
        if len(times)%2:
            toggle.add(point)
    entered = sum(initial.values())
    left = sum(b^(k in toggle) for k,b in initial.items())
    check(left-entered == w.count('0')-w.count('1'))
    valid = []
    for j in range(1,m+1):
        if m%j:
            continue
        partial = {}
        if all(partial.setdefault((l,r%j),b) == b for (l,r),b in initial.items()):
            valid.append(j)
    need = min(valid)
    check(valid == [j for j in range(1,m+1) if m%j == 0 and j%need == 0])
    return Pass(len(w),m,w,dict(blocks),initial,frozenset(toggle),entered,left,need)


def mass_profile(v,n):
    """Minimum mass for n entire periods at each cyclic starting index."""
    check(type(n) is int and n >= 1)
    p = v.p
    total = v.entered*n
    delta = [0]*(p+1)
    maxgap = 0
    for times in v.visits.values():
        for a,b in zip(times,times[1:]):
            if v.word[b%p] == '0':
                continue
            q,r = divmod(b-a,p)
            maxgap = max(maxgap,q+bool(r))
            total += min(q,n)
            if q < n and r:
                # (b-i) mod p < r iff i is in [b-r+1,b] cyclically.
                left,right = (b-r+1)%p,b%p
                if left > right:
                    total += 1
                delta[left] += 1
                delta[right+1] -= 1
    ans = []
    for y in delta[:-1]:
        total += y
        ans.append(total)
    check(all(abs(x-y) <= 1 for x,y in zip(ans,ans[1:]+ans[:1])))
    return ans,maxgap


def bounds(v):
    store = []
    for n in (1,2):
        values,gap = mass_profile(v,n)
        check(gap <= 2)
        store.extend((min(values)-n*v.entered,max(values)-n*v.entered))
    check(store[0] == store[2])
    return store[0],store[1],store[3]


def fold_witness(row,seen,histories):
    """Read one actual orbit. Normalize each prefix of its charged passes."""
    sites = tuple(zip(row[:6:2],row[1:6:2]))
    text,pos,_,phase,_,_ = replay(sites,row[6])
    check(phase == row[10])
    frames = []
    for a,b,P,p in zip(row[12::4],row[13::4],row[14::4],row[15::4]):
        check(2*P <= b-a and P%p == 0)
        if p == 104:
            continue
        check(p in PERIODS)
        w = text[a:a+p]
        if p not in seen:
            seen[p] = passage(canonical(w))
        u = seen[p]
        t = (w+w).find(u.word)
        check(0 <= t < p)
        origin = pos[a+t]
        rotation = (pos[a+t+p]-origin)/(u.m+u.m*1j)
        check(rotation in (1,-1,1j,-1j))
        placement = []
        for old,base,orientation in frames:
            sign = rotation*orientation.conjugate()
            shift = (origin-base)*orientation.conjugate()
            check(sign in (-1,1))
            placement.append((old.p,int(sign.real),int(shift.real-shift.imag),int(shift.real)%old.m))
        histories[p].add(tuple(placement))
        frames.append((u,origin,rotation))


@cache
def catalogue():
    seen = {}
    histories = defaultdict(set)
    for row in data():
        fold_witness(row,seen,histories)
    check(tuple(sorted(seen)) == PERIODS and all(M%v.m == 0 for v in seen.values()))
    check(sorted(sum(LEVELS,())) == list(PERIODS))
    for j,level in enumerate(LEVELS):
        for p in level:
            check(len(histories[p]) == 1 and len(next(iter(histories[p]))) == j,"orders",p,histories[p])
    return seen,{k:next(iter(h)) for k,h in histories.items()}


def reference():
    # Ke's six-site family, k=2, and imfinn's three-site family, j=0.
    six = ((-87,-55),(-87,-52),(-84,-55),(-82,-61),(-81,-55),(-80,-60))
    word = replay(tuple((x-4,y-4) for x,y in six),19183)[0]
    check(word[14723:14723+232] == (V*3)[36:36+232])
    text = replay(((-399,-372),(-600,-579),(-200,-217)),192508)[0]
    C = text[167037:167037+2752]
    ref = [passage(canonical(w)) for w in (W,V,C)]
    check([(u.p,u.m) for u in ref] == [(104,2),(116,2),(2752,20)])
    return ref


def equations(v,n,b):
    """Remove a free b-periodic background on the partial footprint.

    Encode values on line l and residue x as bit (l-low)*n+x. Compare
    consecutive observed residues in each class modulo gcd(b,n).
    """
    check(n%v.m == 0)
    b = gcd(b,n)
    lo,hi = min(l for l,x in v.initial),max(l for l,x in v.initial)
    masks = defaultdict(int)
    rhs = 0
    for l in range(lo,hi+1):
        row = (l-lo)*n
        for r in range(b):
            cols = [(x,v.initial[l,x%v.m]) for x in range(r,n,b) if (l,x%v.m) in v.initial]
            for (x,X),(y,Y) in zip(cols,cols[1:]):
                masks[y-x] |= 1<<(row+x)
                rhs |= (X^Y)<<(row+x)
    def project(z):
        out = 0
        for step,mask in masks.items():
            out |= (z^(z>>step))&mask
        return out
    return lo,hi,project,rhs


def signatures(v,u,n,b):
    """All nonzero signatures of a source u relative to target v.

    Position (s,a,c) uses the source toggle bit at (s*l+a,s*x+c).
    Include the zero vector once for all placements missing the target,
    as well as every actual zero signature which intersects the strip.
    """
    check(n%u.m == 0)
    lo,hi,proj,demand = equations(v,n,b)
    m = u.m
    source_low = min(l for l,x in u.toggle)
    source_high = max(l for l,x in u.toggle)
    copies = ((1<<n)-1)//((1<<m)-1)
    out = defaultdict(list)
    out[0].append(None)
    for s in (-1,1):
        rows = [0]*(source_high-source_low+1)
        for l,x in u.toggle:
            rows[l-source_low] |= 1<<((s*x)%m)
        first = source_low-max(s*lo,s*hi)
        last = source_high-min(s*lo,s*hi)
        for c in range(m):
            k = s*c%m
            shifts = 0
            for j,z in enumerate(rows):
                mask = (z>>k)|((z&((1<<k)-1))<<(m-k))
                y = j if s == 1 else len(rows)-1-j
                shifts |= (mask*copies)<<(n*y)
            for a in range(first,last+1):
                start = lo+a-source_low if s == 1 else source_high+lo-a
                score = proj(shifts>>(n*start) if start >= 0 else shifts<<(-n*start))
                out[score].append((u.p,s,a,c))
    return out,demand


def single(v,u,b):
    n = lcm(v.m,u.m)
    d,x = signatures(v,u,n,b)
    check(x != 0)
    return d.get(x,[])


def pairs(v,first,second,n,b):
    """Check two unknown placements by matching their sum over F_2."""
    cache_first = {}
    for u in second:
        d,req = signatures(v,u,n,b)
        check(req != 0)
        if u.p in first:
            cache_first[u.p] = d
        for e in cache_first.values():
            for val,place in d.items():
                for x in e.get(val^req,()):
                    for y in place:
                        yield x,y
    check(set(cache_first) == set(first))


def shortest(bank,hist):
    """Finite lower bounds and uniqueness of the relative placements."""
    check(tuple(p for p,u in bank.items() if FREE%u.demand == 0) == ROOTS)
    depth_two = []
    for v in sorted(bank.values(),key=lambda x:x.p):
        if v.p == U or SHALLOW%v.demand:
            continue
        found = single(v,bank[U],FREE)
        if v.p == 1624:
            check(not found)
        else:
            check(tuple(found) == hist[v.p],"one",v.p,found,hist[v.p])
            depth_two.append(v.p)
    check(tuple(depth_two) == FIRST)

    # The one depth-three case whose demands have only one factor of 3.
    choices = []
    for p in ROOTS+FIRST:
        n = lcm(bank[p].m,bank[U].m,bank[1624].m)
        choices += list(pairs(bank[1624],(U,),[bank[U],bank[p]] if p != U else [bank[U]],n,FREE))
        # The unordered pair (U,U) is included for each p. It never works.
    check(choices == [hist[1624]],"1624",choices)
    narrow = tuple(p for p in FIRST if bank[p].m%9 == 0)
    check(narrow == (1204,2324,2508,2524,3276,4144))
    deep = tuple(p for p in SECOND+THIRD if p != 1624)
    check(all(bank[p].demand%9 == 0 for p in deep))
    for p in deep:
        possible = [x for h in narrow for x in single(bank[p],bank[h],SHALLOW)]
        if p in THIRD:
            check(not possible)
        else:
            check(possible == [hist[p][-1]],"two",p,possible,hist[p])
            check(hist[p][-1][0] in FIRST)
    # Test one or two 9-divisible sources before each final pass.
    candidates = tuple(p for p in FIRST+SECOND if bank[p].m%9 == 0)
    check(set(FIRST+SECOND)-set(candidates) == {532,3596,5060,1624,21456})
    check(all(bank[p].m in (36,72) for p in candidates))
    for p in THIRD:
        v = bank[p]
        check(not any(single(v,bank[h],SHALLOW) for h in candidates))
        pair = list(pairs(v,narrow,[bank[h] for h in candidates],72,SHALLOW))
        check(pair == [hist[p][-2:]],"three",p,pair,hist[p])
        check([x[0] for x in pair[0]] == [1204,3032])
    print("Unique shortest histories by length",*(len(v) for v in LEVELS))


def summary():
    bank,hist = catalogue()
    rows = sorted(list(bank.values())+reference(),key=lambda x:x.p)
    print("p   m   d   in   out   beta   gamma1   gamma2    charged placements from target")
    for v in rows:
        check(v.p == 104 or v.entered > 0)
        print(v.p,v.m,v.demand,v.entered,v.left,*bounds(v),*hist.get(v.p,()))
    shortest(bank,hist)
    print("PASS")


if __name__ == "__main__":
    if hasattr(sys,"set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("values",nargs="*",type=int,metavar="integer")
    a = parser.parse_args()
    if not a.values:
        summary()
    elif len(a.values) in (2,3):
        p,n = a.values[:2]
        v = catalogue()[0].get(p)
        if v is None:
            v = next((r for r in reference() if r.p == p),None)
        if v is None or n <= 0:
            parser.error("unknown period or nonpositive repetition count")
        mass,_ = mass_profile(v,n)
        if len(a.values) == 3:
            print(mass[a.values[2]%p])
        else:
            print(min(mass),max(mass))
    else:
        parser.error("usage: passages.py [period n [phase]]")

