"""8-legal last sweep, reverse drift increasing x+y.  See anti_rise.md.

Python 3, standard library.  Search finite physical windows, not periods.
"""
from collections import Counter
from axis3 import W

INV = W[::-1].translate(str.maketrans("01", "10"))
PAST, FUTURE, HEAD = 30, 52, 18


def allowed(bits):
    return bits in INV


def turn(dx, dy, colour):
    return (dy, -dx) if not colour else (-dy, dx)


def old_visit():
    """Check the putative earlier white visit to H via a local window."""
    N = 19
    board = {}
    nodes = Counter()

    def valid(x, y, t):
        if x + y >= 0 or (x, y) in ((-2, -2), (-1, 0)):
            return False
        if (x, y) == (0, -1) and t != 0:
            return False
        if (x, y) == (-1, -1) and t >= 0:
            return False
        return True

    def front(x, y, dx, dy, bits):
        nodes["past"] += 1
        i = -len(bits) - 1
        if i < -N:
            # Start with the plate at time 0.  The backward walk has
            # recorded each site's colour immediately before its last read.
            after(0, -1, 1, 0, bits, {})
            return
        x, y = x - dx, y - dy
        if not valid(x, y, i):
            return
        now = board.get((x, y))
        for c in ((1 - now,) if now is not None else (0, 1)):
            seq = str(c) + bits
            if not allowed(seq[:8]) or (i == -1 and c):
                continue
            board[x, y] = c
            front(x, y, *turn(dx, dy, 1 - c), seq)
            if now is None:
                del board[x, y]
            else:
                board[x, y] = now

    def after(x, y, dx, dy, bits, last):
        nodes["future"] += 1
        i = len(bits) - N
        if i == N:
            nodes["survivors"] += 1
            return
        if not valid(x, y, i):
            return
        if not i:
            # Reconstruct colours at the seam from the actual past word.
            a, b, h, k = 0, -1, 1, 0
            for bit in reversed(bits):
                a, b = a - h, b - k
                last.setdefault((a, b), 1 - int(bit))
                h, k = turn(h, k, 1 - int(bit))
        now = last.get((x, y))
        for c in ((now,) if now is not None else (0, 1)):
            seq = bits + str(c)
            if not allowed(seq[-8:]) or (not i and c):
                continue
            h, k = turn(dx, dy, c)
            after(x + h, y + k, h, k, seq, last | {(x, y): 1 - c})

    front(0, -1, 1, 0, "")
    print("earlier H", N, N, "past", nodes["past"],
          "future", nodes["future"], "survivors", nodes["survivors"])
    assert not nodes["survivors"]


def main():
    nodes = Counter()
    window = {}
    table = []

    def shadow(z, c, q, b):
        """Impossible if z is a forced first black and q equals z-jv."""
        return (c and sum(z) >= 0 and z[0] - q[0] == z[1] - q[1]
                and z[0] > q[0] and (z[0] - q[0]) % 2 == 0)

    def permit(z, c, earliest):
        return not any(shadow(z, c, q, b) or shadow(q, b, z, c)
                       for q, b in earliest.items())

    def save(bits, earliest):
        nodes["windows"] += 1
        assert all(allowed(bits[i:i + 8]) for i in range(len(bits) - 7))
        info = {z: [] for z in earliest}
        for t in range(-PAST, FUTURE):
            x, y, c = window[t]
            info[x, y].append((t, c))
        for z, events in info.items():
            assert earliest[z] == events[0][1]
            assert all(a[1] != b[1] for a, b in zip(events, events[1:]))
            if sum(z) >= 0 and events[0][1]:
                assert all((z[0] - 2 * j, z[1] - 2 * j) not in info
                           for j in range(1, PAST + FUTURE))
        # The earlier-H lemma uses only these observations.  It does not
        # classify any window by matching a conjectured infinite pattern.
        hole = (window[0][2] == 1 and (-2, -3) in info
                and window[-3] == (-1, 0, 0)
                and window[-2] == (-1, -1, 1)
                and window[-1] == (0, -1, 1)
                and all(t >= -1 for t, _ in info[0, -1]))
        seq = bits[PAST:]
        head = seq[:HEAD]
        if hole:
            nodes["old H"] += 1
            return
        cost = sum(b for z, b in earliest.items() if sum(z) in (0, 1))
        pos = next((i for i in range(FUTURE) if sum(window[i][:2]) == 2), None)
        nxt = seq[pos:pos + HEAD] if pos is not None and pos + HEAD <= FUTURE else None
        table.append((head, cost, nxt, pos))

    def past(x, y, dx, dy, bits, earliest):
        nodes["past"] += 1
        i = FUTURE - len(bits) - 1
        if i < -PAST:
            save(bits, earliest)
            return
        x, y = x - dx, y - dy
        if x + y >= 0:
            return
        state = earliest.get((x, y))
        for c in ((1 - state,) if state is not None else (0, 1)):
            seq = str(c) + bits
            if not allowed(seq[:8]):
                continue
            if state is None and not permit((x, y), c, earliest):
                continue
            window[i] = (x, y, c)
            past(x, y, *turn(dx, dy, 1 - c), seq, earliest | {(x, y): c})

    def future(x, y, dx, dy, bits, earliest, latest):
        nodes["future"] += 1
        i = len(bits)
        if i == FUTURE:
            nodes["leaves"] += 1
            past(0, 0, 0, 1, bits, earliest)
            return
        state = latest.get((x, y))
        for c in ((1 - state,) if state is not None else (0, 1)):
            seq = bits + str(c)
            if not allowed(seq[-8:]):
                continue
            if state is None and not permit((x, y), c, earliest):
                continue
            window[i] = (x, y, c)
            h, k = turn(dx, dy, c)
            added = earliest if state is not None else earliest | {(x, y): c}
            future(x + h, y + k, h, k, seq, added, latest | {(x, y): c})

    future(0, 0, 0, 1, "", {}, {})
    print("record", PAST, FUTURE, "heads of length", HEAD)
    print("counts", sorted(nodes.items()))
    print("non-hole cases")
    for entry, count in sorted(Counter(table).items(), key=lambda t: str(t[0])):
        print(*entry, count)
    heads = {a for a, *_ in table}
    possible = [(a, b, c, p) for a, b, c, p in table if c is None or c in heads]
    print("possible", len(possible), "costs", sorted(Counter(b for _, b, _, _ in possible).items()))
    assert possible and min(b for _, b, _, _ in possible) == 4
    small = {a for a, b, _, _ in possible if b == 4}
    assert all(c is not None and c not in small for _, b, c, _ in possible if b == 4)


if __name__ == "__main__":
    old_visit()
    main()
