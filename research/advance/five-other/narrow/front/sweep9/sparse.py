"""All sublinear masses. A seven-lane strip and one new site per deletion.

Self-contained Python 3.10+ and the seven short words in sparse-bits.txt.
Words use a zero-based index. Internal coordinates are (F=x+y, D=x-y, h).
All example outputs are simulated from normalized Cartesian seed sets.
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
from math import comb
from pathlib import Path

DATA = Path(__file__).with_name("sparse-bits.txt")
WORDS = dict(z.split() for z in DATA.read_text(encoding="ascii").splitlines())
W, L, A, R, P, Z, C = (WORDS[k] for k in "WLARPZC")
Y = R+3*W+R
X = P+5*W+R
IN = W[:15]+"1"
OUT = C[:319]+"1010"
SHORT = C[:255]+C[263:]
TRIM = (0, 1, 2, 47)
MASS = {0: 108, 1: 109, 2: 110, 47: 110}
RAD = {0: 101, 1: 100, 2: 100, 47: 101}
LONG = (2689, 4519, 6211, 5319, 4399, 4561, 2095)
DXY = ((0, 1), (1, 0), (0, -1), (-1, 0))


def require(t, msg="verification failed"):
    if not t:
        raise ValueError(msg)


def walk(p, w):
    f, d, h = p
    path = []
    for b in map(int, w):
        require((f-d) % 2 == 0 and (h-d) % 2 == 0 and b in (0, 1))
        path.append((f, d, h, b))
        h = (h+1-2*b) % 4
        x, y = DXY[h]
        f, d = f+x+y, d+x-y
    return path, (f, d, h)


def boot(n, a, s):
    return walk((41+16*n+4*a, 23, 1), L[:s])[1]


def plan(n, a, s, chosen):
    """Read through OUT, leaving a standard infinite tail."""
    q = 4*n+a
    return (L[s:]+W*(25+q)+A+W*(42+q)+Y+W*(58+q)+X+W*(50+q)
            +Z+W*(41+q)+Y+W*(42+q)+A+W*(19+q)+IN
            +"".join(SHORT if i in chosen else C for i in range(n))+OUT)


def entry(n, a, s, t):
    return 32051+3932*n+728*a-s-8*t


def design(e, b):
    """At a given exact entry and mass, return (n, a, s, t).

    Construction guaranteed e.g. when b>=110, e>=746947+3924*b.
    The calculated range checks can accept smaller examples.
    """
    require(isinstance(e, int) and isinstance(b, int) and e > 0 and b > 0)
    s = TRIM[(32051-e) % 4]
    t = b-MASS[s]
    x = e-32051+s+8*t
    require(x % 4 == 0)
    a = (x//4*pow(182, -1, 983)) % 983
    n = (x-728*a)//3932
    require(n >= 3 and 0 <= t <= n, "outside this strip's parameter range")
    require(e == entry(n, a, s, t))
    return n, a, s, t


def first_black(path):
    first, last = {}, {}
    for f, d, h, b in path:
        k = f, d
        require(b != last.get(k), ("nonalternating", f, d))
        first.setdefault(k, b)
        last[k] = b
    return {k for k, b in first.items() if b}


@lru_cache(None)
def base(s):
    v, end = walk(boot(3, 0, s), plan(3, 0, s, set()))
    require(end == (64, -4, 0))
    tail, final = walk(end, 4*W)
    require(final == (64, -20, 0))
    black = first_black(v+tail)
    require(len(black) == MASS[s])
    require(all(f < 8 or 24 <= f < 72 or f >= 76 for f, d in black))
    require(sum(f < 8 for f, d in black) == 47)
    require(sum(24 <= f < 72 for f, d in black) == 15)
    require(all(58 <= f <= 66 and -10 <= d <= 0
                for f, d in black if 24 <= f < 72))
    require(max((abs(f-boot(3, 0, s)[0])+abs(d-boot(3, 0, s)[1]))//2
                for f, d in black if f < 8) == 24+RAD[s])
    return frozenset(black)


def seed(n, a, s, chosen):
    """O(t+1) seed after constant-size initialization. No long word generated."""
    require(n >= 3 and a >= 0 and s in MASS)
    shift = 16*(n-3)
    raw = {(f+(0 if f < 8 else shift if f < 72 else shift+4*a), d)
           for f, d in base(s)}
    for j in chosen:
        require(0 <= j < n and (20+16*j, 4) not in raw)
        raw.add((20+16*j, 4))
    f0, d0, h = boot(n, a, s)
    raw = {((f-f0+d-d0)//2, (f-f0-d+d0)//2) for f, d in raw}
    for _ in range(h):
        raw = {(-y, x) for x, y in raw}
    require(max(max(abs(x), abs(y)) for x, y in raw) == 8*n+2*a+RAD[s])
    return raw


@lru_cache(None)
def legal(r):
    require(1 <= r <= 45)
    return {(W+W)[i:i+r] for i in range(104)}


def bad(w, r, cyclic=False):
    good = legal(r)
    if cyclic:
        w = w+w[:r-1]
    return sum(w[i:i+r] not in good for i in range(len(w)+1-r))


@lru_cache(None)
def coef(r, s):
    u, v = bad(C, r, True), bad(SHORT, r, True)
    const = bad(plan(3, 0, s, set())+W, r)-3*u
    return const, u, v-u


def defect(n, a, s, t, r):
    """Number of illegal windows on the whole infinite trajectory."""
    require(r >= 1)
    if r <= 44:
        x, y, z = coef(r, s)
        return x+y*n+z*t
    length = 416*n+104*a
    spans = [x+length for x in LONG]+[463, 463, 671]
    return entry(n, a, s, t)-sum(max(0, k+1-r) for k in spans)


def runs(w):
    """Maximal runs of 45-bit matches, returning full run lengths."""
    ok = legal(45)
    ans, m = [], 0
    for i in range(len(w)-44):
        if w[i:i+45] in ok:
            m += 1
        elif m:
            ans.append(m+44)
            m = 0
    if m:
        ans.append(m+44)
    return ans


def local():
    require(tuple(map(len, (W, L, A, R, P, Z, C))) == (104, 142, 220, 175, 181, 124, 1020))
    require(len(legal(20)) == 104)
    require(C[255:264] == "000111101")
    # Boxes are checked at n=a=0. The upper end then shifts by 16*n+4*a.
    records = [
        ("L", (41, 23, 1), L, (41, 21, 3), (35, 45, 18, 28)),
        ("A-", (-59, 21, 3), A, (-63, 37, 1), (-69, -57, 18, 40)),
        ("Y+", (105, 37, 1), Y, (111, 9, 3), (105, 119, 6, 40)),
        ("X-", (-121, 9, 3), X, (-125, 49, 1), (-133, -119, 6, 52)),
        ("Z+", (75, 49, 1), Z, (75, 57, 3), (69, 79, 46, 64)),
        ("Y-", (-89, 57, 3), Y, (-95, 85, 1), (-103, -89, 54, 88)),
        ("A+", (73, 85, 1), A, (77, 69, 3), (71, 83, 66, 88)),
        ("in", (1, 69, 3), IN, (-3, 65, 3), (-3, 1, 66, 72)),
        ("C", (-3, 65, 3), C, (13, 65, 3), (-7, 23, 0, 94)),
        ("out", (-3, 65, 3), OUT, (16, -4, 0), (-3, 23, -3, 65)),
        ("tail", (16, -4, 0), W, (16, -8, 0), (9, 19, -14, -4)),
        ("W+", (1, 1, 1), W, (5, 1, 1), (1, 11, -6, 4)),
        ("W-", (1, 1, 3), W, (-3, 1, 3), (-9, 1, -2, 8))]
    for name, start, w, stop, box in records:
        v, post = walk(start, w)
        require(post == stop, name)
        require(tuple(z for i in (0, 1) for z in (min(x[i] for x in v), max(x[i] for x in v))) == box)
        print(name, "box", *box)
    powers = [25, 42, 58, 50, 41, 42, 19]
    for i, count in enumerate(powers):
        require(walk(records[i][3], W*count)[1] == records[i+1][1])
    v, _ = walk((16, -4, 0), W*4)
    require(first_black(v) == first_black(v[:104]))
    require(OUT[-2:] == W[-2:] and OUT[-3] != W[-3])
    v, end = walk((-3, 65, 3), C)
    alt, same = walk((-3, 65, 3), SHORT)
    require(end == same and alt == v[:255]+v[263:])
    erase = {(21, 5), (18, 6), (19, 7)}
    cnt = Counter((f, d) for f, d, h, k in v[255:263])
    require({x for x, n in cnt.items() if n % 2} == erase | {(20, 4)})
    require((20, 4) not in {x[:2] for x in v[:255]})
    require(erase.isdisjoint(x[:2] for x in v[263:]))
    require(all(8 < f < 24 for f, d, h, k in v if 4 <= d <= 7))
    require(bad(C, 45, True) == 1020 and bad(SHORT, 45, True) == 1012)
    require(tuple(bad(C, r, True) for r in (5, 6, 10)) == (19, 102, 512))
    require(tuple(bad(SHORT, r, True) for r in (5, 6, 10)) == (20, 104, 513))
    print("Deletion visits", [e[:2] for e in v[255:263]])
    for s in TRIM:
        raw = base(s)
        f0, d0, h = boot(3, 0, s)
        require(max(abs(f-f0)+abs(d-d0) for f, d in raw) == 2*(24+RAD[s]))
        print("Trim, start, mass, radius offset", s, (f0-48, d0, h), len(raw), RAD[s])
        lengths = runs(plan(3, 0, s, set())+W*2)
        require(lengths == [3937, 5767, 463, 7459, 671, 6567, 5647, 463, 5809, 3343, 210])
        require(sorted(lengths[:-1]) == sorted([x+1248 for x in LONG]+[463, 463, 671]))
        require(defect(3, 0, s, 0, 5) == 25+19*3)
        require(defect(3, 0, s, 0, 6) == 89+102*3)
        require(defect(3, 0, s, 0, 45) == coef(45, s)[0]+3*1020)
    print("Long spans", *lengths)
    print("Spectrum correction", *[coef(r, 0)[2] for r in range(1, 46)])


def replay(n, a, s, choices, k=128):
    text = plan(n, a, s, choices)
    E = entry(n, a, s, len(choices))
    require(len(text) == E+2)
    field = seed(n, a, s, choices)
    require(len(field) == MASS[s]+len(choices))
    unseen = field.copy()
    x = y = h = 0
    word = text+W*(5+k//104)
    for i, b in enumerate(word):
        p = x, y
        bit = int(p in field)
        require(str(bit) == b, ("Cartesian play", i, p))
        unseen.discard(p)
        field.symmetric_difference_update({p})
        h = (h+1-2*bit) % 4
        u, v = DXY[h]
        x += u
        y += v
    require(not unseen)
    for r in (5, 6, 10, 21, 35, 44, 45):
        require(bad(word, r) == defect(n, a, s, len(choices), r))
    require(sorted(runs(word)[:-1]) ==
            sorted([q+416*n+104*a for q in LONG]+[463, 463, 671]))
    return Counter(word[i:i+k] for i in range(E))


def trillion():
    """One actual 1,200-site seed. The two outermost changes are fixed."""
    e, b, k = 10**12+2, 1200, 10**8
    n, a, s, t = design(e, b)
    margin = 1+(k+1019)//1020
    spacing = (k+8+1019)//1020
    top = n-2*margin-2-(t-1)*(spacing-1)
    require(comb(top, t-2) > 58*10**6057)
    chosen = [margin+i*spacing for i in range(t-1)]+[n-1-margin]
    require(chosen[-1]-chosen[-2] >= spacing)
    field = seed(n, a, s, chosen)
    require(len(field) == b)
    require(max(max(abs(x), abs(y)) for x, y in field) == 2_034_588_490)
    require((defect(n, a, s, t, 5), defect(n, a, s, t, 6)) ==
            (4_832_144_500, 25_940_982_543))
    print("Trillion example, margins and binomial", margin, spacing, top, t-2)
    return field


def cluster_example():
    """Four clusters of three changes. Spacings between clusters can vary."""
    k, a, s = 2050, 0, 2
    fixed = 1
    margin, spacing = 1+(k+1019)//1020, (k+8+1019)//1020
    types = ((1, 1), (2, 1), (1, 2), (2, 2))

    def positions(order, offsets):
        r = list(range(fixed))+[fixed+margin]
        for i, label in enumerate(order):
            if i:
                r.append(r[-1]+spacing+offsets[i-1])
            for gap in types[label]:
                r.append(r[-1]+gap)
        return r

    first = positions((0, 1, 2, 3), (0, 3, 1))
    second = positions((3, 1, 0, 2), (1, 0, 3))
    n = first[-1]+1+margin
    require(first != second and first[-1] == second[-1])
    x, y = seed(n, a, s, first), seed(n, a, s, second)
    require(x != y and len(x) == len(y) == 123)
    require(replay(n, a, s, set(first), k) == replay(n, a, s, set(second), k))
    words = [plan(n, a, s, set(p)) for p in (first, second)]
    require(words[0][-k-2:] == words[1][-k-2:])
    print("Cluster sample, e b k", entry(n, a, s, len(first)), len(x), k)
    print("Changes", *first)
    print("Changes", *second)


def main():
    local()
    tests = 0
    for s in TRIM:
        for n, a in ((3, 0), (4, 1), (6, 2)):
            u, v = {0, n-1}, {1, n-1}
            require(replay(n, a, s, u) == replay(n, a, s, v))
            tests += 2
    print("Independent replays and 128-letter histograms", tests)
    # d=1. Two distinct gap orders, and windows longer than a single gap.
    left, right = {2, 3, 5, 6}, {2, 3, 4, 6}
    n, k = 9, 1536
    require(replay(n, 0, 47, left, k) == replay(n, 0, 47, right, k))
    print("Permuted gaps, equal histograms", k)
    cluster_example()
    for s in TRIM:
        for a in range(983):
            e = entry(4, a, s, 3)
            require(design(e, MASS[s]+3) == (4, a, s, 3))
    print("Exact congruence checks", 4*983)
    for e, b in ((10**6, 111), (10**8+1, 125), (10**12+2, 1200),
                 (10**17+3, 9000), (10**30+91, 12345)):
        n, a, s, t = design(e, b)
        require(len(seed(n, a, s, range(t))) == b)
        print("e b n a s t", e, b, n, a, s, t)
    trillion()
    print("PASS")


if __name__ == "__main__":
    main()
