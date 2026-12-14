"""Exact finite-box means and saturation frequencies for essential seeds."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
import json
import sys

from build import move, sizes, fixed_groups, fixed_values
from density import HERE, P, profiles, unconditional


def moments(parts, threshold=None):
    """Number of pairs and sum of the linear form over its support."""
    count = total = 0
    for lo, hi, a, b in parts:
        if threshold is not None:
            hi = min(hi, threshold)
        if lo > hi:
            continue
        n = hi - lo + 1
        s = n * (lo + hi) // 2
        sq = (hi * (hi + 1) * (2 * hi + 1) - (lo - 1) * lo * (2 * lo - 1)) // 6
        count += n * a + s * b
        total += s * a + sq * b
    return count, total


def triangle(t):
    return (t + 1) * (t + 2) // 2 if t >= 0 else 0


def rectangle(X, Y, S):
    """Points in 0<=x<=X, 0<=y<=Y, x+y<=S."""
    if min(X, Y, S) < 0:
        return 0
    return (triangle(S) - triangle(S - X - 1) - triangle(S - Y - 1)
            + triangle(S - X - Y - 2))


@dataclass
class Stats:
    count: int = 0
    entry: int = 0
    score: int = 0
    equal: int = 0
    longest: int = -1
    witness: tuple = ()

    def add(self, other):
        self.count += other.count
        self.entry += other.entry
        self.score += other.score
        self.equal += other.equal
        self.offer(other.longest, other.witness)

    def offer(self, length, seed):
        if length > self.longest:
            self.longest, self.witness = length, tuple(seed)

    def data(self):
        if not self.count:
            return {"count": 0}
        assert self.longest >= 20
        return dict(count=self.count, sum_E=self.entry, sum_N=self.score,
                    mean_E=str(Fraction(self.entry, self.count)),
                    mean_N=str(Fraction(self.score, self.count)),
                    count_N_equals_E=self.equal,
                    fraction_N_equals_E=str(Fraction(self.equal, self.count)),
                    saturation_window=self.longest + 1,
                    last_witness=self.witness)


def static(group, r):
    row = group[0]
    return Stats(*fixed_values(group, r), row[32], tuple(row[33:37]))


def contribution(z, r, R):
    kind, s, t = z.shape
    count = sizes(z.shape, R)
    if not count:
        return Stats()
    static_max = z.fixed[-1][0] if z.fixed else 0
    if not kind:
        value = z.peak(r)
        return Stats(1, z.e, value, int(value == z.e), static_max, z.z)
    A, B = (R - s) // 2, (R - t) // 2
    M = min(A, B)
    swap = z.gates[1] == 1 and z.gates[4] == 3
    L, J, C = z.grow
    if swap:
        L, J = J, L
    if kind == 1:
        forms = (((0, B, 1, 0),), (), ())
        X, Y, S = B, 0, B
    elif kind == 3:
        assert not C
        forms = (((0, A, B + 1, 0),), ((0, B, A + 1, 0),), ())
        X, Y, S = A, B, A + B
    else:
        forms = (((0, M, B + 1, -1),),
                 ((0, B - M, M + 1, 0), (B - M + 1, B, B + 1, -1)),
                 ((0, M, 1, 1), (M + 1, B, M + 1, 0)))
        X, Y, S = M, B, B
    domain = [(X, 0), (0, Y), (M, B - M)]
    out = Stats(count, z.e * count, z.peak(r) * count, 0, static_max, z.z)
    peaks = [X, Y, S]
    for i, (g, parts) in enumerate(zip((L, J, C), forms)):
        if not g:
            continue
        n, steps = moments(parts)
        assert n == count
        out.entry += P * steps * len(g)
        for length in g:
            cap = r - 1 - length
            peaks[i] = min(peaks[i], cap // P)
            if cap > 0:
                k, q = moments(parts, cap // P)
                out.score -= cap * k - P * q
        length = max(g) + P * (X, Y, S)[i]
        if length > out.longest:
            a, ma, _, b, mb, _ = z.gates
            j, k = domain[i]
            if swap:
                j, k = k, j
            p, q = move(move((z.z[:2], z.z[2:]), a, ma, j), b, mb, k)
            assert max(map(abs, p + q)) <= R
            out.offer(length, p + q)
    if static_max < r:
        out.equal = rectangle(*peaks)
    assert 0 <= out.equal <= out.count and 0 <= out.score <= out.entry
    return out


def fixed_limit(m, r):
    """Exact limit of the mean at a fixed length as R tends to infinity."""
    data = json.loads((HERE / "limits.json").read_text(encoding="ascii"))
    i, a, hist = data["weights"][m - 1]
    assert i == m
    score = (a[r] if r < 20 else
             a[20] + a[21]*r - sum(n * max(0, length+1-r) for length, n in hist))
    return Fraction(score, a[0])


def saturation(m, R):
    """First length forcing N_r=E throughout the essential radius-R box."""
    if m == 0:
        return 72
    data = json.loads((HERE / "limits.json").read_text(encoding="ascii"))
    early = data["early_saturation"][m-1]
    if R < len(early):
        return early[R] or None
    return 52 * R + (-742 if m==1 else 384) + 52 * (R % 2)


def leading(m, r, R):
    if not R or m == 0:
        return None
    a = min(r, 52 * R)
    b = Fraction(a, 52 * R)
    score = fixed_limit(m, a)
    if m == 1:
        score -= 52 * R * Fraction(23, 22) * b*b/2
        eq = b
    else:
        score -= Fraction(52 * R, 528) * (1026*b**2 - Fraction(929, 3)*b**3)
        cut = 2*b**2 if 2*b <= 1 else 1 - 2*(1-b)**2
        eq = (454*cut + 74*b**2) / 528
    return {"fixed_r_limit_mean": str(fixed_limit(m, r)),
            "uniform_mean_N_main_term": str(score), "fraction_N_equals_E_main_term": str(eq)}


def collect(r, R, singles=None):
    if r < 1 or R < 0:
        raise ValueError("require r>=1 and radius>=0")
    output = [Stats() for _ in range(3)]
    for (m, rho), row in fixed_groups().items():
        if rho <= R:
            output[m].add(static(row, r))
    for p in profiles():
        if singles is not None and p.m == 1:
            singles[p.z[:2]] = p
        if not p.m or p.dim:
            output[p.m].add(contribution(p, r, R))
    for m, s in enumerate(output):
        assert s.count == unconditional(m, R)
        assert s.count == 0 or (s.equal == s.count) == (r > s.longest)
        assert (s.longest + 1 if s.count else None) == saturation(m, R)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("r", type=int)
    parser.add_argument("radius", type=int)
    args = parser.parse_args()
    r, R = args.r, args.radius
    out = {"r": r, "radius": R}
    for m, s in enumerate(collect(r, R)):
        out[f"mass_{m}"] = s.data()
        if m and R:
            out[f"mass_{m}"].update(leading(m, r, R))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    main()
