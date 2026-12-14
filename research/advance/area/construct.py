"""Eight-legal double sweep of a square. Pure integer implementation.

Run python -B construct.py 2 [--spacing 8] [--sites] [--replay].
The optional --sites writes one x,y pair per black cell after the summary.
The optional --replay checks the whole prefix and six periods of the final
road. The proof of that infinite continuation is in SQUARE.md.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from functools import lru_cache

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
A0 = ("1011000011010000100100001111010000100001111010000101100001101"
      "000010000111101000010111100001011110000101101100001101000010")
B0 = "1000010010000100100001001000010010000101100001100001"
J0 = "10110000110100001"
X = "00100001"
Y0 = "101100111100110000110"


def require(statement, label=None):
    if not statement:
        raise ValueError(label)


@dataclass(frozen=True)
class Joint:
    tag: str
    p: int
    q: int
    core: str

    @property
    def word(self):
        return W[:self.p] + self.core + W[self.q:]

    @property
    def length(self):
        return self.p + len(self.core) + 104 - self.q


A = Joint("A", 14, 25, A0)
B = Joint("B", 62, 0, B0)
K = Joint("K", 14, 16, "1")
Y = Joint("Y", 14, 103, Y0)


def J(j):
    require(j >= 0)
    return Joint("J", 14, 16, J0 + X * j)


# Internal coordinates d=x+y and f=y-x. Rotations are clockwise.
def rot(h, d, f):
    return ((d, f), (f, -d), (-d, -f), (-f, d))[h]


@dataclass(frozen=True)
class Pose:
    d: int = 0
    f: int = 0
    h: int = 0  # 0,1,2,3 for north, east, south, west

    def place(self, site):
        d, f = rot(self.h, *site)
        return self.d + d, self.f + f

    def follow(self, other):
        return Pose(*self.place((other.d, other.f)), (self.h + other.h) % 4)

    def road(self, n):
        return Pose(*self.place((0, 4 * n)), self.h)


def xy(site):
    d, f = site
    require((d - f) % 2 == 0)
    return (d - f) // 2, (d + f) // 2


def track(s, pose=Pose()):
    d, f, h = pose.d, pose.f, pose.h
    for bit in s:
        yield (d, f), int(bit)
        h = (h + (1 if bit == "0" else -1)) % 4
        d += (1, 1, -1, -1)[h]
        f += (1, -1, -1, 1)[h]
    return Pose(d, f, h)


def play(s, pose=Pose()):
    """First-read black sites, colour seen after the last read, final pose."""
    first, after = set(), {}
    it = track(s, pose)
    while True:
        try:
            site, bit = next(it)
        except StopIteration as end:
            return first, after, end.value
        if site in after:
            require(bit == after[site], (site, bit))
        elif bit:
            first.add(site)
        after[site] = 1 - bit


START = frozenset(play(W)[0])


@lru_cache(maxsize=32)
def stencil(u):
    """Coordinates of the necessary initial marks at a joint, and its motion."""
    m, _, end = play(W * 3 + u.word + W * 5, Pose().road(-3))
    initial = {Pose().road(-3).place(q) for q in START}
    require(initial <= m)
    return frozenset(m - initial), end.road(-5)


def base(t):
    require(isinstance(t, int) and t >= 2, "t must be at least 2")
    H = 24 * t + 48
    for i in range(t):
        yield (H // 4 if i == 0 else (H - 24 * i) // 2), A
        if i + 1 < t:
            yield (H - 24 * i - 18) // 2, B
        else:
            yield 54, J(12 * t - 18)
    yield 8, K
    for i in range(1, t + 1):
        yield (H - 24 * i) // 2 + (22 if i == 1 else 0), B
        yield (H - 24 * i - 6) // 2, A


def recipe(t, spacing=None):
    """Pairs n,U mean W^n U. Append W forever after the final pair."""
    if spacing is not None:
        require(isinstance(spacing, int) and spacing >= 8, "spacing must be at least 8")
    for n, u in base(t):
        if spacing is not None:
            while n >= spacing + 10:
                yield spacing, Y
                n -= spacing + 2
        require(n >= 8)
        yield n, u


def black_sites(pairs):
    """World coordinates (x,y). Never replays a long road."""
    sites = set(START)
    pose = Pose()
    for n, u in pairs:
        pose = pose.road(n)
        marks, move = stencil(u)
        for q in marks:
            a = pose.place(q)
            require(a not in sites)
            sites.add(a)
        pose = pose.follow(move)
    return {xy(a) for a in sites}, pose


def entry(pairs):
    return sum(104 * n + u.length for n, u in pairs) - (104 - pairs[-1][1].q)


def gaps(pairs):
    """Lengths of the standard pieces before and between the displayed cores."""
    left = 0
    for n, u in pairs:
        yield left + 104 * n + u.p
        left = 104 - u.q


def large_count(pairs, r):
    require(r >= 45)
    return entry(pairs) - sum(max(0, b + 1 - r) for b in gaps(pairs))


def summary(t, spacing=None):
    pairs = list(recipe(t, spacing))
    s = sum(u == Y for n, u in pairs)
    points, end = black_sites(pairs)
    require(len(points) == 92 * t + 13 + 18 * s)
    radius = max(max(abs(a), abs(b)) for a, b in points)
    require(radius == 12 * t + 71)
    require(entry(pairs) == 2496 * t * t + 9072 * t + 4461 - 172 * s)
    require(end == Pose(-24 * (t + 1), -24, 0))
    info = dict(t=t, spacing=spacing, inserts=s, mass=len(points), radius=radius,
                N8=0, N9=38 * t - 21 + 4 * s, N21=460 * t - 158 + 33 * s,
                E=entry(pairs), saturation=1 + max(gaps(pairs)))
    return pairs, points, info


def replay(pairs, points, periods=6):
    black = {(x + y, y - x) for x, y in points}
    pose = Pose()
    for n, u in [*pairs, (periods, None)]:
        for s in (W * n, u.word if u else ""):
            it = track(s, pose)
            while True:
                try:
                    site, bit = next(it)
                except StopIteration as end:
                    pose = end.value
                    break
                require((site in black) == bool(bit), (site, bit))
                if bit:
                    black.remove(site)
                else:
                    black.add(site)
    return pose


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("t", type=int)
    parser.add_argument("--spacing", type=int)
    parser.add_argument("--sites", action="store_true")
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    pairs, points, info = summary(args.t, args.spacing)
    print(" ".join(f"{k}={v}" for k, v in info.items()))
    if args.replay:
        require(replay(pairs, points) == Pose(-24 * (args.t + 1), 0, 0))
        print("replay PASS")
    if args.sites:
        for x, y in sorted(points):
            print(x, y, sep=",")


if __name__ == "__main__":
    main()

