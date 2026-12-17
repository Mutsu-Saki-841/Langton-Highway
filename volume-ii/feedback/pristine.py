"""Independent ray verification for Ke's pristine P104 plus one black cell.

Run python -B pristine.py with Python 3.10+. No downloaded data or certificate
is used. The finite time/depth caps abort rather than accepting a candidate.
"""
from collections import defaultdict

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
V = (-2, 2)
SHIFT = ((0, 1), (1, 0), (0, -1), (-1, 0))
LIMIT = 100_000
DEPTH = 64


def check(ok, *why):
    if not ok:
        raise AssertionError(why)


def add(p, q, n=1):
    return p[0]+n*q[0], p[1]+n*q[1]


def rot(p, h):
    x, y = p
    return ((x, y), (y, -x), (-x, -y), (-y, x))[h % 4]


def level(p):
    return p[1]-p[0]


def strand(p):
    return p[0]+p[1], level(p) % 4


def setup():
    board = set()
    p, h = (0, 0), 0
    for _ in range(9977):
        h = (h + (-1 if p in board else 1)) % 4
        board.symmetric_difference_update([p])
        p = add(p, SHIFT[h])
    check((p, h, len(board)) == ((-15, 10), 3, 715))
    black = {rot(add(q, p, -1), -h) for q in board}
    p, h = (0, 0), 0
    first, last, words, times = {}, {}, [], []
    for t in range(104):
        bit = p in black
        words.append(str(int(bit)))
        if p not in first and bit:
            times.append(t)
        first.setdefault(p, bit)
        last[p] = not bit
        black.symmetric_difference_update([p])
        h = (h + (-1 if bit else 1)) % 4
        p = add(p, SHIFT[h])
    check(''.join(words) == W and (p, h) == (V, 0))
    I = {q for q in first if first[q]}
    S = set(first)
    A = {q for q in last if last[q]} ^ {add(q, V) for q in I}
    check((len(I), len(S), len(A), max(times)) == (13, 40, 12, 99))
    lanes = defaultdict(list)
    for q in S:
        lanes[strand(q)].append(q)
    lower, heads = {}, []
    for key, line in lanes.items():
        line.sort(key=level)
        check(line == [add(line[0], V, i) for i in range(len(line))])
        lower[key] = level(line[0])
        heads.append(line[-1])
    check(len(heads) == 22)
    # The one-block discrepancy must avoid every subsequent clean read.
    check(all(strand(q) not in lower or level(q)-4 < lower[strand(q)] for q in A))
    # G = union_{j >= 1} (A - j V), indexed by the largest allowed f.
    guard = {}
    for q in A:
        key = strand(q)
        guard[key] = max(guard.get(key, level(q)-4), level(q)-4)
    return I, S, A, sorted(heads), lower, guard


I, S, A, HEADS, LOWER, GUARD = setup()


def clean_tail(board, p, h):
    """Compare to the translated and rotated 13-cell base, on all future reads."""
    pattern = {add(p, rot(z, h)) for z in I}
    for z in board ^ pattern:
        q = rot(add(z, p, -1), -h)
        key = strand(q)
        if key in LOWER and level(q) >= LOWER[key]:
            return False
    return True


def in_guard(p):
    key = strand(p)
    return key in GUARD and level(p) <= GUARD[key]


def ray_hits_guard(q, h):
    """Exact intersection of q+j*rot(V,h), j>=0, with the backwards wake."""
    if h == 0:
        return in_guard(q)
    if h == 2:
        return strand(q) in GUARD
    delta = sum(rot(V, h))
    check(abs(delta) == 4 and level(rot(V, h)) == 0)
    for (diag, residue), limit in GUARD.items():
        gap = diag-sum(q)
        if (gap % 4 == 0 and gap//delta >= 0 and
                level(q) % 4 == residue and level(q) <= limit):
            return True
    return False


def replay(z):
    board, p, h = I | {z}, (0, 0), 0
    expected = int(W, 2)
    rolling, mask = 0, (1 << 104)-1
    misses = True
    for t in range(1, LIMIT+1):
        if misses and in_guard(p):
            misses = False
        bit = p in board
        rolling = (2*rolling+int(bit)) & mask
        h = (h + (-1 if bit else 1)) % 4
        board.symmetric_difference_update([p])
        p = add(p, SHIFT[h])
        if t >= 104 and rolling == expected and clean_tail(board, p, h):
            stable = misses and not any(ray_hits_guard(add(p, rot(q, h)), h) for q in S)
            return t, stable
    raise RuntimeError(("no verified terminal time", z))


def main():
    print("initial black positions:", sorted(I))
    print("one-block discrepancy:", sorted(A))
    # Independent bounded cross-check of the ray algebra.
    finite_guard = {add(q, V, -j) for q in A for j in range(1, 100)}
    for x in range(-22, 23):
        for y in range(-22, 23):
            for h in range(4):
                p = (x, y)
                hit = any(add(p, rot(V, h), j) in finite_guard for j in range(80))
                check(hit == ray_hits_guard(p, h), "ray", p, h)
    times = []
    for z in sorted(S-I):
        t, _ = replay(z)
        times.append(t)
    print("active insertions:", len(times), "max certified time:", max(times))
    print("channel x y depth stable_time")
    for index, q in enumerate(HEADS):
        for n in range(1, DEPTH+1):
            t, stable = replay(add(q, V, n))
            times.append(t)
            if stable:
                print(index+1, q[0], q[1], n, t)
                break
        else:
            raise RuntimeError(("no stable depth", q))
    print("verified all 22 channels; finite runs, max time, total steps:",
          len(times), max(times), sum(times))


if __name__ == "__main__":
    main()

