"""A uniform separation of three-site traces after a unit displacement.

Python 3.10+. Run without arguments to verify, or use K R to query.
The independent folding proof is in WAVES.md.
"""
import argparse
from collections import Counter
from functools import cache
import json
import sys

from waves import FACTOR, PHASE, W, base_profile, check, replay, seed, solve, verify

ENTRY = 65891
CHANGED = (-21,-13)
INTERVALS = ((9977,30389),(37265,55998))
LCP = 55998
STEP = 208


def sites(k):
    return seed(k)[:2]+(CHANGED,)


@cache
def base():
    word,pos,head,phase,drift,seen = replay(sites(0),ENTRY)
    small,matching = base_profile(word,ENTRY)
    check(phase == 0 and drift == 2+2j)
    check([seen[complex(*z)] for z in sites(0)] == [30389,30396,LCP])
    check(seen[complex(*seed(0)[2])] > LCP)
    check(pos[LCP] == complex(*CHANGED) and head[LCP] == 1j and word[LCP] == "1")
    def H(z):
        return int(-z.real-z.imag)
    lo,hi = 300,304
    check(all(H(complex(*z)) >= hi for z in sites(0)[:2]))
    check(all(H(complex(*z)) < lo for z in (CHANGED,seed(0)[2])))
    check(max(map(H,pos[:9977+104])) < lo)
    check(min(map(H,pos[30389-104:37265+104])) >= hi)
    check(max(map(H,pos[LCP-104:])) < lo and H(drift) == -4)
    for (a,b),D in zip(INTERVALS,(-2-2j,2+2j)):
        check((a,b) in matching and b-a >= 208)
        check(word[a:b] == (W*((b-a)//104+1))[:b-a])
        check(all(head[t] == head[t+104] and pos[t+104]-pos[t] == D
                  for t in range(a,b-104)))
    check(small[5:11] == (630,2561,4995,8102,10741,12781))
    return small,Counter(b-a for a,b in matching)


def price(k,r):
    small,hist = base()
    if r < 20:
        return small[r]
    start = ENTRY-sum(n*max(0,b+1-r) for b,n in hist.items())
    return start+sum(min(104*k,max(0,r-1-(b-a))) for a,b in INTERVALS)


def compare(k,r):
    if type(k) is not int or k < 0 or type(r) is not int or r < 1:
        raise ValueError("need integers K >= 0 and R >= 1")
    x = solve(k,r)
    y = dict(k=k,r=r,n=price(k,r),entry=ENTRY+STEP*k,phase=0,sites=sites(k))
    return dict(S=x,T=y,lcp=LCP+STEP*k,radius=411+2*k,difference=x["n"]-y["n"])


def check_family():
    check(len(PHASE) == 104 and len(FACTOR[4]) == 16)
    rows = [verify(i) for i in range(18)]
    short_margin = []
    long_margin = []
    long_rate = []
    for i,rec in enumerate(rows):
        gap = rec.price(0,5)-price(i,5)
        growth = rec.change(5)
        check(gap >= 1376 and growth >= 96)
        for r in range(6,45):
            check(price(i,r) == price(0,r) and rec.change(r) > growth)
            short_margin.append(rec.price(0,r)-price(i,r)-gap)
        long_margin.append(rec.price(0,45)-ENTRY-STEP*i-gap)
        long_rate.append(rec.change(45)-18*STEP-growth)
    check(min(short_margin) > 0 and min(long_margin) > 0 and min(long_rate) > 0)
    check(rows[3].price(0,5)-price(3,5) == 1376 and rows[3].change(5) == 96)
    print("T(0) 5..10",*(price(0,r) for r in range(5,11)))
    print("Remainder after subtracting the 5-letter gap")
    print("minimum through r=6..44",min(short_margin))
    print("r >= 45, guaranteed intercept and slope",min(long_margin),min(long_rate))
    # Direct checks of both words, the first mismatching site, and all
    # marked-site touches on examples crossing two residue boundaries.
    for k in (0,1,17,18,36):
        x = compare(k,5)
        s,_,_,phase,_,seen = replay(seed(k),x["S"]["entry"])
        t,pos,head,p,_,f = replay(sites(k),x["T"]["entry"])
        l = x["lcp"]
        check(s[:l] == t[:l] and (s[l],t[l]) == ("0","1"))
        check(head[l] == 1j and pos[l] == complex(*CHANGED))
        check(phase == x["S"]["phase"] and p == 0)
        check([f[complex(*z)] for z in sites(k)] == [30389+104*k,30396+104*k,l])
        check([seen[complex(*z)] for z in seed(k)] == [30389+104*k,30396+104*k,l+1])
        small,matches = base_profile(t,x["T"]["entry"])
        hist = Counter(b-a for a,b in matches)
        for r in (*range(1,46),*(b-a+104*k+j for a,b in INTERVALS for j in (0,1,2)),10**8):
            y = small[r] if r < 20 else x["T"]["entry"]-sum(
                n*max(0,b+1-r) for b,n in hist.items())
            check(y == price(k,r))
    print("PASS")


if __name__ == "__main__":
    if hasattr(sys,"set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("values",nargs="*",type=int)
    args = parser.parse_args()
    if not args.values:
        check_family()
    elif len(args.values) == 2:
        print(json.dumps(compare(*args.values)))
    else:
        parser.error("expect K R")

