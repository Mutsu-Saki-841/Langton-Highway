"""Independent lattice checks of the named placements, including the infinite tail.

This uses unbounded integer coordinates and an initially finite set.
The default tests need only the standard word. The optional --long flag
also realizes the first joint minimum and two kinds of tie. Use --offers
to replay the complete CSV of proposed low-cost square placements.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
WORD = "".join(re.findall("[01]", (ROOT/"formal"/"Standard.lean").read_text(
    encoding="utf8").split("def word :", 1)[1].split("[",1)[1].split("]",1)[0]))
if len(WORD) != 104:
    raise ValueError("Expected the 104-letter standard word.")
W = bytes(map(int, WORD))
DICTIONARY = {r: {(W*2)[i:i+r] for i in range(104)} for r in (*range(5,11),103,104)}
if len(DICTIONARY[103]) != 104:
    raise ValueError("Incomplete synchronizing dictionary.")
DIRECTIONS = ((0,1),(1,0),(0,-1),(-1,0))


def require(condition, *context):
    if not condition:
        raise ValueError(context)


def cells(mask, anchor):
    x,y = anchor
    return {(x+i%4,y+i//4) for i in range(16) if mask >> i & 1}


def prove_tail(black, x, y, d, period):
    """Test the entire future by the first-read conditions in a finite strip."""
    trace = []
    a = b = 0
    start = d
    for digit in period:
        trace.append((a,b,digit))
        d = (d+1-2*digit) % 4
        u,v = DIRECTIONS[d]
        a,b = a+u,b+v
    require(d == start and abs(a) == abs(b) == 2, "drift", a,b)
    def level(i,j):
        return (a//2)*i + (b//2)*j
    labels = [level(i,j) for i,j,_ in trace]
    gap = (max(labels)-min(labels))//4
    # Repeated visits of one physical cell are separated by at most gap
    # in period index. Beyond q=gap all predecessor tests are stationary.
    latest = {}
    now = max((level(i-x,j-y) for i,j in black), default=min(labels)-1)
    first_clear = max(gap, (now - min(labels))//4 + 1)
    for q in range(first_clear+1):
        for i,j,digit in trace:
            w = x+i+q*a, y+j+q*b
            if w in latest:
                require(digit == 1-latest[w], "nonalternating repeat", q, w)
            else:
                require(digit == int(w in black), "wrong first-read colour", q, w)
                if q == first_clear:
                    require(digit == 0, "distant first-read black", q, w)
            latest[w] = digit
    # For all later copies, the previous visit (if any) has the same
    # relative position as in the last tested copy. A first visit is
    # white because its level strictly exceeds all current black sites.


def orbit(points, upper):
    """Find the exact onset, starting with a conservative search horizon."""
    ink = points.copy()
    x = y = d = 0
    buf = bytearray()
    for _ in range(upper + 16*104):
        p = x,y
        b = p in ink
        if b:
            ink.remove(p)
        else:
            ink.add(p)
        buf.append(b)
        d = (d+1-2*b) % 4
        u,v = DIRECTIONS[d]
        x += u
        y += v
    word = bytes(buf)
    tail = word[-104:]
    require(tail in DICTIONARY[104], "no standard suffix", points)
    prove_tail(ink,x,y,d,tail)
    e = len(word)-104
    while e and word[e-1] == word[e+103]:
        e -= 1
    require(e <= upper, "insufficient horizon", points, e, upper)
    # A longer suffix cannot start earlier: a standard suffix has period 104.
    return word,e


def counts(word, e, widths):
    """Long windows from consecutive legal 104-windows, short windows directly."""
    result = {}
    short = sorted({r for r in widths if r < 104})
    for r in short:
        legal = DICTIONARY[r]
        result[r] = sum(word[i:i+r] not in legal for i in range(e))
    runs = []
    if any(r >= 104 for r in widths):
        previous = 0
        legal = DICTIONARY[104]
        for i in range(e):
            if word[i:i+104] in legal:
                previous += 1
            elif previous:
                runs.append(previous)
                previous = 0
        require(previous == 0, "legal run touches the final suffix", e)
        # A run of h 104-windows supports max(0,h+104-r) legal r-windows.
        # Overlap by 103 uniquely fixes the common phase.
        for r in widths:
            if r >= 104:
                result[r] = e - sum(max(0,h+104-r) for h in runs)
    return result, runs


def test(name, points, prices, entry=None, limit=320400, runs=None, floor=0):
    word,e = orbit(points, entry if entry is not None else limit)
    got,blocks = counts(word,e,prices)
    require(entry is None or e == entry, name, "onset", e, entry)
    require(e >= floor, name, "lower bound", e, floor)
    require(all(v is None or got[r] == v for r,v in prices.items()), name, got, prices)
    require(runs is None or list(runs) == blocks, name, blocks, runs)
    print(name, "E",e, "N", {r:got[r] for r in prices})
    return got,e


def basic():
    test("12 consecutive", {(x,-2) for x in range(3,15)},
         dict(enumerate([8,85,173,387,517,606],5)),1647)
    test("F44B",cells(0xF44B,(0,0)),{5:3012,6:12230})
    test("21EF",cells(0x21EF,(0,0)),{5:0})
    test("0CA3",cells(0x0CA3,(20,-5)),{5:8630,10:169247},300655)
    test("B2F3",cells(0xB2F3,(-92,-75)),
         {5:8605,6:34715,7:67408,8:109416,9:145469,10:173750,
          104:313259,242:313811,243:313814,3921:320197},320197,
         runs=[3817,138,2136,847])
    test("8FB5",cells(0x8FB5,(-863,-840)),{5:None},415670)
    test("4238/34",cells(0x4238,(-844,-815)),{5:3992+63*34},415596)
    test("4238/74",cells(0x4238,(-1644,-1615)),{5:8654,6:34714},692076)
    test("4238/75",cells(0x4238,(-1664,-1635)),{5:8717,6:34964},698988)
    for b in (280,281,282,284,285,299,300):
        price = {5:b}
        for r, (slope,intercept,start) in enumerate(
                [(7,586,285),(16,1671,280),(24,2208,299),(36,3841,280),(47,5463,280)],6):
            if b >= start:
                price[r]=b*slope-intercept
        test("453A/"+str(b),cells(0x453A,(425-2*b,454-2*b)),price,limit=50000)
    roots = [(0x0001,-137,-119,199),(0xEF6C,-147,-117,227),
             (0xB14E,-140,-122,333),(0xAD17,-142,-123,522),
             (0xD9CE,-146,-117,1419),(0x597F,-140,-123,3823)]
    for j,(mask,x,y,f) in enumerate(roots,1):
        for k in (0,9):
            test(f"{mask:04X}/{k}",cells(mask,(x-2*k,y-2*k)),
                 {5:f},floor=j*104*k,limit=190000)


def offers():
    """Use only the coordinates and a proposed time as inputs to each replay."""
    source = ROOT/"advance"/"budget"/"data"/"exact-winners.csv"
    with source.open(encoding="ascii",newline="") as f:
        rows = list(csv.DictReader(f))
    actual = {}
    bins = {}
    starts = {6:285,7:280,8:299,9:280,10:280}
    for row in rows:
        key = int(row["mask"],0), (int(row["x"]),int(row["y"]))
        r,b,v = int(row["r"]),int(row["b"]),int(row["M_exact"])
        if key not in actual:
            w,e = orbit(cells(*key),int(row["E"]))
            actual[key] = e,counts(w,e,range(5,11))[0]
        e,p = actual[key]
        require(e == int(row["E"]) and p[r] == v and p[5] == b, key, row, e,p)
        require(all(p[j] == int(row[f"N{j}"]) for j in range(5,11)), key, p)
        require(bins.setdefault((r,b),v) == v, key, "incompatible bills",r,b)
    expected = {(r,b) for r,threshold in starts.items() for b in range(threshold+1)}
    require(set(bins) == expected and len(rows)==1545, "missing or extra costs")
    print(f"Replayed {len(actual)} placements for {len(rows)} tickets in {len(bins)} bins.")


def large():
    for k,r,v in [(432,449462,2827912),(442,460012,2897032),(460,478603,3021448)]:
        n = 4+10*(k-41)
        test(f"4238/K{k}",cells(0x4238,(-146-2*n,-117-2*n)),
             {5:2532+63*(k-41),r:v},v)
    n = (8868-140)//2
    test("597F/tie",cells(0x597F,(-140-2*n,-123-2*n)),
         {5:3823,460012:2897032},174156+624*n)
    m = (43235-141)//2
    values,_ = test("6E3E/tie",cells(0x6E3E,(-141-2*m,-122-2*m)),
                    {5:None,478603:3021448},49799+220*m)
    require(values[5]<=28991,"short tie exceeds its budget")


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--long", action="store_true")
    p.add_argument("--offers", action="store_true")
    args=p.parse_args()
    basic()
    if args.long:
        large()
    if args.offers:
        offers()
    print("PASS. Named trajectories only. No exhaustive search.")
