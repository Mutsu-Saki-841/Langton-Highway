"""Independent bidirectional crossing proof for the four translated seeds.

Python 3.10+, standard library only. No imports from the other experiments.
A seed is a set in Cartesian coordinates, a pose is (x,y,dx,dy), upward y.
Step t reads at poses[t]. The crossing of a cut at t is the arrival, so
the observer there has read exactly bits[:t].
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

Point = tuple[int, int]
Pose = tuple[int, int, int, int]

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
REF = 231
ROOTS = {
    "A": ((-40, -12), (-38, -10), (-35, -2)),
    "B": ((-54, -24), (-54, -21), (-53, -25), (-51, -25), (-50, -21)),
    "C": ((-53, -24), (-53, -23), (-52, -25), (-52, -22), (-51, -23),
          (-50, -26), (-50, -23)),
    "X": tuple((-37+i % 4, -8+i//4) for i in (1, 3, 4, 5, 8, 10, 14)),
}
FIRST = dict(A=225, B=218, C=218, X=225)
INTERCEPT = dict(A=-37205, B=-36209, C=-36141, X=-37653)


def need(ok, msg="check failed"):
    if not ok:
        raise ArithmeticError(msg)


def seed(name, b):
    return tuple((x-2*(b-REF), y-2*(b-REF)) for x, y in ROOTS[name])


def H(p):
    return -p[0]-p[1]


def translate(p, x, y):
    return (p[0]+x, p[1]+y, *p[2:])


@lru_cache(None)
def language(r):
    u = W*((r+103)//104+1)
    return {u[i:i+r]: i for i in range(104)}


@dataclass
class Path:
    name: str
    price: int
    cells: tuple[Point, ...]
    poses: list[Pose]
    word: str
    E: int
    phase: int
    drift: Point

    def known(self, n):
        v = W[self.phase:]+W[:self.phase]
        return self.word[:self.E]+(v*((n+103)//104))[:n]

    def first(self):
        return tuple(next(i for i, p in enumerate(self.poses) if p[:2] == cell)
                     for cell in self.cells)


def repeats(poses: list[Pose], current: set[Point]):
    """If the previous period will repeat forever, return its displacement."""
    first, last = poses[-105], poses[-1]
    if first[2:] != last[2:]:
        return None
    a, b = last[0]-first[0], last[1]-first[1]
    if a == 0:
        return None
    # Undo every flip of the candidate period. Compare all infinite rays
    # of future reads relative to that board and the translated next board.
    old = current.copy()
    tile = {p[:2] for p in poses[-105:-1]}
    for p in poses[-105:-1]:
        old.symmetric_difference_update([p[:2]])
    unlike = old ^ {(x-a, y-b) for x, y in current}
    for x, y in tile:
        for u, v in unlike:
            m, z = divmod(u-x, a)
            if z == 0 and m >= 0 and y+b*m == v:
                return None
    return a, b


def replay(name, price, *, cap=100000):
    """Find E from the physical orbit, without supplying a candidate onset."""
    cells = seed(name, price)
    x, y, dx, dy = 0, 0, 0, 1
    board = set(cells)
    poses = [(x, y, dx, dy)]
    bits = []
    streak = 0
    good = language(21)
    need(len(language(20)) == len(W) == 104)
    for t in range(1, cap+1):
        p = x, y
        if p in board:
            bits.append("1")
            dx, dy = -dy, dx
            board.remove(p)
        else:
            bits.append("0")
            dx, dy = dy, -dx
            board.add(p)
        x += dx
        y += dy
        poses.append((x, y, dx, dy))
        if ''.join(bits[-21:]) not in good:
            streak = 0
            continue
        streak += 1
        if (streak+20) % 104:
            continue
        d = repeats(poses, board)
        if d is None:
            continue
        e = t-(streak+20)
        w = ''.join(bits)
        ph = language(20)[w[e:e+20]]
        trace = Path(name, price, cells, poses, w, e, ph, d)
        need(w == trace.known(len(w)-e))
        need(e == 0 or w[e-1] != W[(ph-1) % 104])
        return trace
    raise RuntimeError("No certified continuation found within cap")


def stretches(w, p):
    """Maximal strings of period p using shifted equality, no reference word."""
    l = 0
    for i in range(p, len(w)):
        if w[i-p] != w[i]:
            if i-l >= 2*p:
                yield (l, i)
            l = i+1-p
    if len(w)-l >= 2*p:
        yield l, len(w)


def cross(z, c):
    return [i for i in range(1, z.E+1)
            if (H(z.poses[i-1]) < c) != (H(z.poses[i]) < c)]
