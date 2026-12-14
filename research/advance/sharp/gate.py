"""A two-ended physical test for the four transition lengths.

The graph from optimal.py is not needed for this test.  Use u=x+y, v=y.
Positions in a frontier are relative to the left endpoint, facing north.
The right endpoint faces south.  A visit list is summarized by its FIRST
and LAST read colors, not the color after flipping the last one.
"""
from __future__ import annotations
from collections import Counter, deque
from functools import cache
from optimal import W, Q, H, moves

R = W[16:] + W[:16]
G = R + R[:93] + H + R[93:]
P, M, Z = R*2 + R[:7], Q[32:60], Q[32:177]

def turn(i):
    return P + M*i + Z

@cache
def trace(word, skip=0):
    log, (x, y, h) = moves(word)
    colors = {}
    for i, j, _, bit in log[skip:]:
        point = i+j, j
        if point in colors:
            assert colors[point] % 2 != bit
            colors[point] = (colors[point] & 2) + bit
        else:
            colors[point] = 3*bit
    return (x+y, y, h), tuple((u, v, c) for (u, v), c in colors.items())

@cache
def placement(right, word, skip=0):
    (u, v, h), cells = trace(word, skip)
    # The displacement and cells are given relative to the joined end.
    if right:  # append, starting south
        return (-u, -v), tuple((-i, -j, c) for i, j, c in cells)
    # Prepend, ending north.  The suffix of a turn is enough on this side.
    assert h in (0, 2)
    a = 1 if h == 0 else -1
    return (-a*u, -a*v), tuple((a*(i-u), a*(j-v), c) for i, j, c in cells)

def extend(state, right, word, skip=0, stop=False):
    u, v, cost, grid = state  # tips (0,0) and (u,v)
    p, q = (u, v) if right else (0, 0)
    (dx, dy), cells = placement(right, word, skip)
    table = {(x, y):c for x, y, c in grid}
    for i, j, b in cells:
        point = i+p, j+q
        a = table.get(point)
        if a is None:
            table[point] = b
        elif right:
            if (a & 1) == (b >> 1):
                return None
            table[point] = (a & 2) + (b & 1)
        else:
            if (a >> 1) == (b & 1):
                return None
            table[point] = (b & 2) + (a & 1)
    if stop:
        # This tip will never grow again. Keep its old reference position.
        return u, v, cost, tuple((x, y, c) for (x, y), c in table.items())
    if right:
        u, v, p, q = u+dx, v+dy, 0, 0
        cost += word == G
    else:
        u, v, p, q = u-dx, v-dy, dx, dy
    low = min(v, 0)-4
    return u, v, cost, tuple(sorted((i-p, j-q, b)
             for (i, j), b in table.items() if j-q >= low))

def initial(i):
    (u, v, h), cells = trace(turn(i))
    assert h == 2 and (u,v) == (20+4*i, 2)
    return u, v, 2*i, tuple(sorted((x, y, c) for x, y, c in cells if y >= -4))

def gate():
    """Exclude a middle turn T_i with 2*i + #G on its right leg < 6."""
    cap = 5
    side_turns = [turn(i) for i in range(9)]
    for right in (False, True):
        for w, rise in ((R, 2), (G, 7)):
            (_, v), cells = placement(right, w)
            assert v == rise and min(y for x, y, c in cells) >= -4
        for w in side_turns:
            _, cells = placement(right, w, 0 if right else 79)
            assert min(y for x, y, c in cells) >= -4
    stats = Counter()

    def stops(t, right):
        for w in side_turns:
            q = extend(t, right, w, 0 if right else 79, True)
            if q is not None:
                yield q

    def legs(t, right):
        for w in (R,G):
            if right and w == G and t[2] == cap:
                continue
            q = extend(t, right, w)
            if q is not None:
                yield q

    def finish(t, right, depth):
        # One outer turn was adjoined. The other side must continue or stop.
        stats[depth] += 1
        assert depth <= 3
        assert not any(stops(t, right))
        for q in legs(t, right):
            finish(q, right, depth+1)

    queue = deque(initial(i) for i in range(3))
    seen = set(queue)
    while queue:
        t = queue.popleft()
        right = t[1] < 0   # lower unfinished tip, left first in a tie
        for q in stops(t, right):
            finish(q, not right, 0)
        for q in legs(t, right):
            if q not in seen:
                seen.add(q)
                queue.append(q)
    print('Two-arm states, u-range, failed completions by depth',
          len(seen), (min(t[0] for t in seen), max(t[0] for t in seen)),
          dict(sorted(stats.items())))
    assert len(seen) == 1204

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    gate()
