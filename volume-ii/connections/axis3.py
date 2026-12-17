"""Finite three-row check for the 8-legal, east-four case in axis3.md.

No search for full periods.  Omit every test that would require the
unseen colour of an unvisited upper-row cell.  Python 3, standard library.
"""
from collections import Counter

MOVES = ((0, 1), (1, 0), (0, -1), (-1, 0))


def cycle():
    x = y = h = 0
    black = set()
    bits = []
    for step in range(12000):
        b = int((x, y) in black)
        black.symmetric_difference_update({(x, y)})
        h = (h + 1 - 2 * b) % 4
        dx, dy = MOVES[h]
        x, y = x + dx, y + dy
        bits.append(str(b))
    word = "".join(bits[-104:])
    assert "".join(bits[-1040:]) == word * 10
    return word * 2


W = cycle()
PROFILES = {}
NODE = Counter()
PRUNE = Counter()


def upper_budget(trail):
    """Check a full prefix ending just outside the top two rows."""
    initial = {}
    change = Counter()
    for x, y, _, _, b in trail:
        if y >= -1:
            k = (x, y)
            z = b ^ ((x + y) % 2)
            initial.setdefault(k, z)
            change[k] += 1 - 2 * z
    for y in (-1, 0):
        if not initial:
            break
        q = 0
        for i in range(min(initial)[0], max(initial)[0] + 4):
            q += change[i, y]
            assert q >= 0
            if q + sum(initial.get((i - j, y), 0) for j in range(4)) > 2:
                return False
        assert q == 0
    return True


def profile(bits, trail):
    k = [(x, "E" if h == 1 else "W") for x, y, _, h, _ in trail
         if y == 0 and h % 2]
    assert len(k) <= 1
    centre, direction = k[0] if k else (0, "-")
    low, high = {}, {}
    for x, y, _, _, b in trail:
        if y == -2:
            z = b ^ (x % 2)
            low.setdefault(x, z)
            high[x] = 1 - z
    cols = range(min(low), max(low) + 1)
    a, b = ("".join(str(state.get(i, ".")) for i in cols)
            for state in (low, high))
    flow = [0]
    for i in reversed(cols):
        flow.append(flow[-1] + low.get(i, 0) - high.get(i, 0))
    flow.reverse()
    PROFILES[bits] = (direction, min(low) - centre, a, b, flow)


def visit(x, y, h, bits, board, trail):
    NODE[len(bits)] += 1
    assert len(bits) < 64   # Reaching the limit would invalidate this check.
    if y == -3:
        profile(bits, trail)
        return
    for b in ([board[x, y]] if (x, y) in board else (0, 1)):
        word = bits + str(b)
        if word[-8:] not in W:
            PRUNE["window"] += 1
            continue
        g = (h + 1 - 2 * b) % 4
        dx, dy = MOVES[g]
        if y + dy > 0:
            PRUNE["ceiling"] += 1
            continue
        if y == 0 and g == 1 and not bits.endswith("10"):
            PRUNE["east"] += 1
            continue
        next_trail = trail + [(x, y, h, g, b)]
        if y == -1 and g == 2 and not upper_budget(next_trail):
            PRUNE["budget"] += 1
            continue
        next_board = board.copy()
        next_board[x, y] = 1 - b
        visit(x + dx, y + dy, g, word, next_board, next_trail)


if __name__ == "__main__":
    visit(0, -2, 0, "", {}, [])
    print("nodes", sum(NODE.values()), "max depth", max(NODE))
    print("prunes", sorted(PRUNE.items()))
    print("profiles", len(PROFILES))
    print("word, direction, first column, occupancy before/after, right flux")
    bad = {}
    for s, row in sorted(PROFILES.items(), key=lambda item: (len(item[0]), item[0])):
        print(s, *row)
        flux = row[-1]
        if flux[0] or min(flux) < 0:
            bad[s] = flux
    assert len(PROFILES) == 16
    assert bad == {
        "0110110101": [-4, -3, -2, -2, -1, 0],
        "01000010110110": [0, -1, -2, -1, -1, 0],
        "101111000010110110": [4, 3, 2, 1, 0, 0],
    }
