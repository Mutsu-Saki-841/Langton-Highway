"""Exact sharp lower loss for each length, including a maximizing (B,R).

The compact-table proof is documented in LOWER.md. Run without options
to verify the finite inequalities, or supply --at r for an exact query.
"""
from __future__ import annotations
import argparse
from fractions import Fraction as Q
from itertools import accumulate
from check_remainder import (Joint, MINIMUM, SIX, DEN, DOWN, coefficients,
                             estimate_scaled)

def ceildiv(x, y):
    return -((-x)//y)

def shifts(d):
    return tuple(t-7280+104*(d//2) for t in SIX)

def clean(r):
    """The two-term formula when the six-cycle ray meets its plateau."""
    m = (307150+6*r)//6912
    return max((Q(2752*(63*k+11), 63)+4*r-max(6912*k-158072, 149078+6*r), k)
               for k in (m, m+1))

def candidates(r):
    """Yield (1260 * gap, B, R) for at most 24 long-family comparisons."""
    m = (307150+6*r)//6912
    for d in (*range(-15, 4, 2), 4):
        e = 63*d if d < 4 else 220   # 1260 times the fractional shift in b
        ds = shifts(d)
        a = (DEN*r-1040*e)//(1040*DEN)
        corners = {a, a+1}
        if d == 4:
            corners.update((max(162, m), max(162, m+1)))
        for k in sorted(corners):
            if k < 162:
                continue
            y = 149078 + sum(min(r, 1040*k+t) for t in ds)
            ell = 2752*(DEN*k+e) + 80*min(63*r, 52*(DEN*k+e))
            yield ell-DEN*max(y, 6912*k-158072), 63*k+ceildiv(e, 20), 20*k+d

def baseline(r):
    return max(14489, 10903+min(r, 20592))

def best(j, d, r):
    """Return the exact maximum of F-J at length r and one pair attaining it."""
    if r < 5:
        raise ValueError('length must be at least five')
    if r == 5:
        return Q(35), 12653, 4017
    if r < 104:
        x = next(g for g in j.growth if g.m == 0x453A)
        return Q(r+285*d[r][0]-x.raw[r-5]), 10000, 20000
    if r >= 449462:
        return DOWN, 27227, 8644
    v, B, R = max(candidates(r))
    if v > DEN*baseline(r):
        return Q(v, DEN), B, R
    return (Q(14489), 10000, 20000) if r <= 3586 else (Q(baseline(r)), 198, 396)

def query(j, d, r):
    loss, b, rho = best(j, d, r)
    z = j.query(b, rho, r)
    assert DEN*(z['value']+loss) == estimate_scaled(d, b, rho, r)
    print('r', r, 'D_minus', loss, 'at', b, rho, 'J', z['value'],
          'witness', z['mask'], z['x'], z['y'])

def short_windows(j, d):
    # S, L are bounded by relaxing a,b upwards to u, u/63, respectively.
    # For each table root, determine the first rounded budget at which it
    # is guaranteed available, even at the smallest possible radius.
    roots = [c for c in j.long if c.f <= 2531]
    g4 = next(g for g in j.growth if g.k == 10 and g.x == -154)
    longs = [g for g in j.growth if g.k == 10]
    assert max(g.raw[0] for g in longs) == 3992
    assert all(20*(g.raw[0]-1) > 63*(-g.x) for g in longs)
    for r in range(5, 104):
        target = best(j, d, r)[0]
        assert target.denominator == 1 and target >= 6*r
        v, g = d[r]
        sv = [0]*225
        lv = [0]*(4055 if r == 5 else 2532)
        pool = j.short[r] if r < 20 else (
            (c.f, c.rho, c.score(r, 0), c.m, c.x, c.y) for c in roots)
        for f, rho, y, *_ in pool:
            i = max(f, (rho+2)//2)
            h = max(f, 1+ceildiv(63*(rho-1), 20))
            if i < len(sv):
                sv[i] = max(sv[i], y)
            if h < len(lv):
                lv[h] = max(lv[h], y)
        assert max(v*i+r-t for i, t in enumerate(accumulate(sv, max))) <= target
        assert max(g*h+63*(4*r-t) for h, t in enumerate(accumulate(lv, max))) <= 63*target
        if r > 5:
            assert g*2594+63*(4*r-g4.raw[r-5]) < 63*target
    assert max((u+20-max(z.raw[0]+63*z.end(u, None) for z in longs), u % 63)
               for u in range(3992, 4055)) == (35, 53)
    print('All lower tests at lengths 5..103 passed')

# Each tuple gives a last rounded budget and a common lower witness.
# The previous row determines the first budget in the interval.
COVER = (
    (202, 0x0923, 5, 11, 0), (260, 0x1347, -64, -48, 0),
    (332, 0x5BEA, -83, -68, 0), (436, 0xB14E, -106, -88, 0),
    (541, 0x0C6D, -138, -120, 0), (712, 0xC574, -140, -122, 13),
    (914, 0x5885, -139, -124, 44), (1142, 0xCD8D, -141, -122, 75),
    (1357, 0xB764, -141, -124, 111), (1557, 0xE72B, -140, -124, 145),
    (1771, 0xF957, -139, -124, 178), (1965, 0x0C35, -139, -122, 212),
    (2128, 0x5546, -140, -123, 233), (2293, 0xF67E, -146, -119, 257),
    (2394, 0x1711, -145, -118, 290), (2531, 0xF7E7, -140, -125, 303),
)

def long_windows(j):
    bykey = {(c.m, c.x, c.y): c for c in j.long}
    assert len(bykey) == len(j.long)
    small = [c for c in j.long if c.f <= 198]
    assert all(not c.p for c in small)
    assert max(c.base for c in small) == 12065
    z = bykey[0x1413, 0, 16]
    assert z.f == 194 and z.score(104, 0) == 12065
    for h in range(1, 199):
        assert any(c.f <= h and c.rho <= 2*h-1 and c.score(104, 0) >= 116*h-10903
                   for c in small)
    one = [c for c in j.long if c.p == 1 and c.f <= 231]
    for h in range(199, 232):
        assert any(c.f <= h and c.rho <= 150 and c.mobile[0] >= 6390
                   and c.score(104, 0)-104 >= 116*h-14489 for c in one)
    for key, p, f, rho, base, truncated in (
            ((0x45B2, -139, -122), 2, 232, 139, 12240, 1300),
            ((0xB14E, -140, -122), 3, 333, 140, 17525, 1175)):
        c = bykey[key]
        assert (c.p, c.f, c.rho, c.base) == (p, f, rho, base)
        assert c.terms[0] <= 103 and 104*ceildiv(1+rho, 2)-c.mobile[0] == truncated
    assert all(12*h+10924 <= baseline(104*h-23164) for h in range(232, 333))
    assert 28803-92*333 < 0
    assert all(6912*f > 63*52*p*146 for p, f in enumerate(MINIMUM, 1))
    assert 6912*132 < 14489*63
    first = 133
    for h, mask, x, y, n in COVER:
        c = bykey[mask, x, y]
        assert c.f <= first and c.rho+2*n <= (20*(first-1))//63+1
        t = Q(1040*h, 63)
        for r in (104, 3586, 20592, t):
            assert c.score(r, n) >= Q(2752*h, 63)+4*min(r, t)-baseline(r)
        first = h+1
    assert first == 2532
    assert 2752*Q(2594, 63)-99864 < 14489
    assert 2752*Q(2594, 63)-125320+4*6982 < baseline(5646)
    assert 1040*Q(2594, 63)-6982 < 35840
    for lo, hi, key in ((2532, 2802, (0xD62C, -142, -121)),
                        (2803, 3329, (0x257F, -140, -122)),
                        (3330, 3822, (0x8B2F, -142, -123))):
        c = bykey[key]
        assert c.p == 5 and c.f <= lo and c.terms[0] < 6982
        assert c.mobile[0] >= 52*(c.rho+1)-5500
        for u in range(lo, hi+1):
            assert Q(1712*u, 63)+35840-c.base < baseline(1040*((u-2532)//63)+6982)
    assert 1040*Q(3822, 63)-35840 > 20592
    assert 672*162-149078+2*35840 < 31495
    assert 672*162-130164+2*5444 < 31495
    assert 1040*(162-41)+6982 > 72588
    print('Long-window baseline verified, including', len(COVER), 'interval witnesses')

def corners():
    # Check the two ends of the non-plateau interval separately by parity.
    for d in (*range(-15, 4, 2), 4):
        e = min(63*d, 220)
        losses = [Q(1040*e, DEN)-t for t in shifts(d)]
        assert min(losses) > 0 and sum(losses) <= 18914
        assert Q(172, 65)*max(losses) < sum(losses)-672
    # The clean line gains 448 per period. The continuous upper bound on
    # non-plateau rows gains more, so its last full period suffices here.
    assert Q(42*1152, 65) > 448
    assert Q(1040*(6*397611+307150), 6912)-1040-397611 > 5184
    assert Q(1040*(6*449461+307150), 6912)-1040-449461 > 0
    for r in range(397593-1151, 397594):
        u, k = clean(r)
        assert u >= Q(42*r, 65)-130164
        assert clean(r+1152) == (u+448, k+1)
    for r in range(397594, 397612):
        assert max(candidates(r))[0] == DEN*clean(r)[0]
    assert max(candidates(397612))[0] > DEN*clean(397612)[0]
    assert max(clean(r)[0] for r in range(149196-1152, 149196)) < 31495
    assert min(clean(r)[0] for r in range(152316, 152316+1152)) > 31495
    intervals = ((149196, 149377), (150236, 150753), (151276, 152129))
    for r in range(149196, 152316):
        assert (clean(r)[0] > 31495) == any(a <= r <= b for a, b in intervals)
    # Independent sample cross-check, keeping even offsets too.
    for r in (104, 3586, 20592, 132640, 155000, 175000, 200000, 250000,
              300000, 355000, 416000, 429000, 444444, 449461, 449462):
        got = max(candidates(r))[0]
        look = -(10**12)
        for k in range(162, 500):
            for d in range(-16, 5):
                e = min(63*d, 220)
                y = 149078+sum(min(r, 1040*k+t) for t in shifts(d))
                ell = 2752*(DEN*k+e)+80*min(63*r, 52*(DEN*k+e))
                look = max(look, ell-DEN*max(6912*k-158072, y))
        assert max(look, DEN*baseline(r)) == max(got, DEN*baseline(r)), (r, got, look)
    print('Two-term period and 24-comparison formula verified')

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--at', type=int)
    args = parser.parse_args()
    joint = Joint()
    coeff = coefficients(joint)
    if args.at is not None:
        query(joint, coeff, args.at)
    else:
        short_windows(joint, coeff)
        long_windows(joint)
        corners()
        for r in (5, 6, 25, 103, 104, 3586, 3587, 20592,
                  149196, 152316, 210000, 397611, 397612, 449461, 449462, 10**30):
            query(joint, coeff, r)
        print('PASS')
