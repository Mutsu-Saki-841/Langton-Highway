"""Local tables and examples for the single-fold non-context-free proof."""

from itertools import product
from spiral import AXIS, B, C, D, I, M, P, S, W, check

AXES = ((0, 1), (1, 0), (0, -1), (-1, 0))
NINE = {(W*2)[i:i+9] for i in range(104)}
GOOD = {(W*3)[i:i+149] for i in range(104)}


def trace(text, pose=(0, 0, 0)):
    x, y, h = pose
    for t, bit in enumerate(text):
        yield t, x, y, h, int(bit)
        h = (h+1-2*int(bit)) % 4
        a, b = AXES[h]
        x, y = x+a, y+b
    yield len(text), x, y, h, None


def physical(text):
    board = {}
    for _, x, y, _, b in trace(text):
        if b is None:
            return True
        if board.get((x, y), b) != b:
            return False
        board[x, y] = 1-b


def bad(text):
    return [i for i in range(len(text)-8) if text[i:i+9] not in NINE]


def reads(text, z):
    return [(i, b) for i, x, y, _, b in trace(text) if b is not None and (x, y) == z]


def rules():
    check(len(M) == 8 and (W*2)[53:61] == (W*2)[68:76] == M)
    for u, v in product((B, C, D), repeat=2):
        check([i for i in range(len(u)) if (u+v).startswith(M, i)] == [len(u)-8])
    for word in product((B, C), repeat=3):
        t = "".join(word)
        check(physical(t) and not bad(t))
    for k, w, goal in (("B", B, (1, 3, 0)), ("C", C, (0, 4, 0)), ("D", D, (-3, -5, 2))):
        steps = list(trace(w))
        check(steps[-1][1:4] == goal)
        bounds = [(min(a), max(a)) for a in zip(*(row[1:3] for row in steps[:-1]))]
        if k in "BC":
            check(bounds[1] == ((0, 2) if k == "B" else (-1, 3)))
        print("Fold component", k, "motion", goal, "ranges", bounds)
    check(physical(C*128 + D + B*128) and not bad(C*128 + D + B*128))
    check(reads(B, (2, 0)) == [(4, 0)])
    check(reads(C, (0, 2)) == [(12, 0), (16, 1), (20, 0)])
    for k in range(4):
        t = C*16 + S + AXIS*16 + I + (W+P)*k + W*16
        check(physical(t) and len(bad(t)) == k+1)
        start = len(t)-16*104-7*(k > 0)
        check([j for j in range(len(t)-148) if t[j:j+149] in GOOD]
              == list(range(start, len(t)-148)))
    # A fresh W period needs only the two earlier periods for alternation.
    # From the third period on there must be no new black first reads.
    check(physical(W*3))
    old = set()
    for i, x, y, _, bit in trace(W*3):
        if i >= 208 and bit == 1:
            check((x, y) in old)
        old.add((x, y))


def examples():
    g, L, n = 128, 1024, 200
    p = q = n
    r, s = n+g-4, n+L-g+3
    def fold(x, y, z, t):
        return B*L + C*L + B*x + C*y + D + B*z + C*t + B*L
    w = fold(p, q, r, s)
    check(physical(C*64 + w + C*64) and not bad(w))
    for k in (0, 1, 3):
        t = w + C*g + S + AXIS*16 + I + (W+P)*k + W*16
        check(physical(t) and len(bad(t)) == k+1)
    for i, j in product((1, 2), (0, 1, 2)):
        lost = fold(p+2*g*i, q+2*g*j, r, s)
        check(not physical(lost) and not bad(lost))
        lost = fold(p, q, r+2*g*j, s+2*g*i)
        check(not physical(lost) and not bad(lost))
    print("One-fold positive word", len(w), "bits. Tested both collision families.")


if __name__ == "__main__":
    rules()
    examples()
    print("PASS")

