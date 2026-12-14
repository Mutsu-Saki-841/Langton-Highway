"""Box counts for essential one- and two-site seeds.

Python 3.10+. The two leading coefficients are exact for every positive
length r and every target N. A pair's unlisted point contribution is
bounded explicitly, and is exact in several useful regimes. See DENSITY.md.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
import gzip
import json
from pathlib import Path
import sys

from build import shape, fixed_groups, fixed_values

HERE = Path(__file__).resolve().parent
RADIAL = json.loads((HERE / "radii.json").read_text(encoding="ascii"))
GATES = (HERE / "profiles.txt.gz")
CORNER = (-109, -90, -85, 93)
RAY3 = (7, 19, -107, -88)
RAY5 = (-77, -55, -56, -69)
POINT2 = (-36, -11, -2, -58)
POINT1 = (7, 7, 0, 0)
RAY1 = (-77, -58, 0, 0)
P = 104


def ceildiv(n, d):
    return -((-n) // d)


def unconditional(m, radius):
    assert m in (0, 1, 2) and radius >= 0
    if m == 0:
        return 1
    if m == 1:
        return 11 * radius + 1200 if radius >= 29 else RADIAL["single"][radius]
    if radius < 92:
        return RADIAL["pair"][radius]
    b, c = (44969, 741523) if radius % 2 else (44947, 740054)
    return (132 * radius ** 2 + b * radius + c) // 2


def restrict(lo, hi, a, c):
    """Intersect an interval of integers with a*x >= c."""
    if a > 0:
        lo = max(lo, ceildiv(c, a))
    elif a < 0:
        hi = min(hi, c // a)
    elif c > 0:
        hi = lo - 1
    return lo, hi


def lattice(lines, A, B, d):
    """x in [0,A], y in [0,B-d*x], and all a*x+b*y>=c in lines.

    Each lower line for y owns an integer interval of x. Break ties on
    rational values before taking ceilings. Sum by residues modulo b.
    """
    left, right = 0, A
    lower = [(0, 1, 0)]
    for a, b, c in lines:
        left, right = restrict(left, right, a - b * d, c - b * B)
        if b:
            lower.append((a, b, c))
    left, right = restrict(left, right, -d, -B)
    if left > right:
        return 0
    ans = taken = 0
    for j, (a, b, c) in enumerate(lower):
        lo, hi = left, right
        for k, (u, v, w) in enumerate(lower):
            if j != k:
                # (c-a*x)/b >= (w-u*x)/v, strict when k precedes j
                lo, hi = restrict(lo, hi, b * u - v * a, b * w - v * c + int(k < j))
        if lo > hi:
            continue
        taken += hi - lo + 1
        for x in range(lo, min(hi + 1, lo + b)):
            n = (hi - x) // b + 1
            y = ceildiv(c - a * x, b)
            ans += n * (1 + B - d * x - y) + (a - b * d) * (n * (n - 1) // 2)
    assert taken == right - left + 1 and ans >= 0
    return ans


@dataclass(slots=True)
class Region:
    kind: int
    s: int
    t: int
    X: int = 0
    Y: int = 0
    lines: tuple = ()
    holes: int = 0

    def at(self, radius):
        if radius < max(self.s, self.t):
            return 0
        if not self.kind:
            return 1
        A, B = (radius - self.s) // 2, (radius - self.t) // 2
        if self.kind == 1:
            return max(0, B - self.X + 1)
        return lattice(self.lines, A, B, int(self.kind == 2))

    def coefficients(self, parity):
        """Return a,b,c for eventual (a*R^2+b*R+c)/8 at this parity."""
        if self.kind == 0:
            return 0, 0, 8
        t = self.t + ((parity - self.t) & 1)
        if self.kind == 1:
            return 0, 4, 8 - 8 * self.X - 4 * t
        alpha = self.s + ((parity - self.s) & 1) + 2 * self.X
        beta = t + 2 * self.Y
        if self.kind == 3:
            return (2, 2 * (4 - alpha - beta),
                    2 * (2 - alpha) * (2 - beta) - 8 * self.holes)
        beta += 2 * self.X
        gamma = max(alpha, beta)
        return 1, 6 - 2 * beta, (2 - gamma) * (4 - 2 * beta + gamma) - 8 * self.holes


class Profile:
    __slots__ = ("m", "z", "gates", "e", "short", "grow", "fixed", "shape", "slope", "base")

    def __init__(self, fields):
        self.m = fields[0]
        self.z = tuple(fields[1:5])
        self.gates = tuple(fields[5:11])
        self.e = fields[11]
        self.short = (0,) * 5 + tuple(fields[12:27])
        self.shape = shape(self.z[:2], self.z[2:], fields[6], fields[9])
        groups = []
        i = 27
        for _ in range(3):
            n = fields[i]
            groups.append(tuple(fields[i + 1:i + n + 1]))
            i += n + 1
        self.grow = tuple(groups)
        self.slope = sum(map(len, groups))
        self.base = self.e - sum(v + 1 for group in groups for v in group)
        assert len(fields) % 2 == i % 2
        self.fixed = tuple(zip(fields[i::2], fields[i + 1::2]))

    @property
    def dim(self):
        return min(2, self.shape[0])

    def peak(self, r):
        if r < 20:
            return self.short[r]
        v = self.base + self.slope * r
        for length, count in reversed(self.fixed):
            if length < r:
                break
            v -= (length - r + 1) * count
        return v

    def value(self, r, i=0, j=0):
        cap = self.peak(r)
        loss = sum(max(0, r - 1 - length - P * amount)
                   for group, amount in zip(self.grow, (i, j, i + j))
                   for length in group)
        return cap - loss

    def region(self, r, N):
        """The whole qualifying subfamily, in the box coordinates of build.shape."""
        missing = self.peak(r) - N
        if missing < 0:
            return None
        if r < 20 or not self.dim:
            return Region(*self.shape)
        caps = [sorted(max(0, r - 1 - l) for l in g) for g in self.grow]
        if self.dim == 1:
            # x is the ray parameter. All-variable subsets reduce to the
            # k largest caps for each k.
            x = total = 0
            for k, cap in enumerate(reversed(caps[0]), 1):
                total += cap
                x = max(x, ceildiv(total - missing, P * k))
            return Region(*self.shape, X=x)
        if self.gates[1] == 1 and self.gates[4] == 3:
            caps[0], caps[1] = caps[1], caps[0]
        # x is the common shift on triangles. In a rectangle it moves p.
        req = {(0, 0): 0}
        for (a, b), group in zip(((1, 0), (0, 1), (1, 1)), caps):
            for cap in group:
                for (s, t), C in tuple(req.items()):
                    u = (s + a, t + b)
                    req[u] = max(req.get(u, 0), C + cap)
        lines = tuple((a, b, ceildiv(C - missing, P))
                      for (a, b), C in req.items() if C > missing)
        X = max((ceildiv(c, a) for a, b, c in lines if not b), default=0)
        Y = max((ceildiv(c, b) for a, b, c in lines if not a), default=0)
        t = ceildiv(max(c for group in caps for c in group), P)
        assert 0 <= X <= t and 0 <= Y <= t
        holes = (t - X) * (t - Y) - lattice(lines, t - 1, t - 1, 0)
        assert holes >= 0
        return Region(*self.shape, X, Y, lines, holes)


def profiles():
    with gzip.open(GATES, "rb") as source:
        for line in source:
            yield Profile(list(map(int, line.split())))


@cache
def polys():
    return {tuple(v[1:5]): Profile(v) for v in json.loads(
        (HERE / "leaders.json").read_text(encoding="ascii"))}


def barriers(r):
    table = polys()
    return dict(point1=table[POINT1].peak(r), ray1=table[RAY1].peak(r),
                point2=table[POINT2].peak(r),
                ray2=table[RAY3 if r <= 94046 else RAY5].peak(r),
                corner2=table[CORNER].peak(r))


@cache
def entry_upper(N):
    q = 0
    with (HERE.parent / "pair" / "census.txt").open(encoding="ascii") as f:
        for z in f:
            if z.startswith("G 2 "):
                _, _, e, a, b, c = z.split()
                if a == b == "0" and int(e) >= N:
                    q += int(c)
    return q


def point_bounds(r, N, pmax, radius):
    """The unenumerated static pairs, with exact cases."""
    all_points = RADIAL["fixed"][min(radius, RADIAL["tail"])]
    if N == 0:
        return all_points, all_points
    if pmax < N:
        return 0, 0
    up = entry_upper(N)
    lo_count = hi_count = enough = 0
    for (m, rho), group in fixed_groups().items():
        if m != 2 or rho > radius:
            continue
        n, _, total, eq = fixed_values(group, r)
        lo_count += max(0, ceildiv(total - n * (N - 1), pmax - N + 1))
        hi_count += min(n, total // N)
        enough += n if r >= N + 20 else eq
    ans = max(lo_count, enough - (2274567 - up))
    if radius >= 58:
        ans = max(ans, 1)  # the listed stationary maximizing point
    assert ans <= min(hi_count, up)
    return ans, min(hi_count, up)


def poly_value(coeff, R):
    a, b, c = coeff
    y = a * R * R + b * R + c
    assert not y % 8
    return y // 8


def evaluate(r, N, radius):
    if r < 1 or N < 0 or radius < 0:
        raise ValueError("require r>=1, N>=0 and radius>=0")
    peaks = barriers(r)
    counts = [0, 0, 0]
    seen = Counter()
    poly = [[[0, 0, 0] for _ in range(2)] for _ in range(3)]
    for z in profiles():
        if z.m == 2 and not z.dim:
            continue
        reg = z.region(r, N)
        if reg is None:
            continue
        seen[z.m, z.dim] += 1
        counts[z.m] += reg.at(radius)
        for parity in range(2):
            for j, val in enumerate(reg.coefficients(parity)):
                poly[z.m][parity][j] += val
    exists = N <= peaks["point2"]
    dim = 2 if seen[2, 2] else 1 if seen[2, 1] else 0 if exists else -1
    assert bool(seen[2, 2]) == (N <= peaks["corner2"])
    assert bool(seen[2, 1]) == (N <= peaks["ray2"])
    point = point_bounds(r, N, peaks["point2"], radius)
    cap = RADIAL["tail"] + 4 * ceildiv(r, P)
    constant = point_bounds(r, N, peaks["point2"], cap)
    if radius >= cap:
        for m in (0, 1, 2):
            assert poly_value(poly[m][radius % 2], radius) == counts[m]
    if N == 0:
        assert counts[0] == 1 and counts[1] == unconditional(1, radius)
        assert counts[2] + point[0] == unconditional(2, radius)
    return dict(r=r, N=N, radius=radius, peaks=peaks,
                all_essential=[unconditional(m, radius) for m in range(3)],
                qualifying_empty=counts[0], qualifying_single=counts[1],
                qualifying_active_pair=counts[2],
                qualifying_total_pair_bounds=[counts[2] + i for i in point],
                pair_dimension=dim, pair_limit_fraction=str(Fraction(poly[2][0][0], 528)),
                single_limit_fraction=str(Fraction(poly[1][0][1], 88)),
                valid_from=cap, single_numerators_over_8=poly[1],
                active_pair_numerators_over_8=poly[2],
                add_unscaled_point_count_bounds=constant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("r", type=int)
    parser.add_argument("N", type=int)
    parser.add_argument("radius", type=int)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.r, args.N, args.radius), indent=2))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    main()
