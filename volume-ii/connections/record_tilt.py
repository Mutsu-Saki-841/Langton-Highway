"""Check the reverse-record inequality of record_tilt.md.

All coordinates in this file use ordinary x,y with positive y pointing north.
No numerical bound on the spatial shift or the time period is used.
"""
from collections import Counter
from hashlib import sha256
from math import inf

from replay import STEPS, W, check, step


def windows(axis):
    future = (28, 42)[axis]
    inverse = W[::-1].translate(str.maketrans('01', '10'))
    factors = {(2*inverse)[i:i+8] for i in range(len(inverse))}
    prefixes = {s[:j] for s in factors for j in range(1, 9)}
    nodes = Counter()
    current, first = {}, {}
    result = []

    def prepend(x, y, h, seq, remaining):
        nodes['past'] += 1
        if not remaining:
            result.append(seq)
            return
        dx, dy = STEPS[h]
        x -= dx
        y -= dy
        if x + y >= 0:
            return
        z = (x, y)
        old = first.get(z)
        for b in (0, 1) if old is None else (1 - old,):
            s = str(b) + seq
            if s[:8] not in factors:
                continue
            first[z] = b
            prepend(x, y, (h - 1 + 2*b) % 4, s, remaining - 1)
            if old is None:
                del first[z]
            else:
                first[z] = old

    def append(x, y, h, seq):
        nodes['future'] += 1
        if len(seq) == future:
            nodes['heads'] += 1
            prepend(0, 0, 0, seq, 24)
            return
        z = (x, y)
        old = current.get(z)
        for b in (0, 1) if old is None else (old,):
            s = seq + str(b)
            if s[-8:] not in prefixes:
                continue
            if old is None:
                # On s>=0 every first read in this window is genuine.
                if x + y >= 0 and any(
                    x + y == u + v and (x-u) % 2 == 0
                    and ((z[axis] > (u,v)[axis] and b)
                         or (z[axis] < (u,v)[axis] and a))
                    for (u, v), a in first.items()
                ):
                    continue
                first[z] = b
            current[z] = 1 - b
            append(*step(x, y, h, b), s)
            if old is None:
                del first[z]
                del current[z]
            else:
                current[z] = old

    append(0, 0, 0, '')
    print('axis', 'XY'[axis], 'enumeration', dict(nodes),
          'word length', 24 + future, 'words', len(result))
    payload = '\n'.join(sorted(result)) + '\n'
    print('sorted words, LF, SHA256', sha256(payload.encode('ascii')).hexdigest())
    return result


def signature(seq, axis):
    x = y = h = 0
    earlier = []
    for b in reversed(seq[:24]):
        dx, dy = STEPS[h]
        x -= dx
        y -= dy
        h = (h - 1 + 2*int(b)) % 4
        earlier.append(((x,y)[axis], x+y))
    x = y = h = 0
    delta = None
    seen = set()
    dark = set()
    for b in seq[24:]:
        s = x + y
        if s == 2 and delta is None:
            delta = (x,y)[axis]
        if (x, y) not in seen and s in (0, 1) and b == '1':
            dark.add(((x,y)[axis], s))
        seen.add((x, y))
        earlier.append(((x,y)[axis], s))
        x, y, h = step(x, y, h, int(b))
    profile = tuple(min((x for x, r in earlier if r == s and x%2 == parity),
                        default=inf)
                    for s in range(-6, 0) for parity in range(2))
    return profile, (frozenset(dark), delta)


def phi(kind, axis):
    dark, delta = kind
    if axis:
        return int(delta == 1 and dark in (
            {(0, 1)}, {(0, 1), (1, 1)}, {(0, 0), (0, 1), (1, 1)}))
    return int(delta == 1 and {(0, 0), (1, 1)} <= dark)


def lower_bound(profile, dark, k):
    return min(
        max((x - profile[2*(r - 2*k + 6) + (x - j) % 2] for x, r in dark),
            default=-inf)
        for j in (0, 1)
    )


def certify(rows, axis):
    coeff = (3, 4)[axis]
    heads = {kind for _, kind in rows}
    print('profiles', len({a for a, _ in rows}), 'types', len(heads),
          'potential 1', sum(phi(t, axis) for t in heads), 'rows', len(rows))
    stages = Counter()
    for profile, kind in rows:
        # Assume coeff*(U_i-U_{i-k})+phi_i-phi_{i-k} < k for k=1,2,3.
        # Keep the least possible lower bound on U_i-U_{i-k}.
        floor = 0
        for k in (1, 2, 3):
            options = []
            for prev in heads:
                dark, delta = prev
                lower = lower_bound(profile, dark, k)
                if delta is not None:
                    lower = max(lower, floor + delta)
                if coeff*lower + phi(kind, axis) - phi(prev, axis) < k:
                    options.append(lower)
            if not options:
                stages[k] += 1
                break
            floor = min(options)
        else:
            raise ArithmeticError(('unresolved row', profile, kind))
    print('rows rejected after 1,2,3 predecessors:', *[stages[k] for k in (1, 2, 3)])


if __name__ == '__main__':
    for axis in (0, 1):
        words = windows(axis)
        check(bool(words), 'empty enumeration')
        certify({signature(w, axis) for w in words}, axis)
