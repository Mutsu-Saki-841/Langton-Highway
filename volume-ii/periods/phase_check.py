"""Sanity tests of formulas in COLUMN-LANGUAGE, WORD-TEMPLATES and SPREAD.

Use only the standard library and this directory's white-board generator.
No enumeration of the large automata or formal verification is attempted.
"""
from collections import Counter, defaultdict
from itertools import product
from math import gcd

from cycle_remainders import sample
from queue_check import trace, D as AXES


def translated(pts, v, t):
    q, t = divmod(t, len(pts))
    x, y, heading, bit = pts[t]
    return x + q * v[0], y + q * v[1], heading, bit


def phase(pts, v, t):
    return [translated(pts, v, t + j) for j in range(len(pts))]


def encode(points, h, j):
    """Normalize d_min and x_min. Keep the linked slots of section 3."""
    x0 = min(x for x, y, *rest in points)
    d0 = min(h*x+j*y for x, y, *rest in points)
    B, = [b for b in range(-x0, abs(j)-x0) if (d0+h*b) % j == 0]
    C = -(d0+h*B)//j
    by_col = defaultdict(list)
    order = {}
    for t, (x, y, heading, bit) in enumerate(points):
        X, Y = x+B, y+C
        order[t] = X, len(by_col[X])
        by_col[X].append((t, h*X+j*Y, heading, bit))
    assert 0 <= min(by_col) < abs(j)
    columns = []
    for X in range(min(by_col), max(by_col)+1):
        slots = []
        for t, d, heading, bit in by_col[X]:
            next_col, slot = order.get(t+1, (X, -1))
            assert abs(next_col-X) <= 1
            slots.append((d, heading, bit, t == 0, next_col-X, slot))
        columns.append((X % abs(j), tuple(slots)))
    return tuple(columns)


def decode(code, h, j, v):
    X0 = code[0][0]
    events = {}
    first = []
    for X, (residue, column) in enumerate(code, X0):
        assert column and X % abs(j) == residue
        for slot, (d, heading, bit, head, jump, successor) in enumerate(column):
            y, r = divmod(d-h*X, j)
            assert not r
            nxt = (X+jump, successor) if successor >= 0 else None
            events[X, slot] = (X, y, heading, bit), nxt
            if head:
                first.append((X, slot))
    start, = first
    cur = start
    visited = Counter()
    points = []
    while cur is not None:
        pt, cur = events[cur]
        x, y, a, b = pt
        assert events[x, visited[x]][0] == pt
        visited[x] += 1
        points.append(pt)
        after = (a+1-2*b) % 4
        u, w = AXES[after]
        dest = x+u, y+w, after
        if cur is None:
            x0, y0, a0, _ = events[start][0]
            assert dest == (x0+v[0], y0+v[1], a0)
        else:
            assert dest == events[cur][0][:3]
    assert len(points) == len(events)
    assert encode(points, h, j) == code
    return points


def markers(pts, v, h, j, A):
    p = len(pts)
    D = h*v[0] + j*v[1]
    assert D
    d = [h*x+j*y for x, y, _, _ in pts]
    heights = []
    for t in range(p):
        z = d[t:] + [d0+D for d0 in d[:t]]
        # This inequality tests the chosen time phase, not the entire orbit.
        if max(z)-min(z) < A:
            heights.append((D*pts[t][0]-v[0]*d[t], t))
    if not heights:
        return []
    low = min(heights)[0]
    return [t for value, t in heights if low == value]


def verify_histories(pts, v, h, j):
    p = len(pts)
    D = h*v[0]+j*v[1]
    assert D
    d = [h*x+j*y for x, y, _, _ in pts]
    b0 = 1+(max(d)-min(d))//abs(D)
    history = defaultdict(list)
    for t in range(-b0*p, (b0+1)*p):
        x, y, _, b = translated(pts, v, t)
        history[x, y].append((t, b))
    for x, y, _, _ in pts:
        visits = history[x, y]
        assert all(i % 2 == b for i, (_, b) in enumerate(visits))
        assert visits[-1][0]-visits[0][0] < b0*p
    mu = []
    for t in range(p):
        # Future-first black read count, from the bounded look-ahead test.
        first = {}
        for u in range(t, (b0+1)*p):
            x, y, _, b = translated(pts, v, u)
            first.setdefault((x, y), b)
        # Remove the untouched far future from a truncated repetition.
        # A black first visit already entails a true earlier white visit.
        seed = {cell for cell, b in first.items() if b}
        earlier = Counter(translated(pts, v, u)[:2] for u in range(-b0*p, t))
        assert seed == {cell for cell in first if earlier[cell] % 2}
        mu.append(len(seed))
        one = phase(pts, v, t)
        g = sum(c % 2 for c in Counter(z[:2] for z in one).values())
        G = sum(1-2*b for x, y, _, b in one)
        assert g <= G+2*mu[-1]
    return mu


def nogap(W, r):
    return (W*((r+len(W)-2)//len(W)+1))[:r+len(W)-1]


def defects(word, W, r):
    ref = nogap(W, r)
    circ = nogap(word, r)
    return sum(circ[i:i+r] not in ref for i in range(len(word)))


def main():
    if not __debug__:
        raise RuntimeError("Assertions must be enabled.")
    W = sample()[1]
    stats = Counter()
    for direction in range(4):
        pts, v = trace(W, direction)
        baseline = None
        for h, j in ((1, 2), (-3, 2), (3, -2), (1, -5), (-5, -1)):
            assert gcd(h, j) == 1
            D = h*v[0] + j*v[1]
            if not D:
                continue
            mu = verify_histories(pts, v, h, j)
            if baseline is None:
                baseline = mu
            assert mu == baseline
            spans = []
            for t in range(len(pts)):
                levels = [h*x+j*y for x, y, *_ in phase(pts, v, t)]
                spans.append(max(levels)-min(levels))
            for A in sorted(set(x+1 for x in spans)):
                preferred = markers(pts, v, h, j, A)
                encodings = set()
                for t in preferred:
                    word = phase(pts, v, t)
                    code = encode(word, h, j)
                    found = decode(code, h, j, v)
                    assert markers(found, v, h, j, A) == sorted(
                        (u-t) % len(word) for u in preferred)
                    assert [(d, b) for x, y, d, b in found] == [
                        (d, b) for x, y, d, b in word]
                    encodings.add(code)
                assert len(encodings) == len(preferred)
                stats['pointed_codes'] += len(encodings)
                stats['phase_classes'] += 1
                stats['largest_multiplicity'] = max(
                    stats['largest_multiplicity'], len(encodings))
            stats['normals'] += 1
    for a in range(1, 4):
        reps, v = trace(W*a, 0)
        mu = verify_histories(reps, v, 3, -2)
        assert mu == mu[:104]*a
        stats['activity_phases'] += len(mu)
    extras = [W, W*2, W[13:]+W[:13], W[:-1], W+"0", W[:-1]+str(1-int(W[-1]))]
    for word in extras + [''.join(t) for r in range(1, 9) for t in product('01',repeat=r)]:
        p = len(word)
        v = defects(word, W, p+104)
        assert v in (0, p) and v == defects(word, W, 3*p+421)
        stats['long_window_cases'] += 1
    print(dict(stats))
    print("one-period active black cells", min(mu), max(mu))


if __name__ == '__main__':
    main()
