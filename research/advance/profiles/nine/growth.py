"""Finite identities and a small replay for GROWTH.md. Python 3.10+."""
from collections import Counter
from itertools import product, combinations, permutations

from grammar import bad, physical, trace, GOOD
from spiral import AXIS, B, C, D, I, J, M, P, S, TOKENS, W, bits, check


def turn_histogram(word, count):
    """Sparse linear combinations of the short match histogram."""
    hist = Counter()
    check(len(word) >= count + 54)
    for i in range(count):
        match = next((j - 1 for j in range(1, 56) if word[i:i+j] not in 2 * W), 55)
        hist[match] += 1
    return (hist[20]-hist[21]+hist[28]-hist[35]+2*hist[54],
            -2*hist[9]+hist[11]+2*hist[12]-2*hist[13]+hist[20]-hist[27]+hist[28],
            hist[9], hist[18]-hist[12]+hist[54], hist[39]-hist[40]+hist[46]-hist[47],
            hist[11]-hist[9], hist[46]-hist[47], hist[41]-hist[46],
            hist[28]-hist[35], hist[47]-hist[54], hist[40]-hist[41],
            hist[20]-hist[21]+hist[28]-hist[35], hist[54], hist[27]-hist[28])


def scores():
    triples = set("""
    AAB ABA ABB ABC BAA BAB BBA BBB BBC BBD BCA BCB BCC BCD BDB
    CAA CAB CBA CBB CBC CBD CCA CCB CCC CCD CDB CDC DBB DBC DCB DCC
    """.split())
    all_edges = {}
    patterns = ("B", "C", "CB", "DB", "DCB", "DCC", "AA", "CA", "BA", "A", "D")
    for t in map("".join, product("ABCD", repeat=5)):
        if any(t[i:i+3] not in triples for i in range(3)):
            continue
        turn = {"A": 1, "D": 2}.get(t[0], 0)
        scores = turn_histogram(bits(t), len(TOKENS[t[0]]))
        labels = (turn, turn) + tuple(int(t.startswith(p)) for p in patterns) + (0,)
        check(len(labels) == len(scores))
        residual = tuple(x-y for x, y in zip(scores, labels))
        all_edges.setdefault(t[:4], []).append((t[1:], residual))
    # Check all formulas directly as coboundaries. No inverse matrix.
    queue = ["BBBB"]
    potential = {"BBBB": (0,) * 14}
    for t in queue:
        for u, residual in all_edges[t]:
            target = tuple(x+y for x, y in zip(potential[t], residual))
            if u not in potential:
                potential[u] = target
                queue.append(u)
            else:
                check(potential[u] == target)
    check(len(potential) == len(all_edges) == 89)
    check(sum(map(len, all_edges.values())) == 253)
    check(turn_histogram(AXIS * 4, len(AXIS)) == (0,) * 13 + (1,))
    print("Two turn identities and twelve sparse inversions on 253 edges. Potential ranges",
          [(min(x), max(x)) for x in zip(*potential.values())])


def arms():
    # Doubled coordinates of the local anchor.
    def displacement(w):
        _, x, y, h, _ = list(trace(w))[-1]
        u, v = (1, -5)
        for _ in range(h):
            u, v = v, -u
        check((u-1) % 2 == (v+5) % 2 == 0)
        return (x+(u-1)//2, y+(v+5)//2, h)
    g = bits("BBBCAB")
    check(displacement(g) == (0, 16, 3) and len(g) == 115)
    for w in (B, C):
        x, y, h = displacement(w)
        check((x, y, h) == ((1, 3, 0) if w == B else (0, 4, 0)))
        check(x+y == 4 and x == int(w == B))
        x, y = y, -x
        check(x-y == 4 and -y == int(w == B))
    corner = C * 128 + g + C * 128
    check(not bad(corner) and physical(corner))
    check(not any(corner[i:i+149] in GOOD for i in range(len(corner)-148)))
    for x, y in product((B, C), repeat=2):
        check([i for i in range(len(x)) if (x+y).startswith(M, i)] == [len(x)-8])
    check(all(any(w[i:i+8] == M == w[i+15:i+23] for i in range(127)) for w in GOOD))
    print("Straight clocks and 115-bit turn passed")


def minor_transition():
    # Exhaustively compare the 0/1 matchings with the increasing one, H0=6.
    for m in range(7):
        for x, y in product(combinations(range(6), m), repeat=2):
            legal = [a for a in permutations(y) if all(j-i in (0, 1) for i, j in zip(x, a))]
            check(not legal or legal == [y])
    print("Ordered one-step subset kernel passed for H0=6")


def example():
    # An exact rational mean step, chosen close to the entropy maximizer.
    # Make the prescribed B count integral and absorb the buffers using C.
    k, w = 8, 125
    part = []
    for i in range(1, k+1):
        a = (k+i)*w
        nb = 72*a//125
        length = a-260
        check(nb < length)
        u = "".join(B if (j+1)*nb//length > j*nb//length else C for j in range(length))
        part.append(C*128 + u + C*128 + bits("BBBCAB"))
    exit_word = "".join(B if (j+1)*72//125 > j*72//125 else C for j in range(5*k*w))
    body = "".join(part) + C*128 + exit_word + C*128 + B*77 + C*16
    check(not bad(body) and physical(body))
    for d in range(4):
        lead = W*16 + J if d == 3 else ""
        rear = (W+P)*(max(2-d, 0)) + (W*16+P)*min(d, 2)
        w0 = (lead + body + S + AXIS*16 + I + rear)[d % 2:]
        full = w0 + W*16
        e = len(w0)-7
        check(physical(full) and len(bad(full)) == 3)
        starts = [i for i in range(len(full)-148) if full[i:i+149] in GOOD]
        runs = [t for z, t in zip([-2]+starts, starts) if t != z+1]
        check(len(runs) == d+1 and runs[-1] == e)
        print("Eight bends and N9=3, d", d, "entry", e)


if __name__ == "__main__":
    scores()
    arms()
    minor_transition()
    example()
    print("PASS")

