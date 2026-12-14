"""Finite coverage for r >= 5 and 0 <= n <= 210.

witness(r, n) returns Cartesian cells, exact entry, phase and selected mass.
The selected mass is minimum when 5 <= r <= 10, or when r > n+20.
For arbitrary r it is at most the sharp uniform budget for n.
uniform(n) returns the sharp mass over all windows and a critical window.
The initial pose is (0,0) facing north. Phase zero starts at W[0].
"""
from bisect import bisect_right
from functools import cache
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
ENTRY_CUTOFF = {4:137, 5:62, 6:58, 7:47, 8:40, 9:36,
                10:32, 11:14, 12:7, 13:0}
EXCEPTIONS = {
    62: (25,26,28),
    63: (26,27,29,36,38,39),
    64: (27,28,30),
    65: (28,29,31),
    66: (29,30,32),
    68: (29,31,32,34),
    69: (30,32,33,35),
    73: (30,34,36,37,39),
    75: (32,),
    77: (34,),
    78: (35,38,39),
}


def budget(r, n):
    """The entry-cutoff guarantee with the exact exceptional pairs removed."""
    if type(r) is not int or r < 5 or type(n) is not int or not 0 <= n <= 210:
        raise ValueError("need integers r >= 5 and 0 <= n <= 210")
    if r in EXCEPTIONS.get(n, ()):
        return 6
    return min(m for m, first in ENTRY_CUTOFF.items() if first <= n)


@cache
def tables():
    seeds = []
    for line in (HERE/"seeds.txt").read_text(encoding="ascii").splitlines():
        e, phase, m, *coords = map(int, line.split())
        sites = tuple(zip(coords[::2], coords[1::2]))
        if len(coords) != 2*m or len(set(sites)) != m:
            raise ValueError("invalid seed row")
        seeds.append((e, phase, sites))
    index = {}
    for line in (HERE/"runs.txt").read_text(encoding="ascii").splitlines():
        n, *values = map(int, line.split())
        cuts = tuple(values[::2])
        ids = tuple(values[1::2])
        if (len(cuts) != len(ids) or cuts[0] != 5 or cuts[-1] > n+21 or
                tuple(sorted(set(cuts))) != cuts or n in index or
                any(i < 0 or i >= len(seeds) for i in ids)):
            raise ValueError("invalid index row")
        index[n] = cuts, ids
    if sorted(index) != list(range(211)):
        raise ValueError("incomplete index")
    return seeds, index


def witness(r, n):
    """Return a fresh dictionary with an independent list of lattice points."""
    limit = budget(r, n)
    seeds, index = tables()
    cuts, ids = index[n]
    e, phase, sites = seeds[ids[bisect_right(cuts, r)-1]]
    if len(sites) > limit or (r > n+20 and e != n):
        raise ValueError("invalid coverage")
    return dict(r=r, n=n, sites=list(sites), entry=e, mass=len(sites), phase=phase)


@cache
def uniform_table():
    rows = tuple(tuple(map(int, s.split())) for s in
                 (HERE/"pointwise.txt").read_text(encoding="ascii").splitlines())
    if len(rows) != 211 or any(i != n or high not in (low, low+1) or r < 5
                              for i,(n,low,high,r) in enumerate(rows)):
        raise ValueError("invalid pointwise table")
    return rows


def uniform(n):
    """Return the exact entry minimum and maximum of the single-window minima."""
    if type(n) is not int or not 0 <= n <= 210:
        raise ValueError("need integer 0 <= n <= 210")
    _,low,high,r = uniform_table()[n]
    return dict(n=n, entry_minimum=low, minimum=high, critical_window=r)


if __name__ == "__main__":
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    if len(sys.argv) != 3:
        raise SystemExit("usage: python -B lookup.py WINDOW TARGET")
    print(json.dumps(witness(*map(int, sys.argv[1:]))))

