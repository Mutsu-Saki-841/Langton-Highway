"""Independent arithmetic for cuts in the finite-seed normal form.

Python 3.10+, standard library only. No input data or imported project code.
The ray test and medium-size simulations are outside the scope of this file.
"""
from collections import Counter, deque
from itertools import product
from functools import cache
import argparse

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
P = len(W)
assert P == 104


def segment(start, length):
    return "".join(W[j % P] for j in range(start, start + length))


def other(bit):
    return "10"[int(bit)]


@cache
def words(length):
    return {segment(j, length) for j in range(P)}


def exceptions(length):
    ans = set()
    for a, b in product(words(length - 1), repeat=2):
        if a[1:] == b[:-1] and a[0] + b not in words(length):
            ans.add(a[0] + b)
    return ans


def path(w):
    """Positions before reads, and the endpoint. Initial direction north."""
    x, y = 0, 0
    u, v = 0, 1
    trail = [(x, y)]
    for b in w:
        u, v = (-v, u) if b == "1" else (v, -u)
        x, y = x + u, y + v
        trail.append((x, y))
    return trail, (u, v)


def physical(w):
    prev = {}
    for z, b in zip(path(w)[0], w):
        if prev.get(z) == b:
            return False
        prev[z] = b
    return True


def diameter(w, indices):
    steps = path(w)[0]
    selected = [steps[t] for t in indices]
    values = [[x + s * y for x, y in selected] for s in (-1, 1)]
    return max(max(a) - min(a) for a in values)


@cache
def profile(p):
    trail, end_dir = path(segment(p, P))
    dx, dy = trail.pop()
    assert end_dir == (0, 1) and abs(dx) == abs(dy) == 2
    # The two projections and their negatives exhaust the signed heights.
    axial = [(dx * x + dy * y) // 2 for x, y in trail]
    lateral = [(dx * y - dy * x) // 2 for x, y in trail]
    return axial, lateral


def shortest(T):
    """First possible absolute displacement >= T, over arbitrary W pieces."""
    if T < 23:
        raise ValueError("This formula is used for thresholds at least 23.")
    return min((P * ((T - a + 3) // 4) + i, p, i, a)
               for p in range(P) for i, a in enumerate(profile(p)[0]))


def source(p):
    return other(W[(p - 2) % P]) + W[(p - 1) % P]


def right_extension(p, length):
    return segment(p, length + 18) + other(W[(p + length + 18) % P])


def shortest_terminal(T):
    """Require the terminal bad 21-start, with no left environment imposed."""
    for length in range(shortest(T)[0], 512):
        for p in range(P):
            height = 4 * (length // P) + profile(p)[0][length % P]
            if height < T:
                continue
            word = right_extension(p, length)
            if physical(word):
                # The same lower-bound witness even permits a marked start.
                assert physical(source(p) + word)
                return length, p, (p + length) % P
    raise AssertionError("No test witness below 512.")


def geometry():
    profiles = [profile(p) for p in range(P)]
    assert max(max(a) for a, _ in profiles) == 13
    assert min(min(a) for a, _ in profiles) == -9
    assert max(max(b) - min(b) for _, b in profiles) == 10
    extreme = [p for p, (_, t) in enumerate(profiles) if max(map(abs, t)) == 10]
    assert extreme == [15, 29, 71, 89]
    violations = [source(p) + segment(p, 3) for p in extreme]
    assert violations == ["10001", "10001", "00000", "00000"]
    assert all(not physical(w) for w in violations)
    print("Axial extrema, transverse width: -9, 13, 10")
    print("Extreme starts", extreme, "forced impossible prefixes", violations)
    starts = [p for p in range(P) if physical(source(p) + segment(p, 125 + 18))]
    ends = [q for q in range(P) if physical(right_extension(q - 125, 125))]
    assert len(starts) == len(ends) == 22
    assert {99, 101} <= set(starts) & set(ends)
    assert all(max(profile(p)[0]) == 13 for p in (99, 101))
    print("One-sided 125-step left and right phase counts:", len(starts), len(ends))
    print("T | geometric minimum, phase, remainder, residual height | terminal minimum, phases")
    for T, g in zip(range(23, 27), (361, 370, 371, 452)):
        value = shortest(T)
        assert value[0] == g and shortest(T + 4)[0] == g + 104
        if T <= 25:
            terminal = shortest_terminal(T)
            assert terminal[0] == (369, 372, 447)[T - 23]
            print(T, value, terminal)
        else:
            print(T, value)


def terminal_words():
    """Continue both exceptional 21-words until the first bad 14-start."""
    for r in range(1, 5):
        assert len(words(r)) == 2**r
    assert len(words(20)) == P
    assert all(not exceptions(r) for r in range(15, 21))
    roots = sorted(exceptions(21))
    assert len(roots) == 2 and all(physical(w) for w in roots)
    queue = deque(roots)
    leaves = []
    while queue:
        w = queue.popleft()
        assert all(w[i:i+14] in words(14) for i in range(len(w) - 13))
        for bit in "01":
            v = w + bit
            if physical(v):
                if v[-14:] in words(14):
                    queue.append(v)
                else:
                    leaves.append(v)
    return leaves


def leaf_info(w):
    d = len(w) - 14
    # Through d - 8 the entire 21-word is visible. Subsequent starts
    # contain the bad 14-factor ending at the last letter of w.
    marks = [i + 2 for i in range(d - 7) if w[i:i+21] not in words(21)]
    marks += list(range(d - 5, d + 3))
    assert marks[0] == 2
    return marks, diameter(w, marks)


def short_groups(d):
    """Mark positions are relative to the good 14-start at l - 5."""
    for a, b in product(sorted(words(14)), repeat=2):
        if a[d+6:] != b[:8-d]:
            continue
        w = a[:d+6] + b
        if not all(w[i:i+14] in words(14) for i in range(5)):
            continue
        if w[5:19] in words(14) or w[5+d:19+d] in words(14):
            continue
        if physical(w):
            yield w


def groups():
    leaves = terminal_words()
    offsets = Counter(len(w) - 14 for w in leaves)
    assert len(leaves) == 52 and (min(offsets), max(offsets)) == (8, 79)
    assert max(leaf_info(w)[1] for w in leaves) == 7
    print("Terminal words, first bad-14 offsets, maximum span:",
          len(leaves), (min(offsets), max(offsets)), 7)
    assert exceptions(14) == {"01101000010110", "11101000010111"}
    singleton, = [w for w in leaves if w[-14:] in exceptions(14)]
    marked, span = leaf_info(singleton)
    assert span == 3
    heavy = [i for i in marked if i - 1 not in marked or i + 1 not in marked]
    assert heavy == [2, 4, 11] and diameter(singleton, heavy) == 2
    print("Extra early start, singleton:", singleton, marked, "span", span)
    for d in range(3):
        candidates = list(short_groups(d))
        worst = max(diameter(w, range(d + 8)) for w in candidates)
        assert (len(candidates), worst) == ((2, 3), (4, 5), (2, 4))[d]
        if not d:
            assert all(diameter(w, (0, 7)) == 1 for w in candidates)
        print("Group width", d, "candidates", len(candidates), "maximum span", worst)
    print("Local arithmetic passed. Universal cut and time arguments are in README.md.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=int, help="extra geometric threshold T >= 23")
    args = parser.parse_args()
    geometry()
    groups()
    if args.target is not None:
        print("Requested geometric bound", args.target, shortest(args.target))
