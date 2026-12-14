"""Exact minimum masses for all widths r >= 5 and targets 0 <= n <= 210.

The head starts at (0,0) facing north. A phase of p means bit W[p] is
read at the earliest permanent entry. All indices start at zero.
The result counts bad starting positions on the full infinite reading.
"""
from bisect import bisect_right
from functools import cache
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
W=("1011000011011000011000011010000101111000010010000111"
   "1010000100001111010000101100111100110000110010110110")


@cache
def tables():
    seeds=[]
    source=HERE/"tiny-seeds.txt"
    for line in source.read_text(encoding="ascii").splitlines():
        e,p,m,*a=map(int,line.split())
        sites=tuple(zip(a[0::2],a[1::2]))
        if not (e>=0 and 0<=p<104 and 2*m==len(a) and len(set(sites))==m):
            raise ValueError("Malformed seed.")
        seeds.append((e,p,sites))
    records=[]
    for line in (HERE/"tiny-runs.txt").read_text(encoding="ascii").splitlines():
        n,*a=map(int,line.split())
        cuts,indices=tuple(a[0::2]),tuple(a[1::2])
        if (n!=len(records) or len(cuts)!=len(indices) or not cuts or cuts[0]!=5 or
            cuts[-1]>n+21 or tuple(sorted(set(cuts)))!=cuts or
            not all(0<=i<len(seeds) for i in indices)):
            raise ValueError("Malformed interval.")
        records.append((cuts,indices))
    if len(records)!=211:raise ValueError("Incomplete table.")
    return tuple(seeds),tuple(records)


def _entry(r,n):
    if type(r) is not int or type(n) is not int or r<5 or not 0<=n<=210:
        raise ValueError("Require integers r >= 5 and 0 <= n <= 210.")
    seeds,records=tables()
    cuts,indices=records[n]
    return seeds[indices[bisect_right(cuts,r)-1]]


def minimum(r,n):
    """Return the exact minimum number of initially black cells."""
    return len(_entry(r,n)[2])


def witness(r,n):
    """Return a fresh dictionary and a fresh list of Cartesian coordinates."""
    e,p,sites=_entry(r,n)
    return dict(r=r,n=n,sites=list(sites),entry=e,mass=len(sites),phase=p)


if __name__=="__main__":
    if hasattr(sys,"set_int_max_str_digits"):sys.set_int_max_str_digits(0)
    if len(sys.argv)!=3:raise SystemExit("usage: python -B tiny_lookup.py WINDOW TARGET")
    print(json.dumps(witness(*map(int,sys.argv[1:]))))
