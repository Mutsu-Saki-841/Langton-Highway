"""Sharp errors of the joint approximation. Python >=3.10, standard library.

Run from any directory. The default checks the compact menu and replays the
small uniqueness screen in REMAINDER.md. Use --at B R r for an exact query.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import sys
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'advance' / 'joint'), str(ROOT / 'tools')]
from solve import Joint
from placement import trace, blank, defects, query as evaluate_one
from wordruns import histogram

MINIMUM = (199, 227, 333, 522, 1419, 3823)
A = (0x0CA3, 20, -5)
P = (0xB2F3, -92, -75)
ROOTS = {A: (8630, 20, 300655), P: (8605, 92, 320197)}
SIX = (1888, 3079, 3793, 4950, 4952, 6416)
UP, DOWN = Q(1500919, 5), Q(1114952, 7)
DEN = 1260

def coefficients(j):
    # g.inc records N5 through N104 in the positive-branch input table.
    v, g = (next(c.inc for c in j.growth if c.k == k) for k in (1, 10))
    assert all(c.inc == (v if c.k == 1 else g) for c in j.growth)
    assert (len(v), len(g), v[0], g[0]) == (100, 100, 1, 63)
    assert set(v[20:]) == {116} and set(g[40:]) == {2752}
    assert all(0 < 10*d < h for d, h in zip(v, g))
    assert all(g[r-5] > 2*r for r in range(5, 45))
    return dict(enumerate(zip(v, g), 5))

def estimate_scaled(d, B, R, r):
    """Exactly 1260 F, so that all comparisons remain integral."""
    v, g = d[min(104, r)]
    a2 = min(2*B, R)
    b1260 = min(20*B, 63*R)
    p = sum(B >= t for t in MINIMUM)
    return max(630*v*a2 + DEN*min(r, 52*a2),
               g*b1260 + 80*min(63*r, 52*b1260),
               DEN*p*min(r, 52*R))

def upper_case(r):
    return P if 17 <= r <= 3291 else A

def lower_cases(B, R, r):
    """All equality parameters for F-J and the names of the winning rays."""
    k, residue = divmod(B, 63)
    if residue != 11 or k < 432 or R < 20*k+4 or r < 1040*k+182:
        return ()
    h = 6912*k-158072
    n, m = (R-140)//2, (R-141)//2
    y = 149078 + sum(min(r, 104*n+i) for i in SIX)
    s = min(49799+220*m, 43393+116*m+r)
    if max(y, s) > h:
        return ()
    return ('4238/4',) + (('597F',) if y == h else ()) + (('6E3E',) if s == h else ())

def replay(j):
    assert evaluate_one(0x21EF, 0, 0)['N5'] == 0
    # The compact menu retains values, not all placements that tie. At the
    # two critical radii every upper equality needs N5 >= 8605. Check every
    # active anchor of every mask surviving the original per-mask upper bound.
    with gzip.open(ROOT/'data/windows.csv.gz', 'rt', encoding='ascii') as h:
        masks = {int(z['mask'], 16) for z in csv.DictReader(h)
                 if z['group'] == '4x4' and int(z['n5']) >= 8605}
    assert masks == {A[0], P[0]}
    transient, tile = blank()
    sites = set(transient)
    for x, y in tile:
        while min(x, y) >= -92:
            sites.add((x, y))
            x -= 2
            y -= 2
    retained = {(c.m, c.x, c.y): c for c in j.long if (c.m, c.x, c.y) in ROOTS}
    ct, hits = 0, {}
    for mask in sorted(masks):
        shape = [(i % 4, i // 4) for i in range(16) if (mask >> i) & 1]
        anchors = {(x-u, y-v) for x, y in sites for u, v in shape
                   if max(abs(x-u), abs(y-v)) in (20, 92)}
        ct += len(anchors)
        for x, y in sorted(anchors):
            _, e, _, _, w, _ = trace({(x+u, y+v) for u, v in shape})
            if e < 8605:
                continue
            bits = bytes(w)
            f = defects(bits, e, 5)
            if f < 8605:
                continue
            key = (mask, x, y)
            hits[key] = f, max(abs(x), abs(y)), e
            c = retained[key]
            assert (c.f, c.rho, c.base) == hits[key] and c.p == 0
            hist = histogram(bits, [], 0, e)
            assert dict(zip(c.terms[::2], c.terms[1::2])) == {t+19: u for t, u in hist.items()}
            for r in range(5, 20):
                val = defects(bits, e, r)
                assert (f, c.rho, val, mask, x, y) in j.short[r]
    assert hits == ROOTS and ct == 206, (hits, ct)
    print('Direct root screen', ct, 'active anchors, survivors', len(hits))
    return retained

def upper(j, d, records):
    assert all(c.mobile == () or min(c.mobile) >= 672 for c in j.long)
    assert all(c.f >= MINIMUM[c.p-1] for c in j.long if c.p)
    # Below 45 every ordinary score is constant from its root. Filtering by
    # E0 >= 276883 is safe on 20..44 because the verified winner exceeds it.
    for r in range(5, 45):
        candidates = j.short[r] if r < 20 else (
            (c.f, c.rho, c.score(r, 0), c.m, c.x, c.y)
            for c in j.long if c.score(None, 0) >= 276883)
        rows = [(DEN*v-estimate_scaled(d, f, rho, r), (m, x, y))
                for f, rho, v, m, x, y in candidates]
        best = max(rows)[0]
        assert [key for s, key in rows if s == best] == [upper_case(r)]
        assert best > DEN*max(g.raw[r-5] for g in j.growth)
        assert r < 20 or best > DEN*276883
        assert best < DEN*UP
    print('Pointwise upper winners through length 44 verified')
    curves = [c for c in j.long if not c.p and (c.m, c.x, c.y) not in records]
    assert max(DEN*c.base - 2752*min(20*c.f, 63*c.rho) for c in curves) == DEN*293340
    caps = [max(max(c.base, c.score(None, 0)-52*c.p*c.rho)
                for c in j.long if c.p == p) for p in range(1, 7)]
    assert caps == [260822, 172023, 285055, 227850, 171035, 149078]
    assert max(g.e for g in j.growth) == 180588
    assert records[P].terms[:10] == (3920, 1, 2239, 1, 950, 1, 241, 1, 99, 1)
    assert records[A].terms[0] == 103
    maxima = []
    for r in range(45, 4785):
        scores = []
        for key, c in records.items():
            f = estimate_scaled(d, c.f, c.rho, r)
            assert f == 2752*63*c.rho+4*DEN*min(r, 52*c.rho)
            scores.append((DEN*c.score(r, 0)-f, key))
        (v, key), (u, _) = sorted(scores, reverse=True)
        assert key == upper_case(r) and u < v
        assert 293743*DEN <= v <= UP*DEN
        if v == UP*DEN:
            maxima.append(r)
    assert maxima == list(range(100, 243))
    assert v == 293743*DEN and key == A
    print('Long upper caps', caps, 'maximum', UP, 'at 100..242')

def lower(j):
    assert max(220*285, 6*52*148+1, 624) < DOWN
    assert 6912*Q(521, 63) < DOWN
    assert 47118-4*52*143 == 17374
    assert 2752*Q(2531, 63)+4*103 < DOWN
    qmax = Q(2594, 63)
    assert 2752*qmax+4*103 < DOWN == 6912*qmax-125320
    longs = [g for g in j.growth if g.k == 10]
    g4 = next(g for g in longs if g.x == -154)
    assert (g4.raw[0], g4.e, max(g4.mobile)+1, g4.fixed) == (2532, 125320, 6982, ())
    assert 6982 < 1040*Q(2531, 63) and 154 < 20*Q(2531, 63)
    assert min(6912*Q(g.raw[0], 63)-g.e for g in longs if g != g4) == Q(1117665, 7) > DOWN
    assert 1040*Q(11, 63) > 181 and 1040*Q(11, 63) < 182
    assert 125320-6912*41 == -158072
    # At R_min the p=5 and p=6 witness positions are already saturated.
    assert 6897-104*71 < 182 and max(SIX)-104*68 < 182
    assert 88399+520*(10*60-71) > 6912*60-158072
    assert 174156-624*68 == 131724
    assert 672*431 < 289796 < 672*432
    assert 1040*432+182 > 320197-130164
    assert all(t < 52*141 for t in SIX)
    assert 149078 + sum(t-52*141 for t in SIX) == 130164
    y = next(c for c in j.long if c.p == 6)
    assert (y.base, y.mobile, y.rho, y.f) == (149078, SIX, 140, 3823)
    s = [g for g in j.growth if g.k == 1]
    star = next(g for g in s if g.m == 0x6E3E)
    assert (star.raw[0], star.x, star.e, star.mobile) == (976, -141, 49799, (6405,))
    assert all(-g.x >= 141 and g.e < 49799 and g.e-g.mobile[0]-1 < 43393
               for g in s if g != star)
    assert (6912*432-158072-149078) % 6 != 0
    for k in (432, 433, 459, 460, 1000, 10**30):
        assert lower_cases(63*k+11, 20*k+4, 1040*k+182) == ('4238/4',)
    for B, R, r, other, value in ((27857, 8868, 460012, 0x597F, 2897032),
                                  (28991, 43235, 478603, 0x6E3E, 3021448)):
        assert lower_cases(B, R, r) == ('4238/4', f'{other:04X}')
        wins = [v for v in j.possible(B, R, r) if v[0] >= value]
        assert sorted(w[2] for w in wins) == [0x4238, other]
        for v, f, mask, x, y, _ in wins:
            z = evaluate_one(mask, x, y, lengths=[r])
            assert z['N5'] == f <= B and z[f'N{r}'] == v == value
            assert max(abs(x), abs(y)) <= R
    print('Sharp lower loss', DOWN, 'from B=27227, R=8644, r=449462')

def check_query(j, d, B, R, r):
    if B < 0 or R < 0 or r < 5:
        raise ValueError('B,R must be nonnegative and r must be at least five')
    z = j.query(B, R, r)
    f = Q(estimate_scaled(d, B, R, r), DEN)
    diff = z['value']-f
    equality = lower_cases(B, R, r)
    assert -DOWN <= diff <= UP
    assert (diff == UP) == (B >= 8605 and R == 92 and 100 <= r <= 242)
    assert (diff == -DOWN) == bool(equality)
    print(z, 'F', f, 'J-F', diff, 'lower equality', equality)

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--at', nargs=3, type=int, metavar=('B', 'R', 'r'))
    args = parser.parse_args()
    joint = Joint()
    d = coefficients(joint)
    if args.at:
        check_query(joint, d, *args.at)
    else:
        upper(joint, d, replay(joint))
        lower(joint)
        for triple in [(8605, 92, 100), (27227, 8644, 449462)]:
            check_query(joint, d, *triple)
        print('PASS')
