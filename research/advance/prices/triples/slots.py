"""Essential additional cells at unchanged N5 and N6.

The 136-letter word J also occurs in reconstruction/sparse.py. Here we
test its exact spacing, including overlaps of two modified footprints.
Calling add_mass(n, m) supplies an exact N6=n seed of essential mass m.
"""
from functools import cache
from itertools import product
from pathlib import Path
import argparse
import importlib.util
import json
import sys

ROOT = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("_slots_local_six", ROOT/"six.py")
if _spec is None or _spec.loader is None:
    raise ImportError("missing six.py next to slots.py")
_six = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_six)
W,STEP,solve,table = _six.W,_six.STEP,_six.solve,_six.table

J = ("1011000011011000011000011010000101111000010010000111"
     "101000010000111101000010110011110011010000111101000010000111101000010110010010110110")
DELTA = (-2,2)
MARK = (-7,0)


def require(ok,*why):
    if not ok:
        raise ArithmeticError(why or ("local check failed",))


def rotate(v,h):
    x,y = v
    for _ in range(h):
        x,y = y,-x
    return x,y


def pose(sites,t):
    ink = set(sites)
    x = y = h = 0
    for _ in range(t):
        b = (x,y) in ink
        ink.symmetric_difference_update({(x,y)})
        h = (h+1+2*b)%4
        dx,dy = STEP[h]
        x += dx
        y += dy
    return x,y,h


def anchor(rec):
    """Return the first phase-zero pose after entry, allowing giant delays."""
    a = rec["entry"]+(-rec["phase"])%104
    if rec["mass"] == 3 and rec["n"] > 210:
        v = table()[rec["n"]%163]
        q = (rec["n"]-v[0])//163
        sites = list(zip(v[2:8:2],v[3:8:2]))
        x,y,h = pose(sites,a-3028*q)
        return a,x-12*q,y-12*q,h
    x,y,h = pose(rec["sites"],a)
    return a,x,y,h


def extend(sites,a,origin,heading,indices):
    """Append a nonempty finite collection of nonadjacent marked slots.

    The caller supplies a correct phase-zero permanent-tail anchor at time
    a. Slots use indices measured from that anchor.
    """
    x,y = origin
    dx,dy = rotate(DELTA,heading)
    sx,sy = rotate(MARK,heading)
    bound = max([a]+[(dx*(u-x)+dy*(v-y))//2 for u,v in sites])
    idx = list(indices)
    if (not idx or any(type(j) is not int for j in idx) or 4*(idx[0]-2) <= bound
            or any(j+2>k for j,k in zip(idx,idx[1:]))):
        raise ValueError("slots too early, adjacent or out of order")
    cells = list(sites)+[(x+sx+j*dx,y+sy+j*dy) for j in idx]
    e = a+104*idx[-1]+32*(len(idx)-1)+125
    return cells,e,93


def add_mass(n,m):
    rec = solve(n)
    if type(m) is not int or m < rec["mass"]:
        raise ValueError("mass below the six-letter minimum")
    k = m-rec["mass"]
    if k == 0:
        return rec
    a,x,y,h = anchor(rec)
    dx,dy = rotate(DELTA,h)
    bound = max([a]+[(dx*(u-x)+dy*(v-y))//2 for u,v in rec["sites"]])
    start = 3+bound//4
    sites,e,p = extend(rec["sites"],a,(x,y),h,range(start,start+2*k,2))
    return dict(r=6,n=n,mass=m,sites=sites,entry=e,phase=p)


def physical(words):
    """Prescribe the first two footprints and test every read of the third."""
    ink = {(-7-2*j,2*j) for j,w in enumerate(words) if w == J}
    x = y = h = 0
    for j,w in enumerate(words):
        seen = set()
        for i,char in enumerate(w):
            b = int(char)
            if j == 2 and b != int((x,y) in ink):
                return False
            if w == J and (x,y) == (-7-2*j,2*j) and (x,y) not in seen:
                require(i == 89 and b == 1)
            seen.add((x,y))
            require(0 <= -x+y-4*j <= 10)
            ink.symmetric_difference_update({(x,y)})
            h = (h+1+2*b)%4
            dx,dy = STEP[h]
            x += dx
            y += dy
        if w == J:
            require((-7-2*j,2*j) in seen)
        require((x,y,h) == (-2*(j+1),2*(j+1),0))
    return True


@cache
def factors(r):
    return {(W*2)[j:j+r] for j in range(104)}


def increment(r):
    if not 1 <= r <= 44:
        raise ValueError("use the exact length formula for r >= 45")
    seq = W+J+W
    return sum(seq[i:i+r] not in factors(r) for i in range(len(seq)-r+1))


def delta(indices,r,phase):
    """Price increase at any length under the marked-slot substitution."""
    k = len(indices)
    if not k:
        return 0
    if r < 45:
        return k*increment(r)
    lengths = [(-phase)%104+104*indices[0]+89]
    lengths += [104*(y-x)-4 for x,y in zip(indices,indices[1:])]
    return 36*k+sum(min(x,r-1) for x in lengths)


def test():
    require(len(J) == 136 and J[:89] == W[:89] and J[89] != W[89])
    require(J[125:] == W[93:] and J[124] != W[92])
    passed = []
    for words in product((W,J),repeat=3):
        good = physical(words)
        require(good == (words[-2:] != (J,J)))
        if good:
            passed.append("".join("W" if w == W else "J" for w in words))
    seq = W+J+W
    good45 = [j for j in range(len(seq)-44) if seq[j:j+45] in factors(45)]
    require(good45 == list(range(193-44))+list(range(229,len(seq)-44)))
    require(increment(5) == increment(6) == 0)
    print("Passing last-slot tests",*passed)
    print("Increments at lengths 5 through 10",*(increment(r) for r in range(5,11)))
    sys.path.insert(0,str(ROOT.parent))
    from three import replay,profile
    for n,k in ((0,4),(5,3),(8,2),(21,1),(35,5)):
        rec = solve(n)
        a,x,y,h = anchor(rec)
        idx = [3+a//4+2*j for j in range(k)]
        cells,e,p = extend(rec["sites"],a,(x,y),h,idx)
        require(add_mass(n,rec["mass"]+k)["sites"] == cells)
        w,_,_,ph,_,first = replay(cells,e)
        require(ph == p and all(complex(*q) in first for q in cells))
        v = replay(rec["sites"],rec["entry"])[0]
        before = profile(v)[0]
        after = profile(w)[0]
        require(all(after[r]-before[r] == delta(idx,r,rec["phase"]) for r in range(5,105)))
    require(add_mass(10**100,9)["mass"] == 9)
    print("PASS")


if __name__ == "__main__":
    if hasattr(sys,"set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("integers",type=int,nargs="*")
    args = p.parse_args()
    if not args.integers:
        test()
    elif len(args.integers) == 2:
        print(json.dumps(add_mass(*args.integers)))
    else:
        p.error("use no arguments to test, or pass TARGET MASS")

