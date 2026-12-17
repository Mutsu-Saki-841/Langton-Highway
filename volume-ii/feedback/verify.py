"""Finite regression checks for the two proofs. Python 3.10+, no dependencies.

Run python -B verify.py.  The assertions below test finite cases only.
W and A,B are the exact turn words in Langton-Highway/research/advance/area/SQUARE.md.
"""
from collections import Counter
from itertools import product
from random import Random
from math import comb

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
A = W[:14] + ("1011000011010000100100001111010000100001111010000101100001101"
              "000010000111101000010111100001011110000101101100001101000010") + W[25:]
B = W[:62] + "1000010010000100100001001000010010000101100001100001" + W
STEP = ((0, 1), (1, 0), (0, -1), (-1, 0))


def check(ok, *info):
    if not ok:
        raise AssertionError(info)


def step(p, h, bit):
    h = (h + (1 if bit == '0' else -1)) % 4
    dx, dy = STEP[h]
    return (p[0] + dx, p[1] + dy), h


def norm(p):
    return max(abs(p[0]), abs(p[1]))


def DF(p):
    return p[0] + p[1], p[1] - p[0]


def history(seed, n):
    black = set(seed)
    last = {}
    words, prev, pos, head = [], [], [(0, 0)], [0]
    for t in range(n):
        p = pos[-1]
        bit = '1' if p in black else '0'
        black.symmetric_difference_update([p])
        words.append(bit)
        prev.append(last.get(p, -1))
        last[p] = t
        q, h = step(p, head[-1], bit)
        pos.append(q)
        head.append(h)
    return ''.join(words), prev, pos, head


def realise(word):
    seen, seed, p, h = {}, set(), (0, 0), 0
    for t, bit in enumerate(word):
        check(seen.get(p) != bit, "nonphysical", p, t)
        if p not in seen and bit == '1':
            seed.add(p)
        seen[p] = bit
        p, h = step(p, h, bit)
    result = history(seed, len(word))
    check(result[0] == word)
    return result


def columns():
    """All 2^12 turn strings, even before requiring physical feasibility."""
    total = Counter()
    for word in product("01", repeat=12):
        p, h = (0, 0), 0
        pts = []
        for bit in word:
            pts.append(p)
            p, h = step(p, h, bit)
        for axis in range(2):
            lo, hi = sorted((0, p[axis]))
            for k in range(lo+1, hi):
                # A signed sum of actual read increments. It has residue 2 even
                # on an impossible prescribed walk, by the local pair argument.
                delta = sum((-1)**(x+y) * (1 - 2*int(bit))
                            for (x, y), bit in zip(pts, word) if (x, y)[axis] == k)
                check(delta % 4 == 2)
                total[axis] += 1
    return (total[0], total[1])


def events(trace, D):
    w, last, _, _ = trace
    return [t for t in range(D, len(w))
            if w[t] == '1' and (last[t] < 0 or t-last[t] > D)]


def shell(trace, D, R):
    w, last, p, _ = trace
    radius = list(map(norm, p))
    h = D//4+1
    S = R+2*h
    ev = events(trace, D)
    marks = sorted(set(ev+[D]))
    outside = {t for t in ev if radius[t] > R}
    fresh = Counter()
    deep, excess = 0, 0
    last_mark = {}
    for a, e in zip(marks, marks[1:]):
        if max(radius[a], radius[e]) > R:
            continue
        c = next((t for t in range(a+1, e) if radius[t] >= S), None)
        if c is None:
            continue
        deep += 1
        axis = 0 if abs(p[c][0]) == S else 1
        col = R+h if p[c][axis] > 0 else -(R+h)
        touched = {}
        for j in range(a, c):
            if p[j][axis] == col:
                touched.setdefault(p[j], []).append(j)
        fringe = []
        for z, js in touched.items():
            check(w[js[0]] == '0' and norm(z) <= S)
            if len(js) % 2:
                check(w[js[-1]] == '0' and z not in p[c:e+1])
                if z in last_mark:
                    q = next(t for t in range(last_mark[z], a) if p[t] == z)
                    check(q in outside and q-last[q] > D)
                    excess += 1
                last_mark[z] = e
                fringe.append(z)
                fresh[z] += 1
        check(len(fringe) >= 2)
    check(2*deep <= (2*S+1)**2+len(outside))
    check(sum(fresh.values()) <= len(fresh)+len(outside))
    return deep, excess


def shell_charges(trace, D, R):
    """Probe the same column argument on outward arcs, allowing intervening events.

    If the column loses a black, that read must be stale. If it gains a
    black, the next read (when observed) must be stale, even if the arc
    contains other events. This tests non-vacuous instances of both charges.
    """
    w, last, p, _ = trace
    h = D//4+1
    S = R+2*h
    inside = True
    a = 0
    future = {}
    following = {}
    for i in reversed(range(len(w))):
        following[i] = future.get(p[i])
        future[p[i]] = i
    old = set(events(trace, D))
    totals = Counter()
    for c in range(D, len(w)):
        r = norm(p[c])
        if r <= R:
            inside = True
            a = c
        if r < S or not inside or a < D:
            continue
        inside = False
        totals["arcs"] += 1
        axis = 0 if abs(p[c][0]) == S else 1
        col = (R+h) * (1 if p[c][axis] > 0 else -1)
        visits = {}
        for j in range(a, c):
            if p[j][axis] == col:
                visits.setdefault(p[j], []).append(j)
        changes = 0
        for z, js in visits.items():
            if len(js)%2 == 0:
                continue
            changes += 1
            if w[js[0]] == '1':
                check(js[0] in old)
                totals["loss"] += 1
            else:
                totals["gain"] += 1
                t = following[js[-1]]
                if t is not None:
                    check(t in old and last[t] == js[-1] and t-js[-1] > D)
                    totals["observed return"] += 1
        check(changes >= 2)
    return totals


def codes(trace, D):
    """Active sets are truncated at the common finite horizon, sufficient here."""
    w, prev, p, head = trace
    H = len(w)
    ev = events(trace, D)
    F = {p[t] for t in ev}
    coded = set()
    active = set()
    act = [None] * (H+1)
    act[H] = frozenset()
    for t in range(H-1, -1, -1):
        if w[t] == '1':
            active.add(p[t])
        else:
            active.discard(p[t])
        act[t] = frozenset(active)
    for t in ev:
        if t > H//2:
            break
        first = frozenset(j-(t-D) for j in range(t-D, t)
                          if prev[j] < t-D and w[j] == '1')
        remains = (act[t-D] & F) - set(p[t-D:t])
        check(p[t] in remains)
        check(len(first)+len(remains) <= len(act[t-D]))
        key = (p[t], head[t], first, remains - {p[t]})
        check(key not in coded)
        coded.add(key)
        # Decode the relative word using only first-black indices.
        q, h, reads, suffix = (0, 0), 0, {}, []
        for i in range(D):
            bit = str(1-int(reads[q])) if q in reads else str(int(i in first))
            reads[q] = bit
            suffix.append(bit)
            q, h = step(q, h, bit)
        check(''.join(suffix) == w[t-D:t])
        x, y = p[t]
        cur = head[t]
        for bit in reversed(suffix):
            dx, dy = STEP[cur]
            x, y = x-dx, y-dy
            cur = (cur-(1-2*int(bit))) % 4
        check((x, y) == p[t-D] and cur == head[t-D])
        tab = set(remains)
        for j in range(t-D, t):
            if p[j] in F:
                if w[j] == '0':
                    tab.add(p[j])
                else:
                    tab.discard(p[j])
        check(act[t] & F <= tab)
        # Any surplus is an actual black not read in this finite suffix.
        check((tab-act[t]).isdisjoint(p[t:H]))
    M = max(map(len, act))
    check(len(coded) <= 4*len(F)*sum(comb(D+len(F)-1, j) for j in range(M)))
    return len(coded)


def cuts(trace):
    """Rebuild the maximal matched intervals and process tiles in time order."""
    w, _, p, head = trace
    H = len(w)
    xy = list(map(DF, p))
    windows = {(W*2)[i:i+20]: i for i in range(104)}
    check(len(windows) == 104)
    tiles = {}
    occupied = {}
    token = 0
    deleted = 0
    exceptions = 0
    runs = {}

    def discard(q):
        nonlocal deleted, exceptions
        exceptions += 1
        z = occupied.get(q)
        if z is not None:
            for site in tiles.pop(z)[0]:
                del occupied[site]
            deleted += 1

    a = 0
    while a+20 < H:
        phase = windows.get(w[a:a+20])
        if phase is None:
            matches = [j for j in range(104) if W[j] == w[a]]
            length = 1
            while any(W[(j+length)%104] == w[a+length] for j in matches):
                matches = [j for j in matches if W[(j+length)%104] == w[a+length]]
                length += 1
            for q in xy[a:a+length]:
                discard(q)
            a += length
            continue
        e = a+20
        while e < H and w[e] == W[(phase+e-a)%104]:
            e += 1
        if e == H:
            break
        start = a + ((-phase) % 104)
        length = (e-start)//104
        if length <= 10:
            for q in xy[a:e]:
                discard(q)
            a = e
            continue
        end = start+length*104
        check(w[e] == '1' and p[e] not in p[a:e])
        u = 1-head[start]%2
        v = 1-u
        direction = 1 if xy[end][u] > xy[start][u] else -1
        origin = xy[start][u]
        low = min(q[v] for q in xy[start:start+104])
        check(low <= xy[e][v] <= low+10)
        check(abs(xy[end][u]-origin) == 4*length)
        runs[a] = (u, direction, e)
        additions = []
        actual = set()
        for i in range(5, length-5):
            long0 = origin + (4*i if direction == 1 else -4*i-4)
            cells = {(l, z) if u == 0 else (z, l)
                     for l in range(long0, long0+4) for z in range(low, low+12)
                     if (l-z)%2 == 0}
            check(len(cells) == 24)
            actual.update(q for q in cells if q[v] <= low+10)
            additions.append((cells, long0, a))
        for j in range(a, e):
            if j < start or j >= end or xy[j] not in actual:
                discard(xy[j])
        for form in additions:
            token += 1
            for site in form[0]:
                check(site not in occupied)
                occupied[site] = token
            tiles[token] = form
        a = e
    for q in xy[a:H]:
        discard(q)

    m = Counter()
    for cells, base, run in tiles.values():
        u, sign, e = runs[run]
        for i in range(base, base+4):
            m[u, i, sign] += 1
    keys = {(u, k) for u, k, sign in m}
    pairs = sum(min(m[u, k, 1], m[u, k, -1]) for u, k in keys)
    imbalance = sum(abs(m[u, k, 1]-m[u, k, -1]) for u, k in keys)
    check(H == 104*(len(tiles)+deleted)+exceptions, H, len(tiles), deleted, exceptions)
    check(4*len(tiles) == 2*pairs+imbalance)
    return len(runs), len(tiles), deleted, pairs, imbalance


def main():
    print("column crossings =", columns())
    rng = Random(20261215)
    trials = [history(set(), 2500)]
    for rep in range(8):
        seed = {(x, y) for x in range(-11, 12) for y in range(-11, 12)
                if rng.random() < 0.3}
        trials.append(history(seed, 1500))
    stats = [shell(trace, D, R) for trace in trials
             for D in (1, 2, 3, 4, 7, 8, 10, 11, 15, 32, 64, 116)
             for R in (0, 1, 2, 3, 5, 8, 12)]
    print("deep event-free interior intervals, repeat charges =", tuple(map(sum, zip(*stats))))
    paid = Counter()
    for trace in trials:
        for D in (1, 4, 8, 12, 16, 20):
            for R in range(13):
                paid.update(shell_charges(trace, D, R))
    check(all(paid[key] for key in ("arcs", "loss", "gain", "observed return")))
    print("outer arcs allowing events =", dict(paid))
    print("joint decodings =", sum(codes(trace, D) for trace in trials
                                   for D in (1, 4, 13, 21, 64, 116, 127)))
    print("tile columns: runs, final tiles, discarded tiles, pairs, imbalance")
    for n in (26, 51, 127):
        for turns in (2, 4):
            word = (W*n + A + W*n + B)*(turns//2) + W*9
            trial = realise(word)
            counts = cuts(trial)
            print(n, turns, counts)
            check(counts[0] == turns and counts[3] > 0)
    print("All finite checks passed.")


if __name__ == "__main__":
    main()

