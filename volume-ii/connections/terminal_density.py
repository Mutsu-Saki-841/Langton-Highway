"""Finite checks for terminal_density.md. Python 3.10+, no external libraries.

Heading order N,E,S,W. A terminal marker is charged at the second of two
adjacent last black reads. A marked point is represented by (X_B,Y_B,role)
where B is the odd-X point of the pair. L and R also give its first heading.
"""
from collections import Counter

from replay import W, step, check

L, R = 1, 2
GOOD8 = {(2*W)[i:i+8] for i in range(104)}
PHASE = {(2*W)[i:i+20]: i for i in range(104)}
CUT = 240


def cycle(i, length):
    i %= 104
    return (W * (length//104 + 2))[i:i+length]


def trace(w):
    """Return poses for the maximal physical prefix."""
    board = {}
    log = []
    x = y = h = 0
    for b in map(int, w):
        if board.get((x, y), b) != b:
            break
        log.append((x, y, h))
        board[x, y] = 1-b
        x, y, h = step(x, y, h, b)
    return log


def marker(x, y, h):
    d = int(h == L)
    return (x+y+d, y-x+d, h)


def protected(z, m):
    x, y = z
    a, b, _ = m
    return abs(x+y-a) <= 1 and y-x <= b


def ordered(a, b):
    """Necessary if marker a precedes marker b."""
    x, y, r = a
    u, v, s = b
    if abs(x-u) > 8:
        return False
    if x == u and y >= v:
        return False
    if y == v and ((x < u and s == L) or (x > u and s == R)):
        return False
    return True


def consecutive(a, b):
    """Extra necessary condition for consecutive markers."""
    x, y, r = a
    u, v, s = b
    if y <= v and ((x < u and r == R) or (x > u and r == L)):
        return y == v and s == r and abs(x-u) == 2
    return True


def short_span():
    """No four markers with span at most 29. No spacing rule presumed."""
    board, log, chosen = {}, [], []
    best = [100]*5
    nodes = 0

    def walk(x, y, h, w):
        nonlocal nodes
        nodes += 1
        if len(w) >= 31:
            return
        z = x, y
        if any(protected(z, m) for m in chosen):
            return
        old = board.get(z)
        for b in (old,) if old is not None else (0, 1):
            if len(w) < 2 and b != 1:
                continue
            v = w + str(b)
            if len(v) >= 8 and v[-8:] not in GOOD8:
                continue
            board[z] = 1-b
            log.append((z, h, b))
            q = step(x, y, h, b)
            if v.endswith("11") and log[-2][1] in (L, R):
                pos, start, _ = log[-2]
                m = marker(*pos, start)
                seen = {z, pos}
                for p, _, c in log[-3::-1]:
                    if p not in seen and c == 0 and protected(p, m):
                        break
                    seen.add(p)
                else:
                    if (not chosen or (consecutive(chosen[-1], m)
                                       and all(ordered(a, m) for a in chosen))):
                        chosen.append(m)
                        n = len(chosen)
                        best[n] = min(best[n], len(v)-2)
                        check(n < 4, (v, chosen))
                        walk(*q, v)
                        chosen.pop()
            if len(v) != 2:
                walk(*q, v)
            log.pop()
        if old is None:
            board.pop(z, None)
        else:
            board[z] = old

    for h in (L, R):
        walk(0, 0, h, "")
    print("short spans", best[1:4], "four absent through 29, nodes", nodes)
    check(best[2] >= 4, "spacing")


def options(log, w, first, need):
    """Candidate ends >= first for prefixes ending at index >= need.

    A triple (t,m,stop) is invalid if the chosen prefix includes index stop.
    The log has initial heading 0. Try all four rotations of that heading.
    """
    choices = [[], [], [], []]
    for i in range(first, len(w)):
        if w[i-1:i+1] != "11":
            continue
        x, y, start = log[i-1]
        for role in (L, R):
            angle = (role-start) % 4

            def rotate(a, b):
                return ((a, b), (b, -a), (-a, -b), (-b, a))[angle]

            m = marker(*rotate(x, y), role)
            stop = len(w)
            for j in range(i+1, len(w)):
                if protected(rotate(*log[j][:2]), m):
                    stop = j
                    break
            if stop <= need:
                continue
            seen = {(x, y), log[i][:2]}
            for j in range(i-2, -1, -1):
                z = log[j][:2]
                if z not in seen and w[j] == "0" and protected(rotate(*z), m):
                    break
                seen.add(z)
            else:
                choices[angle].append((i, m, stop))
    return choices


def most(choices):
    ans = 0

    def go(t, seen, until):
        nonlocal ans
        ans = max(ans, len(seen))
        for i, m, stop in choices:
            if i < t+4:
                continue
            if i >= until:
                break
            if seen and not consecutive(seen[-1], m):
                continue
            if all(ordered(a, m) for a in seen):
                go(i, seen+(m,), min(until, stop))

    go(-5, (), 10**9)
    return ans


def gaps(bound):
    """All bad runs between good ends, possibly visiting W-20 internally."""
    out = []

    def walk(s, i, built):
        if built and s in PHASE:
            out.append((i, built, PHASE[s]))
        if len(built) == bound:
            return
        allowed = ("01" if s not in PHASE
                   else str(1-int(W[(PHASE[s]+20) % 104])))
        for c in allowed:
            if s[-7:]+c in GOOD8:
                walk(s[1:]+c, i, built+c)

    for s, i in PHASE.items():
        walk(s, i, "")
    return out


def long_run(single):
    """After 240 consecutive good ends no later mark in this group."""
    leaves = 0

    def extend(w, t, n):
        nonlocal leaves
        log = trace(w)
        if len(log) < len(w):
            return
        if n == 0:
            leaves += 1
            for seq in options(log, w, t, len(w)-1):
                check(not any(i == t for i, _, _ in seq), (t, w))
            return
        for c in "01":
            if w[-7:]+c in GOOD8:
                extend(w+c, t, n-1)

    for i in range(104):
        word = cycle(i, CUT)
        if word.endswith("11"):
            extend(word, CUT-1, 6)
    lengths = []
    for i, bit, j in single:
        w = cycle(i+20-CUT, CUT)+bit+cycle(j+20, 80)
        length = len(trace(w))-CUT-1
        lengths.append((i, length))
        check(length < 80, "unbounded return")
        for k in range(0, length+1):
            extend(w[:CUT+1+k], CUT+k, 6)
        for ii, _, _ in single:
            check(((ii-j) % 104 or 104) > length, "second singleton")
    print("long runs, following lengths", lengths, "extension leaves", leaves)


def all_groups(gap_list):
    single = [g for g in gap_list if len(g[1]) == 1]
    check(single == [(41, "1", 57), (56, "0", 42)], "single gaps")
    check(not any(1 < len(g[1]) < 8 for g in gap_list), "other short gaps")
    long_run(single)
    counts, maxima = Counter(), Counter()

    def block(pre, j, first, length, depth=0):
        limit = 80 if depth else CUT
        w = pre+cycle(j+20, limit)
        log = trace(w)
        if len(log) <= len(pre):
            return
        if depth:
            check(depth <= 3 and len(log) < len(w), ("singleton bound", w))
        w = w[:len(log)]
        value = max(most(c) for c in options(log, w, first, len(pre)))
        key = length, depth
        counts[key] += 1
        maxima[key] = max(maxima[key], value)
        check(value <= (length//4 if length else 3), (length, w, value))
        for i, bit, k in single:
            g = (i-j) % 104 or 104
            while g <= len(w)-len(pre):
                block(w[:len(pre)+g]+bit, k, first, length, depth+1)
                g += 104

    for i in range(104):
        block(cycle(i, 20), i, 20, 0)
    for i, bits, j in gap_list:
        if len(bits) >= 8:
            block(cycle(i-1, 21)+bits, j, 21, len(bits))
    print("length  valid prefix counts by singleton count  maxima")
    for n in [0]+list(range(8, 24)):
        print(n, [counts[n, i] for i in range(4)],
              [maxima[n, i] if counts[n, i] else "-" for i in range(4)])


if __name__ == "__main__":
    check(len(PHASE) == 104, "unique phase")
    short_span()
    g = gaps(23)
    print("gap histogram", sorted(Counter(len(z) for _, z, _ in g).items()))
    all_groups(g)
