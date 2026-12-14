"""Literal replay of the witness bank. No search routines or external tables."""
from bisect import bisect_left
from collections import Counter
from functools import cache
from lookup import EXCEPTIONS, ENTRY_CUTOFF, HERE, W, budget, tables, witness

STEP = ((0,1),(1,0),(0,-1),(-1,0))
PHASE = {(W*2)[j:j+104]:j for j in range(104)}


def require(ok, *args):
    if not ok:
        raise ValueError(args or ("check failed",))


def prefix(sites, length):
    """Return the requested bits, final black set, poses at all boundaries."""
    ink = set(sites)
    x = y = d = 0
    bits = []
    poses = [(x,y,d)]
    for _ in range(length):
        if (x,y) in ink:
            bits.append("1")
            ink.remove((x,y))
            d = (d-1) % 4
        else:
            bits.append("0")
            ink.add((x,y))
            d = (d+1) % 4
        a,b = STEP[d]
        x += a
        y += b
        poses.append((x,y,d))
    return "".join(bits),ink,poses


def first_candidate(bits):
    """Screen for a putative entry. certify() must prove it separately."""
    p = PHASE.get(bits[-104:])
    if p is None:
        return None
    e = len(bits)-104
    while e > 0 and bits[e-1] == W[p-1]:
        e -= 1
        p = (p-1) % 104
    return e,p


def certify(sites, e, phase):
    """Prove exact entry and return the length-e word.

    Let P be the footprint of the tested period and D its displacement.
    The final board must agree with the translated entering board on the
    union of P+j D for j>=1. This makes the one-period test inductive.
    """
    require(e >= 0 and 0 <= phase < 104 and len(set(sites)) == len(sites))
    w,after,poses = prefix(sites,e+104)
    require(w[e:] == (W*2)[phase:phase+104] and (not e or w[e-1] != W[phase-1]),
            "incorrect entry",sites,e,phase)
    before = after.copy()
    cells = set()
    for x,y,h in poses[e:-1]:
        before.symmetric_difference_update({(x,y)})
        cells.add((x,y))
    a,b,h = poses[e]
    x,y,h1 = poses[-1]
    dx,dy = x-a,y-b
    require(h == h1 and abs(dx) == abs(dy) == 2)
    # Cells on a common D-line agree in determinant and in x modulo two.
    def key(x,y):
        return x*dy-y*dx,x%2
    first = {}
    for x,y in cells:
        k = key(x,y)
        first[k] = min(first.get(k,10**30),x*dx+y*dy)
    def later(x,y):
        return x*dx+y*dy >= first.get(key(x,y),10**30)+8
    translated = {(x+dx,y+dy) for x,y in before}
    for x,y in translated ^ after:
        require(not later(x,y),"translation fails",e,phase,sites,x,y)
    used = {(x,y) for x,y,_ in poses[:-1]}
    for x,y in sites:
        require((x,y) in used or later(x,y),"nonessential cell",x,y)
    return w[:e]


@cache
def factors(r):
    loops = W*(r//104+2)
    return frozenset(loops[j:j+r] for j in range(104))


def profile(text, phase, rmax=231):
    """Bad-start counts through rmax by binary search on each literal start."""
    e = len(text)
    whole = text+(W*(rmax//104+2))[phase:phase+rmax]
    delta = [0]*(rmax+2)
    for i in range(e):
        lo,hi = 0,rmax+1
        while hi-lo > 1:
            mid = (lo+hi)//2
            if whole[i:i+mid] in factors(mid):
                lo = mid
            else:
                hi = mid
        delta[hi] += 1
    ans = [0]*(rmax+1)
    for r in range(1,rmax+1):
        ans[r] = ans[r-1]+delta[r]
    return ans


def upper():
    require(len(W) == len(PHASE) == len(factors(20)) == 104)
    require(len({(r,n) for n,xs in EXCEPTIONS.items() for r in xs}) == 36)
    seeds,index = tables()
    values = []
    for e,p,sites in seeds:
        text = certify(sites,e,p)
        values.append(profile(text,p))
    count = 0
    allids = set()
    maxima = {}
    for n,(cuts,ids) in index.items():
        high = 0
        k = 0
        for r in range(5,n+22):
            if k+1 < len(cuts) and cuts[k+1] == r:
                k += 1
            i = ids[k]
            allids.add(i)
            e,p,sites = seeds[i]
            m = len(sites)
            require(values[i][r] == n and m <= budget(r,n),r,n,i)
            rec = witness(r,n)
            require(rec == dict(r=r,n=n,entry=e,phase=p,mass=m,sites=list(sites)))
            if r <= n+20:
                count += 1
            else:
                require(e == n and witness(10**80+n,n)["sites"] == list(sites))
            if r in EXCEPTIONS.get(n,()):
                require(m == 6)
            high = max(high,m)
        maxima[n] = high
    require(allids == set(range(len(seeds))))
    require(count == 25531)
    bounds = {m:1+max((n for n in maxima if maxima[n]>m),default=-1)
              for m in range(4,14)}
    require(bounds == {**ENTRY_CUTOFF, 5:79},bounds)
    print("Witnesses",len(seeds),"finite (r,n)",count,"unbounded ranges",len(index))
    print("Certified finite-block upper cutoffs",bounds)
    print("Numbers of targets by selected maximum mass",dict(sorted(Counter(maxima.values()).items())))
    return maxima


if __name__ == "__main__":
    upper()
    print("PASS")

