"""One fixed profile and fixed r-word counts at each large input length.

Supplement to nine-words.tex. Python 3.10+, standard library. See
instance() for the two input segments and the common continuation.
"""
from collections import Counter
from itertools import product
from math import isqrt
from grammar import NINE, physical
from spiral import AXIS, B, C, D, I, J, P, S, W, check
from stream import coded, geometry, histogram, trace_end


def parameters(n, b, d, g=128):
    """Requires sufficiently large n for the chosen parameters."""
    check(g >= 128 and 0 <= d <= b and b >= 1)
    k, length, height = n//(3680*g), isqrt(n), n//800
    check(k >= 1 and length > 4*g and height > 4*g)
    a, t = int(d == b), min(d, b-1)
    fixed = (920*g*k + 92*(height+length) + 18*g+912
             + 1725*a + 118*(b-1) + 1560*t - 7*(b > 1))
    cut = (n-fixed) % 2
    j, = [z for z in range(16, 30) if (n-fixed+cut-18*z) % 28 == 0]
    c = (n-fixed+cut-18*j)//28
    check(c >= 3*g)
    return k, length, height, a, t, cut, j, c


def core(X, Y, length, height, g=128, increment=(0, 0, 0, 0)):
    """Join the two disjointness arrays to the seven variable powers."""
    x, y = coded(X, Y)
    p, q, r, s = height, height, height+g-4, height+length-g+3
    p, q, r, s = (i+j for i, j in zip((p, q, r, s), increment))
    stage = (B*(2*g) + C*(2*g), C*(2*g) + B*(2*g))
    left = "".join(stage[int(a)] for a in reversed(x)) + B*length + C*length + B*p + C*q
    right = D + B*r + C*s + B*length + "".join(stage[int(a)] for a in y)
    return left, right


def instance(n, b, d, X, Y, g=128):
    """Return a left part determined by X and a right part determined by Y.

    The third result is the standard phase to repeat after the input.
    All choices have the same formal profile and the same histogram of
    pre-entry windows of every length through 92*g.
    """
    k, length, height, a, t, cut, j, c = parameters(n, b, d, g)
    check(len(X) == len(Y) == k)
    left, right = core(X, Y, length, height, g)
    left = ((W*16+J)*a + C*g + left)[cut:]
    right += C*c + B*j + C*16 + S + AXIS*16 + I + (W+P)*(b-1-t) + (W*16+P)*t
    phase = W
    if b > 1:
        phase = W[-7:]+W[:-7]
        check(right[-7:] == phase[:7])
        right = right[:-7]
    check(len(left)+len(right) == n and right[-1] != phase[-1])
    return left, right, phase


def verify(n, b, d, g=128, r=311):
    k, length, height, a, t, *_ = parameters(n, b, d, g)
    check(r <= 92*g)
    target = None
    segments = {}
    for values in product((0,1), repeat=2*k):
        X, Y = values[:k], values[k:]
        left, right, phase = instance(n, b, d, X, Y, g)
        check(segments.setdefault(("left", X), left) == left)
        check(segments.setdefault(("right", Y), right) == right)
        allbits = left+right+phase*(16+r//104)
        check(physical(allbits) == (not any(a*b for a,b in zip(X,Y))))
        check(sum(allbits[i:i+9] not in NINE for i in range(n)) == b)
        hist, lengths = histogram(allbits, n)
        counts = Counter(allbits[i:i+r] for i in range(n))
        check(len(lengths) == d)
        if target is None:
            target = hist, lengths, counts
        check((hist, lengths, counts) == target)
    print("E", n, "N9", b, "d", d, "lengths", lengths, "shared 149- and",
          str(r)+"-word counts on", 4**k, "pairs")
    left, right = core([0]*k, [0]*k, length, height, g)
    _, i, j, h, _ = trace_end(left+right)
    check((i-1, j+5, h) == (-g,g,2))
    for increment in ((2*g,0,0,0), (0,0,0,2*g)):
        left, right = core([0]*k, [0]*k, length, height, g, increment)
        check(not physical(left+right))


def main():
    geometry()
    for g in (128, 131, 160):
        for n in range(3680*g, 3680*g+28):
            for b in (1,2,4):
                for d in range(b+1):
                    parameters(n,b,d,g)
    for n, b, d in ((471040,1,0), (471041,1,1), (471042,3,1), (471043,3,3)):
        verify(n,b,d)
    verify(588801,3,0,160,487)
    print("PASS")


if __name__ == "__main__":
    main()
