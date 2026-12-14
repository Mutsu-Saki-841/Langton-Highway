"""Direct ant and infinite continuation checks for the budget-200 example."""

from collections import Counter


def walk(m, x, y, onset):
    black = {complex(x+i%4, y+i//4) for i in range(16) if m >> i & 1}
    q, h = 0j, 1j
    tile = set()
    bits = bytearray()
    for t in range(onset+104):
        if t == onset:
            start, incoming, old = q, h, black.copy()
        if t >= onset:
            tile.add(q)
        b = q in black
        bits.append(b)
        black.symmetric_difference_update({q})
        h *= 1j if b else -1j
        q += h
    d = q-start
    assert incoming == h and abs(d.real) == abs(d.imag) == 2
    assert bits[onset-1] != bits[onset+103]
    # After reflecting coordinates, the displacement is (2,2).
    # A forward ray has constant (u-v,u mod 2) and strictly increasing u.
    def label(z):
        u = int(z.real)*(int(d.real)//2)
        v = int(z.imag)*(int(d.imag)//2)
        return (u-v, u % 2), u
    lower = {}
    for z in tile:
        key, u = label(z)
        lower[key] = min(u, lower.get(key, u))
    for z in black ^ {z+d for z in old}:
        key, u = label(z)
        assert key not in lower or u <= lower[key], "future interference"
    return bytes(bits)


def replay(cases):
    w = walk(0, 0, 0, 9977)[9977:]
    stream = w*2
    phases = {stream[i:i+20]: i for i in range(104)}
    good = {stream[i:i+5] for i in range(104)}
    assert len(phases) == 104
    unique = set()
    for c, n in cases:
        assert n >= 0 and (n == 0 or c.mobile)
        moving = [t+104*n for t in c.mobile]
        expected = Counter(dict(c.fixed)) + Counter(moving)
        unique.add((c.m, c.x-2*n, c.y-2*n, c.a+sum(moving), tuple(sorted(expected.items()))))
    assert len(unique) == len({u[:3] for u in unique}) == 318
    for m, x, y, e, expected in sorted(unique):
        bits = walk(m, x, y, e)
        assert bits[e:] in stream
        assert sum(bits[i:i+5] not in good for i in range(e)) == 200
        found = Counter()
        begin = last = None
        for i in range(e+1):
            j = phases.get(bits[i:i+20]) if i < e else None
            if last is not None and j != (last+1) % 104:
                found[i+20-begin] += 1
                begin = None
            if j is not None and begin is None:
                begin = i
            last = j
        assert tuple(sorted(found.items())) == expected, (m,x,y,e)
    print("Direct seed replays, distinct placements", len(unique))

