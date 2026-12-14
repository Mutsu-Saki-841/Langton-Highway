"""Exact finite checks for FIBERS.md. No numerical optimization."""
from itertools import product
from fractions import Fraction

from box import G, replay, program
from spiral import AXIS, B, C, I, S, check


def times(cuts, total):
    return tuple(b-a for a, b in zip((0, *cuts), (*cuts, total)))


def matrix_check():
    for p1, p2, p3, p4 in product((0, Fraction(1, 2), 1), repeat=4):
        a1, a2, a3, a4 = (4-2*p for p in (p1, p2, p3, p4))
        d1 = a1
        d2 = -a2*d1-4*p2
        d3 = -a3*d2+p3*(4-p2)*d1
        d4 = a4*d3-p4*(4-p3)*d2
        check(d4 >= 16)
        # Use independent first differences of the cumulative B counts.
        s1, s2, s3, s4 = 2, -5, 7, -3
        p = [x*y for x, y in zip((p1, p2, p3, p4), (s1, s2, s3, s4))]
        q = [4*x-y for x, y in zip((s1, s2, s3, s4), p)]
        pos = []
        x = y = 0
        for j, (dx, dy) in enumerate(zip(times(p, 0), times(q, 0))):
            for _ in range(j):
                dx, dy = -dy, dx
            x += dx
            y += dy
            pos.append((x, y))
        check(pos[1][1] == a1*s1+p2*s2)
        check(pos[2][0] == 4*s1-a2*s2-p3*s3)
        check(pos[3][1]-pos[1][1] == (4-p2)*s2-a3*s3-p4*s4)
        check(pos[4][0]-pos[2][0] == -(4-p3)*s3+a4*s4)
    print("Cut matrix checked on 81 rational test vectors")


def straights(m, b):
    check(0 <= b <= m and m > 0)
    return "".join(B if (i+1)*b//m > i*b//m else C for i in range(m))


def bulk(t, cuts):
    # Deliberately insert extended C buffers at all four nominal cuts.
    segments = []
    nominal = (t, 3*t, 6*t, 10*t)
    for m in times(nominal, 12*t):
        a = 140
        segments.append(C*a+straights(m-2*a, 72*m//125)+C*a)
    v = "".join(segments)
    # Shift the cut by changing only the split inside its constant C buffer.
    starts = [0]
    for j, piece in enumerate(segments[:-1]):
        starts.append(sum(map(len, segments[:j+1]))+28*(cuts[j]-nominal[j]))
    starts.append(len(v))
    for i in starts[1:-1]:
        check(v[i-128*28:i+128*28] == C*256)
    return G.join(v[a:b] for a, b in zip(starts, starts[1:]))


def examples():
    t = 1000
    baseline = (t, 3*t, 6*t, 10*t)
    def test(cuts):
        w = C*128 + bulk(t, cuts) + C*16 + S + AXIS*16 + I
        return replay(w, len(w), 1, 0, 0)
    base, histogram = test(baseline)
    print("Five-arm base statistics", base)
    for j in range(4):
        p = list(baseline)
        p[j] += 1
        z, hist = test(p)
        check(hist == histogram)
        delta = tuple(x-y for x, y in zip(z, base))
        check(delta == [(0, 0, 4, 4, 4, 4), (0, 0, -4, -4, 4, 0),
                        (0, 0, 0, -4, -4, 0), (0, 0, 0, 4, 0, 0)][j])
        print("Cut", j+1, "change", delta)

    # A small full concatenation. The inner spiral has extra clearance
    # on sides three and four, allowing room for the preceding fold.
    inner = []
    for i in range(4):
        m = 2000+125*i+1500*(i >= 2)
        inner.append(C*128+straights(m-260, 72*m//125)+C*128+G)
    core = "".join(inner) + C*128 + straights(3000, 1728) + C*128
    macro = bulk(6000, (6000, 18000, 36000, 60000))
    w, n = program(54, (14, 14, 1, 1, 1, 1), core+macro)
    z, hist = replay(w, n, 1, 0, 0)
    print("Fold, padded spiral and five-arm continuation E", n, "statistics", z)


if __name__ == "__main__":
    matrix_check()
    examples()
    print("PASS")

