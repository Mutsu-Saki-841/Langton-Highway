"""Exact all-placement means, including placements with unread initial cells."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from functools import cache
import gzip
import json
import sys

from build import COVER, norm
from density import P, unconditional
from law import collect, moments, saturation


@cache
def families():
    with (COVER / "parents.csv").open(encoding="ascii") as f:
        ids = [(int(row["t1"]), (int(row["x1"]), int(row["y1"])), bool(int(row["c"])))
               for row in csv.DictReader(f)]
    weights = {t: Counter() for t, _, _ in ids}
    with gzip.open(COVER / "children.csv.gz", "rb") as f:
        assert next(f).strip() == b"t1,t2,x2,y2,code"
        for line in f:
            t, _, x, y, code = line.split(b",")
            weights[int(t)][code.strip(), max(abs(int(x)), abs(int(y)))] += 1
    return ids, weights


def bands(R):
    """Yield parent base p and weights H(n)=a+b*n on intervals [lo,hi]."""
    ids, weights = families()
    M = (2*R+1)**2
    far = [(t, (R-norm(p))//2) for t,p,remote in ids if remote and norm(p)<=R]
    earlier = 0
    for t,p,remote in ids:
        if norm(p) > R:
            continue
        top = (R - norm(p))//2 if remote else 0
        diff = defaultdict(lambda: [0,0])

        def add(a, b=0, lo=0, hi=top):
            lo = max(0, lo)
            hi = min(top, hi)
            if lo > hi:
                return
            diff[lo][0] += a
            diff[lo][1] += b
            diff[hi+1][0] -= a
            diff[hi+1][1] -= b

        add(M-1-earlier)
        if not remote:
            earlier += 1
        else:
            for u,k in far:
                flag = int(u<t)
                # Prior occurrences: min(k+1, n+flag).
                add(-flag, -1, hi=k+1-flag)
                add(-k-1, lo=k+2-flag)
        for (code,rho), w in weights[t].items():
            if rho>R:
                continue
            k = (R-rho)//2
            if code==b"L":
                add(-w)
            elif code==b"R":
                add(-w, hi=k)
            elif code==b"M":
                add(-w,-w,hi=k)
                add(-w*(k+1),lo=k+1)
            elif code==b"l":
                add(-w*(k+1))
            else:
                assert code==b"r"
                add(-w*(k+1), w, hi=k)
        pieces = []
        a=b=0
        keys=sorted(diff)
        assert keys[0]==0 and keys[-1]==top+1
        for i,lo in enumerate(keys[:-1]):
            hi = keys[i+1]-1
            a += diff[lo][0]
            b += diff[lo][1]
            assert min(a+b*lo, a+b*hi)>=0
            pieces.append((lo,hi,a,b))
        yield p,pieces


def weighted(z, r, parts):
    n, shift = moments(parts)
    e = z.e * n + P * z.slope * shift
    score = z.peak(r) * n
    threshold = parts[-1][1]
    for length in z.grow[0]:
        cap = r-1-length
        threshold = min(threshold,cap//P)
        if cap>0:
            a,b = moments(parts,cap//P)
            score -= a*cap - P*b
    eq = 0 if z.fixed[-1][0]>=r else moments(parts,threshold)[0]
    assert 0<=eq<=n and 0<=score<=e
    return n,e,score,eq


def summarize(r,R):
    singles={}
    essential = collect(r,R,singles)
    only = [0]*4
    for p,parts in bands(R):
        row = weighted(singles[p], r, parts)
        for i,v in enumerate(row):
            only[i]+=v
    M = (2*R+1)**2
    A,B = essential[1].count, essential[2].count
    assert only[0] == M*A - A*(A+1)//2 - B
    empty = essential[0]
    out=[]
    for m in (1,2):
        total = M if m==1 else M*(M-1)//2
        if not total:
            out.append(dict(mass=m,count=0))
            continue
        zero = M-A if m==1 else (M-A)*(M-A-1)//2
        unique = only if m==2 else (0,0,0,0)
        chosen = essential[m]
        assert total == zero + unique[0] + chosen.count
        counts = [zero,chosen.count] if m==1 else [zero,unique[0],chosen.count]
        e = zero * empty.entry + unique[1] + chosen.entry
        v = zero * empty.score + unique[2] + chosen.score
        eq = zero * empty.equal + unique[3] + chosen.equal
        sat = saturation(m,R)
        assert (eq==total)==(r>=sat)
        out.append(dict(mass=m,count=total,by_contacts=counts,
                        sum_E=e,sum_N=v,mean_E=str(Fraction(e,total)),mean_N=str(Fraction(v,total)),
                        count_N_equals_E=eq,fraction_N_equals_E=str(Fraction(eq,total)),
                        saturation_window=sat))
    return out


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    if hasattr(sys,"set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("r",type=int)
    parser.add_argument("radius",type=int)
    args=parser.parse_args()
    print(json.dumps(summarize(args.r,args.radius),indent=2))
