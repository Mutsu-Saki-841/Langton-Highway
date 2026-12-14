"""First-return classification at the baseline rates for 175 <= r <= 178.

Python >= 3.10.  Run with assertions enabled.  Only the standard library and
the supplied files in this project are used.  No saved graph is needed.
"""
from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass
from heapq import heappush, heappop
from itertools import product

from geometry import M, moves, realize, physical, skeleton, box, obstruction
from gate import R, G, P, Z
from optimal import GOOD, graph, potentials

HUB, CUT = 16, 26
AXES = {43340: 30333, 46668: 33972}
LENGTHS = (14, 175, 176, 177, 178)
ZERO = (0,)*5
UNIT = (1, 28, 28, 28, 28)
TAIL = (R*2)[:180]


def add(a, b, n=1):
    return tuple(x+n*y for x, y in zip(a, b))


def q(v):
    return v[2]-28*v[0]


def direct(w):
    s = w+TAIL
    return tuple(sum(s[j:j+r] not in GOOD[r] for j in range(len(w)))
                 for r in LENGTHS)


def data():
    edges, _, words = graph(include_history=True)
    assert (len(edges), sum(map(len, edges))) == (69931, 102357)
    assert words[HUB] == TAIL and words[CUT] == (R*2)[10:190]
    costs = [tuple(int(w[:r] not in GOOD[r]) for r in LENGTHS) for w in words]
    assert all(v[1] <= v[2] for v in costs)
    for a in (2, 3):
        # Verify labels on every edge for 6*(N_{r+1}-N_r)-K <= 0.
        labels = potentials(edges, [6*(v[a+1]-v[a])-v[0] for v in costs])
        print('Marginal after', LENGTHS[a], 'minimum label and pops', *labels)
    return edges, words, costs


@dataclass
class Arc:
    end: int
    loss: int
    path: tuple
    word: str
    cost: tuple


class Scan:
    """An upper potential to the next return or an allowed stop."""
    def __init__(self, data, partial=False):
        edges, words, costs = data
        self.words, self.costs = words, costs
        charge = [q(v) for v in costs]
        rev = [[] for _ in edges]
        for i, out in enumerate(edges):
            if i != HUB:
                for j in out:
                    rev[j].append(i)
        h = [0 if partial or i == HUB else None for i in range(len(edges))]
        queue = deque(i for i, v in enumerate(h) if v is not None)
        pending = set(queue)
        while queue:
            j = queue.popleft()
            pending.remove(j)
            t = h[j]+charge[j]
            for i in rev[j]:
                if h[i] is None or h[i] < t:
                    h[i] = t
                    if i not in pending:
                        queue.append(i)
                        pending.add(i)
        assert h[HUB] == h[CUT] == 0
        if partial:
            assert min(h) == 0
        top = max(charge[j]+h[j] for j in edges[HUB] if h[j] is not None)
        assert top == 2
        reduced = [[] for _ in edges]
        for i, out in enumerate(edges):
            for j in out:
                if h[j] is not None:
                    assert h[i] is not None
                    diff = (top if i == HUB else h[i])-charge[j]-h[j]
                    assert diff >= 0
                    reduced[i].append((j, diff))

        self.cap = top-(1 if partial else -10)
        dist = {HUB: 0}
        heap = [(0, HUB)]
        self.active = {}
        while heap:
            d, i = heappop(heap)
            if d != dist[i]:
                continue
            self.active[i] = []
            for j, c in reduced[i]:
                if d+c > self.cap:
                    continue
                self.active[i].append((j, c))
                if d+c < dist.get(j, self.cap+1):
                    dist[j] = d+c
                    heappush(heap, (d+c, j))
        self.h = h
        self.compress()
        print('Partial' if partial else 'Full', 'finite labels, active V/E, junctions',
              len(h)-h.count(None), len(self.active),
              sum(map(len, self.active.values())), len(self.arcs))

    def compress(self):
        g = self.active
        indeg = Counter(j for out in g.values() for j, _ in out)
        ends = {i for i in g if indeg[i] != 1 or len(g[i]) != 1}
        ends.update((HUB, CUT))
        self.arcs = {i: [] for i in ends}
        for i, arcs in self.arcs.items():
            for j, c in g[i]:
                path = []
                cost = ZERO
                while True:
                    path.append(j)
                    cost = add(cost, self.costs[j])
                    if j in ends:
                        break
                    assert len(path) <= len(g)
                    j, d = g[j][0]
                    c += d
                w = ''.join(self.words[x][0] for x in reversed(path))
                arcs.append(Arc(j, c, tuple(path), w, cost))
        assert sum(len(e.path) for out in self.arcs.values() for e in out) == \
            sum(map(len, g.values()))
        for i, j in AXES.items():
            a, = (e for e in self.arcs[i] if e.end == j)
            b, = self.arcs[j]
            assert b.end == i and a.loss == b.loss == 0
            assert b.word+a.word == M and add(a.cost, b.cost) == UNIT
            assert min(self.h[x] for x in a.path+b.path) > self.cap

    def segments(self, origin):
        stack = [(origin, '', 0, ZERO, 0)]
        while stack:
            i, w, c, k, depth = stack.pop()
            # This check makes unexpected residual cycles a hard failure.
            assert depth < 100
            if i in AXES:
                w = '@'+w
            for e in self.arcs[i]:
                if e.end == AXES.get(i) or c+e.loss > self.cap:
                    continue
                a = e.end, e.word+w, c+e.loss, add(k, e.cost)
                if e.end in (HUB, CUT):
                    yield a
                else:
                    stack.append((*a, depth+1))

    def filter(self, origin):
        hist = Counter()
        kept = []
        for e, w, c, v in self.segments(origin):
            obstruction_size = obstruction(w+self.words[origin])
            hist[obstruction_size] += 1
            if obstruction_size is None:
                assert w.count('@') <= 2
                kept.append((e, w, c, v))
        print('Origin', origin, 'raw, rejected 0/1/2, kept', sum(hist.values()),
              hist[0], hist[1], hist[2], len(kept))
        return kept

    def full(self):
        starts = self.filter(HUB)
        ends = self.filter(CUT)
        assert len(starts) == 28 and all(j == CUT for j, *_ in starts)
        exit_arc, = (e for e in ends if e[0] == HUB)
        assert exit_arc == (HUB, R[:10], 0, ZERO)
        loops = [e for e in ends if e[0] == CUT]
        assert len(loops) == 3 and all(c == 11 for j, w, c, v in loops)
        assert 2*11 > self.cap
        # These also give a family exactly one unit below the cutoff.
        assert (CUT, R[10:], 2, ZERO) in starts
        assert {(R[:10]+w+R[10:], v) for _, w, _, v in loops} == {
            (w, add((7, 184, 185, 186, 187), UNIT, i))
            for w, (i,), _ in pieces('D')}
        out = {}
        for _, a, c, v in starts:
            for _, b, d, u in loops+[(CUT, '', 0, ZERO)]:
                if c+d > self.cap:
                    continue
                w = R[:10]+b+a
                assert w not in out and q(add(v, u)) == 2-c-d
                out[w] = add(v, u)
        return out

    def fragments(self, full):
        # A second CUT would give a zero-loss CUT loop in the full scan.
        for i, out in self.active.items():
            assert all((j, 0) in full.active[i] and c == 0 for j, c in out)
        stack = [(HUB, '', ZERO, False, 0)]
        kept = {}
        failures = 0
        while stack:
            i, w, v, seen, depth = stack.pop()
            assert depth < 100
            if i in AXES:
                w = '@'+w
            for e in self.arcs[i]:
                if e.end == AXES.get(i):
                    continue
                t, u, checked = w, v, False
                for j in e.path:
                    if j == HUB or (j == CUT and seen):
                        break
                    t, u = self.words[j][0]+t, add(u, self.costs[j])
                    assert q(u) == 2-self.h[j]
                    if q(u) <= 0:
                        continue
                    if not checked and obstruction(t+TAIL) is not None:
                        # All further prefixes contain this impossible suffix.
                        failures += 1
                        break
                    checked = True
                    assert t not in kept
                    kept[t] = u
                else:
                    stack.append((e.end, t, u, seen or e.end == CUT, depth+1))
        print('Partial rejected branches and retained patterns', failures, len(kept))
        return kept


# A nominal pattern has one '@' per independent exponent, in reading order.
ATOMS = {
    'R': R, 'G': G, 'T': P+'@'+Z,
    'B': P+'@'+M*3+'110100001011001111001100001100101101011000011011000',
    'C': P+'@'+M*2+'1101000010110011110011000011001011000011011000',
    'D': P+'@'+M+M[:20]+R[9:],
}
FAMILIES = ('R', 'G', 'T', 'B', 'GT', 'C', 'GB', 'BT', 'GC', 'BB',
            'BC', 'CT', 'DT')
LOWER = {'BT': 4, 'BB': 3, 'BC': 2}


def model(name):
    assert all(ATOMS[t].startswith(R) for t in name)
    return ATOMS[name[0]]+''.join(ATOMS[t][104:] for t in name[1:])


def pieces(name):
    # T,B split into 0 and >=1. C,D split into 0, 1, and >=2.
    parts = model(name).split('@')
    split = tuple(1 if c in 'TB' else 2 for c in name if c in 'TBCD')
    assert len(parts) == len(split)+1
    for offsets in product(*(range(z+1) for z in split)):
        free = tuple(a == b for a, b in zip(offsets, split))
        w = parts[0]+''.join(('@' if f else '')+M*n+p
                             for n, f, p in zip(offsets, free, parts[1:]))
        yield w, offsets, free


def check_models(found):
    rows = []
    tests = 0
    residues = set()
    print('Family length K q176 marginal x y h axial unit vectors')
    for name in FAMILIES:
        a = model(name)
        literal = a.replace('@', '')
        if '@' in a:
            assert len(literal) > len(G) and len(literal) % 28 not in residues
            residues.add(len(literal) % 28)
        if a.count('@') == 2:
            middle = a.split('@')[1]
            assert any(c != M[t % 28] for t, c in enumerate(middle))
        v = direct(literal)
        slope = v[2]-v[1]
        assert v[3]-v[2] == v[4]-v[3] == slope
        signs = skeleton(a)[0]
        print(name, len(literal), v[0], q(v), slope, *moves(literal)[1], signs)
        row = []
        for w, offsets, free in pieces(name):
            if w not in found:
                assert name in LOWER and not free[1]
                assert offsets[1]-offsets[0] < LOWER[name]
                continue
            assert found.pop(w) == add(v, UNIT, sum(offsets))
            dirs, caps, limits = skeleton(w+TAIL)
            assert dirs == tuple(d for d, f in zip(signs, free) if f)
            if name in LOWER:
                # The proposed lower bound depends on a difference of two
                # x-levels. Clipping cannot move it across the threshold.
                assert signs == ((1, 0), (-1, 0))
                assert abs(LOWER[name]-offsets[1]+offsets[0]) < caps[0]
            hit = False
            for ns in box(limits):
                it = iter(ns)
                ij = tuple(b+(next(it) if f else 0) for b, f in zip(offsets, free))
                good = name not in LOWER or ij[1]-ij[0] >= LOWER[name]
                assert physical(realize(w+TAIL, ns)) == good
                hit |= good
                tests += 1
            assert hit
            row.append((offsets, free))
        rows.append(len(row))
    assert not found and sum(rows) == 34
    print('Full pattern counts', *rows, 'representative replays', tests)


def check_fragments(found):
    for w, (i,), _ in pieces('T'):
        for s in range(1, 80):
            v = (10+i, *(r+106+28*i-max(0, s+r-254) for r in LENGTHS[1:]))
            assert found.pop(w[s:]) == v
    assert not found


def finite_counts():
    """Direct checks by literal strings for the two finite sublists."""
    for r, d, total, frags in [(177, 6, 385, 618), (178, 3, 121, 152)]:
        records = set()
        counts = []
        for name in FAMILIES:
            template = model(name)
            v = direct(template.replace('@', ''))
            base = d*(v[r-174]-28*v[0])-v[0]
            count = 0
            for ns in product(range(base+10*d+1), repeat=template.count('@')):
                if base-sum(ns) < -10*d:
                    continue
                if name in LOWER and ns[1]-ns[0] < LOWER[name]:
                    continue
                literal = realize(template, ns)
                assert literal not in records and physical(literal+TAIL)
                assert direct(literal) == add(v, UNIT, sum(ns))
                records.add(literal)
                count += 1
            counts.append(count)
        assert len(records) == total
        stops = set()
        for i, s in product(range(9), range(1, 80)):
            value = d*(r-174-max(0, s+r-254))-10-i
            if value > 0:
                w = realize(model('T'), (i,))[s:]
                assert w not in stops
                stops.add(w)
        assert len(stops) == frags
        print(r, 'full by family', *counts, 'total', total, 'positive fragments', frags)


def witness_check(data):
    """Extend each admissible pattern to an actual finite-support trajectory."""
    log, (dx, dy, h) = moves(R)
    assert (dx, dy, h) == (2, -2, 0)
    ys = [y for x, y, t, c in log]
    period_cut = (max(ys)-min(ys))//abs(dy)+1
    assert period_cut == 4 and physical(R*(period_cut+1))
    seen = set()
    for x, y, t, c in moves(R*(period_cut+1))[0]:
        if t >= period_cut*len(R) and (x, y) not in seen:
            assert c == 0
        seen.add((x, y))

    # A common completion for every CT. Check the *full* hub state,
    # including both filters, by following actual graph edges.
    repair = (R*2)[:200]+'110110010000100101'
    edges, words, _ = data
    u = HUB
    for t, bit in enumerate(reversed(repair), start=1):
        u, = (j for j in edges[u] if words[j][0] == bit)
        assert (u == HUB) == (t == len(repair))
    assert moves(repair)[1] == (3, -9, 2)
    assert direct(repair) == (23, 185, 186, 187, 188)

    def completion(template, lower=None, skip_zero=False):
        # Compare earlier sites to the new endpoint projected onto the
        # signed y-axis of forward drift. Each earlier axial power points
        # weakly forward, so 0/1 copies suffice for the upper envelope.
        k = template.count('@')
        logs = [moves(realize(template, ns)) for ns in product((0, 1), repeat=k)]
        h = logs[0][1][2]
        tail, (dx, dy, d) = moves(R, h)
        assert d == h and abs(dy) == 2
        sign = dy//2
        assert all(j*sign >= 0 for i, j in skeleton(template)[0])
        high = max((j-y)*sign for path, (x, y, _) in logs for i, j, _, _ in path)
        low = min(j*sign for i, j, _, _ in tail)
        periods = max(0, (high-low)//2+1)
        assert periods >= 2
        check = template+R*periods
        dirs, caps, limits = skeleton(check)
        if lower is not None:
            assert dirs == ((1, 0), (-1, 0)) and lower < caps[0]
        for ns in box(limits):
            if lower is not None and ns[1]-ns[0] < lower:
                continue
            if skip_zero and ns == (0,):
                continue
            assert physical(realize(check, ns))
        return periods

    periods = []
    for name in FAMILIES:
        w = model(name)+(repair if name == 'CT' else '')
        periods.append(completion(w, LOWER.get(name), name == 'GT'))
    special = realize(model('GT'), (0,))
    assert physical(special+(R*3)[:263]) and not physical(special+(R*3)[:264])
    periods.append(completion(special+G))
    print('Tail periods by family (GT positive index), then GT_0+G', *periods)
    print('Tail periods for D just below the cutoff', completion(model('D')))


def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    x = data()
    full = Scan(x)
    candidates = full.full()
    print('Full patterns prior to checking the inequalities', len(candidates))
    check_models(candidates)
    part = Scan(x, partial=True)
    check_fragments(part.fragments(full))
    finite_counts()
    witness_check(x)
    print('PASS')


if __name__ == '__main__':
    main()
