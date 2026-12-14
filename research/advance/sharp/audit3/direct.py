"""Independent third-line checks. No import of third.py, descent.py or gate.py."""
from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from optimal import W, Q, H, GOOD

R = W[16:]+W[:16]
G = R+R[:93]+H+R[93:]
P, M, Z = R*2+R[:7], Q[32:60], Q[32:177]


def T(j):
    return P+M*j+Z


def B(j):
    return P+M*(j+3)+'110100001011001111001100001100101101011000011011000'


def follow(state, word):
    """Replay every step in absolute Cartesian coordinates."""
    x, y, h, prior = state
    cells = prior.copy()
    for bit in word:
        if cells.get((x, y)) == bit:
            return None
        cells[x, y] = bit
        h = (h+(1 if bit == '0' else 3)) % 4
        dx, dy = ((0, 1), (1, 0), (0, -1), (-1, 0))[h]
        x += dx
        y += dy
    return x, y, h, cells


def tower():
    # Diameter seven in the copy index for a fixed height.
    finishes = [T(i) for i in range(3, 9)]+[P+M*9]
    for w, base, h in [(R, 0, 0), (R, 2, 2), (T(0), 0, 0),
                       (T(3), 2, 2), (T(6), 0, 0),
                       *((word, 2, 2) for word in finishes)]:
        x, y, d, c = follow((0, base, h, {}), w)
        assert all(-6 <= b <= 8 for a, b in c)
        if w == R:
            assert (x+y-base, y-base, d) == (0, 2 if h else -2, h)
        elif w != P+M*9:
            assert (y, d) == ((0, 0) if h else (2, 2))
    initial = follow((0, 0, 0, {}), T(0)[79:])
    good = []
    for a in range(25):
        if initial is None:
            break
        mid = follow(initial, T(3))
        initial = follow(initial, R)
        for b in range(25):
            if mid is None:
                break
            end = follow(mid, T(6))
            mid = follow(mid, R)
            for c in range(25):
                if end is None:
                    break
                good.append((a, b, c))
                assert c < b+8
                for index, w in enumerate(finishes, 3):
                    assert follow(end, w) is None, (a, b, c, index)
                end = follow(end, R)
    print('Tower: consistent prefixes, final failures', len(good), len(good)*7)
    print('Maximum a, b, c', *map(max, zip(*good)))
    print('Admissible prefixes outside the old box',
          sum(max(a, b) > 16 for a, b, c in good))
    assert len(good) == 3127


def concrete(core):
    # Reconstruct an actual finite black set by first visits. Choose enough
    # periods that the original prefix is below the forward row threshold
    # and interactions between copies of R have reached steady translation.
    x, y, h, old = follow((0, 0, 0, {}), core)
    u, v, d, visits = follow((0, 0, h, {}), R)
    assert d == h and abs(v) == 2 and abs(u) == 2
    sign = v//2
    height = max(sign*(b-y) for a, b in old)
    low, high = min(sign*b for a, b in visits), max(sign*b for a, b in visits)
    periods = 1+max(2, (height-low)//2+1, (high-low)//2+1)
    w = core+R*periods
    assert follow((0, 0, 0, {}), w) is not None
    visited = set()
    black = set()
    x = y = h = 0
    for t, c in enumerate(w):
        if (x, y) not in visited:
            if c == '1':
                assert t < len(w)-len(R)
                black.add((x, y))
            visited.add((x, y))
        h = (h+1-2*int(c)) % 4
        x += (0, 1, 0, -1)[h]
        y += (1, 0, -1, 0)[h]
    # Forward simulation again without relying on any specified read.
    ink = black.copy()
    x = y = h = 0
    letters = []
    for _ in w:
        b = int((x, y) in ink)
        letters.append(str(b))
        ink.symmetric_difference_update({(x, y)})
        h = (h+1-2*b) % 4
        x += (0, 1, 0, -1)[h]
        y += (1, 0, -1, 0)[h]
    assert ''.join(letters) == w
    return (len(black), *(sum(w[t:t+r] not in GOOD[r] for t in range(len(core)))
                        for r in (14, 175, 176, 177, 178)))


def witnesses():
    for w, want in [(T(0)+R*3+T(3), (107, 23, 646, 648, 650, 652)),
                    (T(0)+R*25+T(0)+G*6, (158, 56, 1564, 1572, 1580, 1588)),
                    (T(0)+T(3)+R*2+T(7), (181, 40, 1123, 1126, 1129, 1132))]:
        actual = concrete(w)
        print('Finite witness mass, K, N175..178', *actual)
        assert actual == want


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    tower()
    witnesses()
    print('PASS')
