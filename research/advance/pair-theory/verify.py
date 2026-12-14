"""Strict separation checks and geometry tests for DENSITY.md."""
from collections import Counter
from fractions import Fraction
import gzip
import json
from random import Random

from build import move
from density import (GATES, HERE, RADIAL, CORNER, RAY1, RAY3, RAY5, POINT1, POINT2,
                     Profile, barriers, ceildiv, lattice, polys, unconditional)


def check_radial():
    for m, name, bad in ((1, "single", 28), (2, "pair", 91)):
        data = RADIAL[name]
        assert all(y == unconditional(m, r) for r, y in enumerate(data))
        raw = RADIAL["raw_radius"] if m == 2 else RADIAL["single_radius"]
        assert len(data) >= raw + 6
        # At and above raw, all uncompressed shape formulas have become
        # polynomials of degree <=2 on each parity.
        if m == 1:
            assert data[bad] != 11 * bad + 1200
        else:
            assert 2 * data[bad] != 132 * bad ** 2 + 44969 * bad + 741523
        print(name, "previous radius", bad, "actual", data[bad])
    assert RADIAL["fixed"][-1] == 2274567


def check_lattice():
    rng = Random(20261213)
    for _ in range(3000):
        constraints = []
        for _ in range(rng.randrange(12)):
            a, b = rng.randrange(6), rng.randrange(6)
            if a + b:
                constraints.append((a, b, rng.randrange(-2, 60)))
        A = rng.randrange(-2, 20)
        B = rng.randrange(-2, 20)
        d = rng.randrange(2)
        exact = sum(all(a * x + b * y >= c for a, b, c in constraints)
                    for x in range(A + 1) for y in range(B - d * x + 1))
        assert lattice(constraints, A, B, d) == exact
    print("integer half-plane counts checked", 3000)


def check_region(z):
    """Small physical displacement grid, plus arithmetic on a huge window."""
    p, q = z.z[:2], z.z[2:]
    a, mask, _, b, other, _ = z.gates
    cap = max(z.shape[1:])
    R = cap + 4
    delta = max(length for group in z.grow for length in group)
    r = delta + 318
    values = []
    limit = (R - min(z.shape[1:])) // 2 + 1
    if not z.dim:
        return
    for i in range(limit):
        pair = move((p, q), a, mask, i)
        if max(map(abs, pair[0] + pair[1])) > R:
            break
        for j in range(limit if other else 1):
            pp, qq = move(pair, b, other, j)
            if max(map(abs, pp + qq)) > R:
                break
            values.append(z.value(r, i, j))
    assert values
    for N in (min(values), max(values), max(values) + 1, (min(values) + max(values)) // 2):
        ans = z.region(r, N)
        assert (ans.at(R) if ans else 0) == sum(v >= N for v in values)
    huge = 10**60 + 12
    for N in (z.peak(huge), z.peak(huge) - huge // 2):
        reg = z.region(huge, N)
        for R in (10**61, 10**61 + 1):
            a, b, c = reg.coefficients(R % 2)
            assert a * R * R + b * R + c == 8 * reg.at(R)


def main():
    check_radial()
    check_lattice()
    expected = {tuple(v[1:5]): v for v in json.loads((HERE / "leaders.json").read_text())}
    leaders = polys()
    # Each nonchosen profile is compared strictly to the chosen one.
    # For r>=20 even the affine upper bound on the rival suffices.
    groups = {POINT1: "single fixed", RAY1: "single ray", RAY3: "pair rays early",
              RAY5: "pair rays late", CORNER: "pair corners"}
    ranges = {k: (20, None) for k in groups}
    ranges[RAY3] = (20, 94046)
    ranges[RAY5] = (94047, None)
    gaps = {k: [None, None, None] for k in groups}
    peers, cases, waves = Counter(), Counter(), Counter()
    found, tested = set(), set()
    maxs, witness, multiplicity = {}, {}, {}
    single = [0] * 88
    longest_static = Counter()
    for raw in gzip.open(GATES, "rb"):
        row = list(map(int, raw.split()))
        z = Profile(row)
        if z.z in expected:
            assert expected[z.z] == row and z.z not in found
            found.add(z.z)
        if z.m == 0:
            assert all(z.peak(r) < leaders[POINT1].peak(r) for r in range(5, 100))
            assert z.e < leaders[POINT1].e
        if z.m < 2:
            for R in range(max(z.shape[1:]), len(single)):
                top = max(l for l, _ in z.fixed)
                if z.dim:
                    top = max(top, max(z.grow[0]) + 104 * ((R - z.shape[2]) // 2))
                single[R] = max(single[R], top + 1)
        if z.m == 0 or (z.m == 2 and not z.dim):
            continue
        group = ((POINT1,) if z.m == 1 and not z.dim else
                 (RAY1,) if z.m == 1 else
                 (CORNER,) if z.dim == 2 else (RAY3, RAY5))
        for key in group:
            if z.z == key:
                continue
            other = leaders[key]
            start, end = ranges[key]
            a = min(other.peak(r) - z.peak(r) for r in range(5, 20)) if start == 20 else None
            b = other.peak(start) - z.base - z.slope * start
            c = (other.peak(end) - z.base - z.slope * end
                 if end is not None else other.slope - z.slope)
            assert (a is None or a > 0) and b > 0 and c >= int(end is not None)
            for i, v in enumerate((a, b, c)):
                if v is not None:
                    old = gaps[key][i]
                    gaps[key][i] = v if old is None else min(old, v)
            peers[key] += 1
        if not z.dim:
            continue
        if z.dim == 2:
            typ = "rectangle" if z.shape[0] == 3 else "triangle"
            cases[typ, *map(len, z.grow)] += 1
            waves[z.slope] += 2 if typ == "rectangle" else 1
        key = (z.m, z.gates[1], z.gates[4], *map(len, z.grow))
        if key not in tested or z.dim == 2:
            check_region(z)
            tested.add(key)
        s, t = z.shape[1:]
        A, B, C = z.grow
        if z.gates[1] == 1 and z.gates[4] == 3:
            A, B = B, A
        if z.dim == 1:
            parts = ((A, t),)
        elif z.shape[0] == 2:
            parts = ((A, max(s, t)), (B, t), (C, t))
        else:
            assert not C
            parts = ((A, s), (B, t))
        longest_static[z.m] = max(longest_static[z.m], max((l for l, _ in z.fixed), default=0))
        for group, offset in parts:
            if not group:
                continue
            for parity in (0, 1):
                key = z.m, parity
                val = max(group) + 1 - 52 * (offset + ((parity - offset) & 1))
                if key not in maxs or val > maxs[key]:
                    maxs[key], witness[key], multiplicity[key] = val, z.z, 0
                if val == maxs[key]:
                    multiplicity[key] += 1
    assert set(expected) == found and len(expected) == 6
    for k in groups:
        print(groups[k], "rivals", peers[k], "strict short/start, end or slope gap", *gaps[k])
    assert [peers[k] for k in groups] == [2035, 21, 82674, 82674, 505]
    for r in range(5, 975):
        b = barriers(r)
        assert b["corner2"] < b["ray2"] < b["point2"]
        assert b["ray1"] < b["point1"]
    params = {POINT1: (0,106258,99), RAY1: (2,69010,101), POINT2: (0,267793,975),
              RAY3: (3,250574,655), RAY5: (5,62481,582), CORNER: (4,142944,101)}
    for key, z in leaders.items():
        assert (z.slope, z.base, z.fixed[-1][0]+1) == params[key]
    for r in (18623, 18624, 18625, 5739, 5740, 94046, 94047):
        print("thresholds", r, barriers(r))
    print("classes", sorted(cases.items()))
    print("slope weights", sorted(waves.items()))
    assert waves == {2:464, 3:61, 4:3}
    T = sum((a+b)*n for (k,a,b,c), n in cases.items() if k == "triangle")
    U = sum(c*n for (k,a,b,c), n in cases.items() if k == "triangle")
    V = 2 * sum((a+b)*n for (k,a,b,c), n in cases.items() if k == "rectangle")
    assert (T, U, V) == (959, 30, 134)
    print("moment weights", T, U, V, "saturated coefficient",
          Fraction(52 * (2*T + 4*U + 3*V), 6*528))
    print("saturation affine offsets", maxs, "max static lengths", sorted(longest_static.items()))
    assert maxs == {(1,0):-742, (1,1):-690, (2,0):384, (2,1):436}
    for key in maxs:
        assert multiplicity[key] == 1
        assert witness[key] == ((-75,-57,0,0) if key[0] == 1 else (-12,3,-69,-50))
    for R, s in enumerate(single):
        assert s == (72 if R == 0 else 103 if R <= 3 else 374 if R <= 9 else
                     506 if R <= 22 else 52 * R - 742 + 52 * (R % 2))
    print("PASS")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    main()
