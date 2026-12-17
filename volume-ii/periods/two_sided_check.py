"""Small examples for TWO-SIDED.md.  No search certificate is assumed here."""
from collections import defaultdict

DX = (1, 0, -1, 0)
DY = (0, -1, 0, 1)


def require(cond):
    if not cond:
        raise ValueError("check failed")


def walk(n):
    x = y = 0
    d = 3
    board = set()
    path = []
    for _ in range(n):
        black = (x, y) in board
        path.append((x, y, d, int(black)))
        board ^= {(x, y)}
        d = (d + 1 - 2 * black) % 4
        x += DX[d]
        y += DY[d]
    path.append((x, y, d, None))
    # Independently reverse every step from the full terminal board.
    d = (d + 2) % 4
    for px, py, h, b in reversed(path[:-1]):
        x += DX[d]
        y += DY[d]
        after = (x, y) in board
        require((x, y) == (px, py) and after != b)
        board ^= {(x, y)}
        d = (d + 1 - 2 * after) % 4
        require(d == (h + 2) % 4)
    require(not board)
    return path


def standard_weights():
    path = walk(12000)
    for j in range(104):
        s = 9977 + j
        block = path[s:s + 104]
        sums = [sum(1 - 2 * b for _, _, h, b in block if h % 2 == i) for i in range(2)]
        dx = path[s + 104][0] - path[s][0]
        dy = path[s + 104][1] - path[s][1]
        for _ in range(4):
            require(abs(dx) == abs(dy) == 2)
            require(sums == ([4, 8] if dx == dy else [8, 4]))
            sums.reverse()
            dx, dy = dy, -dx
    print("104 phases and four rotations, H/V gains", (4, 8), (8, 4))


def inspect(path, ids, left, length, trim):
    right = left + length - 1
    first_right = next((t for t in ids if path[t][0] == right and path[t][2] == 2), len(path))
    if ids[0] >= first_right:
        return None
    m = max(path[t][0] for t in ids if t < first_right)
    tau = next(t for t in ids if path[t][0] == m)
    fresh = set()
    previous = left - 1
    for t in ids:
        x, y, d, old = path[t]
        if d == 0 and previous < x and left + trim <= x <= right - trim:
            require(t < first_right and x not in fresh)
            fresh.add(x)
        previous = max(previous, x)
    if not fresh:
        return None

    terminal = set()
    before = defaultdict(lambda: [0, 0, 0, 0])
    for t in ids:
        x, y, d, old = path[t]
        require(((x, y) in terminal) == old)
        terminal ^= {(x, y)}
        if t < tau:
            h = d % 2
            before[x][h] += 1
            before[x][2 + h] += old
    for x in fresh - {m}:
        H, V, BH, BV = before[x]
        require(H == V and (BH + BV) % 2 == 1)
        require(min(H - 2 * BH, V - 2 * BV) >= 0)
        require(H + V - 2 * (BH + BV) >= 2)

    # In reverse the unseen columns shrink from either end. A previously
    # unvisited clean target must not be left in the unseen interval.
    lo, hi = left, right
    back = set()
    for t in reversed(ids):
        if t <= tau:
            break
        x = path[t][0]
        if lo <= x <= hi:
            require(x in {lo, hi})
            if x == lo:
                lo += 1
            else:
                hi -= 1
        back.add(x)
    clean = (fresh - {m}) - {x for x, y in terminal}
    require(clean <= back)
    return m, tau, first_right, fresh, clean


def right_entry_example():
    path = walk(2228)
    ids = [t for t, (x, y, _, _) in enumerate(path[:-1])
           if 15 <= x <= 17 and 4 <= y <= 12]
    for t in ids:
        if t - 1 not in ids:
            require(path[t][2] % 2 == 0)
        if t + 1 not in ids:
            require(path[t + 1][2] % 2 == 0)
    m, tau, r, fresh, clean = inspect(path, ids, 15, 3, 1)
    require(m == 16 and r == 2225 and fresh == {16})
    require(all(not (16 <= x < 25 and abs(y - path[tau][1]) <= 9)
                for (x, y, _, _) in path[:tau]))
    east = sum(path[t][0] == 16 and path[t][2] == 0 and t < r for t in ids)
    west = sum(path[t + 1][0] == 15 and path[t + 1][2] == 2 and t < r for t in ids)
    require(east == west)
    print("right re-entry", "first_from_right", r, "prefix_max", m,
          "first_hit", tau, "net_at_old_cut", east - west)


def clean_example():
    # A local replay only: outside times between left arrivals are unspecified.
    arrivals = (0, 0, 4, 2, 6, 4, 4, 0, 4, 4)
    path, board = [], set()
    for entry in arrivals:
        x, y, d = 0, entry, 0
        while x >= 0:
            require(x < 7 and abs(y) < 100 and len(path) < 1000)
            black = (x, y) in board
            path.append((x, y, d, int(black)))
            board ^= {(x, y)}
            d = (d + 1 - 2 * black) % 4
            x += DX[d]
            y += DY[d]
    m, tau, right, fresh, clean = inspect(path, range(len(path)), 0, 7, 1)
    require(len(path) == 280 and m == 6 and 1 in clean)
    print("local left admissions", len(arrivals), "read count", len(path),
          "first maximum", tau, "columns cleaned", sorted(clean))


def audit(path, width, height, trim, ox, oy):
    def key(t):
        x, y = path[t][:2]
        return ((x - ox) // width, (y - oy) // height)

    buckets = defaultdict(list)
    bad = {key(0), key(len(path) - 1)}
    for t in range(len(path) - 1):
        cell = key(t)
        buckets[cell].append(t)
        other = key(t + 1)
        if cell[1] != other[1]:
            bad.update((cell, other))
    good = fresh = paid = clean = 0
    for cell, ids in buckets.items():
        if cell in bad:
            continue
        left = ox + cell[0] * width
        m = inspect(path, ids, left, width, trim)
        if m:
            good += 1
            fresh += len(m[3])
            paid += len(m[3] - {m[0]})
            clean += len(m[4])
    return good, fresh, paid, clean


if __name__ == "__main__":
    standard_weights()
    right_entry_example()
    clean_example()
    totals = [0] * 4
    for n in (600, 1500, 2228, 7000, 10500, 30000):
        path = walk(n)
        for width, height, trim in [(4, 8, 1), (6, 18, 1), (7, 35, 2), (12, 64, 2), (60, 2000, 2)]:
            for offset in (0, 1, 2):
                row = audit(path, width, height, trim, offset, height // 2 + offset)
                totals = [x + y for x, y in zip(totals, row)]
    require(min(totals[:3]) > 0)
    print("90 grids over six prefixes", "kept rectangles", totals[0],
          "local records", totals[1], "paired columns", totals[2],
          "cleared and revisited", totals[3])
