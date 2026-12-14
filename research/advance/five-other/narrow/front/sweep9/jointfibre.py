"""Exact entry/initial-mass interpolation in the independent insertion family."""
from __future__ import annotations

from collections import Counter
from math import isqrt
from random import Random

from sequence import seed, P, Q, R, L, W, coefficients, need
from fibre import slot, correction, SHORT


def design(e, b):
    """Positive e,b. Return (widths, number of insertions, first-step flag).

    Some small or extreme parameters are outside this particular construction.
    The installed checks never truncate the requested mass or entry time.
    """
    need(isinstance(e, int) and isinstance(b, int) and e > 0 and b > 0)
    eps = e % 2
    X = e+8*b-7*eps
    k = isqrt(X//9222)
    need(k >= 1, "below the construction range")
    u, = [v for v in range(16, 74) if (X-1416*k-98*v-94) % 116 == 0]
    m = 8*k+u
    t = b-(159*k+10*u+12)-eps
    S = (X-1416*k-98*u-94)//116
    D = 10*k*m-k*(k+1)//2-S
    need(0 <= D <= k*(m-1-k), "outside the interpolation range")
    need(0 <= t <= S-9*k-m+1, "outside the insertion range")
    q, r = divmod(D, k)
    steps = {j+q+int(j > k-r) for j in range(1, k+1)}
    need(len(steps) == k and min(steps) >= 1 and max(steps) < m)
    widths = [9*k]
    for i in range(1, m):
        widths.append(widths[-1]+int(i in steps))
    need(sum(widths) == S and widths[-1] == 10*k)
    need(e == 116*S+18*m-2-8*t-eps)
    need(b == 8*widths[-1]+10*m-k+12+t+eps)
    return tuple(widths), t, bool(eps)


def sites(widths):
    """Noninitial units where a single initial black may be inserted."""
    for i, n in enumerate(widths):
        if i:
            need(0 <= n-widths[i-1] <= 1)
            for j in range(1, n):
                yield i, j


def make(widths, selected, skip):
    """Normalized initial black set. No need to simulate the whole path."""
    cells = seed(widths)
    for i, j in selected:
        need(1 <= i < len(widths) and 1 <= j < widths[i] <= widths[i-1]+1)
        p = slot(i, j)
        need(p not in cells)
        cells.add(p)
    if skip:
        need((0, 0) not in cells)
        cells.add((0, 0))
        cells = {(-y, x-1) for x, y in cells}
    return cells


def replay(e, b, selected):
    w, t, skip = design(e, b)
    need(len(selected) == t)
    cells = make(w, selected, skip)
    need(len(cells) == b)
    need(max(max(abs(x), abs(y)) for x, y in cells)
         == max(5*len(w)+6+int(skip), 4*w[-1]+3*len(w)+1))
    unseen = cells.copy()
    text = "".join("".join(SHORT if (i, j) in selected else P for j in range(n))
                   +R+Q*n+L for i, n in enumerate(w))
    expected = text[int(skip):]+3*W
    need(len(text) == e+2+int(skip))
    x = y = h = peak = paid = 0
    for i, bit in enumerate(expected):
        if i < e:
            f = -x-y if skip else y-x
            peak = max(peak, f)
            need(peak-f <= 8)
            paid += peak-f == 8
        pos = x, y
        need(int(pos in cells) == int(bit), ("wrong bit", i, x, y))
        unseen.discard(pos)
        cells.symmetric_difference_update({pos})
        h = (h+1-2*int(bit)) % 4
        x += (0, 1, 0, -1)[h]
        y += (1, 0, -1, 0)[h]
    need(not unseen and paid == 3*(sum(w)-len(w))-t)
    for k in (5, 6, 13, 26, 37, 38):
        ok = {(W+W)[i:i+k] for i in range(104)}
        a, c, d = coefficients(k)
        closed = a*sum(w)+c*len(w)+d+t*correction(k)
        closed -= int(skip and P[:k] not in ok)
        need(sum(expected[j:j+k] not in ok for j in range(e)) == closed)
    return Counter(expected[j:j+68] for j in range(e))


def main():
    random = Random(104)
    # All offsets meet the interval test for every k >= 110. The bounds on
    # 116D at X farthest from or closest to 9222*k*k are linear in k.
    for u in range(16, 74):
        for k in (110, 111):
            lo = (1160*u+1358)*k+98*u+94-9222*(2*k+1)
            hi = (1160*u+1358)*k+98*u+94
            need(0 < lo <= hi < 116*k*(7*k+u-1))
    # Build small attainable pairs from the formulas and recover their exact
    # widths using design, including a switch in the just-added last unit.
    examples = 0
    for k, u, D in ((1, 16, 7), (1, 18, 20), (2, 16, 33), (3, 16, 87)):
        m = 8*k+u
        S = 10*k*m-k*(k+1)//2-D
        N = S-9*k-m+1
        for eps in (0, 1):
            t = N//3
            e = 116*S+18*m-2-8*t-eps
            b = 159*k+10*u+12+t+eps
            w, t0, skip = design(e, b)
            places = list(sites(w))
            need((len(places), t0, skip) == (N, t, bool(eps)))
            added = {(i, w[i]-1) for i in range(1, m) if w[i] > w[i-1]}
            first = added | set(random.sample(sorted(set(places)-added), t-len(added)))
            second = set(random.sample(places, t))
            need(first != second and replay(e, b, first) == replay(e, b, second))
            examples += 2
            print("e b N t", e, b, N, t)
    print("Direct replays", examples)
    for e, b in ((120_000_000, 120_000), (120_000_001, 120_000),
                 (10**9+53, 10**6), (10**10+13, 10**7)):
        w, t, skip = design(e, b)
        print("Large parameters e b m N t", e, b, len(w), sum(w)-w[0]-len(w)+1, t)
    print("PASS")


if __name__ == "__main__":
    main()
