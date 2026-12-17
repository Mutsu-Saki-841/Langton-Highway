"""Small checks of the cut substitution and primitivity tests in FIXED-D.md.
Only the standard library and two local, deterministic helpers are used.
"""
from collections import defaultdict
from itertools import groupby

from cycle_remainders import sample
from queue_check import trace


def toy():
    trips = ("LL", "LR", "RL", "LR", "RR")
    log = [(i, j) for i, j in enumerate(''.join(trips))]
    for side in "LR":
        signs = ['+' if (side == 'L') == (i % 2 == 0) else '-'
                 for i, s in log if s == side]
        assert ''.join(signs) == '+-+-+'
    queues = [iter(trips), iter(trips)]
    seen = []
    for enter, leave in trips[:2]:
        j = int(enter == 'R')
        while 0 <= j < 2:
            start, end = next(queues[j])
            assert enter == start
            j += 1 if end == 'R' else -1
            enter = 'R' if end == 'L' else 'L'
        seen.append(end)
    assert seen == ['L', 'L'] and trips[1][1] == 'R'
    print("Two identical toy boxes change the second external exit from R to L.")


def points(word, repeats):
    pts, shift = trace(word * repeats, 0)
    assert shift == (2 * repeats, 2 * repeats)
    return [(x+y, 4+x-y, h, b) for x, y, h, b in pts]


def signature(pts, a, b):
    log = []
    for (s, d, _, _), (r, e, _, _) in zip(pts, pts[1:]):
        j = max(s, r)
        assert abs(s-r) == abs(d-e) == 1
        if j in (a, b):
            log.append(('L' if j == a else 'R', r-s, d, e))
    return log


def runs(pts, a, b):
    for inside, block in groupby(pts, lambda e: a <= e[0] < b):
        yield inside, list(block)


def replace(pts, a, old, new):
    """Keep exterior events, replace interior trips in their genuine order."""
    assert signature(pts, a, old) == signature(pts, a, new)
    trips = iter(block for inside, block in runs(pts, a, new) if inside)
    out = []
    for inside, block in runs(pts, a, old):
        if inside:
            out.extend(next(trips))
        else:
            out.extend((s + (new-old if s >= old else 0), d, h, bit)
                       for s, d, h, bit in block)
    assert next(trips, None) is None
    return out


def boxes(word):
    pts = points(word, 16)
    logs = [signature(pts, 4, b) for b in (8, 12, 16)]
    for side in 'LR':
        left, middle, right = [[e for e in log if e[0] == side] for log in logs]
        assert left == middle == right and len(left) == 21
    assert logs[0] != logs[1] == logs[2]
    labels = [''.join(e[0] for e in log) for log in logs]
    assert labels[0] == 'L'*19 + 'R'*10 + 'L'*2 + 'R'*11
    assert labels[1] == 'L'*21 + 'R'*21
    for b, label in zip((8, 12, 16), labels):
        print(f"[4,{b})   {label}")
    for old, new in ((12, 16), (16, 12)):
        cur = pts
        for t in range(1, 6):
            cur = replace(cur, 4, old, new)
            assert cur == points(word, 16 + t * ((new-old)//4))
    print("Five successive extensions and shortenings agree at every event.")


def decoration(word):
    """Sort the actual incoming directions at each representative of Z^2/<v>."""
    seen = 0
    for h in range(4):
        for m in range(1, 7):
            states, (u, v) = trace(word * m, h)
            assert abs(u) == abs(v) == 2*m
            p = len(states)
            def fold(x, y):
                q = x // u if u > 0 else (-x) // (-u)
                return (x-q*u, y-q*v), q
            visits = defaultdict(list)
            for t, (x, y, direction, bit) in enumerate(states):
                z, q = fold(x, y)
                visits[z].append((t-q*p, direction, bit))
            J = {}
            for z, items in visits.items():
                items.sort()
                assert all(b == i % 2 for i, (_, _, b) in enumerate(items))
                J[z] = tuple(direction for _, direction, _ in items)
            for r in range(2, abs(u)+1):
                if u % r or v % r:
                    continue
                shifted = {fold(x+u//r, y+v//r)[0]: sig for (x,y), sig in J.items()}
                assert (shifted == J) == (m % r == 0)
                seen += 1
    print(f"Decorated-cell translation tests: {seen} passed.")


if __name__ == "__main__":
    _, raw = sample()
    W = raw[45:] + raw[:45]
    toy()
    boxes(W)
    decoration(W)
