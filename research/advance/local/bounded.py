"""Finite parts of the bounded-mass ten-factor theorem.

Run with Python 3.10+ next to locality.py. No SciPy, solver, or downloaded
tables are needed. See BOUNDED.md for the deductions from the finite checks.
The ten-factor graph and A,B folding obstruction follow Ke, with a new
verifier. The tile protection and the potential are checked independently.
"""
from __future__ import annotations
from itertools import product
from locality import W, T, U, DIRECTIONS, factors, replay, require, cyclic_defects

B = ("0011110011000011001011011010110000110100001011110000"
     "10010000111101000010111100001001000011110100001011")
A = "1" + B[75:]


def physical_words(k, n):
    """List every physical k-legal n-word by first-visit branching."""
    legal = factors(W, k)
    last = {}

    def visit(word, x, y, heading):
        if len(word) == n:
            yield word
            return
        z = x, y
        old = last.get(z)
        for bit in (0, 1):
            if old is not None and bit != old:
                continue
            nxt = word + str(bit)
            if len(nxt) >= k and nxt[-k:] not in legal:
                continue
            last[z] = 1 - bit
            h = (heading + 1 - 2 * bit) % 4
            dx, dy = DIRECTIONS[h]
            yield from visit(nxt, x + dx, y + dy, h)
        if old is None:
            last.pop(z, None)
        else:
            last[z] = old

    yield from visit("", 0, 0, 0)


def digraph(words):
    keys = {w[:-1] for w in words} | {w[1:] for w in words}
    out = {z: [] for z in keys}
    rev = {z: [] for z in keys}
    for w in words:
        out[w[:-1]].append(w[1:])
        rev[w[1:]].append(w[:-1])
    return out, rev


def components(out, rev):
    """Kosaraju with iterative DFS, in topological order."""
    done, order = set(), []
    for root in out:
        if root in done:
            continue
        stack = [(root, False)]
        while stack:
            v, leaving = stack.pop()
            if leaving:
                order.append(v)
            elif v not in done:
                done.add(v)
                stack.append((v, True))
                stack.extend((u, False) for u in out[v])
    done.clear()
    for root in reversed(order):
        if root in done:
            continue
        stack, comp = [root], set()
        while stack:
            v = stack.pop()
            if v not in done:
                done.add(v)
                comp.add(v)
                stack.extend(rev[v])
        yield comp


def quotient(H, out):
    """All internal H edges map to the labelled two-cycle quotient."""
    sub = {v: [u for u in out[v] if u in H] for v in H}
    start = next(v for v in H if len(sub[v]) > 1)
    pending, phase = [(start, 0)], {}
    while pending:
        v, i = pending.pop()
        if v in phase:
            require(phase[v] == i)
            continue
        phase[v] = i
        for u in sub[v]:
            if u[-1] == B[i]:
                j = (i + 1) % 102
            else:
                require(i == 0 and u[-1] == "1")
                j = 75
            pending.append((u, j))
    require(set(phase) == H and len(set(phase.values())) == 102)


def check_fold():
    """Rows used in the obstruction to B A^n B A^m B, n,m >= 0."""
    require(len(B) == 102 and B[0] == "0" and A in factors(U, 28))
    pose_a, _, _, va = replay(A)
    pose_b, _, _, vb = replay(B)
    require(pose_a == (0, -4, 0) and pose_b == (1, 11, 2))
    require(max(x for x, y, h, bit in va) == 0)

    def col(v, x):
        return [(i, y, bit) for i, (a, y, h, bit) in enumerate(v) if a == x]

    require(col(va, 0) == [(0, 0, 1), (7, -1, 0), (8, -2, 0),
                            (15, -3, 1), (16, -2, 1), (27, -5, 1)])
    require([(i, y, b) for i, y, b in col(vb, 0) if y >= 2] == [(32, 2, 0)])
    require(max(y for i, y, b in col(vb, 1)) == 12)
    require([(i, y, b) for i, y, b in col(vb, 1) if y in (4, 8, 9)] ==
            [(45, 4, 1), (53, 4, 0), (73, 8, 1), (81, 8, 0), (82, 9, 0), (90, 9, 1)])
    require(vb[1] == (1, 0, 1, 0))


def check_graph():
    words = list(physical_words(10, 150))
    out, rev = digraph(words)
    parts = list(components(out, rev))
    idx = {v: i for i, comp in enumerate(parts) for v in comp}
    require(len(words) == 6605 and len(out) == 6501 and len(parts) == 6010)
    require(sorted(len(c) for c in parts if len(c) > 1) == [24, 104, 366])
    require(not any(v in out[v] for v in out))
    depth = [0] * len(parts)
    for i, comp in enumerate(parts):
        for v in comp:
            for u in out[v]:
                j = idx[u]
                if i != j:
                    require(i < j)
                    depth[j] = max(depth[j], depth[i] + 1)
        if len(comp) <= 1:
            continue
        edges = {v+u[-1] for v in comp for u in out[v] if u in comp}
        if len(comp) == 366:
            require(len(edges) == 370)
            quotient(comp, out)
        else:
            rotor = T if len(comp) == 24 else W
            require(comp == factors(rotor, 149) and edges == factors(rotor, 150))
    require(max(depth) == 329)
    print("Physical 10-legal length-150 edges / vertices / SCCs:",
          len(words), len(out), len(parts))
    print("Cycling SCCs: T 24/24, W 104/104, H 366/370. Condensation depth:", max(depth))
    check_fold()
    require(149 + max(depth) + 2*101 + 2*102 + 2*(23 + 103 + 3*27) == 1298)
    print("A/B folding checks and 1298-literal bound: PASS")


class Strip:
    """Interior input and output data derived from a single rotor."""
    def __init__(self, word):
        self.word = word
        (dx, dy, h), first, last, _ = replay(word)
        require(h == 0)
        self.d = -dx if word == W else -dy
        require((dx, dy) == {W: (-2, 2), T: (0, -2), U: (0, -4)}[word])
        entries = {}
        for z in first:
            u, t = self.coords(*z)
            entries.setdefault((u, t % self.d), []).append((t, z))
        # A point with longitudinal coordinate l is visited in block
        # (l-t)/d. The largest local t gives the earliest block.
        self.before = {key: first[max(rows)[1]] for key, rows in entries.items()}
        self.after = {key: last[min(rows)[1]] for key, rows in entries.items()}
        self.low = min(u for u, r in entries)
        self.high = max(u for u, r in entries)
        tvals = [self.coords(*z)[1] for z in first]
        bounds = self.low, self.high, min(tvals), max(tvals)
        expected = {W: (-7, 3, 0, 8), T: (-2, 1, 0, 3), U: (0, 3, 0, 5)}
        require(bounds == expected[word])
        if word == W:
            require(len(entries) == 22 and not any(self.before.values()))
        else:
            require(len(entries) == (8 if word == T else 14))

    def coords(self, x, y):
        return (x+y, -x) if self.word == W else (x, -y)

    def read(self, x, y, after=False):
        u, t = self.coords(x, y)
        return (self.after if after else self.before).get((u, t % self.d))


TILE = ("*10**11", "1110001", "0001101", "1000100", "0110110", "0010011", "101101*")


def check_tile(strips):
    """Test all relative positions of a live tile and an infinite strip."""
    tile = {(x, y): int(b) for y, row in enumerate(TILE, -8)
            for x, b in enumerate(row) if b != "*"}
    require(len(tile) == 45)
    highway = strips[W]
    require(all(highway.read(*z, after=True) == bit for z, bit in tile.items()))
    require({(x+y, -x % 2) for x, y in tile} == set(highway.after))
    # Rotate the tile about 0. Translate the strip by every transverse offset
    # giving a possible overlap, and by each longitudinal residue mod d.
    checks = {}
    for tag, word in (("T", T), ("U", U), ("W", W)):
        s, checked = strips[word], 0
        for _ in range(4):
            mask = {s.coords(x, y): b for (x, y), b in tile.items()}
            us = [u for u, t in mask]
            for a in range(min(us)-s.high, max(us)-s.low+1):
                for j in range(s.d):
                    hits = [(bit, s.before.get((u-a, (t-j) % s.d)))
                            for (u, t), bit in mask.items()]
                    seen = [(b, e) for b, e in hits if e is not None]
                    if seen:
                        require(any(b != e for b, e in seen))
                        checked += 1
            tile = {(y, -x): b for (x, y), b in tile.items()}
        checks[tag] = checked
    print("45-cell tile covers all 22 W residues. Nonempty strip overlaps tested:", checks)


CODES = {1, 5, 14, 28, 29, 40, 46, 51}
CELLS = list(product(range(3), repeat=2))


def canonical(mask):
    rotations = []
    for _ in range(4):
        rotations.append(mask)
        mask = sum(((mask >> (3*x+y)) & 1) << (3*y+2-x) for x, y in CELLS)
    return min(rotations)


SCORE = [int(canonical(mask) in CODES) for mask in range(512)]


def side_range(strip, columns):
    """Exact change of the potential for one side of four anchor rows.

    In physical coordinates the cells read are x=0..3 (shifted transversely
    to start at 0), y=0..5. Missing coordinates retain the same unknown bit
    before and after. Cells outside the strip are also unconstrained.
    """
    templates, free = [], {}
    for x, y in product(columns, range(4)):
        old, new, wildcard = 0, 0, []
        for i, (p, q) in enumerate(CELLS):
            z = x+p+strip.low, y+q
            a, b = strip.read(*z), strip.read(*z, after=True)
            if a is None:
                require(b is None)
                wildcard.append((1 << free.setdefault(z, len(free)), 1 << i))
            else:
                old |= a << i
                new |= b << i
        templates.append((old, new, wildcard))
    lo, hi = 100, -100
    for assignment in range(1 << len(free)):
        diff = 0
        for old, new, wildcard in templates:
            pattern = 0
            for src, dst in wildcard:
                if assignment & src:
                    pattern |= dst
            diff += SCORE[new | pattern] - SCORE[old | pattern]
        lo, hi = min(lo, diff), max(hi, diff)
    return len(free), lo, hi


def check_potential(strips):
    for mask, weight in enumerate(SCORE):
        if weight and canonical(mask) != 40:
            require(1 <= sum((mask >> i) & 1 for i in (0, 2, 6, 8)) <= 3)
    for tag, word in (("T", T), ("U", U)):
        # Use ONLY anchor groups with bottom y a multiple of 4
        # within each axial block. Both sides may overcount a shared free bit,
        # which can only weaken the upper bound.
        left = side_range(strips[word], range(-2, 2))
        right = side_range(strips[word], range(2, 4))
        expected = (((12, -4, -2), (12, -5, 0)) if word == T
                    else ((15, -12, -3), (12, -3, 2)))
        require((left, right) == expected)
        print(tag, "(free bits, min change, max change) by side:", left, right)
    require(15*1299 + 210*6 + 1638 + 4*652 == 24991 < 25000)
    require(2*21*39 == 1638 and 2*16*18+72+4 == 652)
    require(max(cyclic_defects(u, 14) for u in (T, U)) == 4)
    require(25000*4 + 1299 + 5*13 == 101364)
    print("D_14=4. N_14 <= 16m + 101364(1+N_10).")


if __name__ == "__main__":
    check_graph()
    data = {word: Strip(word) for word in (T, U, W)}
    check_tile(data)
    check_potential(data)
    print("PASS")
