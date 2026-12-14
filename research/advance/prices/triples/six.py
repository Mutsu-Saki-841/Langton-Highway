"""Minimum initial mass for any exact six-letter defect count.

Use solve(n) for a minimum seed. Use triple(n) for the uniform moving
three-cell family at n >= 7585. Coordinates are x east and y north,
the initial heading is north, and phases are numbered from zero.
"""
from functools import cache
import gzip
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
STEP = ((0,1),(1,0),(0,-1),(-1,0))
START = 7585
LAST_TWO = 29901


def validate(n):
    if type(n) is not int or n < 0:
        raise ValueError("need a nonnegative integer")


@cache
def table():
    rows = tuple(tuple(map(int,s.split())) for s in
                 (ROOT/"six.txt").read_text(encoding="ascii").splitlines())
    if (len(rows) != 163 or max(row[0] for row in rows) != START+162 or
            any(len(row) != 14 or row[0]%163 != j for j,row in enumerate(rows))):
        raise ValueError("bad residue table")
    return rows


def triple(n):
    validate(n)
    if n < START:
        raise ValueError("three-site wave requires n >= 7585")
    row = table()[n%163]
    base,phase,x,y,a,b,c,d,e,*_ = row
    q = (n-base)//163
    if q < 0 or n != base+163*q:
        raise ValueError("bad wave root")
    sites = [(x-12*q,y-12*q),(a-12*q,b-12*q),(c,d)]
    return dict(r=6,n=n,sites=sites,entry=e+3028*q,mass=3,phase=phase)


@cache
def bins():
    ans = {1:{},2:{}}
    with gzip.open(ROOT.parent/"price-bins.txt.gz","rt",encoding="ascii") as f:
        next(f)
        for line in f:
            m,r,n,points,rays,quadrants,e,x,y,u,v = map(int,line.split())
            if r != 6:
                continue
            if m not in ans or n in ans[m] or points+rays+quadrants < 1:
                raise ValueError("bad price bins")
            ans[m][n] = (e,((x,y),(u,v))[:m])
    return ans


@cache
def small_module():
    spec = importlib.util.spec_from_file_location(
        "_six_finite_lookup", ROOT.parent/"small"/"lookup.py")
    if spec is None or spec.loader is None:
        raise ImportError("small/lookup.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def minimum(n):
    validate(n)
    if n <= 1:
        return 5
    if n == 2:
        return 4
    if n == 885:
        return 0
    if n > LAST_TWO:
        return 3
    b = bins()
    return 1 if n in b[1] else 2 if n in b[2] else 3


def recorded_phase(sites,e):
    """Read one period at the independently supplied exact entry."""
    ink = set(sites)
    x = y = h = 0
    bits = []
    for t in range(e+104):
        black = (x,y) in ink
        if t >= e:
            bits.append("1" if black else "0")
        ink.symmetric_difference_update({(x,y)})
        h = (h+1+2*black)%4
        a,b = STEP[h]
        x += a
        y += b
    p = (W+W).find("".join(bits))
    if p < 0:
        raise ValueError("bad recorded entry")
    return p


def solve(n):
    validate(n)
    if n <= 210:
        return small_module().witness(6,n)
    m = minimum(n)
    if not m:
        return dict(r=6,n=n,sites=[],entry=9977,mass=0,phase=0)
    if m == 3:
        return triple(n)
    e,sites = bins()[m][n]
    return dict(r=6,n=n,sites=list(sites),entry=e,mass=m,phase=recorded_phase(sites,e))


if __name__ == "__main__":
    if hasattr(sys,"set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -B six.py TARGET")
    print(json.dumps(solve(int(sys.argv[1]))))

