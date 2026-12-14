"""Joint reading/drawdown limit laws. Finite verification of the three caps."""
from __future__ import annotations

from collections import Counter
from itertools import product
from pathlib import Path

from sequence import W, P, Q, L, walk, log, overlap, xy, need
from verify9 import evaluate

CAP = ("01010110101101010", "01010110101010101101011010100",
       "010101101010101010000101011010100")
POWER = (9, 15, 14)
PH = (3, 10, 12, 9, 7, 6, 13, 13, 3)
QH = (3, 9, 9, 6, 5, 5, 3, 0, 0)
HERE = Path(__file__).resolve().parent


def histogram(gaps):
    counts = Counter(gaps)
    need(all(0 <= x <= 8 for x in counts))
    return tuple(counts[h] for h in range(9))


def terminal():
    """The histogram of *all landings* is read from an eight-cut block."""
    results = []
    for line in (HERE/"sweep9.txt").read_text(encoding="ascii").splitlines():
        if not line.startswith("cycle "):
            continue
        name, q, first, *tokens = line.split()
        j, d = int(q), int(first)
        evaluate(j, d, tokens)
        gaps = [9+int(j % 2 == 0)-int(g) for z in tokens for g in z.split(",")[0]]
        first_gap = gaps[0]
        k = first_gap-5 if d else -1
        need(k in (0, 1, 2) if d else first_gap == 6)
        pose, word = ((8, 8, 0), Q) if d else ((1, 3, 1), P)
        path = walk(pose, word)[0]
        record = 13+k if d else 9
        counts = histogram(gaps)
        expected = (0,)*k+QH[:9-k] if d else PH
        need(counts == expected == histogram(record-f for x, f, bit in path))
        results.append(k)
        print("Recovery", "P" if k < 0 else "Q"+str(k), *counts)
    need(sorted(results) == [-1, 0, 1, 2])


def gaplist(v, start):
    result, peak = [], start
    for d, f, k in v:
        peak = max(peak, f)
        result.append(peak-f)
    return result, peak


def check_caps():
    p, _ = walk((1, 3, 1), P)
    q, _ = walk((8, 8, 0), Q)
    _, uout = log(p+q)
    caps = []
    for i, w in enumerate(CAP):
        v, e = walk((1, 3, 1), w)
        before, after = log(v)
        ds = [d for d, f in before]
        fs = [f for d, f in before]
        need(e == (0, 8, 0))
        need((min(ds), max(ds), min(fs), max(fs)) == (1, (7, 7, 8)[i], 2, (8, 14, 15)[i]))
        need(sum(before.values()) == POWER[i])
        need(overlap(uout, before, (6, 8)) == ({(1, 3), (2, 2)}, {(2, 2)}))
        caps.append((before, after))
        for n in (1, 2, 3):
            z = walk((1, 3, 1), P*n+w+Q*n+L)[0]
            for r in (3, 5, 6, 7):
                g, peak = gaplist(z, r)
                need(peak == 13+i and max(g) <= 8)
                need(g.count(8) == 3*(n-1)+(3*n+2)*(i == 2))
        print("Cap", i, "length", len(w), "first blacks", sum(before.values()))
    for i, j in product(range(3), repeat=2):
        touch, blacks = overlap(caps[i][1], caps[j][0], (-2, 8))
        need((not touch and not blacks) if i == 0 else
             (touch == {(3, 3), (4, 2), (7, 5), (6, 6)} and blacks == {(4, 2), (7, 5)}))
    need(not any(f >= 9 for d, f in caps[0][1]))


def path(widths, tags):
    """On a width increase, the cap that precedes it must be type zero."""
    need(widths and len(widths) == len(tags) and widths[0] > 0)
    need(all(0 <= j < 3 for j in tags))
    need(all(a == b or (a < b and not i) for a, b, i in zip(widths, widths[1:], tags)))
    return "".join(P*n+CAP[i]+Q*n+L for n, i in zip(widths, tags))


def values(widths, tags):
    repeat = sum(a == b for a, b in zip(widths, widths[1:]))
    high = sum(i > 0 for i in tags[:-1])
    black = 8*widths[-1]+2*len(widths)+13+sum(POWER[i] for i in tags)+repeat-2*high
    E = 116*sum(widths)+sum(len(CAP[i])+5 for i in tags)-2
    j7 = sum(3*(n-1)+(3*n+2)*(i == 2) for n, i in zip(widths, tags))
    # The penultimate two pre-tail reads are the suffix of L. If one of them
    # has drawdown 8 it would have to be removed from this count.
    end = walk((0, 8, 0), L)[0][-2:]
    need(min(f for x, f, bit in end) > 7)
    return black, E, j7


def seed(widths, tags):
    v, _ = walk((1, 3, 1), path(widths, tags)+W*4)
    first, _ = log(v)
    return {xy(d, f) for (d, f), k in first.items() if k}


def replay(widths, tags):
    board = seed(widths, tags)
    m, E, j7 = values(widths, tags)
    need(m == len(board))
    untouched = board.copy()
    text = path(widths, tags)+W*4
    need(len(text) == E+2+416)
    x = y = h = q = j = 0
    cert = Counter()
    for t, bit in enumerate(text):
        p = x, y
        need(int(p in board) == int(bit))
        if t < E:
            q = max(q, y-x)
            j += q-y+x == 8
            cert[q-y+x] += 1
        board.symmetric_difference_update({p})
        untouched.discard(p)
        h = (h+1-2*int(bit)) % 4
        x += (0, 1, 0, -1)[h]
        y += (1, 0, -1, 0)[h]
    need(j == j7 and max(cert) <= 8 and not untouched)
    return tuple(cert[j] for j in range(9))


def main():
    terminal()
    check_caps()
    for a in product(range(3), repeat=4):
        replay([3]*4, a)
        replay([1, 1, 2, 5, 5, 5], [a[0], 0, 0, *a[1:]])
    print("Independent Cartesian replays", 162)
    for i in range(3):
        widths = [1 << (x.bit_length()-1) for x in range(1, 32)]
        tags = [i if x & (x+1) else 0 for x in range(1, 32)]
        print("Dyadic sample", i, *values(widths, tags), *replay(widths, tags))
    # The event count includes one missing read at time zero.
    lost = (139632+2*7*19)*390815+242+1
    need(lost == 54674237113 and lost*5+4*25 < 274_000_000_000)
    need(4*19*390815 == 29_701_940)
    print("Loss and extra cost per symbol", lost, 4*19*390815)
    print("PASS")


if __name__ == "__main__":
    main()
