"""Finite checks and explicit disjointness examples for STREAM.md. Python 3.10+."""
from collections import Counter
from itertools import product
from grammar import NINE, GOOD, bad, physical, trace
from spiral import AXIS, B, C, D, I, J, P, S, W, check

GAP = 128
R = 2*GAP
M = (B*R + C*R, C*R + B*R)
XM = ("00101", "01001")
YM = ("00010", "01000")


def coded(X, Y):
    check(len(X) == len(Y) and len(X) > 0)
    return ("".join(XM[i] for i in X), "".join(YM[i] for i in Y))


def join(x, y):
    left = "".join(M[int(a)] for a in reversed(x)) + C*(GAP-3)
    right = D + B*(GAP-4) + "".join(M[int(b)] for b in y)
    return left, right


def parameters(n, b, d):
    """Exact profile inputs of length n. Large n is needed for c>=128."""
    check(0 <= d <= b and b >= 1)
    k = n // 235520
    check(k > 0)
    t = min(d, b-1)
    delta = n - 117760*k - 6632 - 118*(b-1) + 7*(b > 1) - 1725*(d == b) - 1560*t
    s = delta % 2
    j, = [j for j in range(16, 30) if (delta+s-18*j) % 28 == 0]
    c = (delta+s-18*j)//28
    check(c >= GAP)
    return k, t, s, j, c


def instance(n, b, d, X, Y):
    """Alice's prefix, Bob's suffix and one period from the first permanent bit."""
    k, t, s, j, c = parameters(n, b, d)
    check(len(X) == len(Y) == k)
    left, right = join(*coded(X, Y))
    if d == b:
        left = W*16 + J + left
    right += C*c + B*j + C*16 + S + AXIS*16 + I + (W+P)*(b-1-t) + (W*16+P)*t
    phase = W
    if b > 1:
        phase = right[-7:] + W[:-7]
        right = right[:-7]
        check(phase == W[-7:] + W[:-7])
    left = left[s:]
    check(len(left)+len(right) == n and right[-1] != phase[-1])
    return left, right, phase


def geometry():
    for marks in (XM, YM):
        x, y = marks
        check(Counter(x) == Counter(y) and (x[0], x[-1]) == (y[0], y[-1]))
        check(Counter(zip(x, x[1:])) == Counter(zip(y, y[1:])))
    for x, y in product((0, 1), repeat=2):
        check([i for i, pair in enumerate(zip(XM[x], YM[y])) if pair == ("1", "1")]
              == ([1] if x*y else []))
    # Exact local checks on the four stage pairs, including both tails.
    for x, y in product((0, 1), repeat=2):
        left, right = join(str(x), str(y))
        full = C*R + left + right + C*R
        check(not bad(full) and physical(full) == (x*y == 0))
    # The displacement after both stage arrays, measured from the initial anchor.
    for a, b in product((0, 1), repeat=2):
        left, right = join(*coded([a], [b]))
        _, x, y, h, _ = trace_end(left + right)
        check((x-1, y+5, h) == (-GAP, GAP, 2))
    # The optional W^16 J starts east and finishes north.
    rows = list(trace(W*16 + J, (0, 0, 1)))
    _, x, y, h, _ = rows[-1]
    check(h == 0 and max(max(abs(2*u-2*x-1), abs(2*v-2*y+5))
                         for _, u, v, _, _ in rows) < 128)
    print("Four stage pairs, codings, offsets, optional initial joint passed")


def trace_end(text):
    for last in trace(text):
        pass
    return last


def histogram(full, n):
    """Exact multiset of all pre-entry 149-windows, and long run lengths."""
    check(n+148 <= len(full))
    values = Counter(full[i:i+149] for i in range(n))
    runs = []
    for i in range(n):
        if full[i:i+149] in GOOD:
            if runs and runs[-1][1] == i:
                runs[-1][1] += 1
            else:
                runs.append([i, i+1])
    check(not runs or runs[-1][1] < n)
    return values, tuple(j-i+148 for i, j in runs)


def main():
    geometry()
    for n in range(235520, 235520+28):
        for b in (1, 2, 4):
            for d in range(b+1):
                parameters(n, b, d)
    for n, b, d in ((235520, 1, 0), (235521, 1, 1), (235522, 3, 1), (235523, 3, 3)):
        target = None
        segments = {}
        for a, b1 in product((0, 1), repeat=2):
            left, right, phase = instance(n, b, d, [a], [b1])
            check(segments.setdefault(("left", a), left) == left)
            check(segments.setdefault(("right", b1), right) == right)
            full = left + right + phase*16
            check(physical(full) == (a*b1 == 0))
            check(sum(full[i:i+9] not in NINE for i in range(n)) == b)
            value = histogram(full, n)
            if target is None:
                target = value
            check(value == target and len(value[1]) == d)
        print("E", n, "N9", b, "d", d, "lengths", target[1],
              "identical 149-histogram for all pairs")
    print("PASS")


if __name__ == "__main__":
    main()

