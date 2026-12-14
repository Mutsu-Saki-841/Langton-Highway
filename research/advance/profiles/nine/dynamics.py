"""Small checks supplementing DYNAMICS.md. Python 3.10+."""

from itertools import product
from math import gcd

from check import (AXIS, B, BENDS, C, D, I, M, P, S, T, TOKENS, W,
                   bad, bits, check, factors, replay)

R = bits(BENDS[0])


def markers():
    for a, b in product(TOKENS.values(), repeat=2):
        q = [j for j in range(len(a)) if (a+b).startswith(M, j)]
        check(q == [len(a) - 8])
    gaps = []
    for a in (T, W):
        q = [j for j in range(len(a)) if (a+a).startswith(M, j)]
        gaps.append([(q[(i+1) % len(q)] - q[i]) % len(a) for i in range(len(q))])
    check(gaps == [[], [28, 15, 61]])
    check(len(factors(T, 149)) == 24 and len(factors(W, 149)) == 104)
    print("All 16 marker seams are unique. T and W gap lists", gaps)


def loop_counts():
    # Integer bracket for lambda. The sign agrees with x^28 - x^10 - 1.
    scale = 10**12
    def f(a):
        return a**28 - a**10 * scale**18 - scale**28
    check(f(1031119645691) < 0 < f(1031119645692))
    check(gcd(len(B), len(C)) == 2)
    r = [1]
    for n in range(1, 300):
        r.append(sum(r[n-l] for l in (18, 28) if n >= l))
    check(all(r[n] > 0 for n in range(224, 300, 2)))
    # Closed walks in the graph with the two directed loops.
    trans = [[] for _ in range(45)]
    for route in ([0, *range(1, 18), 0], [0, *range(18, 45), 0]):
        for u, v in zip(route, route[1:]):
            trans[u].append(v)
    m = [[int(i == j) for j in range(45)] for i in range(45)]
    count = 0
    for n in range(1, 301):
        m = [[sum(m[k][j] for k in trans[i]) for j in range(45)] for i in range(45)]
        t = sum(m[i][i] for i in range(45))
        formula = sum(l*r[n-l] for l in (18, 28) if n >= l)
        check(t == formula)
        count += t
    print("Two-loop graph 45 vertices, period 2. Closed walks through 300", count)


def visits(w, z):
    _, _, _, log = replay(w)
    return [(i, b) for i, (x, y, h, b) in enumerate(log) if (x, y) == z]


def crossings():
    old_b = visits(B, (2, 0))
    old_c = visits(C, (1, 2))
    new_c = visits(C, (0, 2))
    check(old_b == [(4, 0)])
    check(old_c == [(13, 0), (21, 1), (25, 0)])
    check(new_c == [(12, 0), (16, 1), (20, 0)])
    print("Collision visits", old_b, old_c, new_c)
    check(len(R) == 115)
    # A boundary test for the separating family.
    p = 512
    q = (p+64)//4
    for a in (p, p+128):
        w = M + B*a + C*16 + R + C*q + R + C*(3*q+64)
        check(not bad(w))
        check(bool(replay(w)) == (a == p))
    for turn in (D, bits("CAABB")):
        w = C*128 + turn + B*128
        check(replay(w) and not bad(w))
    # Two separated quarter turns with variable straight interiors.
    u, v, z = (B+C)*20, (C+B)*400, B*20
    w = C*32 + u + C*16 + R + C*16 + v + C*16 + R + C*16 + z + C*32
    check(replay(w) and not bad(w))


def grammar():
    n = 150
    exponents = [n, n, n+64, n+64, n+128, n+132]
    w = R.join(C*q for q in exponents)
    check(replay(w + C*128) and not bad(w + C*128))
    for k in range(4):
        t = w + S + AXIS*16 + I + (W+P)*k + W*16
        check(replay(t) and len(bad(t)) == k+1)
        good = factors(W, 149)
        start = len(t) - 16*104 - 7*(k > 0)
        check(next(i for i in range(len(t)) if t[i:i+149] in good) == start)
    for other in (0, 1, 2, 3, 4, 5):
        new = exponents.copy()
        new[0] += 2*n
        new[other] += 3*n
        t = R.join(C*q for q in new)
        check(not bad(t) and replay(t) is None)
    print("Finite checks on the five-turn family passed")


if __name__ == "__main__":
    markers()
    loop_counts()
    crossings()
    grammar()
    print("PASS")

