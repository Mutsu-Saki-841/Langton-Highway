"""Small exact checks accompanying EIGHT.md. Python 3.10+, standard library."""
from __future__ import annotations
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import check_strips as reference

P = "0000111101"
Q = "0000101111"
ROWS = ((3, 2, 2, 1, 1, 1, 2, 0, 1, 2, 3),
        (3, 2, 1, 0, 2, 1, 1, 1, 2, 2, 3))


def require(check, info):
    if not check:
        raise ValueError(info)


def factors(w, k):
    twice = w * (1 + (k + len(w) - 1) // len(w))
    return {twice[i:i + k] for i in range(len(w))}


def profile(w, facing):
    """Sort all events modulo a diagonal translation, with no initial colors."""
    x = x0 = facing % 2
    y = 0
    direction = facing
    events = []
    for t, bit in enumerate(map(int, w)):
        events.append((x - y, y, t, bit))
        direction = (direction + 1 - 2 * bit) % 4
        a, b = reference.MOTION[direction]
        x += a
        y += b
    if direction != facing or x - x0 != y or not y:
        return None
    u = y
    classes = {}
    for d, y, t, bit in events:
        classes.setdefault((d, y % abs(u)), []).append((-u * y, t, bit))
    field = {}
    for key, group in classes.items():
        group.sort()
        if any(left[2] == right[2] for left, right in zip(group, group[1:])):
            return None
        field[key] = (group[0][2], 1 - group[-1][2])
    lo, hi = min(d for d, _, _, _ in events), max(d for d, _, _, _ in events)
    height = [d + 2 * y for d, y, _, _ in events]
    if u < 0:
        height = [-q for q in height]
    lag = 0
    top = height[0]
    for h in height + [v + 2 * abs(u) for v in height]:
        top = max(top, h)
        lag = max(lag, top - h)
    for d, _, t, bit in events:
        if d in (lo, hi):
            require(bit == d % 2, ("boundary", d, t, bit))
    return u, lo, hi, lag, field


def template(w, direction):
    info = profile(w, direction)
    require(info, "missing translation")
    u, lo, hi, lag, field = info
    required = {(d, p) for d in range(lo, hi + 1) for p in range(2)}
    require(abs(u) == 2 and hi - lo == 10 and lo % 2 == 0, "W geometry")
    require(set(field) == required and all(not v[0] for v in field.values()), "W input")
    result = tuple(field[d, 0][1] + 2 * field[d, 1][1] for d in range(lo, hi + 1))
    return u, lag, result


def check_projection(W):
    """Independent nine-step physical filter and path length envelope."""
    legal = factors(W, 8)
    def legal9(w):
        board = {}
        x = y = direction = 0
        for value in map(int, w):
            if board.get((x, y), value) != value:
                return False
            board[x, y] = 1 - value
            direction = (direction + 1 - 2 * value) % 4
            a, b = reference.MOTION[direction]
            x += a
            y += b
        return True
    edges = [(w, w[1:] + str(b), b) for w in legal for b in (0, 1)
             if w[1:] + str(b) in legal and legal9(w + str(b))]
    gain = {(w, d): 0 for w in legal for d in range(4)}
    reach = [0]
    for _ in range(92):
        later = {}
        for w, z, b in edges:
            for d in range(4):
                if (w, d) not in gain:
                    continue
                q = (d + 1 - 2 * b) % 4
                s = gain[w, d] + (1 if q < 2 else -1)
                later[z, q] = max(later.get((z, q), -10000), s)
        gain = later
        reach.append(max(max(gain.values()), reach[-1]))
    require((len(edges), reach[52], reach[64], reach[80], reach[92]) ==
            (88, 20, 22, 28, 30), "envelope")
    print("physical nine-letter edges", len(edges), "reach at 52,64,80,92 steps",
          reach[52], reach[64], reach[80], reach[92])


def main():
    reference.reference()
    W = reference.W
    legal8 = factors(W, 8)
    legal9 = factors(W, 9)
    for source in ("sweep.cpp", "periods.cpp", "frontier.cpp"):
        text = (HERE / source).read_text(encoding="utf-8-sig")
        require('"' + W + '"' in text, (source, "wrong reference"))
        for row in ROWS:
            require("{" + ",".join(map(str, row)) + "}" in text, (source, "wrong field"))
    found = set()
    lags = set()
    for j in range(104):
        w = W[j:] + W[:j]
        aligned = [face for face in range(4) if profile(w, face)]
        require(len(aligned) == 2, ("headings", j))
        for face in aligned:
            u, lag, row = template(w, face)
            require(row == ROWS[int(u > 0)] or
                    tuple(3 - c if c in (1, 2) else c for c in row) == ROWS[int(u > 0)],
                    ("orientation", j, face, row))
            found.add(row)
            lags.add(lag)
    require(len(found) == 4, "orientations and phases")
    print("W phases in both diagonal directions", 208, "distinct fields", len(found),
          "span", 10, "lag", sorted(lags))
    for w, face, entry, output in [(P, 0, "1000", "0001"), (Q, 1, "1110", "0111")]:
        u, lo, hi, lag, field = profile(w, face)
        need = "".join(str(field[d, 0][0]) for d in range(lo, hi + 1))
        done = "".join(str(field[d, 0][1]) for d in range(lo, hi + 1))
        require((u, lo, hi, need, done) == (1, -1, 2, entry, output), w)
        bad = factors(w, 9) - legal9
        require(factors(w, 8) <= legal8 and bad, w)
        print(w, need, "->", done, "span", hi - lo, "lag", lag, "missing factors", sorted(bad))
    for n in range(1, 10):
        for letters in product("01", repeat=n):
            w = "".join(letters)
            if factors(w, 8) <= legal8 and not factors(w, 9) <= legal9:
                for d in range(4):
                    require(not profile(w, d), ("short exception", w, d))
    print("short-period check through 9 complete")
    check_projection(W)


if __name__ == "__main__":
    main()
