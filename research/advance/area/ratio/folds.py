"""Sharp finite-seed bounds using folded paths. Standard library only."""
from __future__ import annotations

from collections import deque
from functools import lru_cache

from ratio import W, HERE
from short import B, C, D, GOOD, M
from verify import walk, physical, check

T22 = "110000110110000110000110"


def turned(w, heading):
    """Read site coordinates and exit pose at the given initial heading."""
    reads, end = walk(w, heading)
    return [(x, y, int(c)) for (x, y), c in zip(reads, w)], end


def block(w, prepend):
    """Displacement and ordered updates, measured from the growing end."""
    if prepend:
        direction = (2 - walk(w)[1][2]) % 4
        reads, (x, y, h) = turned(w, direction)
        check(h == 2)
        return -x, -y, [(a-x, b-y, c) for a, b, c in reversed(reads)]
    reads, (x, y, _) = turned(w, 0)
    return x, y, reads


def fill(memo, anchor, piece, left):
    """At each site keep the earliest and latest bit of the current path."""
    ox, oy = anchor
    for x, y, bit in piece[2]:
        key = x + ox, y + oy
        before = memo.get(key)
        if before is None:
            memo[key] = bit, bit
        elif left:
            if before[0] == bit:
                return False
            memo[key] = bit, before[1]
        else:
            if before[1] == bit:
                return False
            memo[key] = before[0], bit
    return True


def next_b(n):
    """Consume B. Codes -1 and -2 mean arbitrary and at least one."""
    check(n in (-1, -2) or n > 0)
    return n-1 if n > 0 else -1


def exclude(rule, middle=D):
    """Prove impossibility of X (B|C)* middle (B|C|T22)* Z."""
    x, p, q, z = rule
    check(p >= -2 and q >= -1 and x and z and set(x+middle+z) <= {"0", "1"})
    for w in B, C, T22:
        check(walk(w)[1][2] == 0)
    center, (endx, endy, h) = turned(middle, 2)
    check(h == 0)
    memo = {}
    check(fill(memo, (0, 0), (0, 0, center), False))
    # Keys B and C may grow either arm. T22 may grow only the right arm.
    # The empty key stands for the prescribed endpoint, used once.
    parts = ({k: block(k or x, True) for k in ("", B, C)},
             {k: block(k or z, False) for k in ("", B, C, T22)})
    low = [min(b for _, _, cells in a.values() for _, b, _ in cells) for a in parts]
    check(all(dy > 0 for a in parts for k, (_, dy, _) in a.items() if k))

    def frontier(i, arm):
        return arm[1] + low[i]

    def store(ends, quota, cells):
        active = [i for i in (0, 1) if ends[i] is not None]
        check(active, "a complete physical word escaped a fold exclusion", rule)
        y0 = min(frontier(i, ends[i]) for i in active)
        x0 = ends[active[0]][0]
        relative = tuple(None if e is None else (e[0]-x0, e[1]-y0) for e in ends)
        board = tuple(sorted((a-x0, b-y0, first, last)
                             for (a, b), (first, last) in cells.items() if b >= y0))
        return relative, tuple(quota), board

    start = store(((0, 0), (endx, endy)), (p, q), memo)
    states = [start]
    seen = {start}
    for ends, quota, board in states:
        i = min((j for j in (0, 1) if ends[j] is not None),
                key=lambda j: frontier(j, ends[j]))
        point = ends[i]
        for k, piece in parts[i].items():
            if k == B and quota[i] == 0:
                continue
            if k == "" and quota[i] not in (0, -1):
                continue
            cells = {(a, b): (f, l) for a, b, f, l in board}
            if not fill(cells, point, piece, i == 0):
                continue
            dest = list(ends)
            dest[i] = (point[0] + piece[0], point[1] + piece[1]) if k else None
            new = list(quota)
            if k == B:
                new[i] = next_b(quota[i])
            state = store(dest, new, cells)
            if state not in seen:
                seen.add(state)
                states.append(state)
    return len(states)


def automaton(rules):
    # Read from right to left. An item consists of an unfinished literal
    # followed by a phase number and its parameters. The next phase is
    # entered immediately upon completing that literal.
    initial = frozenset((z, 0, (x, p, q)) for x, p, q, z in rules)

    @lru_cache(None)
    def step(bit, items):
        new = set(initial)
        for w, stage, params in items:
            if w[-1] != bit:
                continue
            if len(w) > 1:
                new.add((w[:-1], stage, params))
            elif stage == 0:
                x, p, q = params
                new.add((C, 0, params))
                new.add((T22, 0, params))
                if q:
                    new.add((B, 0, (x, p, next_b(q))))
                if q in (0, -1):
                    new.add((D, 1, (x, p)))
            elif stage == 1:
                x, p = params
                new.add((C, 1, params))
                if p:
                    new.add((B, 1, (x, next_b(p))))
                if p in (0, -1):
                    new.add((x, 2, ()))
            else:
                return None
        return frozenset(new)
    return initial, step


def graph(bans, rules, machine=automaton):
    initial, step = machine(rules)
    keep = {s[i:] for s in bans for i in range(1, len(s)+1)}
    for n in range(1, 13):
        keep.update(GOOD[n])

    @lru_cache(None)
    def literal(bit, current):
        w = bit + current
        if w.startswith(bans):
            return None
        while w not in keep:
            w = w[:-1]
        return w

    def root(i):
        old = "", initial
        for _ in range(20):
            s, h = old
            for b in reversed(W[i:] + W[:i]):
                s, h = literal(b, s), step(b, h)
                check(s is not None and h is not None)
            if (s, h) == old:
                return old
            old = s, h
        raise ValueError("periodic state failed to stabilize")

    states = [root(i) for i in range(104)]
    index = {u: i for i, u in enumerate(states)}
    check(len(index) == 104)
    edges, words = [], []
    for i, (s, h) in enumerate(states):
        words.append(s)
        out = []
        for b in "01":
            v = literal(b, s), step(b, h)
            if None in v:
                continue
            if v not in index:
                index[v] = len(states)
                states.append(v)
            out.append(index[v])
        if i < 104:
            check((i-1) % 104 in out)
        edges.append(out)
    step.cache_clear()
    literal.cache_clear()
    return edges, words


def labels(edges, words, k, p, q):
    weight = [q*(w[:12] not in GOOD[12]) - p*(w[:k] not in GOOD[k]) for w in words]
    h = [None] * len(edges)
    h[:104] = [0] * 104
    todo = deque(range(104))
    queued = set(todo)
    while todo:
        i = todo.popleft()
        queued.remove(i)
        for j in edges[i]:
            t = h[i] + weight[j]
            check(t <= 0)
            if h[j] is None or h[j] < t:
                h[j] = t
                if j not in queued:
                    queued.add(j)
                    todo.append(j)
    check(max(h) == 0 and h[:104] == [0] * 104)
    for i, out in enumerate(edges):
        for j in out:
            check(h[j] >= h[i] + weight[j])
    print(f"{q}*N12 <= {p}*N{k}", "least integer label", min(h))


def verify(k, p, q):
    name = "finite" + str(k)
    bans = tuple((HERE / (name + "-bad.txt")).read_text(encoding="ascii").split())
    rules = []
    for line in (HERE / (name + "-folds.txt")).read_text(encoding="ascii").splitlines():
        x, i, j, z = line.split()
        rules.append((x, int(i), int(j), z))
    check(all(physical(w) is None for w in bans))
    sizes = [exclude(r) for r in rules]
    print(name, len(bans), "literals", len(rules), "folds", sum(sizes),
          "paired states, largest", max(sizes))
    edges, words = graph(bans, rules)
    print(len(edges), "vertices", sum(map(len, edges)), "edges")
    labels(edges, words, k, p, q)


if __name__ == "__main__":
    verify(11, 9, 5)
