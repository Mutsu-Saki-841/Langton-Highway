from collections import defaultdict, deque
from functools import lru_cache
from tables import W, A, B, C, D, M, T22, inputs
from three import machine
GOOD = {k: {(W * 2)[i:i + k] for i in range(len(W))} for k in range(1, 13)}
bans, rules = inputs()

def lang(fam):
    n, x, p, mid, q, z = fam
    rphase = 2 if n == 2 else 3
    return (z, rphase, x, p, mid, q)
origin = frozenset(map(lang, rules))

@lru_cache(None)
def follow(task):
    """Partial tasks are identified by the word still to read and their continuation."""
    w, arm, x, p, mid, q = task
    if len(w) > 1:
        return ((w[:-1], arm, x, p, mid, q),)
    if arm == 0:
        return None
    ans = []
    if arm == 3:
        for block in (C, T22):
            ans.append((block, 3, x, p, mid, q))
        ans.append((D + B, 2, x, p, mid, q))
    if arm == 2:
        for block in (C, T22):
            ans.append((block, 2, x, p, mid, q))
        if q != 0:
            ans.append((B, 2, x, p, mid, max(-1, q - 1)))
        if q in (-1, 0):
            ans.append((mid, 1, x, p, None, None))
    if arm == 1:
        ans.append((C, 1, x, p, None, None))
        if p != 0:
            ans.append((B, 1, x, max(-1, p - 1), None, None))
        if p in (-1, 0):
            ans.append((x, 0, None, None, None, None))
    return tuple(ans)
fids = {origin: 0}
flist = [origin]

@lru_cache(None)
def back(pos, b):
    pending = set()
    for task in flist[pos]:
        if task[0][-1] != b:
            continue
        nxt = follow(task)
        if nxt is None:
            return -1
        pending.update(nxt)
    new = origin | pending
    if new not in fids:
        fids[new] = len(flist)
        flist.append(new)
    return fids[new]
keys = set()
for w in list(bans) + list(GOOD[12]):
    for i in range(len(w) + 1):
        keys.add(w[i:])
assert set.union(*(set(GOOD[k]) for k in range(1, 13))) <= keys

@lru_cache(None)
def litt(a, b):
    """Explicit longest prefix over the finite suffix vocabulary."""
    new = b + a
    if any((new.startswith(s) for s in bans)):
        return None
    return max((new[:i] for i in range(len(new) + 1) if new[:i] in keys), key=len)
start, step = machine(rules)

def pred(s, b):
    """Product of an independent residual NFA and the production bit vector."""
    a, r, o = s
    l = litt(a, b)
    f = back(r, b)
    g = step(b, o)
    assert (f < 0) == (g is None)
    return None if l is None or f < 0 else (l, f, g)
roots = []
for i in range(104):
    phase = W[i:] + W[:i]
    s = ('', 0, start)
    for _ in range(20):
        t = s
        for b in phase[::-1]:
            t = pred(t, b)
            assert t is not None
        if s == t:
            break
        s = t
    else:
        raise AssertionError()
    roots.append(s)
nodes = list(roots)
ids = {s: i for i, s in enumerate(nodes)}
edges = []
for s in nodes:
    dst = []
    for b in '01':
        v = pred(s, b)
        if v is None:
            continue
        if v not in ids:
            ids[v] = len(nodes)
            nodes.append(v)
        dst.append(ids[v])
    edges.append(dst)
print('product graph', len(nodes), sum(map(len, edges)), len(flist), flush=True)
mapping = {}
for l, f, g in nodes:
    assert mapping.setdefault((l, g), f) == f
assert len(mapping) == len(nodes) == 68137 and sum(map(len, edges)) == 124889
project = lambda n: (n[0], n[1])
quotient = {}
for i, s in enumerate(nodes):
    dest = tuple((project(nodes[j]) for j in edges[i]))
    assert quotient.setdefault(project(s), dest) == dest
nodes = list(quotient)
ids = {s: i for i, s in enumerate(nodes)}
assert [ids[project(r)] for r in roots] == list(range(104))
edges = [[ids[t] for t in quotient[s]] for s in nodes]
print('residual NFA quotient', len(nodes), sum(map(len, edges)))
assert len(nodes) == 68115 and sum(map(len, edges)) == 124847
for k, p in [(10, 16), (11, 9)]:
    cost = [p * int(w[:k] not in GOOD[k]) - 5 * int(w[:12] not in GOOD[12]) for w, _ in nodes]
    dist = [0] * 104 + [10 ** 20] * (len(nodes) - 104)
    todo = deque(range(104))
    while todo:
        i = todo.popleft()
        for j in edges[i]:
            if dist[i] + cost[j] < dist[j]:
                dist[j] = dist[i] + cost[j]
                assert dist[j] >= 0
                todo.append(j)
    assert max(dist) < 10 ** 20 and all((dist[i] + cost[j] >= dist[j] for i, e in enumerate(edges) for j in e))
    assert max(dist) == (86 if k == 10 else 51)
    print('denominator', k, 'largest distance', max(dist))
for letters in ('ACD', 'ACDBCCCCCDB'):
    prefix = '011' + M + ''.join((dict(A=A, B=B, C=C, D=D)[x] for x in letters)) + B[:-1]
    tail = W[16:] + W[:16]
    pos = 0j
    h = 1j
    known = set()
    last = {}
    seed = set()

    def read(c):
        global pos, h
        if pos in last:
            assert c != last[pos]
        elif c == '1':
            seed.add(pos)
        last[pos] = c
        h *= 1j if c == '1' else -1j
        pos += h
    for bit in prefix:
        read(bit)
    a = pos
    initial_h = h
    for bit in tail:
        read(bit)
    drift = pos - a
    assert h == initial_h and drift.real ** 2 + drift.imag ** 2 == 8
    for _ in range(10):
        old = set(seed)
        for bit in tail:
            read(bit)
    assert old == seed
    board = set(seed)
    pos = 0j
    h = 1j

    def replay(c):
        global pos, h
        assert (pos in board) == (c == '1')
        board.symmetric_difference_update([pos])
        h *= 1j if c == '1' else -1j
        pos += h
    for c in prefix:
        replay(c)
    for n in range(12):
        before = set(board)
        sites = set()
        for c in tail:
            sites.add(pos)
            replay(c)
        diff = before ^ {z - drift for z in board}
        if all(((v - z) / drift != int(((v - z) / drift).real) or ((v - z) / drift).real < 0 for z in sites for v in diff)):
            break
    else:
        raise AssertionError()
    counts = [sum(((prefix + tail)[i:i + k] not in GOOD[k] for i in range(len(prefix)))) for k in range(9, 13)]
    assert n == 0
    assert (len(seed), counts) == ((36, [1, 3, 5, 9]) if letters == 'ACD' else (78, [1, 5, 9, 16]))
    print('seed', letters, len(seed), counts, 'direct induction at', n)
