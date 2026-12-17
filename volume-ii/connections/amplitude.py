"""Finite cross-check of amplitude.md, independent of its recursion.

Run with Python 3.10+.  This does not establish coverage beyond the chosen
time bound and is not needed in the proof.  Direction codes run E,N,W,S.
"""
from collections import Counter
import sys

from replay import W

STEP = ((1, 0), (0, 1), (-1, 0), (0, -1))
A = "0000111101"
Z = "01000010000111101"
LONG = "0000111101000010000111101000010"
H, L, Y = (0, -1), (-1, 0), (-1, -1)


def check(test, msg):
    if not test:
        raise ValueError(msg)


def validate(n, reads, poses, cells, entrance, counts, by_time, shortest):
    # Finite suffix first-black differences on white blocks.
    seen = set()
    gain = [0]*n
    for i in range(n-1, -1, -1):
        x, y, d = poses[i]
        if reads[i] == "0" and (x, y) in seen:
            gain[i] = 1
        seen.add((x, y))
    w = "".join(reads)
    check(any("1" not in w[i:i+q] and sum(gain[i:i+q]) >= 3
              for q in (3, 4) for i in range(n-q+1)), ("no gain", w))
    check(entrance[2] == 1 and sum(entrance[:2]) == 2, "arrival")
    check(w[n-1] == "1" and poses[n-1][2] == 0, "predecessor")
    if w[n-2] == "0":
        # Necessary cells are already fixed or in the initial white half-plane.
        q = dict(cells)
        x, y, d = entrance
        end = n + (31 if q.get((x-1, y), 0) else 15)
        while len(w) < end:
            z = x, y
            check(z in q or x+y >= 0, ("unknown continuation", w, z))
            bit = q.get(z, 0)
            w += str(bit)
            q[z] = 1-bit
            d = (d + 2*bit - 1) % 4
            x += STEP[d][0]
            y += STEP[d][1]
        if end == n+31:
            kind = "N-dark"
            check(w[n:] == LONG and w[n+8:n+25] == Z, (kind, w))
        else:
            kind = "N-light"
            check(w[n-2:] == Z, (kind, w))
    else:
        # Search for the predicted occurrence directly, without backtracking
        # along the row. The first record at 0 may itself supply a witness.
        kind = "S"
        initial = "".join(reads)
        # At time 0 the L state determines whether we may need sites -2,-1.
        # An occurrence from -2 requires L white at time 0. If so Y was read
        # white, then H black. L is first queried at 5.
        extended = ("01" if reads[5] == "0" else "??") + initial
        check(any(poses[u][2] == 1 and sum(poses[u][:2]) == 0
                  and extended[u:u+len(Z)] == Z for u in range(n-14)),
              (kind, w))
    counts[kind] += 1
    by_time[n] += 1
    candidate = (n, w)
    shortest[kind] = min(shortest.get(kind, candidate), candidate)


def exhaust(bound):
    counts, times, shortest = Counter(), Counter(), {}
    cells, reads, poses = {}, [], []
    nodes = 0

    def visit(x, y, d):
        nonlocal nodes
        s = x+y
        t = len(reads)
        if t+2-s > bound:
            return
        nodes += 1
        if s == 2:
            validate(t, reads, poses, cells, (x, y, d), counts, times, shortest)
            return
        z = x, y
        old = cells.get(z)
        options = (old,) if old is not None else ((0,) if s >= 0 else (0, 1))
        poses.append((x, y, d))
        for bit in options:
            cells[z] = 1-bit
            k = (d+2*bit-1) % 4
            reads.append(str(bit))
            visit(x+STEP[k][0], y+STEP[k][1], k)
            reads.pop()
        poses.pop()
        if old is None:
            del cells[z]
        else:
            cells[z] = old

    # At the first record, H was read black just before.  If L is white,
    # Y was northbound and read white two steps before the record.  If L is
    # black we allow either colour of Y.  All other lower sites are free.
    # Counts distinguish the three initial choices even when Y is not read.
    for l, y in ((0, 1), (1, 0), (1, 1)):
        cells = {H: 0, L: l, Y: y}
        visit(0, 0, 1)
    print("bound", bound, "nodes", nodes, "hits", sum(counts.values()))
    print("by time", sorted(times.items()))
    for kind in sorted(counts):
        print(kind, counts[kind], "first", *shortest[kind])


def main():
    for word in (A, Z, LONG):
        print(word, [j for j in range(104) if (W+W).startswith(word, j)])
    check([j for j in range(104) if (W+W).startswith(Z, j)] == [53], "Z phase")
    exhaust(int(sys.argv[1]) if len(sys.argv) > 1 else 42)


if __name__ == "__main__":
    main()
