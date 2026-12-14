"""Explicit lower-bound family. No files are read. Python 3.10+.

pieces() gives a run-length program for a finite prefix, followed by
W forever. The last seven prefix bits can already be permanent.
The initial heading is east before the optional one-letter truncation.
"""

from itertools import repeat
from typing import Iterator

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
M = "01000010"
A = "000111101000010"
B = "010000111101000010"
C = "1111000010010000111101000010"
D = "1100111100110000110010110110101100001101000010"
AXIS = "000011000011011000011011"
I = "00001100001"
J = W[:61]
P = W[:14]
S = "11000011011"
SHORT = "11"
TOKENS = dict(A=A, B=B, C=C, D=D)
FOLDS = ("D", "CDC", "CCDCC", "CAABB")
BENDS = ("BBBCAB", "BBCBAB")
GAP = 256


def check(ok):
    if not ok:
        raise ValueError("invalid parameter or failed check")


def bits(word):
    return "".join(TOKENS[k] for k in word)


def groups(names, counts):
    for name, n in zip(names, counts):
        yield from repeat(name, n)


def dimensions(n, turns):
    """n = first highway exponent. turns = six multiplicities in displayed order."""
    check(len(turns) == 6 and all(type(q) is int and q >= 0 for q in turns))
    d, m = sum(turns[:4]), sum(turns[4:])
    check(type(n) is int and n >= 1 and d > 0 and d % 2 == 0 and m > 0 and m % 4 == 0)
    radius = GAP * (n + 1 + d)
    base = 16 * radius
    min_c = (10 * (base + GAP * (m // 4)) + GAP) // 4
    return d, m, base, min_c


def core(n, turns):
    """Pairs (token string, multiplicity), from J to the last rectangular bend."""
    d, m, base, _ = dimensions(n, turns)
    a = GAP * (n + 2)
    # The first fold is at (u,v)=(0,a). Each run thereafter first
    # advances horizontally in (u,v), then vertically.
    yield "C", a
    for j, turn in enumerate(groups(FOLDS, turns[:4]), 1):
        yield turn, 1
        if j == d:
            break
        a_next = a + GAP
        yield "B", (0 if j == 1 else a) + a_next - 4
        yield "C", a + a_next + 3
        a = a_next
    x = base + GAP
    yield "B", a + x - 4
    y = 3 * x - 4 * a - 12
    # In (x,y), each bend advances by 16 along the old direction.
    # The run preceding it supplies the rest of that side.
    corners = groups(BENDS, turns[4:])
    for layer in range(1, m // 4 + 1):
        top = 5 * x
        for length in (top - y, 2 * x, 2 * top, 2 * x + GAP):
            check(length % 4 == 0 and length >= 4 * 128 + 16)
            yield "C", (length - 16) // 4
            yield next(corners), 1
        x += GAP
        y = -top


def pieces(ns, turns, a, b, c, f, cut=0, short=False) -> Iterator[tuple[str, int]]:
    """One finite seed reading program for budget len(ns).

    ns gives the standard exponents. a is the free axial exponent.
    b,c,f count free B, C and BC copies. The final C run out of the
    rectangular region must be sufficiently long, see dimensions().
    Use short=True for the alternate two-bit seam in section 7.
    """
    check(ns and all(type(i) is int and i >= 16 for i in ns[1:]))
    check(all(type(i) is int and i >= 16 for i in (a, b, c, f)) and cut in range(104))
    _, m, base, min_c = dimensions(ns[0], turns)
    check(c >= min_c and 104 * ns[0] + 61 - cut >= 149)
    if short:
        check(2 * a >= 2 * (base + GAP * (m // 4 + 1)) + b + f + GAP)
    yield W[cut:], 1
    if ns[0] > 1:
        yield W, ns[0] - 1
    yield J, 1
    for word, count in core(ns[0], turns):
        yield bits(word), count
    yield C, c
    yield B, b
    yield C, 16
    yield B + C, f
    yield C, 16
    yield SHORT if short else S, 1
    yield AXIS, a
    yield I, 1
    for exponent in ns[1:]:
        yield W, exponent
        yield P, 1


def entry(ns, turns, a, b, c, f, cut=0, short=False):
    stream = pieces(ns, turns, a, b, c, f, cut, short)
    return sum(len(w) * count for w, count in stream) - 7 * (len(ns) > 1)


def lengths(ns, cut=0):
    return ([104 * ns[0] + 61 - cut] +
            [104 * n + 14 + 7 * (j > 0) for j, n in enumerate(ns[1:])])


def prescribe(e, shortest, later_ns, turns, a, b0, f):
    """Return arguments for pieces() with the requested e and shortest length.

    This solves the two congruences from section 7, holding the other
    parameters fixed. The B exponent is selected in [b0,b0+13].
    An error means these particular free parameters fail the margins.
    """
    check(type(e) is int and type(shortest) is int and shortest >= 149)
    n = (shortest - 61 + 103) // 104
    cut = 104 * n + 61 - shortest
    ns = (n, *later_ns)
    check(min(lengths(ns, cut)) == shortest)
    c_min = dimensions(n, turns)[3]
    e0 = entry(ns, turns, a, b0, c_min, f, cut)
    short = (e - e0) % 2 == 1
    target = e - e0 + 9 * short
    # 9 * 11 is 1 modulo 14.
    delta_b = 11 * (target // 2) % 14
    b = b0 + delta_b
    c = c_min + (target - 18 * delta_b) // 28
    args = (ns, turns, a, b, c, f, cut, short)
    check(entry(*args) == e)
    return args


if __name__ == "__main__":
    import sys

    example_ns = (16, 17, 18)
    example_turns = (1, 1, 1, 1, 2, 2)
    c0 = dimensions(example_ns[0], example_turns)[3]
    prog = list(pieces(example_ns, example_turns, 16, 16, c0, 16, 1))
    if sys.argv[1:] in (["--program"], ["--short"]):
        if sys.argv[1:] == ["--short"]:
            args = prescribe(5000000, 149, (), (0, 0, 1, 1, 2, 2), 20000, 16, 16)
            check(args[-1])
            prog = pieces(*args)
        for block, count in prog:
            print(block, count)
        sys.exit(0)
    print("Budget", len(example_ns), "turns", example_turns, "c", c0)
    print("Program", len(prog), "blocks before appending W forever")
    print("Entry", entry(example_ns, example_turns, 16, 16, c0, 16, 1))
    print("Finite standard lengths", lengths(example_ns, 1))

