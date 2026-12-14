"""Independent onset check by direct inverse extension of infinite read streams.

Python 3.10+ standard library. No imported project tables or 149-state graph.
See ONSET.md for the geometric closure at reverse depths 312/336/360.
"""
from collections import defaultdict
from typing import NamedTuple

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
G = {0: "101100001101100001100001", 16: "011000011011000011000011"}
AXIS = {0: 1, 16: 0}  # y for phase 0, x for phase 16
DIR = ((0, 1), (1, 0), (0, -1), (-1, 0))
GOOD = {(W+W)[i:i+9] for i in range(104)}
MU0 = (11, 14, 14, 14, 14, 13, 14, 15, 14, 13, 12, 11, 12, 13, 12, 13, 13, 13)
MU1 = (12, 12, 11, 12, 13, 12, 13, 13, 14, 14, 14, 13,
       14, 15, 14, 13, 12, 11, 12, 13, 12, 13, 13, 14)
PEAK = {1: (35, -97, "00001100001"), 0: (38, -106, "01100001100001")}


def check(condition):
    if not condition:
        raise AssertionError("onset check failed")


def path(bits):
    """Induced positions only. Physical consistency is checked separately."""
    x = y = h = 0
    visits = []
    for bit in map(int, bits):
        visits.append((x, y, bit))
        h = (h+1-2*bit) % 4
        dx, dy = DIR[h]
        x, y = x+dx, y+dy
    return (x, y, h), visits


def simulate(black, steps):
    x = y = h = 0
    board, result = set(black), []
    for _ in range(steps):
        z = x, y
        b = int(z in board)
        result.append(str(b))
        board.symmetric_difference_update({z})
        h = (h+1-2*b) % 4
        dx, dy = DIR[h]
        x, y = x+dx, y+dy
    return ''.join(result)


class Rays:
    """Exact infinite first-colour oracle for a phase of the standard highway."""

    def __init__(self, phase):
        self.phase = phase
        self.period = W[phase:]+W[:phase]
        (self.dx, self.dy, h), visits = path(self.period)
        check(abs(self.dx) == abs(self.dy) == 2 and h == 0)
        raw = defaultdict(lambda: defaultdict(list))
        for x, y, bit in visits:
            q, a = self.address(x, y)
            raw[q][a].append(bit)
        self.rays, self.black = {}, set()
        for q, cells in raw.items():
            offsets = sorted(cells, reverse=True)
            line = [bit for a in offsets for bit in cells[a]]
            check(line[0] == 0 and all(a != b for a, b in zip(line, line[1:])))
            self.rays[q] = [(a, cells[a][0]) for a in offsets]
            for k in range(min(offsets), max(offsets)):
                z = q[0]+k*self.dx, q[1]+k*self.dy
                if self.first(z) == 1:
                    self.black.add(z)
        check(simulate(self.black, 3*104) == self.period*3)

    def address(self, x, y):
        a = x // self.dx
        return (x-a*self.dx, y-a*self.dy), a

    def first(self, z):
        q, k = self.address(*z)
        for a, bit in self.rays.get(q, ()):
            if a <= k:
                return bit
        return None  # no read in any future copy


class Row(NamedTuple):
    phase: int
    prefix: str
    mass: int
    x: int
    y: int
    h: int


def extend(tail, limit):
    """All reverse extensions with first standard time exactly len(prefix)."""
    stack = [(Row(tail.phase, '', len(tail.black), 0, 0, 0), {})]
    while stack:
        row, changed = stack.pop()
        yield row
        phase, prefix, m, x, y, h = row
        if len(prefix) == limit:
            continue
        dx, dy = DIR[h]
        z = x-dx, y-dy
        after = changed[z] if z in changed else tail.first(z)
        right = (prefix+tail.period[:8])[:8]
        for letter in '01':
            if not prefix and letter == tail.period[-1]:
                continue  # the standard trace would start at least one step earlier
            if letter+right not in GOOD:
                continue
            b = int(letter)
            if after == b:
                continue  # consecutive visits to this cell must alternate
            delta = b-int(after == 1)
            earlier = changed.copy()
            earlier[z] = b
            prev = Row(phase, letter+prefix, m+delta, *z, (h-1+2*b) % 4)
            stack.append((prev, earlier))


def seed(row, tail):
    """Exact minimal initial black set, normalized to start at (0,0), north."""
    initial = set(tail.black)
    x = y = h = 0
    for b in map(int, reversed(row.prefix)):
        dx, dy = DIR[h]
        x, y = x-dx, y-dy
        if b:
            initial.add((x, y))
        else:
            initial.discard((x, y))
        h = (h-1+2*b) % 4
    check((x, y, h) == (row.x, row.y, row.h) and len(initial) == row.mass)
    board = {(a-x, b-y) for a, b in initial}
    for _ in range(h):
        board = {(-b, a) for a, b in board}
    return board


def spine(rows, p, n):
    return next(row for row in rows[24*n]
                if row.phase == p and row.prefix == G[p]*n)


def verify_closure(rows, tails):
    check({z.phase for z in rows[1]} == {0, 16})
    for p in G:
        axis = AXIS[p]
        (x, y, h), foot = path(G[p])
        check((x, y)[axis] == 2 and (x, y)[1-axis] == h == 0)
        check(min(z[axis] for z in foot) == 0 and max(z[axis] for z in foot) == 3)
        (x, y, h), foot = path(tails[p].period)
        check((x, y)[axis] == 2 and min(z[axis] for z in foot) >= -1)
        # In 48 reverse steps there are <=24 moves on this axis. When n>=13,
        # all copies beyond the first 13 and the W tail lie strictly ahead.
        check(2*13-1 > 48//2)
        for n in (13, 14, 15):
            root = spine(rows, p, n)
            check(root.h == 0 and (root.x, root.y)[axis] == -2*n)
            check((root.x, root.y)[1-axis] == 0)
            check(root.mass == (11 if p == 0 else 14)+2*n)
    for n in (13, 14):
        # Every node one level later has a spine as its depth-24n ancestor.
        for row in rows[24*(n+1)]:
            check(row.prefix[24:] == G[row.phase]*n)
    check([len(rows[e]) for e in (312, 336, 360)] == [5, 5, 5])
    print('closure: 13 copies shield 48 reverse steps; levels 312/336/360 = 5/5/5')
    print('spines at 312/336/360, phase 0: 37/39/41; phase 16: 40/42/44')


def mu(e):
    if e < 18:
        return MU0[e]
    n, r = divmod(e-18, 24)
    return MU1[r]+2*n


def verify_extrema(rows, tails):
    hist = [sorted(z.mass for z in r) for r in rows]
    check(all(hist[e][0] == mu(e) for e in range(len(hist))))
    mismatch = [e for e in range(len(hist)-24)
                if hist[e+24] != [u+2 for u in hist[e]]]
    check(max(mismatch) == 46 and mu(41) != mu(17)+2)
    print('minimal masses 0..17:', MU0)
    print('minimal masses 18..41:', MU1)
    print('shift by +2 over 24 steps: minimum from 18; full multiset from 47')
    for parity, (winner, margin, prefix) in PEAK.items():
        values = {r: r-12*mu(r)-12*((parity-mu(r)) % 2) for r in range(18, 42)}
        check(max(values.values()) == margin)
        check([r for r in values if values[r] == margin] == [winner])
        check(mu(winner) == 12-parity and mu(winner) % 2 == parity)
        for e in range(winner, len(rows), 24):
            n = (e-winner)//24
            best = [z for z in rows[e] if z.mass == mu(e)]
            check(len(best) == 1 and best[0].phase == 0)
            row = best[0]
            check(row.prefix == prefix+G[0]*(n+1))
            board = seed(row, tails[0])
            check(simulate(board, e+312) == row.prefix+W*3)
            if n == 0:
                print('m=%d E=%d seed=%s' % (row.mass, e, sorted(board)))
    print('Emax: no solution m<11; odd m: 12m-97; even m: 12m-106')


def main():
    check(len(W) == 104 and len({W[i:]+W[:i] for i in range(104)}) == 104)
    check(simulate(set(), 9977+104)[9977:] == W)
    tails = [Rays(i) for i in range(104)]
    rows = [[] for _ in range(361)]
    for t in tails:
        for x in extend(t, 360):
            rows[len(x.prefix)].append(x)
    check(all(len({(z.phase, z.prefix) for z in q}) == len(q) for q in rows))
    check(sum(map(len, rows)) == 2353)
    print('104 phases; 2353 exact streams for E=0..360 including all infinite rays')
    verify_closure(rows, tails)
    verify_extrema(rows, tails)
    print('PASS')


if __name__ == '__main__':
    main()
