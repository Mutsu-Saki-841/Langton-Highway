from functools import lru_cache
from collections import deque
from tables import inputs, W, A, B, C, M, D, T22

@lru_cache(None)
def proj(word, h):
    """Use complex sites and unit headings. Zero means actual reverse steps from a south-facing exit."""
    z = 0
    checks = []
    if h == 0:
        d = -1j
        for b in map(int, reversed(word)):
            z -= d
            checks.append((z, b))
            d *= -1j if b else 1j
    else:
        d = h * 1j
        for b in map(int, word):
            checks.append((z, b))
            d *= 1j if b else -1j
            z += d
    return (tuple(checks), z, d)

def read(board, anchor, w, h):
    """At each site encode first and last as 2*first+last. None signals a repeated bit."""
    cells = board.copy()
    for d, b in proj(w, h)[0]:
        z = anchor + d
        if z in cells:
            c = cells[z]
            if h == 0:
                if c // 2 == b:
                    return None
                c = 2 * b + c % 2
            else:
                if c % 2 == b:
                    return None
                c = 2 * (c // 2) + b
        else:
            c = 3 * b
        cells[z] = c
    return cells

def join(a, b):
    out = a.copy()
    for z, c in b.items():
        if z in out:
            if out[z] % 2 == c // 2:
                return None
            out[z] = 2 * (out[z] // 2) + c % 2
        else:
            out[z] = c
    return out

def pack(d, o, F):
    return frozenset(((z - o, c) for z, c in d.items() if z.imag >= F))

def quota(n):
    assert n != 0
    return max(-1, n - 1)

def dd(w, h):
    return proj(w, h)[1]
for w in (B, C, T22):
    assert dd(w, 0) == dd(w, 1)
    assert proj(w, 0)[2] == -1j and proj(w, 1)[2] == 1j
for h in (D, A + A):
    assert proj(h, -1)[2] == 1j

def pair(x, p, mid, q, z):
    """Right-first ties, a spare row of memory, and Q as preferred horizontal origin."""
    assert p >= -2 and q >= -1 and (mid in (D, A + A))
    left = [B, C, x]
    right = [C, T22, B, z]
    lm = min(0, min((v.imag for w in left for v, c in proj(w, 0)[0])))
    rm = min(0, min((v.imag for w in right for v, c in proj(w, 1)[0])))
    seen = set()
    todo = deque()

    def add(P, Q, p, q, board):
        assert P is not None or Q is not None
        F = min(([P.imag + lm] if P is not None else []) + ([Q.imag + rm] if Q is not None else []))
        o = (Q if Q is not None else P).real + F * 1j
        s = (P - o if P is not None else None, Q - o if Q is not None else None, p, q, pack(board, o, F - 1))
        if s not in seen:
            seen.add(s)
            todo.append(s)
    add(0, dd(mid, -1), p, q, read({}, 0, mid, -1))
    while todo:
        P, Q, p, q, board = todo.pop()
        forleft = Q is None or (P is not None and P.imag + lm < Q.imag + rm)
        a, m, k, opts = (P, 0, p, left) if forleft else (Q, 1, q, right)
        for j, w in enumerate(opts):
            end = j == len(opts) - 1
            if end and k not in (0, -1) or (not end and w == B and (not k)):
                continue
            board1 = read(dict(board), a, w, m)
            if board1 is None:
                continue
            k1 = quota(k) if not end and w == B else k
            a1 = None if end else a + dd(w, m)
            if forleft:
                add(a1, Q, k1, q, board1)
            else:
                add(P, a1, p, k1, board1)
    return len(seen)

def triple(z):
    """Cross -5 rather than -3, offer five wake positions, process Q before P, keep one extra row."""
    assert all((min((v.imag for v, c in proj(w, 0)[0])) >= 0 for w in (M + D, B, C, T22)))
    assert all((min((v.imag for v, c in proj(w, 1)[0])) >= -8 for w in (B, C, T22, D + B)))
    assert min((v.imag for v, c in proj(D, -1)[0])) >= -3
    assert [dd(w, 1) for w in (B, C, T22)] == [1 + 3j, 4j, 2j]
    assert proj(D + B, 1)[2] == -1j
    assert dd(D, -1) == 3 + 5j and dd(D + B, 1) == -4 - 8j
    assert min((v.imag for v, c in proj(z, -1)[0])) >= -4
    seen = set()
    todo = deque()
    head = read({}, 0, D, -1)

    def add(P, Q, H, p, q, before, after):
        lev = ([P.imag] if P is not None else []) + ([Q.imag - 8] if Q is not None else []) + ([H] if H is not None else [])
        assert lev
        f = min(lev)
        floor = f - (5 if Q is not None and H is None else 1)
        for site, c in after.items():
            if site.imag < floor and site in before and (before[site] % 2 == c // 2):
                return
        offset = (0 if Q is not None else P.real) + 1j * f
        state = (P - offset if P is not None else None, Q - offset if Q is not None else None, H - f if H is not None else None, p, q, pack(before, offset, floor), pack(after, offset, floor))
        if state not in seen:
            seen.add(state)
            todo.append(state)

    def seed(H, later):
        add(0, 3 + 5j, H, -2, 4, head, later)
    seed(None, {})
    for y in (-5, -4):
        seed(y, read({}, 3 + y * 1j, z, -1))
    root = pack(read({}, 0, z, -1), 0, -1)
    small = [root]
    for frozen in small:
        for w in (C, T22):
            arm = read(dict(frozen), 0, w, 0)
            if arm is None:
                continue
            dz = dd(w, 0)
            for s in range(-5 - int(dz.imag), -5):
                seed(s + dz.imag, {a + 3 + s * 1j: c for a, c in arm.items() if a.imag + s >= -5})
            shifted = pack(arm, dz, dz.imag - 1)
            if shifted not in small:
                small.append(shifted)
    while todo:
        P, Q, H, p, q, f, g = todo.pop()
        before, after = (dict(f), dict(g))
        if Q is not None and H is None:
            for y in range(5):
                t = read({}, 3 + 1j * y, z, -1)
                if t is not None:
                    add(P, Q, y, p, q, before, t)
        if Q is not None and Q.imag == 8:
            if H == 0 and q == 0:
                assert Q.real == 7
                a = read(before, Q, D + B, 1)
                if a is not None:
                    total = join(a, after)
                    if total is not None:
                        add(P, None, None, p, q, total, {})
            for w in (C, T22, B):
                if w == B and (not q):
                    continue
                a = read(before, Q, w, 1)
                if a is not None:
                    add(P, Q + dd(w, 1), H, p, q - int(w == B), a, after)
        elif P is not None and P.imag == 0:
            if p == -1:
                a = read(before, P, M + D, 0)
                if a is not None:
                    add(None, Q, H, p, q, a, after)
            for w in (B, C):
                a = read(before, P, w, 0)
                if a is not None:
                    add(P + dd(w, 0), Q, H, quota(p) if w == B else p, q, a, after)
        else:
            assert H == 0
            for w in (C, T22):
                a = read(after, 3, w, 0)
                if a is not None:
                    add(P, Q, dd(w, 0).imag, p, q, before, a)
    return (len(seen), len(small))
bad, rules = inputs()
assert all((n == 2 or (n, x, p, mid, q) == (3, M + D, -2, D, 4) for n, x, p, mid, q, z in rules))
assert all((read({}, 0, w, 1) is None for w in bad))
pstats = [pair(x, p, mid, q, z) for n, x, p, mid, q, z in rules if n == 2]
print('pairs', len(pstats), sum(pstats), max(pstats), flush=True)
tstats = [triple(z) for n, x, p, mid, q, z in rules if n == 3]
print('triples', len(tstats), sum((n for n, _ in tstats)), tstats)
assert len(pstats) == 67 and sum(pstats) == 9715 and (max(pstats) == 1438)
assert len(tstats) == 7 and sum((a for a, b in tstats)) == 42636
