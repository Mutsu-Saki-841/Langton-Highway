"""Independent checks for the two sharp length-twelve multipliers.

Python 3.10+, standard library only. Run python -B three.py.
"""
from __future__ import annotations

from functools import lru_cache

from folds import (T22, block, turned, fill, next_b, exclude, graph, labels)
from ratio import HERE
from short import A, B, C, D, M
from verify import check, physical


def packed(cells, x=0, y=0, low=None):
    return tuple(sorted((i-x, j-y, a, b) for (i, j), (a, b) in cells.items()
                        if low is None or j >= low))


def unpacked(board):
    return {(x, y): (first, last) for x, y, first, last in board}


def from_below(terminal, thirds):
    """Finite closure for a third arm whose endpoint begins below -3."""
    end = {}
    check(fill(end, (0, 0), terminal, False))
    partial = [packed(end, low=0)]
    emitted = set()
    for board in partial:
        for piece in thirds:
            cells = unpacked(board)
            if not fill(cells, (0, 0), piece, True):
                continue
            dy = piece[1]
            # The step from y to y+dy is the first crossing of -3.
            for y in range(-3-dy, -3):
                touches = {(i+3, j+y): bits for (i, j), bits in cells.items()
                           if j+y >= -3}
                emitted.add((y+dy, packed(touches)))
            new = packed(cells, y=dy, low=dy)
            if new not in partial:
                partial.append(new)
    return emitted


def three_arms(z):
    """Exclude MD L D R DB S Z with #B(L)>=1, #B(R)=4, S in (C|T22)*."""
    first = block(M+D, True)
    center, (ex, ey, h) = turned(D, 2)
    check((ex, ey, h) == (3, 5, 0))
    bridge = block(D+B, False)
    check(bridge[:2] == (-4, -8) and turned(D+B, 0)[1][2] == 2)
    terminal = (0, 0, turned(z, 2)[0])
    lefts = {w: block(w, True) for w in (B, C)}
    rights = {w: block(w, False) for w in (B, C, T22)}
    thirds = [block(w, True) for w in (C, T22)]
    for w, step in [*lefts.items(), *rights.items()]:
        check(step[0] == int(w == B) and 1 <= step[1] <= 4)
        check(turned(w, 0)[1][2] == 0)
    for step in thirds:
        check(step[0] == 0 and 1 <= step[1] <= 4)
    for step in (*lefts.values(), first, *thirds):
        check(all(y >= 0 for x, y, c in step[2]))
    for step in (*rights.values(), bridge):
        check(all(y >= -8 for x, y, c in step[2]))
    delta = min(y for _, y, _ in terminal[2])
    check(delta <= 0)

    # P is the incoming arm grown backwards. Q grows forwards up to
    # the bridge. H is the height of the backwards-growing third arm,
    # always at horizontal coordinate 3. P and Q share the first board.
    # The third arm has its own ordered pairs until the bridge is inserted.
    states = []
    seen = set()

    def add(P, Q, H, p, q, earlier, later):
        levels = []
        if P is not None:
            levels.append(P[1])
        if Q is not None:
            levels.append(Q[1]-8)
        if H is not None:
            levels.append(H)
        check(levels, "a physical path escaped the exclusion", z)
        floor = min(levels)
        dormant = Q is not None and H is None
        low = floor + (delta if dormant else 0)
        for site, (a, _) in later.items():
            if site[1] < low and site in earlier and earlier[site][1] == a:
                return
        x0 = P[0] if Q is None else 0
        state = (None if P is None else (P[0]-x0, P[1]-floor),
                 None if Q is None else (Q[0]-x0, Q[1]-floor),
                 None if H is None else H-floor, p, q,
                 packed(earlier, x0, floor, low), packed(later, x0, floor, low))
        if state not in seen:
            states.append(state)
            seen.add(state)

    start = {}
    check(fill(start, (0, 0), (0, 0, center), False))
    add((0, 0), (3, 5), None, -2, 4, start, {})
    for height, board in from_below(terminal, thirds):
        add((0, 0), (3, 5), height, -2, 4, start, unpacked(board))

    for P, Q, H, p, q, first_board, last_board in states:
        before = unpacked(first_board)
        after = unpacked(last_board)

        # The lowest active level is zero in this frame. Any activation
        # at heights 0 to 3 is offered before advancing the frontier.
        if Q is not None and H is None:
            for y in range(4):
                later = {}
                if fill(later, (3, y), terminal, False):
                    add(P, Q, y, p, q, before, later)

        if P is not None and P[1] == 0:
            for w, piece in lefts.items():
                cells = before.copy()
                if fill(cells, P, piece, True):
                    dest = P[0] + piece[0], P[1] + piece[1]
                    add(dest, Q, H, next_b(p) if w == B else p, q, cells, after)
            if p == -1:
                cells = before.copy()
                if fill(cells, P, first, True):
                    add(None, Q, H, p, q, cells, after)
            continue

        if Q is not None and Q[1] == 8:
            if H == 0 and q == 0:
                check(Q[0] == 7)
                cells = before.copy()
                if fill(cells, Q, bridge, False):
                    if all(s not in cells or cells[s][1] != a
                           for s, (a, _) in after.items()):
                        for s, (a, b) in after.items():
                            cells[s] = (cells[s][0] if s in cells else a), b
                        add(P, None, None, p, q, cells, {})
            for w, piece in rights.items():
                if w == B and q == 0:
                    continue
                cells = before.copy()
                if fill(cells, Q, piece, False):
                    dest = Q[0] + piece[0], Q[1] + piece[1]
                    add(P, dest, H, p, q-int(w == B), cells, after)
            continue

        check(H == 0 and Q is not None)
        for piece in thirds:
            cells = after.copy()
            if fill(cells, (3, H), piece, True):
                add(P, Q, H+piece[1], p, q, before, cells)
    return len(states)


def machine(rules):
    """Compile an ordinary reverse nondeterministic automaton into bit sets.

    A task reads one nonempty literal from right to left. On its last bit
    it rejects (phase 0) or starts the indicated arm (phase 1, 2 or 3).
    """
    codes = {}
    tasks = []
    width = 0

    def register(word, phase, params):
        nonlocal width
        state = (word, phase, params)
        if state not in codes:
            check(word and set(word) <= {"0", "1"})
            codes[state] = 1 << width
            tasks.append(state)
            width += len(word)
        return codes[state]

    start = 0
    for arms, x, p, mid, q, z in rules:
        start |= register(z, arms, (x, p, mid, q))
    advance = [0, 0]
    finish = [0, 0]
    reject = [0, 0]
    successors = {}
    for item in tasks:
        w, phase, params = item
        bit = codes[item]
        for c in reversed(w[1:]):
            advance[int(c)] |= bit
            bit <<= 1
        if phase == 0:
            reject[int(w[0])] |= bit
            continue
        finish[int(w[0])] |= bit
        x, p, mid, q = params
        if phase == 3:
            new = (register(C, 3, params) | register(T22, 3, params)
                   | register(D+B, 2, params))
        elif phase == 2:
            new = register(C, 2, params) | register(T22, 2, params)
            if q:
                new |= register(B, 2, (x, p, mid, next_b(q)))
            if q in (-1, 0):
                new |= register(mid, 1, (x, p, "", 0))
        else:
            check(phase == 1)
            new = register(C, 1, params)
            if p:
                new |= register(B, 1, (x, next_b(p), "", 0))
            if p in (-1, 0):
                new |= register(x, 0, ())
        successors[bit] = new

    states = [start]
    ids = {start: 0}

    @lru_cache(None)
    def step(b, state):
        k = int(b)
        mask = states[state]
        if mask & reject[k]:
            return None
        result = start | ((mask & advance[k]) << 1)
        endings = mask & finish[k]
        while endings:
            bit = endings & -endings
            result |= successors[bit]
            endings -= bit
        if result not in ids:
            ids[result] = len(states)
            states.append(result)
        return ids[result]
    return 0, step


def inputs():
    bans, rules = [], []
    for k in (11, 10):
        prefix = "finite" + str(k)
        bans.extend((HERE / (prefix + "-bad.txt")).read_text(encoding="ascii").split())
        lines = (HERE / (prefix + "-folds.txt")).read_text(encoding="ascii").splitlines()
        for row in lines:
            if k == 11:
                x, p, q, z = row.split()
                n, mid = 2, D
            else:
                n, x, p, mid, q, z = row.split()
            rules.append((int(n), x, int(p), mid, int(q), z))
    return tuple(bans), tuple(rules)


def main():
    bans, rules = inputs()
    check(len(set(bans)) == len(bans) and all(physical(w) is None for w in bans))
    print(len(bans), "impossible literals")
    pairs, triples = [], []
    for n, x, p, mid, q, z in rules:
        if n == 2:
            check(mid in (D, A+A))
            pairs.append(exclude((x, p, q, z), mid))
        else:
            check((n, x, p, mid, q) == (3, M+D, -2, D, 4))
            triples.append(three_arms(z))
    print(len(pairs), "two-arm rules", sum(pairs), "states, largest", max(pairs))
    print(len(triples), "three-arm rules", sum(triples), "states", triples)
    edges, words = graph(bans, rules, machine)
    print(len(edges), "vertices", sum(map(len, edges)), "edges")
    labels(edges, words, 10, 16, 5)
    labels(edges, words, 11, 9, 5)


if __name__ == "__main__":
    main()
