"""Reconstruct the three-token certificate. Python 3.10+, no third-party dependencies."""
from __future__ import annotations
from collections import defaultdict
from itertools import product
from pathlib import Path
import csv

BASE = Path(__file__).resolve().parent
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
T = "000011011000011000011011"
M = "01000010"
TOKEN = {
    "A": "000111101000010",
    "B": "010000111101000010",
    "C": "1111000010010000111101000010",
    "D": "1100111100110000110010110110101100001101000010",
    "E": "1100111100110000110010110110101100001101100001100001101000010",
}
DIR = ((0, 1), (1, 0), (0, -1), (-1, 0))
SQUARE = tuple(product(range(3), repeat=2))
CREDIT = (480, 835, 201, 1534, 1900, 1534, 201, 835, 480)
WEIGHT = list(map(int, (BASE / "weights.txt").read_text().split()))


def replay(word):
    x = y = h = 0
    colour = {}
    path = []
    for ch in word:
        b = int(ch)
        if colour.get((x, y), b) != b:
            return None
        colour[x, y] = 1-b
        path.append(((x, y), b))
        h = (h+1-2*b) % 4
        dx, dy = DIR[h]
        x, y = x+dx, y+dy
    return path, (x, y, h)


def factors(w, k):
    return {(w+w)[i:i+k] for i in range(len(w))}


def text(s):
    return "".join(TOKEN[x] for x in s)


def possible(s):
    return replay(M + text(s)) is not None


def language():
    f = factors(W, 9)
    assert len(f) == 79 and len(W) == 104 and len(T) == 24
    assert len(factors(T, 20)) == 24
    path, pose = replay(T)
    assert pose == (0, -2, 0) and path[23] == ((0, -3), 1)
    assert min(p[1] for p, b in path) == -3 and (0, -3) not in dict(path[:23])

    def more(words):
        return {w+b for w in words for b in "01" if (w+b)[-9:] in f and replay(w+b)}

    live = {w for w in f if M not in w}
    for _ in range(9, 61):
        live = {w for w in more(live) if not w.endswith(M)}
    assert len(live) == 96 and all(w[35:56] in factors(T, 21) for w in live)
    past = {M}
    for _ in range(len(M), 19):
        past = {b+w for w in past for b in "01" if (b+w)[:9] in f and replay(b+w)}
    assert past == {"0001100001101000010", "1101100001101000010",
                    "0101100001101000010", "0010000111101000010"}
    for w in past:
        live, returns = {w}, set()
        for _ in range(61):
            nxt = more(live)
            returns.update(v[len(w):] for v in nxt if v.endswith(M))
            live = {v for v in nxt if not v.endswith(M)}
        assert not live
        assert returns == {TOKEN[c] for c in ("ABCDE" if w.startswith("001") else "ABC")}

    assert text("ECA") == W[76:] + W[:76]
    assert M + text("ECA") == (W*2)[68:180]
    assert not possible("DE") and not possible("EE")
    assert all(not possible(u+"E"+v) for u in "BC" for v in TOKEN)
    assert {a for a in TOKEN if possible(a+"AE")} == {"C"}
    assert {a for a in TOKEN if possible(a+"CAE")} == {"D", "E"}
    assert not any(possible(a+"DCAE") for a in TOKEN)
    bad = more(f) - factors(W, 10)
    assert bad == {"1100001000", "0100001001"}
    for k in range(11, 27):
        bad = more(bad)
        if k == 13:
            assert all(w.startswith("0100001001") for w in bad)
    assert bad == {M+TOKEN["B"]}
    print("Marker-free words 96. Histories 4. Return lengths 15 18 28 46 61.")
    print("E predecessors and the two possible ten-letter defects verified.")

    q = {s for s in map("".join, product("ABCD", repeat=3)) if possible(s)}
    levels = [len(q)]
    for _ in range(3):
        q = {v for v in q if any(c+v[:2] in q and possible(c+v) for c in "ABCD")
             and any(v[1:]+c in q and possible(v+c) for c in "ABCD")}
        levels.append(len(q))
    assert levels == [49, 37, 36, 33]
    print("Triple pruning", *levels)
    return sorted(q)


def rotate(m):
    return sum(((m >> (3*i+j)) & 1) << (3*j+2-i) for i, j in SQUARE)


def score_table():
    assert len(WEIGHT) == 512 and WEIGHT[0] == min(WEIGHT) == 0
    assert max(WEIGHT) == 2378
    for m in range(512):
        assert WEIGHT[m] == WEIGHT[rotate(rotate(m))]
        assert WEIGHT[m] <= sum(w for k, w in enumerate(CREDIT) if m >> k & 1)
    for p in (0, 1):
        assert sum(CREDIT[3*i+j if (p+i+j) % 2 == 0 else 3*j+2-i]
                   for i, j in SQUARE) == 8000
    reps = {min(m, rotate(rotate(m))) for m in range(512) if WEIGHT[m]}
    assert len(reps) == 172
    print("Score table 172 nonzero half-turn classes. One black site costs at most 8000.")
    return [WEIGHT, [WEIGHT[rotate(m)] for m in range(512)]]


def factors_at(s, tables, keep_zero=False, center=1):
    # The four snapshots all use the coordinate frame before the marker.
    path, _ = replay(M+text(s))
    board = {}
    for q, b in path:
        board.setdefault(q, b)
    t = 0
    snapshots = []
    for chunk in [M, *(TOKEN[u] for u in s)]:
        for q, b in path[t:t+len(chunk)]:
            assert board[q] == b
            board[q] ^= 1
        t += len(chunk)
        snapshots.append(board.copy())
    assert 1 <= center < len(s)-1
    snapshots = snapshots[center-1:center+3]
    changed = {q for q in board if snapshots[1][q] != snapshots[2][q]}
    anchors = sorted({(x-i, y-j) for (x, y) in changed for i, j in SQUARE})
    for x, y in anchors:
        cells = [(x+i, y+j) for i, j in SQUARE]
        old, now, nxt, end = [sum(B.get(q, 0) << i for i, q in enumerate(cells))
                              for B in snapshots]
        if now == nxt:
            continue
        new = now if nxt != end else nxt
        if old == new and not keep_zero:
            continue
        unknown = [i for i, q in enumerate(cells) if q not in board]
        scope = tuple(cells[i] for i in unknown)
        F = tables[(x+y) % 2]
        values = []
        for a in range(1 << len(unknown)):
            fill = sum(((a >> k) & 1) << i for k, i in enumerate(unknown))
            values.append(F[new | fill] - F[old | fill])
        yield (x, y), scope, values


def eliminate(terms, log=None):
    width = tests = steps = 0
    while any(scope for scope, vals in terms):
        incident = defaultdict(list)
        for j, (scope, vals) in enumerate(terms):
            for v in scope:
                incident[v].append(j)

        def joined(v):
            return {x for j in incident[v] for x in terms[j][0]}

        v = min(incident, key=lambda t: (len(joined(t)), -len(incident[t]), t))
        remain = tuple(sorted(joined(v)-{v}))
        union = remain+(v,)
        width = max(width, len(union))
        tests += 1 << len(union)
        steps += 1
        values = [0]*(1 << len(union))
        for j in incident[v]:
            scope, table = terms[j]
            positions = [union.index(t) for t in scope]
            for assignment in range(len(values)):
                key = sum(((assignment >> b) & 1) << k for k, b in enumerate(positions))
                values[assignment] += table[key]
        mid = len(values)//2
        message = list(map(max, values[:mid], values[mid:]))
        if log is not None:
            log.append((v, remain, message))
        terms = [(u, f) for u, f in terms if v not in u]+[(remain, message)]
    return sum(t[0] for scope, t in terms), (width, tests, steps)


def turn(q, h):
    x, y = q
    for _ in range(h):
        x, y = y, -x
    return x, y


def rows(name):
    with (BASE / name).open(encoding="ascii", newline="") as f:
        next(f)
        return [(k, *map(int, z)) for k, *z in csv.reader(f)]


def main():
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    triples = language()
    tables = score_table()
    states = rows("states.csv")
    H = {u: h for u, h, x, y in states}
    offset = {u: (x, y) for u, h, x, y in states}
    assert len(H) == len(states) == 12 and min(H.values()) == 0 and max(H.values()) == 4164
    assert max(abs(q) for p in offset.values() for q in p) == 455
    assert {p for s in triples for p in (s[:2], s[1:])} == set(H)
    edges = rows("edges.csv")
    assert [s for s, *_ in edges] == triples
    width = tests = steps = 0
    for s, expected, dist, slack in edges:
        terms = [(u, f) for p, u, f in factors_at(s, tables)]
        top, (w, n, k) = eliminate(terms)
        assert top == expected, (s, top, expected)
        width, tests, steps = max(width, w), tests+n, steps+k
        a, b = s[:2], s[1:]
        x, y, h = replay(TOKEN[s[1]])[1]
        i, j = turn(offset[b], h)
        u, v = offset[a]
        assert dist == max(abs(70*x+i-u), abs(70*y+j-v))
        assert slack == H[b]-H[a]-top-dist and slack >= 1
    print("Verified 12 heights and all 33 integer edge bounds.")
    print("Eliminated bits", steps, "maximum joint scope", width, "assignment tests", tests)
    print("PASS. Every nonstandard infinite nine-legal trace has lower radial density >= 7/800.")


if __name__ == "__main__":
    main()

