"""Exact periodic-strip tests for a local Lyapunov obstruction. Python 3.10+."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path

BASE = Path(__file__).resolve().parent
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
MARK = "100001"
DIRECTIONS = ((0, 1), (1, 0), (0, -1), (-1, 0))
CELLS = tuple(product(range(3), repeat=2))


def factors(word, k):
    return {(word*3)[i:i+k] for i in range(len(word))}


LEGAL = factors(W, 8)


def replay(word):
    x = y = h = 0
    tape = {}
    path = []
    for c in word:
        bit = int(c)
        if tape.get((x, y), bit) != bit:
            return None
        path.append(((x, y), h, bit))
        tape[x, y] = 1-bit
        h = (h+1-2*bit) % 4
        dx, dy = DIRECTIONS[h]
        x, y = x+dx, y+dy
    return path, (x, y, h)


def alphabet():
    histories = factors(W, 7)
    free = {v for v in histories if not v.endswith(MARK)}
    for _ in range(29):
        free = {(v+b)[1:] for v in free for b in "01"
                if v+b in LEGAL and not (v+b).endswith(MARK)}
    assert not free
    active = {v for v in histories if v.endswith(MARK)}
    returns = set()
    for _ in range(30):
        nxt = {v+b for v in active for b in "01"
               if (v+b)[-8:] in LEGAL and replay(v+b) is not None}
        returns.update(v[7:] for v in nxt if v.endswith(MARK))
        active = {v for v in nxt if not v.endswith(MARK)}
    assert not active and len(returns) == 19
    return dict(zip("ABCDEFGHIJKLMNOPQRS", sorted(returns, key=lambda v: (len(v), v))))


TOKEN = alphabet()


def expand(s):
    return "".join(TOKEN[c] for c in s)


def rotate(m):
    return sum(((m >> (3*i+j)) & 1) << (3*j+2-i) for i, j in CELLS)


def mask_class(parity, m):
    r = rotate(m) if parity else m
    return min(r, rotate(rotate(r)))


@lru_cache(None)
def strip(s):
    word = expand(s)
    assert factors(word, 8) <= LEGAL
    path, (u, v, h) = replay(word)
    assert (u or v) and h == 0 and (u+v) % 2 == 0
    assert {heading for _, heading, _ in path} == set(range(4))

    def split(x, y):
        k = x // u if u else y // v
        return (x-k*u, y-k*v), k

    def key(x, y):
        return split(x, y)[0]

    visits = defaultdict(list)
    for j, ((x, y), _, bit) in enumerate(path):
        p, k = split(x, y)
        visits[p].append((j-k*len(word), bit))
    before = {}
    after = {}
    for p, seq in visits.items():
        order = [bit for _, bit in sorted(seq)]
        assert all(a != b for a, b in zip(order, order[1:]))
        before[p] = order[0]
        after[p] = 1-order[-1]
    anchors = {key(x-i, y-j) for x, y in before if before[x, y] != after[x, y]
               for i, j in CELLS}
    squares = {(x, y): tuple(key(x+i, y+j) for i, j in CELLS) for x, y in anchors}
    external = sorted({p for cells in squares.values() for p in cells if p not in before})
    return (u, v), before, after, squares, external


def change(s, code):
    _, before, after, squares, external = strip(s)
    assert 0 <= code < (1 << len(external))
    fill = {p: (code >> i) & 1 for i, p in enumerate(external)}
    delta = Counter()
    for base, sign in ((before, -1), (after, 1)):
        board = base | fill
        for (x, y), cells in squares.items():
            mask = sum(board[p] << i for i, p in enumerate(cells))
            delta[mask_class((x+y) % 2, mask)] += sign
    assert sum(delta.values()) == 0
    return delta


def check_front():
    assert TOKEN["G"] == "0111100001"
    assert factors(TOKEN["G"], 9)-factors(W, 9) == {"110000101"}
    d, old, new, _, _ = strip("G")
    assert d == (1, 1)
    assert old == {(0, -2): 0, (0, -1): 1, (0, 0): 1, (0, 1): 1}
    assert new == {(0, -2): 1, (0, -1): 1, (0, 0): 1, (0, 1): 0}

    def ink(t):
        if t in (0, 1):
            return 1
        return t % 2 if t < 0 else 1-t % 2

    for t in range(-8, 9):
        assert old.get((0, t), ink(t)) == ink(t)
        assert new.get((0, t), ink(t)) == ink(t+2)
    print("Period G has displacement (1,1) and one forbidden nine-letter factor.")


def combine(path):
    seen = set()
    result = Counter()
    for line in path.read_text(encoding="ascii").splitlines():
        s, bits, weight = line.split()
        code, weight = int(bits, 16), int(weight)
        assert factors(expand(s), 9)-factors(W, 9)
        assert weight > 0 and (s, code) not in seen
        seen.add((s, code))
        for k, c in change(s, code).items():
            result[k] += weight*c
    print("Integer combination", len(seen), "strips using", len({s for s, _ in seen}), "periods.")
    return result


def finite_class(m, parity=0):
    """Translate to the bounding box and identify the four allowed rotations."""
    if m == 0:
        return 0
    labels = []
    for angle in range(4):
        sites = [(i, j) for i, j in CELLS if m >> (3*i+j) & 1]
        x0 = min(x for x, _ in sites)
        y0 = min(y for _, y in sites)
        bits = sum(1 << (3*(x-x0)+y-y0) for x, y in sites)
        labels.append(bits+512*((x0+y0+angle+parity) % 2))
        m = rotate(m)
    return min(labels)


def finite_counts(label):
    """Nonwhite local masks in the full sum of a finite pattern, including its rim."""
    parity, m = divmod(label, 512)
    sites = {(i, j) for i, j in CELLS if m >> (3*i+j) & 1}
    result = Counter()
    for x, y in {(x-i, y-j) for x, y in sites for i, j in CELLS}:
        r = sum(((x+i, y+j) in sites) << (3*i+j) for i, j in CELLS)
        result[mask_class((x+y+parity) % 2, r)] += 1
    return result


def finite_weights(delta):
    """Obtain candidate combination weights. The identity is rechecked directly."""
    out = Counter()
    left_right = (7, 448)
    bottom_top = (73, 292)
    for m, c in delta.items():
        out[finite_class(m)] += 4*c
        for edge in left_right+bottom_top:
            out[finite_class(m & ~edge)] -= 2*c
        for side, end in product(left_right, bottom_top):
            out[finite_class(m & ~(side | end))] += c
    out.pop(0, None)
    assert all(c % 4 == 0 for c in out.values())
    return {p: c//4 for p, c in out.items()}


def verify_identity(delta):
    labels = {finite_class(m, parity) for m in range(1, 512) for parity in (0, 1)}
    assert len(labels) == 218
    weights = finite_weights(delta)
    assert labels == set(weights) and min(weights.values()) >= 1
    expected = Counter()
    for label, coeff in weights.items():
        for m, n in finite_counts(label).items():
            expected[m] += coeff*n
    actual = {m: c for m, c in delta.items() if m}
    assert actual == dict(expected)
    print("Exact identity on all nonwhite score columns.",
          "Finite pattern classes", len(labels), "weight range",
          min(weights.values()), max(weights.values()), "sum", sum(weights.values()))


def main():
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    assert len(LEGAL) == 73 and expand("FBEGCHAHNO") in W+W
    check_front()
    result = combine(BASE / "strips.txt")
    classes = {mask_class(0, m) for m in range(1, 512)}
    assert len(classes) == 271 and min(result[m] for m in classes) > 0
    print("All 271 nonwhite mask classes have positive coefficients.",
          "Minimum", min(result[m] for m in classes))
    verify_identity(result)
    print("PASS")


if __name__ == "__main__":
    main()

