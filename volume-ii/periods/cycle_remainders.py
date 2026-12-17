"""Finite remainders for a standard highway. Requires only Python 3."""
from itertools import product


def sample():
    black, positions, readings = set(), [], []
    x = y = heading = 0
    for _ in range(12000):
        here = (x, y)
        positions.append(here)
        bit = int(here in black)
        readings.append(bit)
        black.symmetric_difference_update([here])
        heading = (heading + (3 if bit else 1)) % 4
        x += (1, 0, -1, 0)[heading]
        y += (0, -1, 0, 1)[heading]
    word = ''.join(map(str, readings[9977:9977 + 104]))
    assert readings[9977:-104] == readings[9977 + 104:]
    assert len({word[i:] + word[:i] for i in range(104)}) == 104
    return positions, word


def white_tail(positions):
    """Verify the whole future by matching complete forward half-planes."""
    black = set()
    for t, (x, y) in enumerate(positions):
        if 9977 <= t < len(positions) - 104:
            dx, dy = x - positions[t - 1][0], y - positions[t - 1][1]
            u, v = positions[t + 104][0] - x, positions[t + 104][1] - y
            if u * dx + v * dy == 2 and all(
                (i - x) * dx + (j - y) * dy >= 0
                for i, j in positions[t:t + 104]
            ):
                later = black.copy()
                for p in positions[t:t + 104]:
                    later.symmetric_difference_update([p])
                first = {(i + u, j + v) for i, j in black
                         if (i - x) * dx + (j - y) * dy >= 0}
                second = {(i, j) for i, j in later
                          if (i - x - u) * dx + (j - y - v) * dy >= 0}
                if first == second and positions[t + 103] == (x + u - dx, y + v - dy):
                    print(f"Whole-half-plane match at t={t}, shift=({u},{v})")
                    return
        black.symmetric_difference_update([(x, y)])
    raise AssertionError("No tail certificate")


def check_words(path, word):
    from pathlib import Path
    import re
    rows = Path(path).read_text(encoding="utf-8-sig").splitlines()
    candidates = [m[1] for row in rows if (m := re.search(r'word=([01]+)', row))]
    assert len(candidates) == 4 and all(len(w) == 104 for w in candidates)
    shifts = sorted((word + word).index(w) for w in candidates)
    assert shifts == [25, 100, 102, 103]
    assert any("k=16 " in row and ("words=4" in row or "distinct=4" in row)
               for row in rows)
    print(path, "4 distinct cyclic shifts", shifts)


def remainders(positions):
    bounds = []
    for i, n in product(range(9977, 9977 + 104), range(104)):
        x = abs(positions[i + n][0] - positions[i][0])
        y = abs(positions[i + n][1] - positions[i][1])
        u = abs(positions[i + 104][0] - positions[i][0])
        v = abs(positions[i + 104][1] - positions[i][1])
        assert (u, v) == (2, 2)
        bounds.append((52 * max(x, y) - n, 26 * (x + y) - n, i, n))
    a = max(bounds)
    b = max(bounds, key=lambda p: p[1])
    assert (a[0], b[1]) == (395, 279)
    print(f"Chebyshev remainder {a[0]} at t={a[2]}, length={a[3]}")
    print(f"Taxicab remainder {b[1]} at t={b[2]}, length={b[3]}")


def templates(word):
    from pathlib import Path
    import re
    src = Path(__file__).with_name('stream.cpp').read_text(encoding='utf-8-sig')
    choices = re.findall(r'\.build\("([01]{104})"\)', src)
    assert len(choices) == 2
    offsets = [(word * 2).index(pattern) for pattern in choices]
    print("Template shifts relative to t=9977", offsets)


if __name__ == "__main__":
    p, w = sample()
    white_tail(p)
    remainders(p)
    templates(w)
    import sys
    for filename in sys.argv[1:]:
        check_words(filename, w)


