"""A 300-node conditional entry certificate for Langton's ant.

Pure Python 3.10+, standard library only. The proof assumes eventual entry
for the upper bound, and uses no forward graph or attraction result.
Run python -B three_trees.py with assertions enabled.
"""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import argparse

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
A = "101100001101100001100001"
D = "011000011011000011000011"
C = "00001100001"
Q = "011" + C
V = W[16:] + W[:16]
DIR = ((0, 1), (1, 0), (0, -1), (-1, 0))
GOOD = {(W+W)[i:i+9] for i in range(104)}
GOOD12 = {(W+W)[i:i+12] for i in range(104)}


def replay(s):
    x = y = h = 0
    first, last, visits = {}, {}, []
    for b in map(int, s):
        p = x, y
        assert last.get(p, b) == b
        first.setdefault(p, b)
        visits.append(p)
        last[p] = 1-b
        h = (h+1-2*b) % 4
        dx, dy = DIR[h]
        x += dx
        y += dy
    return (x, y, h), first, visits


def cover(s):
    return replay(s)[1]


def blacks(s):
    return {p for p, b in cover(s).items() if b}


def terminal():
    assert len(W) == len({W[i:]+W[:i] for i in range(104)}) == 104
    assert len(GOOD) == 79
    conflicts, survive = {}, []
    sizes = []
    for p in range(104):
        word = W[p:]+W[:p]
        _, first, positions = replay(word)
        sizes.append(sum(first.values()))
        b = 1-int(word[-1])
        if str(b)+word[:8] not in GOOD:
            continue
        if first.get((0, -1)) == b:
            conflicts[p] = positions.index((0, -1))
        else:
            survive.append((p, b))
    assert min(sizes) == 11
    assert len(conflicts) == 13 and survive == [(0, 1), (16, 1)]
    print("Terminal first-black minimum:", min(sizes))
    print("Conflicts (phase, first visit to previous cell):", sorted(conflicts.items()))
    print("Surviving (phase, predecessor):", survive)


def check_blocks():
    assert len(A) == len(D) == 24 and A[:11] == W[:11] and D[:11] == V[:11]
    assert (A+W)[:30] == (A+A)[:30] and (D+V)[:30] == (D+D)[:30]
    for g, axis, jump, pair in (
        (A, 1, (0, 2, 0), ((0, 2), (-2, 3))),
        (D, 0, (2, 0, 0), ((2, -1), (3, 1))),
    ):
        end, _, visits = replay(g)
        assert end == jump and all(0 <= p[axis] <= 3 for p in visits)
        assert {p[axis] for p in pair} == {2, 3}
        assert set(pair) <= blacks((g+g)[:30])
    for w, axis, floor in ((W, 1, 3), (A+W, 1, 9), (V, 0, 11)):
        assert sum(p[axis] >= 2 for p in blacks(w)) == floor
    z = {p: b for p, b in cover(W).items() if p[1] <= 1}
    a = {p: b for p, b in cover(A+A).items() if p[1] <= 1 or p == (-3, 2)}
    d = {p: b for p, b in cover(D+D).items()
         if cover(V).get(p) == b and (p[0] <= 1 or p == (2, 2))}
    assert (len(z), len(a), len(d)) == (19, 9, 8)
    assert a[(-3, 2)] == d[(2, 2)] == cover(D)[(0, -1)] == 0
    assert a.items() <= cover((A+A)[:30]).items()
    assert d.items() <= cover((D+D)[:30]).items()
    print("High black counts at W, AW, W16: 3, 9, 11. Each earlier full block adds 2.")
    return z, a, d


def audit_tree(name, g, initial, depth, axis, high, min_n, force_one):
    """Read backwards from a suffix, keeping only required input colours.

    The high-zone lower bound is high + 2*n. Every successful predecessor
    lies in the low zone. Each nonterminal node is a possible stopping point.
    """
    stack = [("", 0, 0, 0, initial)]
    total, ends, tight, margins = 0, 0, [], Counter()
    while stack:
        s, x, y, h, need = stack.pop()
        total += 1
        # An empty front followed directly by W or V is standard.
        # Otherwise this test sees the true 12-bit prefix, since G and
        # the matching rotated W agree through the first 11 bits.
        assert (s+g)[:12] in GOOD12
        if len(s) == depth:
            assert s.endswith(g)
            ends += 1
            continue
        # With m >= a + 2*n and e = len(s)+24*n the common 24*n cancels.
        a = high + sum(b for p, b in need.items() if p[axis] <= 1)
        assert a + 2*min_n >= 11
        margin = 12*a - (97 if a % 2 else 106) - len(s)
        assert margin >= 0
        margins[margin] += 1
        if margin == 0:
            tight.append((len(s), a, s))
        dx, dy = DIR[h]
        z = x-dx, y-dy
        for b in (0, 1):
            if not s and force_one and not b:
                continue
            t = str(b)+s
            if (t+g)[:9] not in GOOD or need.get(z) == b:
                continue
            assert z[axis] <= 1
            parent = need.copy()
            parent[z] = b
            stack.append((t, *z, (h-1+2*b) % 4, parent))
    expected = [(11, 9, C), (14, 10, Q), (35, 11, C+A), (38, 12, Q+A)]
    assert sorted(tight) == (expected if name == "A" else [])
    print(name, "depth", depth, "nodes", total, "full", ends, "min slack", min(margins))
    if tight:
        print("  Equality (depth, mass minus 2*n, word):", sorted(tight))
    return total, ends


def update(ink, pose, bits):
    x, y, h = pose
    board, visits = set(ink), []
    for b in map(int, bits):
        assert ((x, y) in board) == bool(b)
        visits.append((x, y))
        board.symmetric_difference_update({(x, y)})
        h = (h+1-2*b) % 4
        u, v = DIR[h]
        x, y = x+u, y+v
    return board, (x, y, h), visits


def road(p):
    x, y = p
    return x <= 0 and (y >= 0 or (y == -1 and -3 <= x <= -2))


def transfer(ink, pose, bits, end, allowed, target):
    after, final, visits = update(ink, pose, bits)
    assert end == final
    x, y, _ = final
    residue = {(a-x, b-y) for a, b in after} ^ target
    assert not any(map(allowed, residue))
    return visits


def construction():
    origin = (0, 0, 0)
    high = {(-6, 2), (-5, 2), (-5, 3), (-4, 2), (-4, 4),
            (-3, 4), (-2, 3), (0, 2), (0, 4)}
    pair = {(0, 2), (-2, 3)}
    low = {(-2, 1), (-1, 1), (0, 0), (0, 1)}
    assert len(high) == 9 and min(y for _, y in high) == 2
    assert {y for _, y in pair} == {2, 3}
    west, north = (-1, 0, 3), (-1, -1, 0)
    base = blacks(W)
    assert len(base) == 13
    v = transfer(base, origin, W, (-2, 2, 0), road, base)
    assert all(map(road, v))
    v = transfer(low | high, origin, A, (0, 2, 0), road, base)
    assert all(y >= 0 for x, y in v)
    future = lambda p: p[1] >= 0
    v = transfer(low | pair, origin, A, (0, 2, 0), future, low)
    assert all(0 <= y <= 3 for x, y in v)
    for start, cells, s in ((west, {(-2, 1), (-1, -1)}, C),
                            (north, {(-2, 1), (0, -1), (0, 0)}, Q)):
        v = transfer(cells, start, s, origin, future, low)
        assert all(y <= 1 for x, y in v)
        assert len(cells) == (2 if s == C else 3) and all(y <= 1 for x, y in cells)
    for s, t in ((C, A), (Q, A), (A, A), (A, W)):
        assert all((s+t)[i:i+12] in GOOD12 for i in range(len(s)))
    assert A[-1] != W[-1]
    print("Construction: both prefixes, axial insertion, standard base, strict onset and 12-legality.")


def compare_lean():
    """Optional provenance audit; no Lean input to the independent proof."""
    root = Path(__file__).resolve().parent
    terminal_code = (root / "EntryTerminal.lean").read_text(encoding="utf-8")
    for p in range(104):
        forced = [point for point, b in cover(W[p:]+W[:p]).items() if b][:11]
        xs = ",".join(f"({x},{y})" for x, y in forced)
        assert f"  | {p} => [{xs}]" in terminal_code.splitlines()
    mask = sum(1 << int(word[::-1], 2) for word in GOOD)
    gate_code = (root / "EntryCheck.lean").read_text(encoding="utf-8")
    assert f"def mask9 : Nat := {mask}" in gate_code.splitlines()
    print("Matched the Lean mask and all 104 rows of 11 forced sites.")


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-lean", action="store_true",
                        help="compare the Lean witness lists and nine-bit mask")
    options = parser.parse_args()
    terminal()
    z, a, d = check_blocks()
    sizes = [audit_tree("Z", A, z, 24, 1, 3, 0, True),
             audit_tree("A", A, a, 47, 1, 7, 1, False),
             audit_tree("D", D, d, 48, 0, 11, 0, True)]
    assert sizes == [(33, 1), (133, 3), (134, 3)]
    print("All three trees pass the 12-bit extension test.")
    construction()
    if options.check_lean:
        compare_lean()
    print("PASS. 300 inverse nodes. No convergence premise is discharged by this check.")


if __name__ == "__main__":
    main()
