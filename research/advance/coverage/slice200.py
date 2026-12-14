"""A parity effect in the joint optimum at five-letter budget 200.

Read the published menu and positive-ray table only. The arithmetic
depends on the correctness of those inputs. See PARITY.md for the proof.
"""
from __future__ import annotations
import argparse
import csv
import gzip
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "joint" / "data"
BASE = 12414


@dataclass(frozen=True)
class Row:
    f: int
    m: int
    x: int
    y: int
    a: int
    mobile: tuple[int, ...]
    # Each pair is (length plus one, multiplicity), in increasing order.
    fixed: tuple[tuple[int, int], ...]

    @property
    def radius(self):
        return max(abs(self.x), abs(self.y))

    def score(self, r, R):
        assert self.radius <= R
        n = (R-self.radius)//2
        return (self.a + len(self.mobile)*r
                - sum(max(0, r-t-104*n) for t in self.mobile)
                - sum(max(0, t-r)*q for t, q in self.fixed))

    def upper(self, parity):
        """Pair (a,h) giving min(a+r,h+52R) as an upper bound."""
        u = self.radius + (parity-self.radius) % 2
        if self.mobile:
            return self.a, self.a+self.mobile[0]-52*u
        return self.a-self.fixed[-1][0], self.a-52*u


def rows():
    with (DATA / "positive.csv").open(encoding="ascii", newline="") as file:
        data = (list(map(int, row)) for row in csv.reader(file))
        rates = {k: inc[0] for k, *inc in (next(data), next(data))}
        assert rates == {1: 1, 10: 63}
        costs = []
        for m, x, y, k, e, delay, p, *tail in data:
            f = tail[1+p+tail[p]:]
            assert k in rates and len(f) == 100
            costs.append(f[0])
        assert len(costs) == 27 and min(costs) == 285
    short = {r: [] for r in range(5, 20)}
    with gzip.open(DATA / "menu.csv.gz", "rt", encoding="ascii", newline="") as file:
        for kind, *fields in csv.reader(file):
            if int(fields[0]) > 200:
                continue
            if kind == "S":
                f, r, w, m, x, y = map(int, fields)
                short[r].append((w, max(abs(x),abs(y))))
                continue
            assert kind == "C"
            f, m, x, y, a, p, *tail = map(int, fields)
            fixed = tuple((L+1, n) for L, n in zip(tail[p::2], tail[p+1::2]))
            assert len(tail) == p+2*len(fixed) and fixed and 0 <= p <= 1
            assert tuple(sorted(fixed)) == fixed and all(t >= 21 and n > 0 for t,n in fixed)
            yield Row(f, m, x, y, a, tuple(tail[:p]), fixed)
    for r, points in short.items():
        assert max(w for w, rho in points) == max(w for w, rho in points if rho<=25)


def maximal(rows, parity):
    rays = {c.upper(parity): c for c in rows if c.mobile}
    return {(a, h): c for (a, h), c in rays.items()
            if not any(u >= a and v >= h and (u, v) != (a, h) for u, v in rays)}


def main():
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    curves = list(rows())
    assert Counter(len(c.mobile) for c in curves) == {0: 1336, 1: 25}
    seeds = {(c.m, c.x, c.y): c for c in curves}
    assert len(seeds) == len(curves)
    base = seeds[0xF055, 25, -10]
    examples = [(base, 0)]
    assert (base.f, base.a, base.fixed[-1]) == (200, BASE, (100, 1))
    assert not base.mobile
    assert max(c.score(100, 24) for c in curves if c.radius <= 24) == 12392
    assert max(c.score(99, 25) for c in curves if c.radius <= 25) == 12413
    # At smaller windows and R>=25, every at-most-200 long-row
    # maximum for 20..99 is already attainable at R=25.
    for r in range(20, 100):
        top = max(c.a+len(c.mobile)*r-sum(max(0,t-r)*q for t,q in c.fixed)
                  for c in curves)
        assert top == max(c.score(r, 25) for c in curves if c.radius <= 25)
    for parity in (0, 1):
        pairs = maximal(curves, parity)
        assert len(pairs) == 5 and max(a for a,h in pairs) == 10549
        for c in curves:
            if not c.mobile and c.a <= BASE:
                continue
            a, h = c.upper(parity)
            assert any(u >= a and v >= h for u, v in pairs)
        early = 0
        print("Parity", parity)
        for (a, h), c in sorted(pairs.items(), reverse=True):
            examples.append((c, 0))
            # When a term improves BASE, r >= BASE+1-a. Thus all
            # the shorter fixed matches in the witness have vanished.
            assert c.f == 200 and c.fixed[-1][0] <= BASE+1-a
            assert c.x < 0 and c.y < 0 and len(c.mobile) == 1
            print(f"  {a:5} {h:4}   0x{c.m:04X}  ({c.x}, {c.y})")
            for R in range(25, c.radius):
                if R % 2 != parity or 52*R+h <= BASE:
                    continue
                n = (R-c.radius)//2
                d = seeds[c.m, c.x-2*n, c.y-2*n]
                examples.append((d, 0))
                assert d.radius <= R and not d.mobile and d.f == 200
                assert d.a == 52*R+h and d.fixed[-1] == (d.a-a, 1)
                assert all(t <= BASE+1-a for t,q in d.fixed[:-1])
                early += 1
            # Every pair has a strictly exposed sample at r=52R+h-a.
            R = 200+parity
            examples.append((c, (R-c.radius)//2))
            r = 52*R+h-a
            assert c.score(r, R) == 52*R+h > BASE
            assert all(min(r+u, 52*R+v) < 52*R+h for u,v in pairs if (u,v)!=(a,h))
        assert early == 214
        print("  Earlier endpoint checks", early)
        score, winner = max((min(a-960, h), c.m) for (a,h), c in pairs.items())
        assert (score, winner) == ((9522, 0x54DA), (9493, 0x0172))[parity]
        c = next(c for c in pairs.values() if c.m == winner)
        assert c.radius % 2 == parity and c.x == -c.radius and c.y-c.x == (22,26)[parity]
        assert max(h for a,h in pairs) == (9672, 9724)[parity]

    # A smaller-radius rival that loses only on one parity.
    u, z = seeds[0x54DA, -142, -120], seeds[0x0172, -143, -117]
    examples.append((u, 1))
    def static(c, r):
        return c.a+r-sum(max(0, t-r)*q for t,q in c.fixed)
    knots = {20, *(t for c in (u,z) for t,q in c.fixed)}
    assert min(static(u,r)-static(z,r) for r in knots) == 39
    assert u.mobile == (6391,) and z.mobile == (6476,)
    assert [(u.score(6476,R), z.score(6476,R)) for R in (143,144)] == [
        (16906,16929), (16991,16929)]
    assert max(c.score(1900,55) for c in curves if c.radius <= 55) == 12414
    assert 52*55+9493 == 12353 and min(52*56+9522, 52*57+9493) > BASE
    if args.replay:
        from replay200 import replay
        replay(examples)
    print("PASS. Five pairs per parity for R>=25 and r>=100. Alternation from R=56.")


if __name__ == "__main__":
    main()

