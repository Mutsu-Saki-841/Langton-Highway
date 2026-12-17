"""An elementary finite check of §§3–4 of AXIAL.md. No search cutoff."""
from itertools import product


def parity():
    # m=2a+i, n=2b+j. Determine the permitted interval for a-b.
    feasible = {}
    for i, j in product((0, 1), repeat=2):
        low = 1 - j
        high = j - 2 * i
        if low <= high:
            feasible[i, j] = tuple(range(low, high + 1))
    assert feasible == {(0, 1): (0, 1)}
    print("Parity (m mod 2, n mod 2) and possible floor differences", feasible)


def local():
    q, h, u, r, v, l = (-1, -1), (0, -1), (0, 0), (1, 0), (1, -1), (-1, 0)
    # Q enters north. An entry from the north via L is excluded by (1).
    # Enumerate colours at time -2 rather than fixing any later colour by hand.
    kept = []
    for colours in product((0, 1), repeat=6):
        board = dict(zip((q, h, u, r, v, l), colours))
        x, y, dx, dy = *q, 0, 1
        trace = []
        for t in range(-2, 10):
            pos = (x, y)
            if pos != { -2:q, -1:h, 0:u, 1:r, 2:v }.get(t, pos):
                break
            c = board[pos]
            if t in (-1, 0, 1, 2) and c != int(t == -1):
                break
            trace.append((t, pos, c))
            board[pos] = 1 - c
            dx, dy = (-dy, dx) if c else (dy, -dx)
            x, y = x + dx, y + dy
            if y > 0:
                assert t in (5, 9)
                kept.append((t, trace))
                break
        else:
            raise AssertionError(trace)
    assert sorted(t for t, _ in kept) == [5, 9]
    for t, trace in sorted(kept):
        print("Last permitted read", t, "bits", "".join(str(a) for _, _, a in trace))


if __name__ == "__main__":
    parity()
    local()
