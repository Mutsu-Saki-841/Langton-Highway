"""Exact small tables for perfect westward passages. Standalone, Python 3.10+."""
from collections import defaultdict
from fractions import Fraction as F

D = ((0, 1), (1, 0), (0, -1), (-1, 0))


def require(value, *args):
    if not value:
        raise AssertionError(args)


def highway():
    x = y = h = 0
    black = set()
    word = []
    for t in range(9977 + 208):
        bit = int((x, y) in black)
        black.symmetric_difference_update(((x, y),))
        if t >= 9977:
            word.append(bit)
        h = (h + 1 - 2 * bit) % 4
        dx, dy = D[h]
        x, y = x + dx, y + dy
    require(word[:104] == word[104:])
    return word[:104]


def wake(word, sign):
    h = h0 = 1 if sign == 1 else 2
    x = y = 0
    visits = defaultdict(list)
    columns = []
    for j, bit in enumerate(word):
        z = y - sign*x
        visits[x % 2, z].append((-x, j, bit))
        columns.append(x)
        h = (h + 1 - 2 * bit) % 4
        dx, dy = D[h]
        x, y = x + dx, y + dy
    require((x, y, h) == (2, 2*sign, h0))
    require(set(visits) == {(p, z) for p in (0, 1) for z in range(-3, 8)})
    print("east slope", sign, "first heading", h0, "x extrema", min(columns), max(columns))
    for parity in (0, 1):
        ink = []
        for z in range(-3, 8):
            seq = sorted(visits[parity, z])
            require([bit for _, _, bit in seq] == [j % 2 for j in range(len(seq))])
            if len(seq) % 2:
                ink.append(z)
        require([z for z in ink if z % 2 == 0] == [[0, 2], [-2, 6]][parity])
        print("x parity", parity, "black offsets", ink)


# a - b*bad_windows + d*vertical_displacement <= potential(next)-potential(now)
CERTS = {
    8: (3, 5, -5, "0099373201000000"),
    9: (7, 6, -5, "00ee6a4408000000"),
    10: (3, 2, -1, "00002444022222220024000000000000"),
    11: (5, 3, 0, "00000033020022220014000011111111"),
    12: (11, 6, 0, "0000000000003333000500002222222200000044000000001111111111111111"),
    13: (2, 1, 0, "0"*64),
}


def costs(word):
    count = 0
    for k, (a, b, d, code) in CERTS.items():
        legal = {tuple((word+word)[i:i+k]) for i in range(104)}
        q = (k + 2)//2
        pot = [int(c, 16) for c in code]
        require(len(pot) == 2**(q-1))
        minimum = 2
        for i in range(2**q):
            bits = [(i >> j) % 2 for j in reversed(range(q))]
            segment = tuple(t for v in bits for t in (v, 1-v))
            bad = sum(segment[s:s+k] not in legal for s in (0, 1))
            minimum = min(minimum, bad)
            y = 1-2*bits[0]
            require(a-b*bad+d*y <= pot[i % len(pot)] - pot[i//2], k, i)
            count += 1
        print("k", k, "edges", 2**q, "minimum per pair", minimum, "a,b,d", a, b, d)
        if k == 13:
            require(minimum == 2)
    print(count, "inequalities verified")


def strengthened_gap():
    # Eq. (2), (3), (4), (5), (7), (8), (9) in the quantitative appendix.
    q_loss = F(32, 5)
    exceptional = q_loss / 2
    distinct = 18 * exceptional
    uncovered = 3200
    require(F("260.2") + 54*(3*F("9.72") + 2*F("12.6")) <= uncovered)
    peaks = 3 * exceptional
    holes = F(122)
    require((25 * q_loss + 2 * uncovered) / 54 <= holes)
    wrong_twice = 2*peaks + holes
    removed = wrong_twice + holes
    loose_west = F(63)
    require((26 * q_loss + uncovered) / 54 <= loose_west)
    groups = distinct + loose_west + 2*removed
    bound = uncovered + 54*groups
    require((wrong_twice, removed, groups, bound) == (F("141.2"), F("263.2"), 647, 38138))
    require(bound <= 40000)
    print("gap appendix: 1 <= %s * Delta <= 40000 * Delta" % bound)


if __name__ == "__main__":
    w = highway()
    print("W", "".join(map(str, w)))
    wake(w, 1)
    wake(w, -1)
    costs(w)
    strengthened_gap()
