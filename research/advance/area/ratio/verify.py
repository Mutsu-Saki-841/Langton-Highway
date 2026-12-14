"""All two-window inequalities. Python 3.10+, no third-party packages.

Run python -B verify.py. All checks remain active under python -O.
"""
from __future__ import annotations

from collections import deque
from functools import lru_cache
from itertools import groupby, product

from ratio import W, U, D, HERE, ROWS, counts, finite_rows, ratio, seed, witness

CAP = 180
STEPS = ((0, 1), (1, 0), (0, -1), (-1, 0))
GOOD = {k: {(W * 3)[i:i+k] for i in range(104)} for k in range(13, CAP + 1)}
A = "1100001001000011110100001011"
FOLDS = (
    (("10000110100001011",),
     ("0011110011000011001011011010110000110100001011110000100100001111"
      "01000010111100001001000011110100001011"),
     ("00", "1100001001000010111")),
    (("00110100001011", "1110100001001000011110100001011"),
     "0011110011000011001011011010110000110100001011",
     ("00", "110000100100001111010000100001111010000100",
      "00111100110000110010110011110011000011001011011010110000110100001011"
      "110000100100001111010000100001111010")),
)


def check(fact, *args):
    if not fact:
        raise ValueError(args or "verification failed")


def walk(w, h=0):
    """Read sites, in order, then the exit pose. Ignores consistency."""
    x = y = 0
    sites = []
    for c in w:
        sites.append((x, y))
        h = (h + 1 - 2 * int(c)) % 4
        dx, dy = STEPS[h]
        x += dx
        y += dy
    return sites, (x, y, h)


def physical(w):
    """Reconstruct initial black cells, returning None on first conflict."""
    x = y = h = 0
    last = {}
    initial = set()
    for c in w:
        z = x, y
        if z not in last:
            if c == "1":
                initial.add(z)
        elif last[z] == c:
            return None
        last[z] = c
        h = (h + 1 - 2 * int(c)) % 4
        dx, dy = STEPS[h]
        x += dx
        y += dy
    return initial


def local():
    check(len(W) == len(GOOD[20]) == 104)
    for j in range(14, 20):
        check(all(w + b in GOOD[j+1] for w in GOOD[j] for b in "01"
                  if (w + b)[-14:] in GOOD[14]))
    live = GOOD[14]
    check(all(physical(w) is not None for w in live))
    for _ in range(15, 94):
        live = {w + b for w in live for b in "01"
                if (w + b)[-14:] in GOOD[14] and physical(w + b) is not None}
    check(len(live) == 202 and all(w[:21] in GOOD[21] for w in live))
    print("14-legal physical 93-words", len(live), "all begin with a W 21-factor")


def tail(prefix, phase):
    """Check prefix Z^omega from the first-black set of prefix Z^6."""
    z = W[phase:] + W[:phase]
    reads, (x, y, h) = walk(prefix)
    cycle, (dx, dy, j) = walk(z, h)
    check(j == h and dx * dx + dy * dy == 8)
    span = [a * dx + b * dy for a, b in cycle]
    check(max(span) - min(span) < 6 * 8)
    check(all((a - x) * dx + (b - y) * dy < min(span) + 6 * 8
              for a, b in reads))
    marks = physical(prefix + 7 * z)
    check(marks is not None and marks == set(seed(prefix, phase)))
    return len(marks)


def profiles():
    z = W[23:] + W[:23]
    a, h = walk(U)
    b, t = walk(z)
    check(h == (0, -4, 0) and min(y for x, y in a) == -5 and max(y for x, y in a) == 0)
    check(t == (-2, -2, 0) and max(y for x, y in b) == 0)
    check(physical(U + U) is not None and tail(U, 23) == 20)
    check(all((2 * U)[i:i+13] in GOOD[13] for i in range(len(U))))
    full, pose = walk(W)
    seam, other = walk(W[:14])
    check(pose == (-2, 2, 0) and other == (-1, 3, 0))
    check(all(0 <= y - x <= 10 for x, y in full))
    check(all(y >= x for x, y in seam))
    tail("", 0)
    data = dict(finite_rows())
    check(len(data) == len(ROWS) - 2 and 0 not in data and D not in data)
    data[0] = (U, 23)
    data[D] = witness(D, 180)
    print("row  prefix  phase  marks  N14..20  N21  gaps")
    for i in range(len(ROWS)):
        w, p = data[i]
        check(set(w) <= {"0", "1"} and 0 <= p < 104)
        marks = tail(w, p)
        s = 2 * U if i == 0 else w + (W[p:] + W[:p])
        e = 319 if i == D else len(w)
        if i:
            check(s[e-1] != s[e-1+104] and s[e:len(w)] == s[e+104:len(w)+104])
        for j in range(14, 22):
            good = [s[a:a+j] in GOOD[j] for a in range(e)]
            check(good.count(False) == counts(j)[i], i, j)
        if not i:
            off = good.index(False)
            good = good[off:] + good[:off]
        else:
            check(not good[-1])
        gaps = tuple(len(list(g)) for bit, g in groupby(good) if bit)
        check(gaps == ((306,) if i == D else ROWS[i][-1]), i, gaps)
        a, b, c, _ = ROWS[i]
        print(i, len(w), p, marks, (a, a + 6 * b), c, gaps)


def filters():
    banned = tuple((HERE / "forbidden.txt").read_text(encoding="ascii").split())
    check(len(banned) == len(set(banned)) == 162)
    check(all(set(w) == {"0", "1"} and physical(w) is None for w in banned))
    for h, dx in ((3, 4), (1, -4)):
        reads, pose = walk(A, h)
        check(pose == (dx, 0, h) and all(0 <= x * dx <= 20 for x, y in reads))
    total = 0
    for j, (xs, c, zs) in enumerate(FOLDS):
        reads, pose = walk(c, 3)
        check(pose == (-(11, 3)[j], 1, 1) and all(-12 <= x <= 2 for x, y in reads))
        for w in xs:
            h = (3 - walk(w)[1][2]) % 4
            reads, (e, _, end) = walk(w, h)
            check(end == 3 and all(abs(x - e) <= 7 for x, y in reads))
        for w in zs:
            check(all(abs(x) <= 7 for x, y in walk(w, 1)[0]))
        for x, z, n, m in product(xs, zs, range(24), range(24)):
            check(physical(x + A*n + c + A*m + z) is None, j, x, z, n, m)
            total += 1
    print("forbidden words", len(banned), "max length", max(map(len, banned)),
          "fold rectangles", total)
    return banned


def graph(banned):
    proper = {w[i:] for w in banned for i in range(1, len(w) + 1)}
    initial = frozenset((z, j, 0) for j, (_, _, zs) in enumerate(FOLDS) for z in zs)

    @lru_cache(None)
    def literal(bit, memory):
        s = bit + memory
        if s.startswith(banned):
            return None
        while s not in proper:
            s = s[:-1]
        return s

    @lru_cache(None)
    def fold(bit, state):
        new = set(initial)
        for s, j, flag in state:
            if bit != s[-1]:
                continue
            if len(s) > 1:
                new.add((s[:-1], j, flag))
            elif flag == 0:
                new.update(((A, j, 0), (FOLDS[j][1], j, 1)))
            elif flag == 1:
                new.add((A, j, 1))
                new.update((x, j, 2) for x in FOLDS[j][0])
            else:
                return None
        return frozenset(new)

    def root(i):
        t, h = "", initial
        for _ in range(12):
            old = t, h
            for b in reversed(W[i:] + W[:i]):
                t, h = literal(b, t), fold(b, h)
                check(t is not None and h is not None)
            if old == (t, h):
                return (W * 3)[i:i+CAP], t, h
        raise ValueError("periodic root did not stabilize")

    @lru_cache(None)
    def advance(s):
        x = y = h = 0
        bits = "01"
        for b in s:
            if (x, y) == (0, -1):
                bits = "0" if b == "1" else "1"
                break
            h = (h + 1 - 2 * int(b)) % 4
            dx, dy = STEPS[h]
            x += dx
            y += dy
        nxt = []
        for b in bits:
            v = (b + s)[:CAP]
            n = 0
            for i in range(14, len(v) + 1):
                if v[i-14:i] not in GOOD[14]:
                    n += 1
                    if n == 3:
                        v = v[:i]
                        break
            check(n == 3 or len(v) == CAP)
            nxt.append((b, v))
        return nxt

    states = [root(i) for i in range(104)]
    index = {u: i for i, u in enumerate(states)}
    check(len(index) == 104)
    edges, depth = [], []
    for i, (s, t, h) in enumerate(states):
        left, right = 13, CAP + 1
        while left + 1 < right:
            mid = (left + right) // 2
            if s[:mid] in GOOD[mid]:
                left = mid
            else:
                right = mid
        depth.append(left)
        out = []
        for b, v in advance(s):
            f, g = literal(b, t), fold(b, h)
            if f is not None and g is not None:
                u = v, f, g
                if u not in index:
                    index[u] = len(states)
                    states.append(u)
                out.append(index[u])
        if i < 104:
            check((i-1) % 104 in out and left == CAP)
        edges.append(tuple(out))
    print("graph", len(edges), "vertices", sum(map(len, edges)), "edges", flush=True)
    return edges, depth


def tests():
    for r in range(15, 180):
        for lo, hi in ((14, min(20, r)), (21, r if r <= 105 else 20)):
            values = [ratio(k, r) for k in range(lo, hi + 1)]
            inv = [1 / q for q, _ in values]
            for k in range(lo, min(hi + 1, r)):
                q, ids = values[k - lo]
                strict = ids == (0,)
                if lo < k < hi and not strict:
                    j = k - lo
                    if 2 * inv[j] == inv[j-1] + inv[j+1]:
                        continue
                yield k, r, q.numerator, q.denominator, strict, False
    for k in (14, 20):
        yield k, 179, 1, k - 8, False, True


def certify(edges, depth, data):
    k, r, p, q, strict, marginal = data
    cost = [q * (d == r if marginal else d < r) - p * (d < k)
            for d in range(CAP + 1)]
    w = [cost[d] for d in depth]
    labels = [None] * len(edges)
    labels[:104] = [0] * 104
    todo = deque(range(104))
    queued = bytearray(len(edges))
    queued[:104] = bytes([1]) * 104
    while todo:
        i = todo.popleft()
        queued[i] = 0
        x = labels[i]
        for j in edges[i]:
            y = x + w[j]
            if labels[j] is None or y > labels[j]:
                if y > 0 or (strict and y == 0 and w[j] > 0):
                    raise ValueError(("upper bound", data, i, j, y))
                labels[j] = y
                if not queued[j]:
                    queued[j] = 1
                    todo.append(j)
    check(labels[:104] == [0] * 104 and max(labels) == 0)
    for i, out in enumerate(edges):
        x = labels[i]
        if strict and w[i] > 0 and x >= 0:
            raise ValueError(("equality obstruction", data, i))
        for j in out:
            if x + w[j] > labels[j]:
                raise ValueError(("label violation", data, i, j))
    return min(labels)


def inspect_cases():
    winners = {}
    limits = {}
    thresholds = {}
    for k in range(14, 180):
        cutoff = k
        for r in range(k, 180):
            q, ids = ratio(k, r)
            if len(ids) == 1:
                winners.setdefault(ids[0], (k, r))
            if ids == (0,):
                limits.setdefault(k, []).append(r)
            if D not in ids:
                cutoff = r + 1
        thresholds[k] = cutoff
        check(cutoff <= (179 if k <= 20 else max(105, k)))
    check(D in ratio(21, 105)[1] and all(D in ratio(k, 179)[1] for k in range(14, 21)))
    print("one unique win per row", sorted(winners.items()))
    check(len(winners) == len(ROWS))
    print("unattained intervals", sum(map(len, limits.values())), "pairs")
    for k, rs in limits.items():
        check(rs == list(range(k+1, rs[-1] + 1)))
        print(k, k + 1, rs[-1])
    print("last crossover to row D")
    for v, ks in groupby(range(14, 180), lambda k: 0 if thresholds[k] == k else thresholds[k]):
        ks = list(ks)
        print(ks[0], ks[-1], v or "k")


def main():
    local()
    profiles()
    inspect_cases()
    edges, depth = graph(filters())
    cases = list(tests())
    print("tests", len(cases), "strict", sum(t[-2] for t in cases),
          "marginal", sum(t[-1] for t in cases), flush=True)
    floor = min(certify(edges, depth, data) for data in cases)
    print("all inequalities certified, least vertex label", floor)


if __name__ == "__main__":
    main()
