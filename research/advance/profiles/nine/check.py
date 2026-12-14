"""Exact graph, histogram and spiral checks for NINE.md. Python 3.10+."""

import re
import sys
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

from spiral import (A, AXIS, B, BENDS, C, D, FOLDS, I, J, M, P, S, SHORT, TOKENS, W,
                    bits, check, core, dimensions, entry, lengths, prescribe)

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "local"))
import bounded
from locality import T, certify_period, factors, replay

TRIPLES = set("""
AAB ABA ABB ABC BAA BAB BBA BBB BBC BBD BCA BCB BCC BCD BDB
CAA CAB CBA CBB CBC CBD CCA CCB CCC CCD CDB CDC DBB DBC DCB DCC
""".split())
PATTERNS = ("B", "C", "CB", "DB", "DCB", "DCC", "AA", "CA", "BA")
BASIS = (("B", "C", "BC") + tuple("CCCC" + w + "BBBB" for w in FOLDS)
         + tuple("CCCC" + w + "CCCC" for w in BENDS))
LENGTHS = (9, 11, 12, 13, 20, 21, 26, 27, 28, 39)
GOOD = factors(W, 9)


def check_inputs():
    text = (ROOT / "crossing.cpp").read_text(encoding="ascii")
    h = text.split("const set<string> triples = {")[1].split("};")[0]
    check(set(re.findall(r'"([A-D]{3})"', h)) == TRIPLES | {"DBA", "DCA"})
    x = text.split("const array<string,6> code = {{")[1].split("}};")[0]
    check(["".join(re.findall(r'"([01]+)"', field)) for field in x.split(",")]
          == [A, B, C, D, T, W])
    check(f'const string marker = "{M}"' in text)
    check(all(w.endswith(M) for w in TOKENS.values()))
    check(not any(a.startswith(b) for a in TOKENS.values() for b in TOKENS.values()
                  if a != b))
    check(AXIS in T * 2 and len(AXIS) == len(T))


def graphs():
    out, rev = bounded.digraph(set(bounded.physical_words(9, 150)))
    check(all(v not in out[v] for v in out))
    comps = sorted((g for g in bounded.components(out, rev) if len(g) > 1), key=len)
    sizes = [len(g) for g in comps]
    print("Graph", len(out), sum(map(len, out.values())), sizes)
    check(sizes == [24, 104, 34712])
    axial, standard, h = comps
    check(axial == factors(T, 149) and standard == factors(W, 149))
    check(all(sum(u in g for u in out[v]) == 1 for g in comps[:2] for v in g))
    # No legal path from H into the highway cycle.
    prev = set(standard)
    queue = list(prev)
    for v in queue:
        for u in rev[v]:
            if u not in prev:
                prev.add(u)
                queue.append(u)
    check(prev.isdisjoint(h))
    check(all(0 <= v.find(M) <= 45 for v in h))
    triples = set()
    for v in h:
        if not v.startswith(M):
            continue
        suffix = v[len(M):]
        t = ""
        for _ in range(3):
            k, = (k for k, w in TOKENS.items() if suffix.startswith(w))
            t += k
            suffix = suffix[len(TOKENS[k]):]
        triples.add(t)
    check(triples == TRIPLES)
    print("Predecessors of W", len(prev), "H marker distance", max(v.find(M) for v in h),
          "triples", len(triples))


def determinant_inverse(rows):
    n = len(rows)
    z = [[Fraction(u) for u in v] + [Fraction(j == k) for k in range(n)]
         for j, v in enumerate(rows)]
    det = Fraction(1)
    for j in range(n):
        i = next(i for i in range(j, n) if z[i][j])
        if i != j:
            det = -det
            z[i], z[j] = z[j], z[i]
        d = z[j][j]
        det *= d
        z[j] = [a / d for a in z[j]]
        for i in range(n):
            if i != j:
                z[i] = [a - z[i][j] * b for a, b in zip(z[i], z[j])]
    check(abs(det) == 1)
    check(all(u.denominator == 1 for row in z for u in row))
    return int(det), [list(map(int, row[n:])) for row in z]


def score(w, n):
    # Exact first mismatch at lengths through 60.
    check(len(w) >= n + 59)
    q = Counter()
    for i in range(n):
        check(w[i:i+9] in GOOD)
        j = next(k for k in range(10, 61) if w[i:i+k] not in W * 2)
        q[j-1] += 1
    return [q[i] for i in range(9, 60)]


def cyclic(w):
    return score(w * (2 + 60 // len(w)), len(w))


def counts(w):
    return [sum((w * 4).startswith(z, i) for i in range(len(w))) for z in PATTERNS]


def mul(v, rows):
    return [sum(a * b for a, b in zip(v, col)) for col in zip(*rows)]


def histograms():
    mat = [cyclic(bits(w)) for w in BASIS] + [cyclic(T)]
    det, _ = determinant_inverse([[r[i-9] for i in LENGTHS] for r in mat])
    dc, inv = determinant_inverse([counts(w) for w in BASIS])
    check((dc, det) == (1, -1))
    weights = [mul(row, mat[:-1]) for row in inv]
    print("Count and histogram determinants", dc, det)
    # The finite potential identity on the token graph.
    out = {}
    for letters in product("ABCD", repeat=5):
        q = "".join(letters)
        if not all(q[i:i+3] in TRIPLES for i in range(3)):
            continue
        label = score(bits(q), len(TOKENS[q[0]]))
        normal = mul([int(q.startswith(z)) for z in PATTERNS], weights)
        res = [a - b for a, b in zip(label, normal)]
        out.setdefault(q[:4], []).append((q[1:], res))
    queue = ["BBBB"]
    pot = {queue[0]: [0] * 51}
    for v in queue:
        for u, res in out[v]:
            expected = [a + b for a, b in zip(pot[v], res)]
            if u in pot:
                check(pot[u] == expected)
            else:
                pot[u] = expected
                queue.append(u)
    check(set(pot) == set(out) and len(pot) == 89 and sum(map(len, out.values())) == 253)
    print("Token graph", len(pot), sum(map(len, out.values())),
          "maximum absolute potential", max(abs(u) for row in pot.values() for u in row))


def rotate(x, y, h):
    return ((x, y), (y, -x), (-x, -y), (-y, x))[h]


def anchored(w):
    (x, y, h), first, _, _ = replay(w)
    u, v = rotate(1, -5, h)
    a, b = (2*x + u - 1), (2*y + v + 5)
    check(a % 2 == b % 2 == 0)
    radius = max(max(abs(2*i - 1), abs(2*j + 5)) for i, j in first)
    return (a // 2, b // 2, h), radius


def bad(w):
    return [i for i in range(len(w) - 8) if w[i:i+9] not in GOOD]


def bend_checks():
    table = {w: anchored(bits(w)) for w in ("A", "B", "C", "D") + FOLDS + BENDS}
    check([table[k][0] for k in "ABCD"] ==
          [(0, 2, 3), (1, 3, 0), (0, 4, 0), (-4, 0, 2)])
    check(all(table[w][0] == (-4, 0, 2) for w in FOLDS))
    check(all(table[w][0] == (0, 16, 3) for w in BENDS))
    check(all(r <= 36 for _, r in table.values()))
    print("Anchors", list(table.items()))
    tests = [C * 128 + bits(w) + B * 128 for w in FOLDS]
    tests += [C * 128 + bits(w) + C * 128 for w in BENDS]
    tests += [B * 128 + C * 128, C * 128 + B * 128]
    tests += [bits("".join(w)) for w in product("BC", repeat=3)]
    for w in tests:
        check(replay(w) and not bad(w))
    for w in (B, C):
        _, colors, _, _ = replay(w)
        check(-1 <= min(y for x, y in colors) and max(y for x, y in colors) <= 3)
    # Every cyclic or seam word used in the construction has legal
    # triples when regarded as a block string in the H portion.
    for w in BASIS:
        check(all((w * 4)[i:i+3] in TRIPLES for i in range(len(w))))
    for w in ("BBB", "BBC", "BCB", "BCC", "CBB", "CBC", "CCB", "CCC"):
        check(w in TRIPLES)


def frame(w, h):
    (x, y, g), first, _, _ = replay(w)
    a, b = rotate(x, y, h)
    pts = [rotate(*z, h) for z in first]
    return (a, b, (h+g) % 4), tuple((min(q), max(q)) for q in zip(*pts))


def joints():
    table = {
        "Win": frame(W, 1), "J": frame(J, 1), "S": frame(S, 0),
        "axis": frame(AXIS, 3), "I": frame(I, 3), "Wout": frame(W, 0), "P": frame(P, 0)
    }
    print("Joints", table)
    check([v[0] for v in table.values()] ==
          [(2, 2, 1), (2, 7, 0), (0, 1, 3), (0, 2, 3), (1, 0, 0),
           (-2, 2, 0), (-1, 3, 0)])
    check(all(-8 <= a <= b <= 8 for _, ranges in table.values() for a, b in ranges))
    alt = [frame(w, h) for w, h in ((SHORT, 0), (AXIS, 2), (I, 2), (W, 3), (P, 3))]
    print("Alternate seam", alt)
    check([v[0] for v in alt] ==
          [(-1, -1, 2), (-2, 0, 2), (0, 1, 3), (-2, -2, 3), (-3, -1, 3)])
    check(all(-8 <= a <= b <= 8 for _, ranges in alt for a, b in ranges))
    check(W[len(J)] != C[0] and P[-7:] == W[-7:] and P[-8] != W[-8] and I[-1] != W[-1])
    check(J.endswith(M))
    certify_period(W)
    left = W*16 + J + C*16
    right = C*16 + S + AXIS*16 + I + W*16
    other = C*16 + SHORT + AXIS*16 + I + W*16
    middle = W*16 + P + W*16
    for s in (left, right, middle, other):
        check(replay(s))
    check(not bad(left) and len(bad(right)) == len(bad(middle)) == 1)
    check(bad(right) == bad(other) == [444])
    print("Local bad nine-starts", bad(left), bad(right), bad(middle))
    # The first switch to W and the gap between two long intervals
    # cannot hide extra long standard intervals.
    def runs(w):
        good = factors(W, 149)
        ans = []
        for i in range(len(w) - 148):
            if w[i:i+149] not in good:
                continue
            if not ans or ans[-1][1] != i:
                ans.append([i, i])
            ans[-1][1] += 1
        return [(i, j+148-i) for i, j in ans]
    check(runs(left) == [(0, 16*104 + 61)])
    check(runs(right) == [(len(right)-16*104, 16*104)])
    check(runs(other) == [(len(other)-16*104, 16*104)])
    check(runs(middle) == [(0, 16*104 + 14), (16*104 + 7, 16*104 + 7)])
    unit = W + P
    check(frame(unit, 0)[0] == (-3, 5, 0) and frame(unit, 0)[1][1] == (-1, 4))
    for k in range(4):
        padded = AXIS*16 + I + unit*k + W*16
        start = 16*24 + len(I) + k*118 - 7*(k > 0)
        check(replay(padded) and len(bad(padded)) == k)
        check(runs(padded) == [(start, 16*104 + 7*(k > 0))])
    print("Short WP repetitions", frame(unit, 0), "checked K = 0, 1, 2, 3")
    # T long runs and straight runs have the stated cyclic scores.
    check(cyclic(T) == cyclic(AXIS))
    for w in (T, B, C, B+C):
        check(sum(cyclic(w)) == len(w))


def compressed_example():
    ns, turns = (16, 17, 18), (1, 1, 1, 1, 2, 2)
    _, _, base, c = dimensions(ns[0], turns)
    x = y = h = 0
    for block, times in core(ns[0], turns):
        (a, b, g), _ = anchored(bits(block))
        check(not g or times == 1)
        dx, dy = rotate(a, b, h)
        x += dx * times
        y += dy * times
        h = (h + g) % 4
    check((x, y, h) == (base + 2*256, -5*(base+256), 0))
    e = entry(ns, turns, 16, 16, c, 16, 1)
    check(e == 18937323 and lengths(ns, 1) == [1724, 1782, 1893])
    print("Example", (x, y, h), c, e, lengths(ns, 1))
    cases = set()
    for l in range(149, 149 + 104):
        for e in range(100000000, 100000028):
            args = prescribe(e, l, (), turns, 100000, 16, 16)
            check(entry(*args) == e and lengths(args[0], args[6]) == [l])
            cases.add((args[3], args[6], args[7]))
    check(len(cases) == 104 * 28)
    print("Prescribed entry and shortest length", len(cases), "residue combinations")


if __name__ == "__main__":
    check_inputs()
    graphs()
    histograms()
    bend_checks()
    joints()
    compressed_example()
    print("PASS")

