"""Two successive nonstandard periods from three translated black cells.

Run with no arguments for the finite proof. Pass Q and R for a member
and its complete window count, at any nonnegative Q and positive R.
"""
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from three import W, replay, profile

SEED = ((-326,-303),(-317,-307),(-293,-334))
ENTRY = 199813
RATE = 15152
DRIFT = -36-36j
CUT = 300
WIDTH = 72
STANDARD = ((9977,26039),(35510,50650),(59345,75513),(82345,97903))
ASCENT = (115145,154147)
DESCENT = (158111,172798)
BLOCKS = (*STANDARD,ASCENT,DESCENT)
PERIODS = (1872,1872,1872,1872,5340,2324)
UP = (ROOT/"wave.txt").read_text(encoding="ascii").strip()
HASH = "6018f115cb6cdfdeb733befda3a45fc2cdfa181e300a00b7c16bcc50e1c7d83a"


def check(ok,*why):
    if not ok:
        raise ArithmeticError(why or ("check failed",))


def height(z):
    return int(-z.real-z.imag)


def span(a):
    return min(map(height,a)),max(map(height,a))


def inside(a,high):
    lo,hi = span(a)
    check(lo >= CUT+WIDTH if high else hi < CUT,lo,hi,high)
    return lo,hi


def rates(word):
    ans = {}
    for r in range(1,67):
        ok = {(W+W)[i:i+r] for i in range(104)}
        ans[r] = sum((word+word)[i:i+r] not in ok for i in range(len(word)))
    return ans


def periodic(word,part):
    start = (part+part).find(word[:len(part)])
    check(0 <= start < len(part))
    check(word == (part*(len(word)//len(part)+2))[start:start+len(word)])


@cache
def certificate():
    word,pos,heads,k,d,first = replay(SEED,ENTRY)
    check(k == 99 and d == 2-2j)
    check([first[complex(*p)] for p in SEED] == [26039,26342,75513])
    inside([complex(*p) for p in SEED],True)
    down = word[DESCENT[0]:DESCENT[0]+2324]
    check(sha256(down.encode("ascii")).hexdigest() == HASH)
    check(len(UP) == 1780 and (UP+UP).find(UP,1) == 1780)
    check((down+down).find(down,1) == 2324)
    check(sum(PERIODS) == RATE)
    prev = 0
    stats = []
    for j,((a,b),p) in enumerate(zip(BLOCKS,PERIODS)):
        high = bool(j%2)
        check(prev < a and b-a >= 2*p and b <= ENTRY)
        stats.append((a,b,p,inside(pos[prev:a],high),
                      inside(pos[a:a+p],high),inside(pos[b-p:b],not high)))
        periodic(word[a:b],W if j < 4 else UP if j == 4 else down)
        step = -DRIFT if high else DRIFT
        check(all(pos[i+p] == pos[i]+step and heads[i] == heads[i+p]
                  for i in range(a,b-p)))
        prev = b
    check(inside(pos[prev:],False) == (-41,245) and height(d) == 0)
    # A good run from every recognized 20-letter phase.
    phases = {(W+W)[i:i+20]:i for i in range(104)}
    check(len(phases) == 104)
    matches = []
    start = old = None
    for i in range(ENTRY+1):
        now = phases.get(word[i:i+20])
        if start is not None and now != (old+1)%104:
            matches.append((start,i+19))
            start = None
        if start is None and now is not None:
            start = i
        old = now
    check(start == ENTRY)
    check(all(b in matches for b in STANDARD))
    lengths = Counter(b-a for a,b in matches if (a,b) not in STANDARD)
    check(max(lengths) == 383)
    score,_ = profile(word)
    short = {1:0,2:0,3:0,4:0,**score}
    f,g = rates(UP),rates(down)
    check(f[44] == 1779 and f[45] == 1780)
    check(g[65] == 2323 and g[66] == 2324)
    return stats,short,f,g,lengths


def solve(q,r):
    if type(q) is not int or q < 0 or type(r) is not int or r <= 0:
        raise ValueError("use Q >= 0 and R >= 1")
    stats,short,f,g,lengths = certificate()
    e = ENTRY+q*RATE
    if r <= 65:
        n = short[r]+q*(3*f[r]+g[r])
    else:
        n = e-sum(max(0,b-a+1872*q-r+1) for a,b in STANDARD)
        n -= sum(k*max(0,l-r+1) for l,k in lengths.items())
    return dict(q=q,r=r,n=n,entry=e,phase=99,
                sites=[(x-36*q,y-36*q) for x,y in SEED])


def main():
    stats,short,f,g,lengths = certificate()
    for s in stats:
        print(*s)
    print("Other matches >= 66",sorted((l,k) for l,k in lengths.items() if l >= 66))
    print("r N_r(0) up down increase")
    for r in (5,6,7,8,9,10,21,45,46,65,66):
        print(r,short[r],f[r],g[r],3*f[r]+g[r])
    for q in (0,1,3):
        rec = solve(q,5)
        word,_,_,k,d,_ = replay(rec["sites"],rec["entry"])
        check(k == 99 and d == 2-2j)
        scores,runs = profile(word)
        for r in range(5,105):
            check(solve(q,r)["n"] == scores[r],q,r)
        for r in (383,384,15140,16160,18500,24400,10**50):
            # Long-order checks use the full list of recorded maximal runs.
            check(solve(q,r)["n"] == rec["entry"]-sum(max(0,b-a-r+1) for a,b in runs))
    check(solve(10**100,10**111)["n"] == ENTRY+RATE*10**100)
    print("PASS")


if __name__ == "__main__":
    if hasattr(sys,"set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("values",type=int,nargs="*")
    a = p.parse_args()
    if len(a.values) == 2:
        print(json.dumps(solve(*a.values)))
    elif not a.values:
        main()
    else:
        p.error("use no arguments or Q R")

