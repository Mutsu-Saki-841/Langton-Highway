"""The six-dimensional fiber construction of BOX.md. Python 3.10+."""
from collections import Counter
from itertools import product
from grammar import GOOD, NINE, bad, physical, trace
from spiral import A, AXIS, B, C, I, J, P, S, W, bits, check

G = bits("BBBCAB")
GAP = 128


def maps(word, pose):
    first, final = {}, {}
    for _, x, y, _, bit in trace(word, pose):
        if bit is None:
            break
        check(final.get((x, y), bit) == bit)
        first.setdefault((x, y), bit)
        final[x, y] = 1-bit
    return first, final


def overlap(old, a, new, b):
    _, post = maps(old, a)
    pre, _ = maps(new, b)
    shared = {z: post[z] for z in post.keys() & pre.keys()}
    check(all(pre[z] == v for z, v in shared.items()))
    return shared


def local_checks():
    origin = (0, 0, 0)
    for l, r in product((B, C), repeat=2):
        seen = maps(l, origin)[0]
        full = maps(l+r, origin)[0]
        check((sum(full.values())-sum(seen.values()), len(full)-len(seen))
              == ((2, 10) if r == B else (5, 14)))
    for j in range(-4, 5):
        shared = overlap(B, origin, B, (j, 3*j, 2))
        check(shared == {0: {(0, 0): 0}, 1: {(0, 1): 0, (1, 2): 1}}.get(j, {}))
        shared = overlap(C, origin, C, (3, 4*j-1, 0))
        check(shared == {1: {(2, 2): 1, (2, 3): 1}}.get(j, {}))
    # On the C line the two shared sites belong to no other period.
    for z in ((2, 2), (2, 3)):
        old = [j for j in range(-2, 3) if z in maps(C, (0, 4*j, 0))[0]]
        new = [j for j in range(-2, 3) if z in maps(C, (3, 4*j-1, 0))[0]]
        check((old, new) == ([0], [1]))
    g = GAP
    for w in (C*g+B*(2*g)+A+A+B*(4*g)+C*g, C*g+G+C*g):
        check(physical(w) and not bad(w))
        check(not any(w[i:i+149] in GOOD for i in range(len(w)-148)))
    shared = overlap(B*g+C*(4*g), (-g, -3*g, 0), C*(2*g)+B*g+C*g, (3, -4*g-1, 0))
    for w, target in ((A+A, (-1, -3, 2)), (G, (-2, 13, 3))):
        check(list(trace(w))[-1][1:4] == target)
    print("Two contact savings (m,v)=(1,3),(2,2). C band test", len(shared), "sites")


def program(N, params, V, b=1, d=0, s=0):
    """Return the word before the displayed tail and the actual entry."""
    f, q, a, h, k, t = params
    g = GAP
    U = 8*N+k
    check(b >= 1 and 0 <= d <= b and s in (0, 1))
    check(all(N <= 4*z and 3*z <= N for z in (f, q)))
    check(all(N <= 100*z and 50*z <= N for z in (a, h, k, t)))
    check(2*N-q+g-2*k-2*h-a >= 16 and U-g >= 16)
    z = (C*g + B*f + A+A + B*N + C*(g+a) + B*(9*N-f-2*t)
         + C*N + G + C*(U-g) + B*t + C*g + G + C*(13*N+h) + G
         + C*(U-g) + B*(t+1) + C*g + G
         + C*(12*N+h+q) + B*g + C*(2*N-q+g-2*k-2*h-a) + V + C*16)
    u = min(d, b-1)
    w = ((W*16+J if d == b else "") + z + S+AXIS*16+I
         + (W+P)*(b-1-u) + (W*16+P)*u)[s:]
    e = 1412*N+1362+102*g+len(V)-s+1725*(d == b)+118*(b-1)+1560*u-7*(b > 1)
    check(len(w)-7*(b > 1) == e)
    return w, e


def replay(w, e, b, d, s):
    # Use the frame of the first C^g, retaining the literal orientation.
    x, y, h = (0, 0, 1 if d == b else 0)
    if s:
        h = (h + 1 - 2*int((W if d == b else C)[0])) % 4
    body = w + W*16
    m = v = 0
    lo = [10**9, 10**9]
    hi = [-10**9, -10**9]
    board = {}
    for i, x, y, _, bit in trace(body, (x, y, h)):
        if bit is None:
            break
        key = (x << 32) + y
        previous = board.get(key, None)
        if previous is not None:
            check(previous == bit)
        else:
            v += int(i < e)
            if bit:
                check(i < len(w) + 3*104)
                m += 1
                if x < lo[0]: lo[0] = x
                if x > hi[0]: hi[0] = x
                if y < lo[1]: lo[1] = y
                if y > hi[1]: hi[1] = y
        board[key] = 1-bit
    check(sum(body[i:i+9] not in NINE for i in range(e)) == b)
    check(body[e:e+149] in GOOD and body[e-1:e+148] not in GOOD)
    runs = []
    hist = Counter()
    for i in range(e):
        z = body[i:i+149]
        hist[z] += 1
        if z in GOOD:
            if runs and runs[-1][1] == i:
                runs[-1][1] = i+1
            else:
                runs.append([i, i+1])
    check(len(runs) == d)
    return (m, v, lo[0], hi[0], lo[1], hi[1]), hist


def examples():
    N = 512
    params = (132, 136, 9, 9, 9, 9)
    # The variable B powers have length at least 162 bits in this example.
    V = (B*16+C*16+B*17+C*16)*2
    V2 = (B*17+C*16+B*16+C*16)*2
    def record(p, suffix=V, b=1, d=0, s=0):
        w, e = program(N, p, suffix, b, d, s)
        return e, replay(w, e, b, d, s)
    e, (base, hist) = record(params)
    print("Box example E", e, "N9=1 d=0", base)
    expected = [(-1, -3, 2, 2, 6, 6), (-2, -2, 0, 0, 0, 0),
                (0, 0, 0, 0, 0, -4), (0, 0, 0, 0, 8, 4),
                (0, 0, 0, 4, 8, 0), (0, 0, 2, 5, 6, 6)]
    for j, symbol in enumerate("fqahkt"):
        p = list(params)
        p[j] += 1
        e1, (row, hist1) = record(p)
        delta = tuple(x-y for x, y in zip(row, base))
        print("Change", symbol, delta, flush=True)
        check(e1 == e and hist1 == hist and delta == expected[j])
    check(record(params, V2) == (e, (base, hist)))
    for b, d, s in ((1, 1, 1), (3, 1, 1), (3, 3, 0)):
        e1, (base1, hist1) = record(params, V2, b, d, s)
        print("Other stratum E", e1, "N9", b, "d", d, "resources", base1)


if __name__ == "__main__":
    local_checks()
    examples()
    print("PASS")

