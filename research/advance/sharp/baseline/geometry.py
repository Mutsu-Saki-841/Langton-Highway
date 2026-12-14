"""Physical checks for words with independent axial powers.

Every '@' stands for M^n with its own nonnegative n.  See BASELINE.md
for the proof of the finite clipping rule.  No simulation cutoff is used.
"""
from __future__ import annotations

from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gate import M
from optimal import moves


def realize(template, ns):
    parts = template.split('@')
    assert len(parts) == len(ns) + 1 and min(ns, default=0) >= 0
    return parts[0] + ''.join(M*n + w for n, w in zip(ns, parts[1:]))


def physical(word):
    # Positions in these finite checks are small integers.  h = 0 is north.
    directions = ((0, 1), (1, 0), (0, -1), (-1, 0))
    cells = {}
    x = y = h = 0
    for c in word:
        if cells.get((x, y)) == c:
            return False
        cells[x, y] = c
        h = (h + (1 if c == '0' else -1)) % 4
        dx, dy = directions[h]
        x += dx
        y += dy
    return True


def skeleton(template):
    """Return signed axial unit vectors, clipping gaps, and exponent bounds."""
    parts = template.split('@')
    sites = []
    signs = []
    x = y = h = 0

    def log(word):
        visits, (dx, dy, d) = moves(word, h)
        sites.extend((x+i, y+j) for i, j, _, _ in visits)
        return x+dx, y+dy, d

    for t, part in enumerate(parts):
        x, y, h = log(part)
        if t + 1 < len(parts):
            a, b, d = log(M)  # Include these sites but do not advance.
            assert d == h and (a-x, b-y) in ((4, 0), (-4, 0), (0, 4), (0, -4))
            signs.append(((a-x)//4, (b-y)//4))
    caps = tuple((max(axis)-min(axis))//4+2 for axis in zip(*sites))
    limits = tuple(caps[t]*sum(abs(v[t]) for v in signs)
                   for v in signs for t in [int(v[1] != 0)])
    return tuple(signs), caps, limits


def box(limits):
    return product(*(range(limit+1) for limit in limits))


@lru_cache(4096)
def possible(template):
    if '@' not in template:
        return physical(template)
    return any(physical(realize(template, ns))
               for ns in box(skeleton(template)[2]))


def obstruction(template):
    """Return the power count of an impossible factor, or None.

    A factor uses complete consecutive literal parts, including the powers
    between them.  Only factors with at most two variable powers are tried.
    This is a sufficient rejection test for longer templates.
    """
    parts = template.split('@')
    for d in range(min(len(parts), 3)):
        for i in range(len(parts)-d):
            if not possible('@'.join(parts[i:i+d+1])):
                return d
    return None
