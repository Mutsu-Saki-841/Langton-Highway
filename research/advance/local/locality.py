"""Exact finite certificates for local forcing along Langton-ant traces.

Python 3.10+, standard library. Run from any directory without optimization.
Coordinates are east and north. Heading 0 is north. White 0 turns right.
No trajectory or table from the main project is read.
"""
from __future__ import annotations
from itertools import product

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
U = "0010111100001001000011110100"
T = "000011011000011000011011"
Z = W[23:] + W[:23]
DIRECTIONS = ((0, 1), (1, 0), (0, -1), (-1, 0))


def require(condition, note="verification failed"):
    if not condition:
        raise ValueError(note)


def replay(word):
    """Return end pose, first colours, final colours, visit log or None."""
    x = y = h = 0
    first, last, visits = {}, {}, []
    for ch in word:
        b = int(ch)
        z = x, y
        if last.get(z, b) != b:
            return None
        first.setdefault(z, b)
        last[z] = 1 - b
        visits.append((x, y, h, b))
        h = (h + 1 - 2 * b) % 4
        dx, dy = DIRECTIONS[h]
        x, y = x + dx, y + dy
    return (x, y, h), first, last, visits


def factors(word, r):
    stream = word * (r // len(word) + 2)
    return {stream[i:i+r] for i in range(len(word))}


def on(board):
    return {z for z, b in board.items() if b}


def translated(points, dx, dy):
    return {(x + dx, y + dy) for x, y in points}


def certify_period(word):
    """Check an infinite tail from its finite first-black set.

    The symmetric difference after a period and the shifted initial board
    misses every future period footprint. By induction no future read changes.
    """
    (dx, dy, h), first, last, _ = replay(word)
    require(h == 0 and dy != 0)
    delta = on(last) ^ translated(on(first), dx, dy)
    height = max(y for x, y in first) - min(y for x, y in first)
    # delta is inside X union (X+d). For k>1+height/|dy| it misses X+kd.
    for k in range(1, 2 + height // abs(dy)):
        require(delta.isdisjoint(translated(first, k * dx, k * dy)))
    return first, last


def finite_seed(n):
    """A finite black set with exact trace U**n Z**omega, n >= 1."""
    require(isinstance(n, int) and n >= 1)
    u = on(replay(U)[1])
    z = on(replay(Z)[1])
    result = set(u)
    for j in range(1, n):
        result |= translated(u - {(1, -1)}, 0, -4*j)
    result |= translated(z - {(1, -1), (0, -1)}, 0, -4*n)
    return result


def simulate(black, length):
    """Forward execution from a supplied black set, independently of replay."""
    black = set(black)
    x = y = h = 0
    bits = []
    for _ in range(length):
        b = (x, y) in black
        bits.append("1" if b else "0")
        black.symmetric_difference_update({(x, y)})
        h = (h + (-1 if b else 1)) % 4
        dx, dy = DIRECTIONS[h]
        x += dx
        y += dy
    return "".join(bits)


def cyclic_defects(word, r):
    stream = word * (r // len(word) + 2)
    good = factors(W, r)
    return sum(stream[i:i+r] not in good for i in range(len(word)))


def check_seeds():
    require(len(W) == len(set(factors(W, 20))) == 104)
    require(simulate(set(), 9977 + 104)[9977:] == W)
    certify_period(W)
    z, _ = certify_period(Z)
    require(replay(Z)[0] == (-2, -2, 0))
    pose, u, out, _ = replay(U)
    require(pose == (0, -4, 0))
    require((min(y for x, y in u), max(y for x, y in u)) == (-5, 0))
    require(max(y for x, y in z) == 0)
    prev = {(x, y+4): b for (x, y), b in out.items()}
    for nxt, common in ((u, {(1, 0), (1, -1)}), (z, {(1, -1), (0, -1)})):
        require(set(prev) & set(nxt) == common)
        require(all(nxt[q] == prev[q] for q in common))
    require(len(on(u)) == 6 and len(on(z)) == 16)
    require((1, -1) in on(u) and {(1, -1), (0, -1)} <= on(z))
    require(U[-2:] == Z[-2:] and U[-3] != Z[-3])
    for n in (1, 2, 3, 17, 100):
        seed = finite_seed(n)
        require(len(seed) == 5*n + 15)
        require(simulate(seed, 28*n + 104*4) == U*n + Z*4)
    # d_r is the cyclic count on U. e_r counts the final 28 starts on UZ^infty.
    table = []
    for r in range(5, 41):
        d = cyclic_defects(U, r)
        good = factors(W, r)
        e = sum((U+Z)[i:i+r] not in good for i in range(28))
        if r <= 13:
            require(d == 0)
        if 14 <= r <= 20:
            require(d == r - 13)
        if r == 21:
            require(d == 9)
        if 22 <= r <= 39:
            require(d == r - 11)
        if r in range(5, 15) or r in (21, 22, 39, 40):
            table.append((r, d, e))
    require([e for r, d, e in table if r <= 14] == [0, 2, 4, 5, 6, 7, 8, 9, 10, 11])
    require((21, 9, 18) in table)
    print("Seed family U^n Z^omega, |S_n|=5n+15, E=28n-2")
    print("Selected (r, cyclic U, last U before Z):", table)


def check_local():
    good14 = factors(W, 14)
    good20 = factors(W, 20)
    good21 = factors(W, 21)
    require(len(factors(W, 19)) == 103 and len(good20) == 104)
    # Every 14-legal word of length r is standard for r=15,...,20.
    for r in range(15, 22):
        prev = factors(W, r-1)
        joined = {a+b for a in prev for b in "01" if (a+b)[1:] in prev}
        missing = joined - factors(W, r)
        if r < 21:
            require(not missing)
    require(missing == {"000100001111010000100", "100100001111010000101"})
    print("Two possible exceptional 21-words:", sorted(missing))

    # At length k the values store the exact tuple of exceptional 21-starts.
    # The suffix condition enforces every 14-window; replay enforces physics.
    words = {w: () for w in good20}
    require(all(replay(w) for w in words))
    margin = [0] * 89
    longest = ""
    cluster_min = {}
    max_c = 0
    count93 = 0
    for k in range(21, 21 + 88 + 72 + 1):
        words = {w+b: bad + (() if w[-20:]+b in good21 else (k-21,))
                 for w, bad in words.items() for b in "01"
                 if w[-13:]+b in good14 and replay(w+b)}
        if k == 93:
            count93 = len(words)
        for w, bad in words.items():
            for i in bad:
                if i <= 88:
                    margin[i] = max(margin[i], k-21-i+1)
            # Every segment with exceptions can be cropped to its first one.
            if not bad or bad[0] != 0:
                continue
            longest = w
            require(k <= 92 and len(bad) <= 3)
            max_c = max(max_c, len(bad))
            j = k - 13
            # Append a bad 14-start at j, then locate the first good one.
            # Only a=1,2,3 need to be tested. a>=4 suffices for the bound.
            for a in (1, 2, 3):
                for tail in product("01", repeat=a+1):
                    v = w + "".join(tail)
                    if (v[-14:] not in good14 or
                        any(v[t:t+14] in good14 for t in range(j, j+a)) or
                        not replay(v)):
                        continue
                    require(len(bad) == 1)
                    if a == 1:
                        require(j == 9)
                    cluster_min[a] = max(cluster_min.get(a, 0), j)
    require(max_c == 3 and len(longest) == 92 and cluster_min.get(1) == 9)
    frontier = [(i, n) for i, n in enumerate(margin) if not i or n != margin[i-1]]
    require(frontier == [(0, 72), (20, 56), (50, 42), (51, 41), (52, 40),
                         (53, 39), (55, 29), (73, 11), (85, 10), (87, 9), (88, 3)])
    # Arbitrarily long admissible left context still does not suffice for R=2.
    # All copies of a site occur within at most 10 consecutive blocks since
    # blocks have common drift (2,2) and total local x-span < 20.
    v = W[41:] + W[:41]
    b = "10010000111101000010110"
    require(replay(v)[0] == (2, 2, 0))
    xs = [x for a in (v, b) for x, y in replay(a)[1]]
    require(max(xs) - min(xs) < 20 and replay(v*10+b))
    require(b[:21] in missing)
    require(all((v+v+b)[i:i+14] in good14 for i in range(len(v+v+b)-13)))
    print("14-legal physical words of length 93:", count93)
    print("Longest with first 21 exceptional:", len(longest), longest)
    print("Minimal sufficient margins (L,R):", frontier)
    print("Peak exceptions per 14-legal segment:", max_c)
    print("Largest offset to the next short bad-14 run by run length:", cluster_min)


if __name__ == "__main__":
    check_local()
    check_seeds()
    print("PASS")
