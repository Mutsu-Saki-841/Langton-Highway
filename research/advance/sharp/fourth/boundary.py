"""Endpoint conditions at the low-charge cuts for the 177-bit line."""
from collections import Counter
from functools import lru_cache
from neighbor import V
from arms import initial, left_g, lower_tip, advance, piece
from direct import R, G, T, P, M, B


def C(i):
    return P+M*(2+i)+'1101000010110011110011000011001011000011011000'


def GT(i):
    return G+T(i)[104:]


@lru_cache(None)
def patch(side, w):
    # Pairs are (required color, exposed color) in the direction of growth.
    if side < 0:
        dx, dy, _, raw = piece(w, -1)
        return dx, dy, tuple((x, y, b, a) for x, y, a, b in raw)
    dx, dy, _, raw = piece(w, 0)  # start south by rotating the entire log
    return -dx, -dy, tuple((-x, -y, a, b) for x, y, a, b in raw)


def test(left, right, margin, incoming, include_infinite=False):
    # Every site has a distinct bit. Negative y down to -margin is kept.
    width = 384
    top = 32
    guard = sum(1 << (row*width+width-t) for row in range(top+margin+1)
                for t in range(1, 6))

    def bit(x, y):
        if y < -margin:
            return 0
        assert -width//2 <= x < width//2-5 and y <= top
        return 1 << ((y+margin)*width+x+width//2)

    def project(cells, x, y, index):
        m = [0, 0]
        for (a, b), pair in cells:
            m[pair[index]] |= bit(a-x, b-y)
        return tuple(m)

    @lru_cache(1024)
    def needed(side, word, x=0, y=0):
        masks = [0, 0]
        for a, b, c, _ in patch(side, word)[2]:
            masks[c] |= bit(a+x, b+y)
        return tuple(masks)

    choices = {-1: left, 1: right}
    ends = {}
    leg = {}
    for side in (-1, 1):
        ends[side] = [(key, w, *needed(side, w)) for key, w in choices[side]]
        leg[side] = []
        for w in (R, G):
            dx, dy, cc = patch(side, w)
            assert (dx, dy) == ((-2, 2) if w == R else (-5, 7))
            out = [0, 0]
            for a, b, _, v in cc:
                out[v] |= bit(a, b)
            leg[side].append((int(w == G), *needed(side, w), *out, width*dy+dx))
        for w in [R, G]+[word for _, word in choices[side]]:
            assert min(y for x, y, a, b in patch(side, w)[2]) >= -margin

    # Two arms open. Only scores up to 6 are tested.
    states = [initial(i, margin) for i in range(4)]
    seen = set(states)
    pending = []
    ids = {}

    def insert(state):
        if state not in ids:
            ids[state] = len(pending)
            pending.append(state)
        return ids[state]

    for s in states:
        x, y, h, cells = s
        side = lower_tip(s, False)
        tx, ty, ax, ay = (x, y, 0, 0) if side > 0 else (0, 0, x, y)
        m0, m1 = project(cells, tx, ty, int(side > 0))
        p0, p1 = project(cells, ax, ay, int(side < 0))
        for key, w, r0, r1 in ends[side]:
            if r0 & m1 or r1 & m0:
                continue
            # Closing one side does not change the colors exposed towards
            # the other side at any already known site. For a new site use
            # the entry color of the stopping block in its growth direction.
            n0, n1 = needed(side, w, tx-ax, ty-ay)
            insert((-side, h, bool(left_g(s)), key,
                    p0 | (n0 & ~p1), p1 | (n1 & ~p0)))
        for w in (R, G):
            if side > 0 and h+int(w == G) > 6:
                continue
            new = advance(s, side, w, margin)
            if new is not None and new not in seen:
                states.append(new)
                seen.add(new)
    both = len(states)
    del states, seen

    # One arm open. The origin follows its tip.
    hits = Counter()
    pure = {}
    for i, (side, h, g, key, m0, m1) in enumerate(pending):
        assert not (m0 & m1)
        for mark, w, r0, r1 in ends[side]:
            if r0 & m1 or r1 & m0:
                continue
            first, last = (mark, key) if side < 0 else (key, mark)
            if not incoming:
                first = int(g or first)  # predecessor score is positive
            hits[first, last, h] += 1
        for cost, r0, r1, e0, e1, shift in leg[side]:
            if r0 & m1 or r1 & m0 or (side > 0 and h+cost > 6):
                continue
            # Renormalizing translates x to the right by at most five
            # units. No horizontal coordinate can wrap to another row.
            assert not (guard & (m0 | m1 | e0 | e1))
            z0 = ((m0 & ~r0) | e0) >> shift
            z1 = ((m1 & ~r1) | e1) >> shift
            j = insert((side, h+(cost if side > 0 else 0),
                        g or (side < 0 and bool(cost)), key, z0, z1))
            if side > 0 and cost == 0:
                pure[i] = j
    # An infinite right leg is eventually all R. The deterministic R
    # successor must eventually repeat an open state.
    loops = set()
    if incoming or include_infinite:
        for i in pure:
            path = set()
            while i in pure and i not in path:
                path.add(i)
                i = pure[i]
            if i in path:
                side, h, g, key, _, _ = pending[i]
                assert side > 0
                loops.add((key if incoming else int(key or g), h))
    print('Incoming' if incoming else 'Outgoing', 'margin, both open, one open',
          margin, both, len(pending))
    print('Compatible endpoint classes', sorted(hits), 'infinite legs', sorted(loops))
    return set(hits), loops


def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    turns = [(int(i > 0), T(i)[79:]) for i in range(26)]
    exits = [('B', B(i)+V) for i in range(11)]
    exits += [('C', C(i)+V) for i in range(6)]
    exits += [('GT', GT(i)+V) for i in range(4)]
    hits, _ = test(turns, exits, 8, False)
    assert hits == {(0, 'B', 6), (0, 'C', 6), (0, 'GT', 6), (1, 'GT', 6)}
    entries = [('B', B(i)) for i in range(4)]+[('GT', T(0)[104:])]
    assert GT(0).endswith(T(0)[104:])
    hits, loops = test(entries, [('T', T(i)) for i in range(26)], 4, True)
    assert hits == {('GT', 'T', 6)} and loops == {('GT', 6)}
    print('PASS')


if __name__ == '__main__':
    main()
