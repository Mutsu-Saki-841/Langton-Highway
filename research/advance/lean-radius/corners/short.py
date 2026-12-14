"""All short costs in the normalized 4 by 4 domain, without a radius cutoff.

  python -B short.py 0 0 6
  python -B short.py 7172 7268 6
  python -B short.py 8605 8885 6
  python -B short.py 5387 153 10
  python -B short.py --self-test
"""
from __future__ import annotations

from collections import defaultdict
from functools import cache
from pathlib import Path
import argparse
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "plateau"))
from query import encode, growth, require

SOURCE = HERE / "cards.csv"


@cache
def deck():
    with SOURCE.open(encoding="ascii",newline="") as f:
        rows = [tuple(map(int,q)) for q in csv.reader(f)]
    for m,x,y,t,u,*v in rows:
        require(0<m<65536 and t in (0,1) and len(v)==5 and u>=0,"card row")
        require(not t or max(x,y)<=0,"mobile anchor")
    return tuple(rows)


def fixed(B,R,r):
    for q in deck():
        m,x,y,t,b = q[:5]
        rho = max(abs(x),abs(y))
        if b<=B and rho<=R:
            yield q[r-1],m,x,y,b,1+t*((R-rho)//2)


def collect(rows):
    """Merge duplicates and adjacent winners only at equal cost and mask."""
    bins = defaultdict(list)
    for v,m,x,y,b,n in rows:
        bins[(m,x-y,x%2,b)].append((x-2*(n-1),x))
    entries = []
    for (m,d,_,b),parts in sorted(bins.items()):
        intervals = []
        for l,u in sorted(parts):
            if not intervals or l>intervals[-1][1]+2:
                intervals.append([l,u])
            else:
                intervals[-1][1] = max(intervals[-1][1],u)
        for l,u in intervals:
            entries.append(encode(v,m,u,u-d,b,(u-l)//2+1))
    return entries


def query(B,R,r):
    if B<0 or R<0 or not 5<=r<=10:
        raise ValueError("Use a nonnegative budget and radius with 5 <= r <= 10.")
    possible = [*fixed(B,R,r),*growth(B,R,r)]
    value = max(q[0] for q in possible)
    optimal = [w for w in possible if w[0]==value]
    report = dict(B=B,R=R,objective=f"N{r}",value=value,complete=r>=6)
    if r==5:
        _,m,x,y,f,_ = min(optimal,key=lambda q:(max(abs(q[2]),abs(q[3])),q[1:4]))
        report["placements"] = [encode(value,m,x,y,f,1)]
    else:
        winners = collect(optimal)
        report["placements"] = winners
        report["count"] = sum(line.get("count",1) for line in winners)
    return report


def maxima():
    """Each row gives r, Bmin, Bmax, Rmin, Rmax, value, number, mask and first anchor."""
    return [
        (6,7172,7267,7268,7268,29053,3587,0x6F7C,-96,-79),
        (7,4479,4484,3633,3634,35983,1773,0x199D,-89,-61),
        (8,5524,5535,5098,5098,72378,2509,0xDF26,-82,-58),
        (9,5524,5535,4508,4508,95978,2214,0xDF26,-82,-58),
        (10,5387,5391,3983,3984,111283,1916,0xD1CF,-153,-134),
    ]


def self_test():
    for r,b,a,v0,v1 in [(5,4489,154,4488,4489),(6,5387,153,21833,22127),
        (7,5387,153,42522,43261),(8,5387,153,69122,70030),
        (9,5387,153,91844,93088),(10,5387,153,109665,111283)]:
        require(query(b,a-1,r)["value"]==v0 and query(b,a,r)["value"]==v1,
                ("sharp radius",r))
    for r,b0,b1,a0,a1,v,n,m,x,y in maxima():
        for b in [b0,b1]:
            for R in {a0,a1}:
                result = query(b,R,r)
                require(result["count"]==n and result["value"]==v,("maximum",r,b,R))
                require(result["placements"]==[encode(v,m,x,y,b0,n)],("line",r,b,R))
        for b,R in [(b0-1,a0),(b0,a0-1),(b1+1,a1),(b1,a1+1)]:
            require(query(b,R,r)["count"]<n,("boundary",r,b,R))
    require(query(8716,8886,6)["count"]==2,"obstruction")
    for r in range(6,11):
        require(query(0,0,r)["count"]>=1,"zero query")
        f = 10**120+123
        require(query(f,2*f,r)["count"]==1,"large query")
    print("PASS. Endpoint changes, optimizer intervals, zero and large parameters.")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for v in ("B","R","r"):
        p.add_argument(v,nargs="?",type=int)
    p.add_argument("--self-test",action="store_true")
    args=p.parse_args()
    if args.self_test:
        self_test()
        return
    if args.r is None:
        p.error("Provide B R r.")
    try:
        print(json.dumps(query(args.B,args.R,args.r),indent=2))
    except ValueError as e:
        p.error(str(e))


if __name__=="__main__":
    main()
