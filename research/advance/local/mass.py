"""Integer checks for mass bounds, including the 8-legal spiral.

Python >=3.10; uses only locality.py and deficit-forbidden.txt in this folder.
No LP solver, compiled extension or training database is used.
"""
from __future__ import annotations
from collections import deque
from itertools import product
from pathlib import Path
from locality import W, DIRECTIONS, factors, on, replay, require

GOOD9 = factors(W, 9)
G = '00001101101011'
C = '0011110011000011001011011'
# A 90-step witness for the sharp ten-factor additive constant from Ke.
WITNESS = ('111101000010110011110011000011001011011010110000110100001011'
           '001111001100001100101101101011')
# Unspecified entry values are just the deficit of the initial eight letters.
ADJUST = {10: -33, 19: 22, 37: -1, 44: -27, 45: 25, 53: 53, 55: 124,
          66: -76, 67: 13, 73: -24, 89: 77, 105: 30, 106: 43, 109: 101,
          133: 20, 173: 100, 217: 78}


def defect(w, r):
    legal = factors(W, r)
    return sum(w[j:j+r] not in legal for j in range(len(w)-r+1))


def loss(w):
    return 2*w.count('1') - len(w)


def deficit(w):
    return 3*len(w) + 26*loss(w)


def physical(n):
    return {s for s in map(''.join, product('01', repeat=n)) if replay(s)}


def loss_bound(edges, rate):
    """Relax each 9-letter arc. Initial weight counts the first full arc."""
    graph = [(w[:-1], w[1:], loss(w[-1]) - rate*(w not in GOOD9))
             for w in sorted(edges)]
    d = {v: -10**6 for u, v, g in graph}
    for u, v, g in graph:
        d[v] = max(d[v], loss(u) + g)
    for _ in range(len(d)):
        changed = False
        for u, v, g in graph:
            if u in d and d[v] < d[u] + g:
                changed = True
                d[v] = d[u] + g
        if not changed:
            break
    for u, v, g in graph:
        require(d[v] >= loss(u)+g and (u not in d or d[v] >= d[u]+g))
    return max(d.values())


def check_loss():
    good, arcs = GOOD9, physical(9)
    require(len(good) == 79 and good <= arcs and len(arcs) == 262)
    require(loss_bound(good, 0) == 4)
    require(loss_bound(arcs, 2) == 5 and loss_bound(arcs, 3) == 4)
    for w, k, b in [('1101101011', 0, 4), ('111101111', 1, 7)]:
        require(replay(w) and defect(w, 9) == k and loss(w) == b)
    require(max(loss(z) for n in range(9) for z in physical(n)) == 6)
    print('loss: symbolic 9-legal <=4; physical <=min(2K+5,3K+4) for length>=9')
    print('loss: maximum over lengths 0..8 = 6')


def check_spiral():
    def box(w):
        points = replay(w)[1]
        u = [x-3*y for x, y in points]
        v = [3*x+y for x, y in points]
        return min(u), max(u), min(v), max(v)
    require(replay(G)[0] == (1, -3, 0) and box(G) == (-1, 13, -8, 3))
    require(replay(C)[0] == (3, 0, 3) and box(C) == (-2, 9, -7, 12))
    for w, seed, h, k in [(G, 6, 0, 1), (C, 8, 1, 0),
                          (G+G, 11, 0, 2), (G+C, 13, 1, 2), (C+G, 13, 1, 2)]:
        result = replay(w)
        require(result and len(on(result[1])) == seed and loss(w) == h)
        require([defect(w, j) for j in (8, 9, 10)] == [0, k, 2*k])
    # Optional finite illustrations. The proof for arbitrary k is geometric.
    w = ''
    for k in range(1, 13):
        w += G*k+C
        t = k*(k+1)//2
        pose, first, last, _ = replay(w)
        require(len(w) == 7*k*k + 32*k)
        require(len(on(first)) == 5*t+7*k+1 and len(on(last)) == 5*t+6*k+1)
        n = t+2*k-1
        require([defect(w, j) for j in (8, 9, 10)] == [0, n, 2*n])
    print('spiral: G,C,GG,GC,CG verified; examples k=1..12 checked')


def entries():
    words = sorted(physical(8))
    a = {z: ADJUST.get(int(z, 2), deficit(z)) for z in words}
    require(len(a) == 154 and sum(a[z] > deficit(z) for z in a) == 17)
    require(all(a[z] >= deficit(z) for z in a))
    require(max(deficit(z) for n in range(8) for z in physical(n)) <= 322)
    return a


def enumerate_short(a):
    """Cover all initial physical 9-legal words to depth 150, dead ends too."""
    c = dict(a)
    adj = {}
    last = {}

    def visit(word, x, y, heading, score):
        n = len(word)
        if n == 8:
            score = a[word]
        if n >= 8:
            end = word[-8:]
            if c[end] < score:
                c[end] = score
        if n == 150:
            adj.setdefault(word[:-1], []).append(word[1:])
            adj.setdefault(word[1:], [])
            return
        z = x, y
        old = last.get(z)
        for b in (0, 1):
            if old is not None and old != b:
                continue
            w = word + str(b)
            if n >= 8 and w[-9:] not in GOOD9:
                continue
            last[z] = 1-b
            h = (heading+1-2*b) % 4
            dx, dy = DIRECTIONS[h]
            visit(w, x+dx, y+dy, h, score+52*b-23)
        if old is None:
            last.pop(z, None)
        else:
            last[z] = old

    visit('', 0, 0, 0, 0)
    require(len(adj) == 157114 and sum(map(len, adj.values())) == 164283)
    require(max(c.values()) == 322)
    print('physical 150 graph: vertices=157114 edges=164283, short maximum=322')
    return c, adj


def extend(adj):
    """Add longest matching proper-prefix memory for 7 genuine obstructions."""
    file = Path(__file__).with_name('deficit-forbidden.txt')
    banned = set(file.read_text(encoding='ascii').splitlines())
    require(sorted(map(len, banned)) == [153, 161, 193, 209, 229, 249, 265])
    for z in banned:
        require(set(z) == set('01') and not defect(z, 9))
        require(not replay(z) and replay(z[:-1]) and replay(z[1:]))
    extra = {z[:k] for z in banned for k in range(150, len(z))}
    base = {z[:149] for z in banned}
    require(base <= adj.keys())
    graph = adj.copy()
    for w in sorted(base | extra):
        links = []
        for v in adj[w[-149:]]:
            y = w+v[-1]
            if any(y.endswith(f) for f in banned):
                continue
            # Every base transition already knows the last 149 letters.
            links.append(next((y[i:] for i in range(len(y)-149)
                               if y[i:] in extra), v))
        graph[w] = links
    print('forbidden=7 extra states=%d vertices=%d edges=%d' %
          (len(extra), len(graph), sum(map(len, graph.values()))))
    return graph


def close_scores(a, c, adj):
    graph = extend(adj)
    initial = {w: a[w[:8]] + deficit(w[8:]) for w in adj}
    score = initial.copy()
    pending = deque(adj)
    queued = set(pending)
    while pending:
        u = pending.popleft()
        queued.remove(u)
        for v in graph[u]:
            candidate = score[u]+(29 if v[-1] == '1' else -23)
            require(candidate <= 322)
            if v not in score or candidate > score[v]:
                score[v] = candidate
                if v not in queued:
                    queued.add(v)
                    pending.append(v)
    # Independently certify every upper-bound inequality at the fixed point.
    require(score.keys() == graph.keys())
    for u, s in initial.items():
        require(score[u] >= s)
    for u, links in graph.items():
        for v in links:
            require(score[v] >= score[u]+deficit(v[-1]))
        c[u[-8:]] = max(c[u[-8:]], score[u])
    require(max(c.values()) == 322)
    print('long maximum=%d maximum over all runs=%d' %
          (max(score.values()), max(c.values())))


def check_deficit():
    a = entries()
    c, adj = enumerate_short(a)
    close_scores(a, c, adj)
    bad = physical(9) - GOOD9
    charge = max(c[w[:-1]] + deficit(w[-1]) - a[w[1:]] for w in bad)
    require(charge == 227 and len(bad) == 183)
    require(replay(WITNESS) and len(WITNESS) == 90 and deficit(WITNESS) == 322)
    require(defect(WITNESS, 9) == defect(WITNESS, 10) == 0)
    print('entries=154 adjusted=17 bad transitions=183 maximum charge=227')
    print('D <= 227*N9 + 322. The physical 90-letter 9-legal witness attains 322.')


if __name__ == '__main__':
    check_loss()
    check_spiral()
    check_deficit()

