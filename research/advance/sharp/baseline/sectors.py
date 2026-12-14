"""Exact one-return envelope by mass and the number of phase-26 visits.

See SECTORS.md.  The second potential only needs the length 180.
"""
from __future__ import annotations

from collections import Counter, deque
from heapq import heappop, heappush
from itertools import product

from returns import (HUB, CUT, R, G, M, TAIL, GOOD, Scan, data, model,
                     pieces, physical, realize, moves, skeleton, add, UNIT)

F = R+R[:93]+'00011011000011000011010110'+R[93:]
T = model('T')
D = model('D')
TEST = (14, 46, 176, 179, 180)


def score(w):
    s = w+TAIL
    return tuple(sum(s[t:t+r] not in GOOD[r] for t in range(len(w))) for r in TEST)


def graph_facts(data):
    edges, words, _ = data
    costs = [tuple(int(w[:r] not in GOOD[r]) for r in TEST) for w in words]
    rev = [[] for _ in edges]
    for i, out in enumerate(edges):
        assert len({words[j][0] for j in out}) == len(out)
        for j in out:
            rev[j].append(i)
    assert all(rev[i] == [i+1] for i in range(HUB, CUT+1))
    assert len(GOOD[20]) == 104
    assert [i for i, w in enumerate(words) if w in GOOD[180]] == list(range(104))
    print('Every return ends via 26 to 16. Unique 20-bit phases and 180-bit states.')
    return edges, words, costs, rev


def potential(tables):
    edges, words, costs, rev = tables
    charge = [v[4]-28*v[0] for v in costs]
    h = [None]*len(edges)
    h[HUB] = h[CUT] = 0
    todo = deque([HUB, CUT])
    pending = set(todo)
    while todo:
        j = todo.popleft()
        pending.remove(j)
        z = h[j]+charge[j]
        for i in rev[j]:
            if i in (HUB, CUT):
                continue
            if h[i] is None or h[i] < z:
                h[i] = z
                if i not in pending:
                    pending.add(i)
                    todo.append(i)
    upper = {HUB: 6, CUT: 4}
    reduced = [[] for _ in edges]
    for i, out in enumerate(edges):
        for j in out:
            if h[j] is not None:
                assert h[i] is not None
                c = upper.get(i, h[i])-charge[j]-h[j]
                assert c >= 0
                reduced[i].append((j, c))
    # Use both boundary vertices as sources. Segments stop on first
    # reaching either of them. Bound twelve suffices for checking all ties.
    dist = {HUB: 0, CUT: 0}
    heap = [(0, HUB), (0, CUT)]
    g = {}
    while heap:
        d, i = heappop(heap)
        if d != dist[i]:
            continue
        g[i] = []
        for j, loss in reduced[i]:
            if d+loss > 12:
                continue
            g[i].append((j, loss))
            if d+loss < dist.get(j, 13):
                dist[j] = d+loss
                heappush(heap, (d+loss, j))
    scan = Scan.__new__(Scan)
    scan.h, scan.words, scan.costs, scan.active, scan.cap = h, words, costs, g, 12
    scan.compress()  # verifies the M increment at every length in TEST
    print('180-potential finite labels and active graph', len(h)-h.count(None),
          len(g), sum(map(len, g.values())))
    ends = scan.filter(CUT)
    assert [(w, c, v) for j, w, c, v in ends if j == HUB] == [(R[:10], 4, (0,)*5)]
    assert {(R[:10]+w+R[10:], c, v) for j, w, c, v in ends if j == CUT} == {
        (w, 11, add((7, 55, 185, 188, 189), UNIT, i)) for w, (i,), _ in pieces('D')}
    scan.cap = 0
    starts = scan.filter(HUB)
    assert {(j, R[:10]+w, c, v) for j, w, c, v in starts} == {
        (CUT, w, 0, add((10, 152, 282, 285, 286), UNIT, i)) for w, (i,), _ in pieces('T')}


def small_mass(tables):
    edges, words, costs, rev = tables
    b = [v[0] for v in costs]
    dist = [None]*len(edges)
    dist[CUT] = 0
    todo = deque([CUT])
    while todo:
        j = todo.popleft()
        v = dist[j]+b[j]
        for i in rev[j]:
            if i in (HUB, CUT):
                continue
            if dist[i] is None or v < dist[i]:
                dist[i] = v
                todo.append(i)
    for i, out in enumerate(edges):
        for j in out:
            if i not in (HUB, CUT) and dist[j] is not None:
                assert dist[i] is not None and dist[i] <= b[j]+dist[j]
    assert min(b[j]+dist[j] for j in edges[CUT] if dist[j] is not None) == 7
    stack = [(HUB, '', 0)]
    raw = 0
    good = []
    while stack:
        i, w, k = stack.pop()
        assert len(w) < 1000
        for j in edges[i]:
            if dist[j] is None or k+b[j]+dist[j] > 9:
                continue
            t = words[j][0]+w
            if j == CUT:
                raw += 1
                if physical(t+TAIL):
                    good.append(R[:10]+t)
            else:
                stack.append((j, t, k+b[j]))
    expected = {0: (R, 0), 6: (G, 4), 7: (F, -23),
                8: (realize(model('C'), (0,)), 2),
                9: (realize(model('B'), (0,)), 3)}
    hist = Counter()
    wins = set()
    for w in good:
        k, lo, _, _, hi = score(w)
        hist[k] += 1
        best, value = expected[k]
        assert hi-28*k <= value
        if hi-28*k == value:
            assert w == best
            assert hi-lo == (134 if k else 0)
            wins.add(k)
    assert wins == set(expected)
    print('Minimum return mass at 26 is 7. Small starts raw and retained',
          raw, sorted(hist.items()))
    at45 = {w: sum((w+TAIL)[j:j+45] not in GOOD[45] for j in range(len(w)))-28*9
            for w in good if score(w)[0] == 9}
    assert max(at45.values()) == -133
    assert {w for w, v in at45.items() if v == -133} == {
        realize(model('B'), (0,)), realize(model('C'), (1,))}
    print('At r=45, K=9, best value -133 at B_0 and C_1.')


def extrema(w, heading=0):
    log, (a, b, h) = moves(w, heading)
    u = [x+y for x, y, _, _ in log]
    return min(u), max(u), a+b, h


def universal(template):
    """Replay all clipped representatives. Only horizontal powers occur."""
    dirs, caps, limits = skeleton(template)
    assert all(v == (1, 0) for v in dirs)
    # In this monotone case each power is a single consecutive layer gap.
    for ns in product(range(caps[0]+1), repeat=len(limits)):
        assert physical(realize(template, ns))


def tail(template):
    # Trial copies with exponent one include every possible y-coordinate.
    w = template.replace('@', M)
    log, (x, y, h) = moves(w)
    visits, (_, dy, d) = moves(R, h)
    assert d == h and abs(dy) == 2
    sign = dy//2
    high = max(sign*(j-y) for i, j, _, _ in log)
    low = min(sign*j for i, j, _, _ in visits)
    n = max(2, 1+(high-low)//2)
    universal(template+R*n)
    return n


def chains():
    d, t, g = D[104:], T[104:], G[104:]
    d0 = realize(d, (0,))
    assert extrema(R) == (-1, 9, 0, 0)
    assert extrema(R, 2) == (-9, 1, 0, 2)
    assert extrema(g) == (-3, 9, -2, 0)
    for k in (0, 1):
        assert extrema(realize(d, (k,))) == (-1, 17+4*k, 8+4*k, 0)
        assert extrema(realize(t, (k,))) == (-1, 24+4*k, 20+4*k, 2)
    for last in (d, t):
        universal(R+d+last)
        universal(R+d+d0+last)
    print('Four two-power tests for arbitrarily many D sectors passed.')
    print('Tail tests for low mass, T and final R/G blocks',
          *(tail(w) for w in [R, G, F, realize(model('C'), (0,)),
                              realize(model('B'), (0,)), T,
                              R+d, R+d+d, R+d+g, R+d+d+g]))


def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    tables = graph_facts(data())
    potential(tables)
    small_mass(tables)
    chains()
    print('PASS')


if __name__ == '__main__':
    main()
