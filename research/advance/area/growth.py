"""Finite local tables for GROWTH.md. Python 3.10+, no dependencies."""
from __future__ import annotations

from collections import Counter, defaultdict

from construct import W, require


G = [(W*2)[i:i+21] for i in range(104)]
phase = {g: i for i, g in enumerate(G)}
require(len({w[:20] for w in G}) == 104)


def step(z, bit):
    x, y, h = z
    h = (h + 1 + 2*bit) % 4
    return x + (h == 1) - (h == 3), y + (h == 0) - (h == 2), h


def path():
    z = (0, 0, 0)
    for ch in W:
        yield z
        z = step(z, int(ch))
    require(z == (-2, 2, 0))


route = list(path())


def point(j):
    k, i = divmod(j, 104)
    x, y, h = route[i]
    return x - 2*k, y + 2*k, h


def box(points):
    x, y = zip(*points)
    return min(x), max(x), min(y), max(y)


def add(a, z):
    x, y = z[:2]
    return min(a[0], x), max(a[1], x), min(a[2], y), max(a[3], y)


def union(a, b):
    return min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3])


def local_cost(A, K):
    return (max(0, K[0]-A[0]) + max(0, A[1]-K[1]) +
            max(0, K[2]-A[2]) + max(0, A[3]-K[3]))


def replay(i, word, n):
    """Return first bits on the full word, bounding box through position n."""
    z = route[i]
    A = box([z[:2]])
    first, after = {}, {}
    for r, bit in enumerate(map(int, word)):
        p = z[:2]
        if p not in first:
            first[p] = bit
        elif after[p] != bit:
            return None
        after[p] = 1-bit
        z = step(z, bit)
        if r < n:
            A = add(A, z)
    return first, A


def arbitrary():
    maxima = [0]*11
    counts = [0]*11
    prelude = [0]*10
    def visit(z, last, A, K, n, w):
        counts[n] += 1
        maxima[n] = max(maxima[n], local_cost(A, K))
        if n == 10:
            return
        for g in G:
            if any((w+g)[i:i+21] in phase for i in range(n)):
                continue
            result = replay(0, w+g, n)
            if result:
                F, _ = result
                k = box([(0,0)] + [p for p,b in F.items() if b])
                prelude[n] = max(prelude[n], local_cost(A, k))
        p = z[:2]
        for bit in ((1-last[p],) if p in last else (0, 1)):
            nxt = step(z, bit)
            k = add(K, p) if bit and p not in last else K
            visit(nxt, last | {p: bit}, add(A, nxt), k, n+1, w+str(bit))
    visit((0,0,0), {}, (0,)*4, (0,)*4, 0, "")
    require(maxima == [0,1,2,2,2,3,4,4,4,4,4])
    require(max(15*m - 7*i for i,m in enumerate(maxima)) == 18)
    print("arbitrary 0..10", maxima, "word counts", counts)
    print("before one good start", prelude)
    require(max(15*m - 7*i for i,m in enumerate(prelude)) == 9)


def road():
    require(box(z[:2] for z in route) == (-8,0,-1,4))
    max_gap = 0
    for i in range(104):
        prev = [k for k in range(i-4*104, i) if point(k)[:2] == point(i)[:2]]
        if prev:
            require(W[prev[-1] % 104] != W[i])
        if W[i] == "1":
            require(prev)
            max_gap = max(max_gap, i-prev[-1])
    require(max_gap == 116)
    print("preceding visit at every standard black read, max delay", max_gap)


def contexts():
    """i is the phase of the last good start in the first good run."""
    out = [(i,g,0) for i,g in enumerate(G)]
    k = 0
    while k < len(out):
        i, w, e = out[k]
        k += 1
        for bit in "01":
            u = w + bit
            if u[-21:] in phase:
                # The first run was stopped at its last good start.
                if e and replay(i, u, 0):
                    out.append((i, u, e))
            else:
                for bit2 in "01":
                    v = u + bit2
                    if v[-21:] in phase and replay(i, v, 0):
                        out.append((i, v, e+1))
    tally = Counter(e for i,w,e in out)
    require(tally == {0:104, 1:114, 2:14, 3:9})
    require(max(len(w) for i,w,e in out) == 93)
    print("contexts by isolated defects", sorted(tally.items()), "max length 93")
    return out


def cases():
    """(phase, isolated count, gap or 20, word, number of charged steps)."""
    for i, w, e in contexts():
        a = len(w)-21
        g = w[-21:]
        predicted = W[(phase[g]+21) % 104]
        yield i, e, 20, w + str(1-int(predicted)), a+21
        for b in range(2,20):
            for t in G:
                if g[b+1:] != t[:20-b]:
                    continue
                joined = g[:b+1] + t
                if any(joined[k:k+21] in phase for k in range(1,b+1)):
                    continue
                yield i, e, b, w[:a+b+1]+t, a+b+1


CUTOFF = 42*104
LIMIT = CUTOFF+103


def prefix_table(i):
    """All boxes and contacts for the preceding ell steps ending at phase i."""
    initial = box([route[i][:2]])
    A = initial
    table = [(A, initial)]
    nearest = {}
    for ell in range(1,LIMIT+1):
        u = i-ell
        p = point(u)[:2]
        nearest.setdefault(p, (ell, int(W[u % 104])))
        A = add(A, p)
        if ell <= 116+103:
            seen = set()
            K = box([p])
            for k in range(u, i):
                z = point(k)[:2]
                if z not in seen and W[k % 104] == "1":
                    K = add(K, z)
                seen.add(z)
        else:
            x0,x1,y0,y1 = table[ell-104][1]
            K = (x0+2, x1+2, y0-2, y1-2)
        table.append((A, K))
    return table, nearest


def all_prefixes(data, F, A):
    """Maximum local cost over all physically compatible preceding lengths."""
    table, nearest = data
    end = LIMIT
    marks = []
    for p, bit in F.items():
        l, old = nearest.get(p, (LIMIT+1, -1))
        if old == bit:
            end = min(end, l-1)
        if bit:
            marks.append((l, p))
    marks.sort()
    best, cursor, extra = -1, 0, None
    for ell in range(end+1):
        while cursor < len(marks) and marks[cursor][0] <= ell:
            cursor += 1
            extra = None
        if cursor < len(marks) and extra is None:
            extra = box([p for l,p in marks[cursor:]])
        a, k = table[ell]
        if ell >= CUTOFF:
            require(extra is not None)
        K = k if extra is None else union(k, extra)
        best = max(best, local_cost(union(A,a), K))
    return best


def tables():
    by_phase = defaultdict(list)
    for i,e,b,w,n in cases():
        require(len(w) <= 113 and n <= len(w))
        item = replay(i,w,n)
        if item is not None:
            by_phase[i].append((e,b,*item))
    short, long = {}, {}
    ct = Counter()
    for i, entries in by_phase.items():
        data = prefix_table(i)
        for e,b,F,A in entries:
            z = all_prefixes(data, F, A)
            ct[e] += 1
            if b == 20:
                long[e] = max(long.get(e, -1), z)
                require(15*z+18 <= 7*(e+20))
            else:
                k = e+b
                short[k] = max(short.get(k, -1), z)
                require(15*z <= 7*k)
    require(ct == {0:540, 1:396, 2:34, 3:9})
    require(long == {0:7, 1:8, 2:9, 3:9})
    print("compatible tails by isolated defects", sorted(ct.items()))
    print("prefix lengths 0..", LIMIT)
    print("short gap (isolated+gap, growth)", sorted(short.items()))
    print("long gap (isolated, matched growth)", sorted(long.items()))


if __name__ == "__main__":
    arbitrary()
    road()
    tables()
    print("PASS")

