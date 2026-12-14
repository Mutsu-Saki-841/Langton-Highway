"""Physical realizability of legal finite words. No solver is used.

Enumerate the minimal physical obstructions inside the 13- and 14-legal
languages, prove the lower family for k<=12, and verify local identities
for the long-return example. See MEMORY.md for the universal arguments.
"""
from collections import Counter
from pathlib import Path
import sys
from bounded import A, B, T, U, W, DIRECTIONS, components, digraph, physical_words
from locality import factors, on, replay, require

R = B[32:]
C = ("0010000111101000010010000111101000010111100001001000"
     "0111101000010111100001001000011110100")


def legal(word, k):
    good = factors(W, k)
    return all(word[i:i+k] in good for i in range(len(word)-k+1))


def bbox(word):
    _, z, _, _ = replay(word)
    return min(x for x, y in z), max(x for x, y in z), min(y for x, y in z), max(y for x, y in z)


def check_lower():
    require(replay(R)[0] == (1, 9, 2) and bbox(R) == (0, 4, -1, 10))
    require(replay(A)[0] == (0, -4, 0) and bbox(A) == (-3, 0, -5, 0))
    require(replay(B)[0] == (1, 11, 2) and bbox(B) == (-2, 4, -2, 12))
    require([(j, y, b) for j, (x, y, h, b) in enumerate(replay(R)[3]) if x == 0] == [(0, 0, 0)])
    require([(j, b) for j, (x, y, h, b) in enumerate(replay(A)[3]) if (x, y) == (0, -2)] ==
            [(8, 0), (16, 1)])
    require(replay(R + A*2) and replay(A*4 + B + A*4))
    require(legal(R+A*4+B+A*4, 12))
    for n in (5, 6, 15, 40):
        w = R + A*n+B+A*(n-1)+A[:9]
        require(len(w) == 56*n+153 and legal(w, 12))
        require(replay(w) is None and replay(w[1:]) and replay(w[:-1]))
    print("Fold: legal through length 12, minimal obstruction length 56n+153.")


def check_returns():
    require(replay(U)[0] == (0, -4, 0) and bbox(U) == (0, 3, -5, 0))
    require(replay(C)[0] == (13, -4, 3) and bbox(C) == (0, 14, -4, 0))
    require(len(C) == 89 and replay(U*2 + C + U*2))
    require(legal(U*2+C+U*2, 9) and legal(C+U[:4]+"0", 9))
    remaining = replay(U)[3][12:]
    require(max(y for x, y, h, b in remaining) <= -2)
    require([(t, b) for t, (x, y, h, b) in enumerate(remaining) if (x, y) == (2, -2)] == [(0, 1)])
    require(replay(U[:4]+"0")[3][-1] == (2, -2, 2, 0))
    for n in (5, 6, 13, 40):
        z = U*n+C
        length = 4*len(z)
        v = (z*5)[12:length+4]+"0"
        rec = replay(v)
        require(rec and legal(v, 9) and len(v) == length-7)
        require([i for i, (x, y, h, b) in enumerate(rec[3]) if x == y == 0] == [0, length-8])
        require(len(on(rec[1])) == 20*n+46)
        require(replay(v[:-1]+"1") is None and replay(v[1:-1]+"1"))
    print("Long return: 9-legal, consecutive visits separated by 112n+348.")


def walk(word, pose=(0, 0, 0)):
    x, y, h = pose
    for bit in word:
        h = (h + 1 - 2*int(bit)) % 4
        x += DIRECTIONS[h][0]
        y += DIRECTIONS[h][1]
    return x, y, h


def det(a, b):
    return a[0]*b[1]-a[1]*b[0]


def solve(pose, cycles):
    x, y, _ = pose
    d = -x, -y
    if not cycles:
        return () if d == (0, 0) else None
    if len(cycles) == 1:
        a = cycles[0][2]
        j = next(i for i in (0, 1) if a[i])
        n = d[j] // a[j]
        return (n,) if n >= 0 and d == (n*a[0], n*a[1]) else None
    require(len(cycles) == 2)
    a, b = cycles[0][2], cycles[1][2]
    r = det(a, b)
    require(abs(r) == 8)
    n, m = det(d, b) // r, det(a, d) // r
    if min(n, m) >= 0 and d == (n*a[0]+m*b[0], n*a[1]+m*b[1]):
        return n, m
    return None


def long_words(k):
    """All closed first-to-last-site candidates of length >150."""
    words = list(physical_words(k, 150))
    out, rev = digraph(words)
    parts = list(components(out, rev))
    colours = sorted(len(c) for c in parts if len(c) > 1)
    require(colours == ([28, 104] if k == 13 else [104]))
    require((len(out), len(words)) == ((732, 735) if k == 13 else (107, 107)))
    circuit = {}
    for comp in parts:
        if len(comp) == 1:
            v = next(iter(comp))
            require(v not in out[v])
            continue
        rotor = W if len(comp) == 104 else U
        require(comp == factors(rotor, 149))
        for v in comp:
            cur, lap = v, ""
            while True:
                [cur] = [u for u in out[cur] if u in comp]
                lap += cur[-1]
                if cur == v:
                    break
            require(len(lap) == len(comp) and lap in factors(rotor, len(rotor)))
            circuit[v] = lap

    seen, bad, returns = set(), set(), set()
    statistics = Counter()

    def visit(v, skeleton, pose, cycles):
        seen.add(v)
        if v in circuit and (not cycles or len(cycles[-1][1]) != len(circuit[v])):
            x, y, h = walk(circuit[v], (0, 0, pose[2]))
            require(h == pose[2])
            require(sorted((abs(x), abs(y))) == ([2, 2] if len(circuit[v]) == 104 else [0, 4]))
            cycles = cycles + [(len(skeleton), circuit[v], (x, y))]
        statistics["paths"] += 1
        mult = solve(pose, cycles)
        if mult is not None and out[v]:
            pre = skeleton
            for (i, lap, d), n in reversed(list(zip(cycles, mult))):
                pre = pre[:i]+lap*n+pre[i:]
            if len(pre) >= 150:
                require(walk(pre)[:2] == (0, 0))
                for u in out[v]:
                    word = pre+u[-1]
                    rec = replay(word)
                    if word[0] == word[-1]:
                        statistics["same bit"] += 1
                        if not rec and replay(word[1:]) and replay(pre):
                            bad.add(word)
                    elif rec and not any(x == y == 0 for x, y, h, b in rec[3][1:-1]):
                        returns.add(word)
        for u in out[v]:
            if u not in seen:
                visit(u, skeleton+u[-1], walk(u[-1], pose), cycles)
        seen.remove(v)

    for v in out:
        visit(v, v, walk(v), [])
    require((statistics["paths"], statistics["same bit"]) ==
            ((151320, 23) if k == 13 else (11134, 13)))
    print(k, "simple paths", statistics["paths"], "closed equal-bit candidates",
          statistics["same bit"], "long minimal obstructions", len(bad))
    return bad, max(map(len, returns), default=1)-1


def short_words(k):
    legal_k = factors(W, k)
    words = set(legal_k)
    require(all(replay(w) for w in words))
    longest_gap = 0
    bad = set()
    for n in range(k+1, 151):
        nxt = set()
        for w in words:
            for c in "01":
                v = w+c
                if v[-k:] not in legal_k:
                    continue
                rec = replay(v)
                if rec:
                    nxt.add(v)
                    if rec[3][-1][:2] == (0, 0) and not any(
                            x == y == 0 for x, y, h, b in rec[3][1:-1]):
                        longest_gap = max(longest_gap, n-1)
                elif v[1:] in words:
                    bad.add(v)
        words = nxt
    return bad, longest_gap


def check(write=False):
    check_lower()
    check_returns()
    all_bad = {}
    for k in (13, 14):
        a, ga = long_words(k)
        b, gb = short_words(k)
        result = a | b
        all_bad[k] = result
        hist = sorted(Counter(map(len, result)).items())
        require((len(result), hist[-1]) == ((28, (177, 2)) if k == 13 else (17, (117, 1))))
        print(k, "minimal obstructions by length", hist)
        print(k, "largest gap between consecutive visits", max(ga, gb))
    require(all_bad[14] <= all_bad[13])
    rows = ["length,legal14,word"]
    for w in sorted(all_bad[13], key=lambda v: (len(v), v)):
        rows.append(f"{len(w)},{int(w in all_bad[14])},{w}")
    data = "\n".join(rows)+"\n"
    target = Path(__file__).with_name("minimal-forbidden.csv")
    if write:
        target.write_text(data, encoding="ascii")
    else:
        require(target.read_text(encoding="ascii") == data)
    print("PASS")


if __name__ == "__main__":
    check("--write" in sys.argv[1:])
