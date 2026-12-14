"""Exact finite and infinite examples for the eight-level drawdown allowance.

All public seed coordinates are normalized to initial position (0,0), north.
No external packages. Running the module checks the local identities and also
replays finite examples from their explicit seeds, in Cartesian coordinates.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import comb

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
P = "0100001111010111100001000010100001111010000100001111010000100001111011001101"
Q = "1001000011110100001000011110100001010010"
R = "0101101011010"
L = "10010"
DF, DD = (1, 1, -1, -1), (-1, 1, 1, -1)

# Relative coordinates (D,F). Each set consists of initially black sites.
A = {(2, 2), (2, 4), (4, 4), (5, 5), (6, 2), (6, 4), (7, 3), (7, 5)}
A0 = {(2, 2), (2, 4)}
LEFT = {(-1, 9), (0, 8)}
RIGHT = {(2, 2), (2, 8), (4, 2), (4, 8), (5, 3), (5, 5), (5, 7)}
TAIL = {(1, 3), (1, 5), (0, 6), (2, 4), (3, 5), (0, 8), (-1, 9), (-3, 9),
        (-5, 9), (-4, 8), (-3, 7), (-3, 5), (-2, 4)}


def need(test, why="failed check"):
    if not test:
        raise ValueError(why)


def xy(d, f):
    need((d-f) % 2 == 0)
    return (d-f+2)//2, (d+f-4)//2


def band(previous, n):
    """New first-black requirements in one pass, in its local coordinates."""
    need(0 <= previous <= n and n > 0)
    points = LEFT | A0
    for j in range(previous, n):
        tile = A-A0 if j == previous else A
        points.update((8*j+d, f) for d, f in tile)
    right = RIGHT-{(2, 2)} if previous == n else RIGHT
    points.update((8*n+d, f) for d, f in right)
    return points


def seed(widths, tail=True):
    """Return the explicit finite black set. widths is nonempty and nondecreasing."""
    n = 0
    black = set()
    m = 0
    for i, w in enumerate(widths):
        points = band(n, w)
        black.update(xy(d-2*i, f+8*i) for d, f in points)
        n, m = w, i+1
    need(m > 0)
    if tail:
        black.update(xy(d-2*m, f+8*m) for d, f in TAIL)
    return black


def rays():
    """The 17 rays for widths 1,2,3,... . Each item gives (origin, step)."""
    for d, f in sorted(band(0, 1)):
        yield xy(d, f), ((-5, 3) if (d, f) in LEFT | A0 else (-1, 7))


def prefix(widths):
    return "".join(P*n+R+Q*n+L for n in widths)


def coefficients(r):
    """N_r = a * sum(widths) + b * len(widths) + c."""
    need(r >= 1)
    r = min(r, 38)
    legal = {(W+W)[i:i+r] for i in range(104)}

    def count(u, v):
        need(len(v) >= r-1)
        return sum((u+v)[i:i+r] not in legal for i in range(len(u)))

    a = count(P, P)+count(Q, Q)
    b = count(P, R+Q)+count(R, Q)+count(Q, L+P)+count(L, P)-a
    c = count(Q+L, W)-count(Q+L, P)
    return a, b, c


def stats(widths):
    n, m, s = widths[-1], len(widths), sum(widths)
    repeats = sum(i == j for i, j in zip(widths, widths[1:]))
    return (8*n+9*m+repeats+13, max(5*m+6, 4*n+3*m+1),
            116*s+18*m-2, 3*(s-m), 4*s+m+1, 11*s+3*m+2)


def walk(start, word):
    """Explicit (D,F,h) visits including bit values and final pose."""
    d, f, h = start
    visits = []
    for k in map(int, word):
        need((d-f) % 2 == (f-h) % 2 == 0)
        visits.append((d, f, k))
        h = (h+1-2*k) % 4
        d += DD[h]
        f += DF[h]
    return visits, (d, f, h)


def log(visits):
    """Map each visited cell to first-read and final colors."""
    before, after = {}, {}
    for d, f, k in visits:
        need(after.get((d, f), k) == k, ("site", d, f))
        before.setdefault((d, f), k)
        after[d, f] = 1-k
    return before, after


def overlap(old, new, offset):
    """Match old final colors to new input colors, in the new coordinates."""
    u, v = offset
    inherited, shared = set(), set()
    for (d, f), k in new.items():
        if (d+u, f+v) in old:
            need(old[d+u, f+v] == k, ("overlap", offset, d, f))
            shared.add((d, f))
            if k:
                inherited.add((d, f))
    return shared, inherited


def local_checks():
    need(tuple(map(len, (P, Q, R, L, W))) == (76, 40, 13, 5, 104))
    p, e = walk((1, 3, 1), P)
    need(e == (9, 3, 1))
    q, e = walk((8, 8, 0), Q)
    need(e == (0, 8, 0))
    r, e = walk((1, 3, 1), R)
    need(e == (0, 8, 0))
    l, e = walk((0, 8, 0), L)
    need(e == (-1, 11, 1))
    w, e = walk((1, 3, 1), W)
    need(e == (1, 7, 1))
    names = "PQRLW"
    boxes = []
    for name, visits in zip(names, (p, q, r, l, w)):
        ds, fs, _ = zip(*visits)
        boxes.append((min(ds), max(ds), min(fs), max(fs)))
        print(name, "box", *boxes[-1])
    need(boxes == [(1, 8, 1, 9), (1, 8, 7, 13), (1, 5, 2, 8),
                   (-2, 0, 7, 10), (-6, 4, 3, 13)])
    for high in (3, 5, 9):
        gaps = []
        for _, f, _ in p:
            high = max(high, f)
            gaps.append(high-f)
        need(max(gaps) <= 8)
        need(gaps.count(8) == (3 if gaps[0] == 6 else 0))
    uin, uout = log(p+q)
    lin, lout = log(l)
    rin, _ = log(r)
    win, _ = log(w)
    blacks = lambda a: {p for p, k in a.items() if k}
    need([blacks(a) for a in (uin, lin, rin, win)] == [A, LEFT, RIGHT, TAIL])
    # The five possible contacts with the next pass.
    for after, before, shift, expected in (
        (lout, lin, (-2, 8), set()),
        (lout, uin, (-2, 8), set()),
        (uout, uin, (-2, 8), A-A0),
        (uout, uin, (6, 8), A0),
        (uout, rin, (6, 8), {(2, 2)}),
    ):
        shared, inherited = overlap(after, before, shift)
        need(inherited == expected)
        print("Contact", shift, "shared", len(shared), "inherited", len(inherited))
    need(not overlap(uout, win, (-2, 8))[0])
    need(rin[5, 3] == 1 and uout[3, 11] == 0)  # A decrease is impossible.
    # W has vertical span ten. Every fourth copy is already disjoint
    # from the first. The last three checks therefore continue indefinitely.
    runs, _ = walk((1, 3, 1), W*4)
    first, _ = log(runs)
    need(blacks(first) == TAIL)
    need(L[-2:] == W[-2:] and L[-3] != W[-3])
    need(coefficients(5) == (4, 1, 1))
    need(coefficients(6) == (11, 3, 2))
    need(coefficients(38) == (116, 18, -2))
    print("Finite local checks passed")


def replay(widths):
    """Independent north-facing play, driven only by the explicit black set."""
    black = seed(widths)
    mass, radius, E, J7, n5, n6 = stats(widths)
    need(len(black) == mass)
    need(max(max(abs(x), abs(y)) for x, y in black) == radius)
    initial = set(black)
    x = y = h = high = j7 = j8 = 0
    head = prefix(widths)
    text = head+4*W
    for t, c in enumerate(text):
        here = x, y
        bit = int(here in black)
        need(bit == int(c), ("Cartesian replay", widths, t, x, y))
        initial.discard(here)
        if t < E:
            high = max(high, y-x)
            j7 += high-(y-x) >= 8
            j8 += high-(y-x) >= 9
        black.symmetric_difference_update({here})
        h = (h+1-2*bit) % 4
        x += (0, 1, 0, -1)[h]
        y += (1, 0, -1, 0)[h]
    need(not initial)
    need((E, J7, 0) == (len(head)-2, j7, j8))
    need(text[E:E+104] == W[-2:]+W[:-2])
    for k in (5, 6, 11, 21, 37, 38, 104):
        ok = {(W+W)[i:i+k] for i in range(104)}
        bad = sum(text[i:i+k] not in ok for i in range(E))
        a, b, c = coefficients(k)
        need(bad == a*sum(widths)+b*len(widths)+c)
        if k in (5, 6):
            need(bad == (n5 if k == 5 else n6))
    return mass, radius, E, J7, n5, n6


def equal_widths(k, a, b):
    """a,b are zero-based sets of k positions among 2k, with equal sums."""
    need(len(a) == len(b) == k and sum(a) == sum(b))
    universe = set(range(2*k))
    need(set(a) <= universe and set(b) <= universe)
    widths = [1]
    for z, indices in ((a, range(2*k)), (b, reversed(range(2*k)))):
        for i in indices:
            widths.append(widths[-1]+(i in z))
    return tuple(widths)


def main():
    local_checks()
    count = 0
    for m in range(1, 5):
        for widths in combinations_with_replacement(range(1, 6), m):
            replay(widths)
            count += 1
    print("Independent Cartesian replays", count)
    for m in (1, 2, 5, 20):
        projected = {(x+i*dx, y+i*dy) for (x, y), (dx, dy) in rays()
                     for i in range(m)}
        need(seed(range(1, m+1), False) == projected and len(projected) == 17*m)
        print("Increasing widths", m, *replay(tuple(range(1, m+1))))
    for k in (1, 2, 3, 4, 5, 10):
        table = Counter(sum(c) for c in combinations(range(2*k), k))
        families = sum(x*x for x in table.values())
        need(families*(k*k+1) >= comb(2*k, k)**2)
        a = set(range(k))
        w = equal_widths(k, a, a)
        need(stats(w) == (54*k+30, 20*k+11, 464*k*k+652*k+132,
                          12*k*k+3*k, 16*k*k+24*k+6, 44*k*k+67*k+16))
        print("Same spectrum", k, families, *replay(w))
    for k in (1, 2, 5):
        w = tuple(min(9*k+i, 10*k) for i in range(8*k))
        b, _, E, *_ = replay(w)
        need((b, E) == (159*k+12, 9222*k*k+86*k-2))
        print("Quadratic growth", k, b, E)
    print("r a b c")
    for r in range(1, 39):
        print(r, *coefficients(r))
    print("PASS")


if __name__ == "__main__":
    main()
