"""Exact entry and all defect counts for imfinn's three-site wave.

Source of the family and the 2752-step wave:
https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/WAVE.md
This is an independent replay, with no imported data or simulator.
Run python -B wave.py or python -B wave.py j r [r ...].
"""
from collections import Counter
from functools import cache
import argparse
import sys

W = "10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110"
SEED = ((-399,-372),(-600,-579),(-200,-217))
E = 192508
A, U = 167037, 2752
# Half-open intervals in the base reading, period, sign of the height change.
PARTS = ((9977,29765,1040,1), (97385,127513,1040,-1),
         (133195,143355,1040,1), (147257,157406,1040,-1),
         (A,189640,U,1))
LENS = tuple(b-a for a,b,_,_ in PARTS[:-1])
PHASE = {(W+W)[i:i+20]: i for i in range(104)}


def base():
    ink, bits, path = set(SEED), [], []
    x = y = h = 0
    for t in range(E+104):
        if t == E:
            before = ink.copy()
        path.append((x,y,h))
        bit = (x,y) in ink
        bits.append("1" if bit else "0")
        ink.symmetric_difference_update({(x,y)})
        h = (h+1-2*bit) % 4
        u,v = ((0,1),(1,0),(0,-1),(-1,0))[h]
        x,y = x+u,y+v
    w = "".join(bits)
    assert path[E] == (-156,-212,2) and (x,y,h) == (-154,-214,2)
    assert w[E:] == W and w[E-1] != W[-1]
    # The disagreement between two aligned boards misses every future site.
    difference = before ^ {(u-2,v+2) for u,v in ink}
    foot = {(u,v) for u,v,_ in path[E:]}
    assert max(u-v for u,v in difference) == 62
    assert min(u-v for u,v in foot) == 56
    assert difference.isdisjoint(foot | {(u+2,v-2) for u,v in foot})
    return w,path


def geometry(w,path):
    levels = [-x-y for x,y,_ in path]
    assert min(-x-y for x,y in SEED) >= 240
    tests = []
    previous = 0
    for a,b,p,s in PARTS:
        assert b-a >= p and w[a:b-p] == w[a+p:b]
        x,y,h = path[a]
        assert path[a+p] == (x-20*s,y-20*s,h)
        still = levels[previous:a]
        first,last = levels[a:a+p], levels[b-p:b]
        if s == 1:
            assert max(still) < 200 and max(first)-40 < 200 and min(last)+40 >= 240
        else:
            assert min(still) >= 240 and min(first)+40 >= 240 and max(last)-40 < 200
        tests.append([(min(f),max(f)) for f in (still, first, last)])
        previous = b
    assert min(levels[previous:]) == 329
    assert (min(levels[E:]),max(levels[E:])) == (361,371)
    return tests


def runs(w):
    """Half-open matches from all runs of successively phased 20-starts."""
    intervals = []
    start = prev = None
    for i in range(len(w)-19):
        q = PHASE.get(w[i:i+20])
        if prev is not None and q != (prev+1) % 104:
            intervals.append((start,i+19))
            start = None
        if q is not None and start is None:
            start = i
        prev = q
    if start is not None:
        intervals.append((start,len(w)))
    return intervals


def profile(word,n):
    # At least 19 letters of lookahead are available past the n starts.
    short = [0]+[sum(word[i:i+r] not in W+W for i in range(n)) for r in range(1,20)]
    return short,Counter(b-a for a,b in runs(word[:n+19]))


@cache
def certificate():
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    assert len(W) == len(PHASE) == 104
    assert len({(W+W)[i:i+4] for i in range(104)}) == 16
    assert sum(p for _,_,p,_ in PARTS) == 6912
    w,path = base()
    tests = geometry(w,path)
    v = w[A:A+U]
    assert v.startswith("01010") and "01010" not in W+W
    assert path[A] == (-13,-50,3)
    b = PARTS[-1][1]
    assert divmod(b-A,U) == (8,587) and w[A:A+2*U] == v+v
    assert w[A-1] != v[-1] and w[b] != v[587]
    assert all((v+v)[i:i+20] not in PHASE for i in range(U-19,U))
    assert {(a,b) for a,b,_,_ in PARTS[:-1]} <= set(runs(w[:E+19]))
    fixed,wave = profile(w,E),profile(v+v,U)
    assert (fixed[0][5],wave[0][5]) == (2748,63)
    assert (fixed[0][9],wave[0][9]) == (47630,1096)
    assert (fixed[0][10],wave[0][10]) == (57150,1324)
    assert sum((v+v)[i:i+5] == "01010" for i in range(U)) == 63
    assert (sum(fixed[1].values()),sum(wave[1].values())) == (1508,41)
    assert max(wave[1]) == 44 and max(fixed[1]) == 30128
    assert Counter({l:n for l,n in fixed[1].items() if l>=104}) == Counter((*LENS,10266))
    assert E-5-sum(LENS)-10266 == 112012
    return fixed,wave,tests


def amount(profile,n,r):
    short,hist = profile
    return short[r] if r < 20 else n-sum(c*max(0,l-r+1) for l,c in hist.items())


def entry(j):
    if j < 0:
        raise ValueError("require j >= 0")
    return E+6912*j


def count(j,r):
    if j < 0 or r < 1:
        raise ValueError("require j >= 0 and r >= 1")
    fixed,wave,_ = certificate()
    return (amount(fixed,E,r)+j*amount(wave,U,r)
            +sum(min(1040*j,max(0,r-l-1)) for l in LENS))


def main():
    if hasattr(sys,"set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("j",type=int,nargs="?",default=0)
    cli.add_argument("lengths",type=int,nargs="*")
    args = cli.parse_args()
    if args.j < 0 or any(r<1 for r in args.lengths):
        cli.error("expected j >= 0 and positive window lengths")
    fixed,wave,tests = certificate()
    if not args.lengths:
        print("Unchanged part before each crossing, first period, last period")
        for part,row in zip(PARTS,tests):
            print(part,row)
        print("Base finite matches",sorted(fixed[1].items()))
        print("Wave matches per period",sorted(wave[1].items()))
        print("r    N_r(0)    v_r")
        for r in range(1,46):
            print(f"{r:2} {amount(fixed,E,r):9} {amount(wave,U,r):6}")
    print("PASS. Base, tail, five crossings and seams verified.")
    print("j",args.j,"E",entry(args.j))
    for r in args.lengths:
        print("r",r,"N",count(args.j,r))


if __name__ == "__main__":
    main()
