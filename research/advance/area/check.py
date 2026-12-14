"""Finite data for SQUARE.md and PACKING.md, with extra whole-path tests.

The proof uses the local tables, not extrapolation from the sample paths.
All computations use Python integers. Run python -B check.py.
"""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache

import construct as c


def check(condition, what=None):
    if not condition:
        raise AssertionError(what)


def df(z):
    x, y = z
    return x + y, y - x


def independent(word, x=0, y=0, dx=0, dy=1):
    """Cartesian replay. This uses neither the exported track nor its poses."""
    sites, first, last = [], set(), {}
    for ch in word:
        z = (x, y)
        if z in last:
            check(last[z] != ch, (z, len(sites)))
        elif ch == "1":
            first.add(z)
        last[z] = ch
        sites.append(z)
        dx, dy = ((dy, -dx) if ch == "0" else (-dy, dx))
        x, y = x + dx, y + dy
    return sites, first, (x, y), (dx, dy)


def bounds(it):
    seq = list(it)
    return min(seq), max(seq)


@lru_cache(maxsize=None)
def good(k):
    return {(c.W * 2)[i:i+k] for i in range(104)}


def table_road():
    w = c.W
    check(len(w) == 104 and len(good(20)) == 104)
    path, init, end, h = independent(w)
    check(end == (-2, 2) and h == (0, 1))
    check(len(init) == 13 and set(map(df, init)) == c.START)
    check(bounds(df(z)[0] for z in path) == (-7, 3))
    check(bounds(df(z)[1] for z in path) == (0, 10))
    check(bounds(df(z)[1] for z in init) == (0, 6))
    classes = defaultdict(list)
    # Translate each time in a single road period to a visit at f in 0..3.
    for i, z in enumerate(path):
        d, f = df(z)
        j, u = divmod(f, 4)
        classes[(d, u)].append((i - 104*j, int(w[i])))
    check(set(classes) == {(d, u) for d in range(-7, 4) for u in range(4)
                           if (d-u) % 2 == 0})
    totals, output = [0]*4, [[] for u in range(4)]
    for d, u in sorted(classes):
        seq = [bit for _, bit in sorted(classes[d, u])]
        check(seq == [i % 2 for i in range(len(seq))])
        totals[u] += len(seq)
        if len(seq) % 2:
            output[u].append(d)
    check(totals == [25, 32, 27, 20])
    check(output == [[-6, 0, 2], [-7, 3], [-2], [-7, -5, -3, -1, 1, 3]])
    check(independent(w * 5)[1] == init)
    print("W", "classes", len(classes), "visits", totals, "final-black", output)


def joint(u, expected, j=0):
    marks, motion = c.stencil(u)
    path, _, end, h = independent(u.word)
    goal = c.Pose(*df(end), ((0, 1), (1, 0), (0, -1), (-1, 0)).index(h))
    check(goal == motion and (len(u.word), len(marks), *df(end), goal.h) == expected)
    complete = c.W*3 + u.word + c.W*5
    _, seed, _, _ = independent(complete, 6, -6)
    old = {(d, f-12) for d, f in c.START}
    check(set(map(df, seed)) == old | marks)
    check(not old & marks)
    sites = set(map(df, path))
    check(u == c.Y or marks <= sites)
    allsites = sites | marks
    dspan, fspan = [bounds(z[i] for z in allsites) for i in range(2)]
    out = [c.rot(-motion.h % 4, d-motion.d, f-motion.f)[1]
           for d, f in allsites]
    expected_span = {
        "A": ((-3, 15), (-4, 14), 6),
        "B": ((-19, 3), (0, 20), 14),
        "K": ((-3, 9), (0, 14), 6),
        "J": ((-3, 2*j+11), (0, 2*j+16), 6),
        "Y": ((-6, 3), (0, 14), 6),
    }
    check((dspan, fspan, max(out)) == expected_span[u.tag])
    if u.tag in "JK":
        check(bounds(f-d for d, f in allsites) == (0, 10))
        check(max(f-d for d, f in marks) == 10)
    # A mature four-period left extension and an additional right extension
    # must use the same marks. The proof cuts at three incoming periods.
    _, more, _, _ = independent(c.W*7 + u.word + c.W*9, 14, -14)
    check(set(map(df, more)) == {(d, f-28) for d, f in c.START} | marks)
    if u.tag != "J" or j == 6:
        print(u.tag, "length mass d f h", expected, "D F outMax", dspan, fspan, max(out))


def pump():
    # Split the one variable joint including the adjoining road pieces.
    P = c.W*3 + c.W[:14] + c.J0
    Q = c.W[16:] + c.W*5
    path, _, start, h = independent(P, 6, -6)
    check((df(start), h) == ((3, 7), (-1, 0)))
    check(bounds(df(z)[0] for z in path) == (-7, 5))
    path_x, _, end_x, hx = independent(c.X, *start, *h)
    check((df(end_x), hx) == ((5, 9), h))
    check(bounds(df(z)[0] for z in path_x) == (3, 7))
    path_q, _, _, _ = independent(Q, *start, *h)
    check(bounds(df(z)[0] for z in path_q) == (1, 31))
    # For j>=3 the last X sees at most two preceding copies, and Q sees at
    # most three. The added initial cost per interior X is one.
    check(len(independent(c.X*3, *start, *h)[1]) -
          len(independent(c.X*2, *start, *h)[1]) == 1)
    for j in (3, 4, 6, 7, 18):
        joint(c.J(j), (119+8*j, 18+j, 5+2*j, 9+2*j, 1), j)
    print("pump P X Q, d ranges [-7,5], [3,7]+2i, [1,31]+2j")


def defects(u, k):
    s = c.W + u.word + c.W
    return [i-104-u.p for i in range(len(s)-k+1) if s[i:i+k] not in good(k)]


def table_words():
    data = [(c.A, (0,7,59,110)), (c.B, (0,6,49,72)), (c.K, (0,1,8,21)),
            (c.J(6), (0,8,62,85)), (c.Y, (0,4,19,33))]
    for u, exact in data:
        v = tuple(len(defects(u, k)) for k in (8,9,14,21))
        check(v == exact, u)
        check(defects(u, 45) == list(range(-44, len(u.core))))
        print(u.tag, "defects 8 9 14 21", v, "all core hits bad at 45")
    x = c.X
    extra = {}
    for k in range(1, 46):
        extra[k] = sum((x*7)[i:i+k] not in good(k) for i in range(8))
        check(len(defects(c.J(7), k)) - len(defects(c.J(6), k)) == extra[k])
    check([extra[k] for k in (8,9,14,21,45)] == [0,1,7,8,8])
    print("X added defects 8 9 14 21 45", [extra[k] for k in (8,9,14,21,45)])


def samples():
    # The samples are regression tests only. They are not used to infer
    # any statement for an unbounded parameter.
    for t, g in ((2, None), (2, 8), (3, None), (6, 17)):
        pairs, points, info = c.summary(t, g)
        s = info["inserts"]
        check(sum(n for n,u in pairs) == 24*t*t + 78*t + 45 - 2*s)
        check(info["saturation"] == 1248*t + 3687 if g is None
              else info["saturation"] <= 104*(g+9)+151)
        word = "".join(c.W*n+u.word for n,u in pairs)
        read = word + c.W * 7
        sites, init, z, h = independent(read)
        check(points == init and h == (0,1) and df(z) == (-24*t-24,4))
        check(max(max(abs(x), abs(y)) for x, y in sites[:len(word)]) <= 12*t+72)
        check(c.replay(pairs, points) == c.Pose(-24*t-24, 0, 0))
        for k, cnt in ((8, 0), (9, info["N9"]), (14, 300*t - 147 + 19*s),
                       (21, info["N21"]), (45, c.large_count(pairs, 45))):
            check(sum(read[i:i+k] not in good(k)
                      for i in range(len(read)-k+1)) == cnt)
        r = info["saturation"]
        check(c.large_count(pairs, r) == info["E"])
        check(c.large_count(pairs, r-1) < info["E"])
        print("sample", info)


if __name__ == "__main__":
    table_road()
    joint(c.A, (214,25,8,2,2))
    joint(c.B, (218,15,-16,14,2))
    joint(c.K, (103,15,3,7,1))
    joint(c.Y, (36,18,0,8,0))
    pump()
    table_words()
    samples()
    print("PASS")

