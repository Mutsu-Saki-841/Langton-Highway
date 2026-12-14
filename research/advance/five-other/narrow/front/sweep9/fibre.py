"""A one-site insertion controls each interior outward pass independently."""
from __future__ import annotations

from collections import Counter
from itertools import combinations
from math import comb, isqrt

from sequence import A0, P, Q, W, R, L, seed, log, walk, need, coefficients

H = P[9:]
X = P[:9]
Y = "0"
SHORT = Y+H


def slot(i, j):
    """First row and first tile have index zero and are never marked."""
    return 4*j+2-5*i, 4*j+1+3*i


def make(n, m, chosen, skip=False):
    """Return the initial black set, normalized to origin/north."""
    need(n >= 2 and m >= 2)
    initial = seed([n]*m)
    for i, j in chosen:
        need(1 <= i < m and 1 <= j < n)
        p = slot(i, j)
        need(p not in initial)
        initial.add(p)
    if skip:
        # First step goes east. Translate to that point and rotate left.
        need((0, 0) not in initial)
        initial.add((0, 0))
        initial = {(-y, x-1) for x, y in initial}
    return initial


def text(n, m, chosen):
    return "".join("".join(SHORT if (i, j) in chosen else P for j in range(n))
                   +R+Q*n+L for i in range(m))


def correction(r):
    r = min(r, 38)
    ok = {(W+W)[i:i+r] for i in range(104)}

    def count(u):
        return sum((H+u+H)[i:i+r] not in ok for i in range(67+len(u)))

    return count(Y)-count(X)


def defect(r, n, m, t, skip=False):
    a, b, c = coefficients(r)
    z = a*n*m+b*m+c+correction(r)*t
    k = min(r, 38)
    return z-int(skip and P[:k] not in W+W)


def params(E):
    """One common-spectrum family for each E >= 907200."""
    need(E >= 907200)
    H0 = E+(E % 2)
    n = isqrt(H0//112)
    good = [m for m in range(n, n+4) if ((116*n+18)*m-2-H0) % 8 == 0]
    need(len(good) == 1)
    m, = good
    t = ((116*n+18)*m-2-H0)//8
    need(0 <= t <= (n-1)*(m-1))
    return n, m, t, bool(E % 2)


def local():
    need(X == "010000111" and len(H) == 67 and len(SHORT) == 68)
    need(SHORT == P[:3]+P[11:] and P[3:11] == "00011110")
    p, end = walk((1, 3, 1), P)
    short, same = walk((1, 3, 1), SHORT)
    need(end == same and short == p[:3]+p[11:])
    gap, old = p[3:11], p[:3]+p[11:]
    once = {pos for pos, count in Counter((d, f) for d, f, _ in gap).items()
            if count % 2}
    erased = {(3, 1), (2, 4), (1, 3)}
    need(once == erased | {(4, 2)})
    q, _ = walk((8, 8, 0), Q)
    need(erased.isdisjoint((d, f) for d, f, _ in p[11:]+q))
    need((4, 2) not in {(d, f) for d, f, _ in p[:3]})
    a, b = log(p+q)
    c, d = log(short+q)
    need((2, 10) not in b and (2, 4) in A0)
    need(a[4, 2] == 0 and c[4, 2] == 1)
    need({k for k in a.keys() | c.keys() if a.get(k) != c.get(k)}
         == {(4, 2), (2, 4), (3, 1)})
    need({k for k in b.keys() | d.keys() if b.get(k) != d.get(k)} == erased)
    need(min(f for _, f, _ in short) == 1 and max(f for _, f, _ in short) == 9)
    need(sum(f == 1 for _, f, _ in short) == 2)
    # Every black reading in the standard tail has a same-site predecessor
    # less than or equal to 116 steps earlier, for every possible start phase.
    w, _ = walk((1, 3, 1), W*3)
    last = {}
    lags = []
    for t, (d, f, k) in enumerate(w):
        if t >= 208 and k:
            lags.append(t-last[d, f])
        last[d, f] = t
    need(max(lags) == 116 and len(lags) == W.count("1"))
    print("Black-read return lags in W", sorted(Counter(lags).items()))
    delta = [correction(r) for r in range(1, 39)]
    need(delta == [0]*4+[1, 2, 1, -1, -3, -4, -5, -6, -7]+[-8]*25)
    print("Per-site spectrum correction", *delta)


def replay(n, m, selected, skip):
    """Direct Cartesian play using only the seed as input."""
    t = len(selected)
    E = (116*n+18)*m-2-8*t-int(skip)
    cells = make(n, m, selected, skip)
    unseen = cells.copy()
    need(len(cells) == 8*n+10*m+12+t+int(skip))
    need(max(max(abs(x), abs(y)) for x, y in cells)
         == max(5*m+6+int(skip), 4*n+3*m+1))
    x = y = h = peak = 0
    J7 = J8 = 0
    bits = []
    for i in range(E+3*104):
        if i < E:
            f = y-x if not skip else -x-y
            peak = max(peak, f)
            J7 += peak-f >= 8
            J8 += peak-f >= 9
        pos = x, y
        bit = int(pos in cells)
        bits.append(str(bit))
        unseen.discard(pos)
        cells.symmetric_difference_update({pos})
        h = (h+1-2*bit) % 4
        x += (0, 1, 0, -1)[h]
        y += (1, 0, -1, 0)[h]
    need(not unseen and not J8 and J7 == 3*(n-1)*m-t)
    word = "".join(bits)
    need(word == (text(n, m, selected)[int(skip):]+W*3)[:len(word)])
    for r in (5, 6, 7, 13, 22, 37, 38, 68):
        ok = {(W+W)[i:i+r] for i in range(104)}
        need(defect(r, n, m, t, skip) == sum(word[i:i+r] not in ok for i in range(E)))
    return word, E


def main():
    local()
    total = 0
    for skip in (False, True):
        for n, m in ((2, 2), (3, 3), (4, 3)):
            slots = [(i, j) for i in range(1, m) for j in range(1, n)]
            for t in range(len(slots)+1):
                fixed = None
                for selected in combinations(slots, t):
                    word, E = replay(n, m, set(selected), skip)
                    # Equality of these 68-letter histograms implies equality
                    # for every shorter word at the very same starting positions.
                    hist = Counter(word[i:i+68] for i in range(E))
                    if fixed is None:
                        fixed = hist
                    need(hist == fixed)
                    total += 1
    print("Direct replays and 68-letter histograms", total)
    for E in (907200, 907201, 1_000_000, 1_000_001, 2_000_000):
        n, m, t, skip = params(E)
        power = comb((n-1)*(m-1), t).bit_length()-1
        print("Entry", E, "n,m,t,skip", n, m, t, int(skip), "at least 2^", power)
    print("PASS")


if __name__ == "__main__":
    main()
