"""Independent Cartesian ascent and descent, using pre/post colors.

The descent stores cells relative to the moving head. Its horizontal
filter is the exact set of sites reachable before the required G blocks
run out. Omitted bands are recomputed from the predecessor, not stored.
"""
from __future__ import annotations

from collections import Counter, deque
from functools import lru_cache
from direct import R, G, T, B

STEPS = ((0, 1), (1, 0), (0, -1), (-1, 0))


@lru_cache(None)
def piece(word, side):
    """Use side -1 to undo a prefix, 1 to append, 0 to travel north."""
    x = y = 0
    h = 2 if side == 1 else 0
    cells = {}
    for c in (word[::-1] if side < 0 else word):
        b = int(c)
        if side < 0:
            dx, dy = STEPS[h]
            x -= dx
            y -= dy
            h = (h-1+2*b) % 4
            before, after = cells.get((x, y), (1-b, 1-b))
            assert before == 1-b
            cells[x, y] = (b, after)
        else:
            before, after = cells.get((x, y), (b, b))
            assert after == b
            cells[x, y] = (before, 1-b)
            h = (h+1-2*b) % 4
            dx, dy = STEPS[h]
            x += dx
            y += dy
    if side:
        assert min(j for i, j in cells) >= -4
    return x, y, h, tuple((i, j, a, b) for (i, j), (a, b) in cells.items())


@lru_cache(32)
def lookup(cells):
    return dict(cells)


def paste(state, side, word):
    """Join to the current board with the union kept in its old frame."""
    x, y, _, cells = state
    tx, ty = (x, y) if side > 0 else (0, 0)
    offset_x, offset_y, _, patch = piece(word, side)
    data = lookup(cells)
    for i, j, a, b in patch:
        history = data.get((i+tx, j+ty))
        if history is not None:
            if (history[1] != a if side > 0 else history[0] != b):
                return None
    merged = data.copy()
    for i, j, a, b in patch:
        point = i+tx, j+ty
        history = merged.get(point)
        if history is None:
            merged[point] = a, b
        elif side > 0:
            merged[point] = history[0], b
        else:
            merged[point] = a, history[1]
    return offset_x, offset_y, merged


def initial(j, margin):
    x, y, h, cells = piece(T(j), 0)
    assert (x, y, h) == (18+4*j, 2, 2)
    return (x, y, 2*j, frozenset(((a, b), (first, after))
             for a, b, first, after in cells if b >= -margin))


def left_g(state):
    x, y, score, _ = state
    g = 20+2*score-x-y
    assert g >= 0 and g % 2 == 0
    return g//2


def advance(state, side, word, margin):
    x, y, score, _ = state
    q = paste(state, side, word)
    if q is None:
        return None
    dx, dy, board = q
    assert dy == (7 if word == G else 2)
    if side > 0:
        x += dx
        y += dy
        score += int(word == G)
        dx = dy = 0
    else:
        x -= dx
        y -= dy
    bottom = min(y, 0)-margin
    cells = frozenset(((i-dx, j-dy), color) for (i, j), color in board.items()
                      if j-dy >= bottom)
    ans = x, y, score, cells
    assert left_g(ans) == left_g(state)+int(word == G and side < 0)
    return ans


def stopped(state, side, word):
    q = paste(state, side, word)
    if q is not None:
        return (*state[:3], frozenset(q[2].items()))


def lower_tip(state, tie_right):
    return 1 if state[1] < 0 or (tie_right and state[1] == 0) else -1


def violates(p, y, k):
    if k < 0:
        return y < 6
    return (y < 6 or (y == 6 and p != 0) or (p >= 6 and y <= 10 and k >= 2)
            or (p >= 7 and y <= 12 and k >= 3))


def guard(margin=4, tie_right=False):
    calls = Counter()
    left = [(i, T(i)[79:]) for i in range(28)]
    right = [(k, T(k)) for k in range(28)]+[(-1-k, B(k)) for k in range(4)]
    # Give a bit to every coordinate touched by any stopping piece. A stop
    # is possible iff its required-color masks agree on the overlap.
    bits = {-1: {}, 1: {}}
    masks = {-1: [], 1: []}
    for side, choices in [(-1, left), (1, right)]:
        index = bits[side]
        for i, w in choices:
            need = [0, 0]
            for a, b, pre, post in piece(w, side)[3]:
                tag = index.setdefault((a, b), 1 << len(index))
                need[pre if side > 0 else post] |= tag
            masks[side].append((i, w, *need))

    def possible(s, side):
        x, y = s[:2] if side > 0 else (0, 0)
        present = [0, 0]
        index = bits[side]
        for (a, b), (pre, post) in s[3]:
            tag = index.get((a-x, b-y), 0)
            present[post if side > 0 else pre] |= tag
        for i, w, m0, m1 in masks[side]:
            if not (m0 & present[1] or m1 & present[0]):
                yield i, w

    def finish(s, side, fixed, depth):
        # A fixed p means the right side is open and conversely.
        assert depth < 10
        calls[depth] += 1
        y = s[2]
        g = left_g(s)
        for i, w in possible(s, side):
            p, k = (fixed, i) if side > 0 else (g+2*i, fixed)
            assert not violates(p, y, k)
        for w in (R, G):
            if side > 0 and not violates(fixed, y+int(w == G), 3):
                continue
            new = advance(s, side, w, margin)
            if new is not None:
                finish(new, side, fixed, depth+1)

    queue = deque(initial(i, margin) for i in range(7))
    seen = set(queue)
    while queue:
        s = queue.popleft()
        side = lower_tip(s, tie_right)
        y, g = s[2], left_g(s)
        for i, w in possible(s, side):
            p, k = (7, i) if side > 0 else (g+2*i, 3)
            if not violates(p, y, k):
                continue
            new = stopped(s, side, w)
            assert new is not None
            finish(new, -side, k if side > 0 else p, 0)
        for w in (R, G):
            if side > 0 and y+int(w == G) > 12:
                continue
            new = advance(s, side, w, margin)
            if new is not None and new not in seen:
                seen.add(new)
                queue.append(new)
    print('Guard', margin, tie_right, len(seen), dict(sorted(calls.items())))
    if (margin, tie_right) == (4, False):
        assert len(seen) == 5663 and calls == {0: 34971, 1: 24220, 2: 406, 3: 255}


def climb(margin, tie_right):
    root = initial(0, margin)
    ids = {root: 0}
    nodes = [root]
    back = [[]]
    starts = []
    closes = Counter()
    stops = Counter()

    def right_only(s, depth):
        closes[depth] += 1
        assert depth <= 8
        if s[2] >= 7:
            assert all(paste(s, 1, T(k)) is None for k in range(7))
        for w in (R, G):
            if s[2]+int(w == G) <= 11:
                t = advance(s, 1, w, margin)
                if t is not None:
                    right_only(t, depth+1)

    for i, s in enumerate(nodes):
        x, y, h, _ = s
        side = lower_tip(s, tie_right)
        if side < 0:
            for k in range(7):
                if left_g(s)+2*k < 6:
                    continue
                z = stopped(s, side, T(k))
                if z is not None:
                    right_only(z, 0)
        elif h >= 7:
            for k in range(7):
                z = paste(s, side, T(k))
                if z is None:
                    continue
                assert k <= 2
                stops[h, k] += 1
                dx, dy, table = z
                # The moving head is the coordinate origin in descent.
                lx, ly = -(x+dx), -(y+dy)
                starts.append((i, lx, ly, 6-2*k, {(a+lx, b+ly): color[1]
                               for (a, b), color in table.items()}))
        for w in (R, G):
            if side > 0 and h+int(w == G) > 11:
                continue
            t = advance(s, side, w, margin)
            if t is None:
                continue
            if t not in ids:
                ids[t] = len(nodes)
                nodes.append(t)
                back.append([])
            back[ids[t]].append((i, side, w))
    print('Ascent', margin, tie_right, len(nodes), dict(sorted(closes.items())), len(starts))
    print('Right closures', dict(sorted(stops.items())))
    if (margin, tie_right) == (4, False):
        assert len(nodes) == 4649 and closes == {0: 3400, 1: 1983, 2: 128}
        assert len(starts) == 716
    return nodes, back, starts


def accessible(d):
    # Before a future R or G the offset is (2r+5g, -2r-7g) for any
    # r >= 0 and 0 <= g < d. A site is reachable exactly when it belongs
    # to one of the resulting north-west/south-east half-lines.
    low = {}
    for g in range(d):
        for w in (R, G):
            for x, y, _, _ in piece(w, 0)[3]:
                key = x+y-2*g, (x+5*g) % 2
                low[key] = min(x+5*g, low.get(key, x+5*g))
    return low


def descend(margin=4, tie_right=False):
    nodes, incoming, starts = climb(margin, tie_right)
    bottoms = [min(0, s[1])-margin for s in nodes]
    need = min(y for w in (R, G) for x, y, a, b in piece(w, 0)[3])
    reach = {d: accessible(d) for d in range(1, 7)}

    @lru_cache(None)
    def restore(j):
        # Reconstruct an omitted part by replaying a possible precursor.
        # Coordinates of the patch are relative to the *current* left tip.
        out = []
        if j == 0:
            out.append((-1, 0, 0, tuple((x, y, post)
                for x, y, pre, post in piece(T(0), 0)[3] if y < bottoms[0])))
        for i, side, w in incoming[j]:
            dx, dy, table = paste(nodes[i], side, w)
            if side > 0:
                dx = dy = 0
            assert bottoms[i] <= dy+bottoms[j]
            lost = []
            kept = {}
            for (x, y), (before, post) in table.items():
                a, b = x-dx, y-dy
                if b < bottoms[j]:
                    assert y >= bottoms[i]
                    lost.append((a, b, post))
                else:
                    kept[a, b] = before, post
            assert frozenset(kept.items()) == nodes[j][3]
            out.append((i, -dx, -dy, tuple(lost)))
        return out

    seen = set()
    counts = Counter()

    def push(i, lx, ly, d, grid):
        reachable = reach[d]
        cells = tuple(sorted((x, y, b) for (x, y), b in grid.items()
                             if (low := reachable.get((x+y, x % 2))) is not None and x >= low))
        state = i, lx, ly, d, cells
        if state not in seen:
            seen.add(state)
            todo.append(state)

    todo = deque()
    for item in starts:
        push(*item)
    while todo:
        j, lx, ly, d, cells = todo.popleft()
        counts[d] += 1
        if j >= 0 and need < ly+bottoms[j]:
            # A prior visit under the known rows may matter. Never erase
            # the new colors of visited sites above the restored band.
            for i, dx, dy, patch in restore(j):
                table = {(x, y): bit for x, y, bit in cells}
                for x, y, bit in patch:
                    p = x+lx, y+ly
                    assert p not in table
                    table[p] = bit
                push(i, lx+dx, ly+dy, d, table)
        else:
            for w in (R, G):
                table = {(x, y): bit for x, y, bit in cells}
                dx, dy, h, patch = piece(w, 0)
                for x, y, before, post in patch:
                    if table.get((x, y), before) != before:
                        break
                    table[x, y] = post
                else:
                    new_d = d-int(w == G)
                    assert new_d > 0
                    push(j, lx-dx, ly-dy, new_d,
                         {(x-dx, y-dy): bit for (x, y), bit in table.items()})
    print('Exact-reach descent', len(seen), dict(sorted(counts.items())))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    descend()
    guard()
    print('PASS')
