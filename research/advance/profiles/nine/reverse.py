"""Independent graph reconstruction for NINE.md by backward physical steps.

Only the displayed literals in spiral.py and Python 3.10+ are needed.
Vertices are unsigned integers representing binary words of length 149.
"""
from collections import deque
from hashlib import sha256
import sys
from spiral import AXIS, B, C, M, TOKENS, W, check

DIRECTIONS = ((0, 1), (1, 0), (0, -1), (-1, 0))
BITS = 149
MASK = (1 << BITS)-1


def cyclic(word, size):
    repeated = word * (2+size//len(word))
    return {int(repeated[j:j+size], 2) for j in range(len(word))}


def generate():
    """Keep a fixed final pose and peel the path backwards."""
    allowed = cyclic(W, 9)
    # Earlier requested bit at each reverse-visited site.
    pending = {}
    def step(x, y, h, n, z):
        if n == BITS+1:
            yield z
            return
        dx, dy = DIRECTIONS[h]
        x -= dx
        y -= dy
        need = pending.get((x, y))
        for b in (0, 1) if need is None else (need,):
            u = z+(b << n)
            if n >= 8 and (u >> (n-8)) not in allowed:
                continue
            pending[x, y] = b ^ 1
            yield from step(x, y, (h - 1 + 2*b) % 4, n+1, u)
        if need is None:
            pending.pop((x, y), None)
        else:
            pending[x, y] = need
    yield from step(0, 0, 0, 0, 0)


def reach(graph, a):
    stack = [a]
    visited = {a}
    while stack:
        for x in graph[stack.pop()]:
            if x not in visited:
                visited.add(x)
                stack.append(x)
    return visited


def tokenize(component):
    words = [format(x, "0149b") for x in component]
    markers = [w.find(M) for w in words]
    check(min(markers) == 0 and max(markers) == 45)
    seen = set()
    for w in words:
        if w.startswith(M):
            start, row = len(M), ""
            for _ in range(3):
                a, = [a for a, code in TOKENS.items() if w.startswith(code, start)]
                row += a
                start += len(TOKENS[a])
            seen.add(row)
    printed = """AAB ABA ABB ABC BAA BAB BBA BBB BBC BBD BCA BCB BCC BCD BDB
                 CAA CAB CBA CBB CBC CBD CCA CCB CCC CCD CDB CDC DBB DBC DCB DCC"""
    check(seen == set(printed.split()))
    print("Backward H markers", markers.count(0), "max first offset", max(markers),
          "three-token words", len(seen))


def main():
    edges = list(generate())
    check(len(edges) == len(set(edges)) == 164283)
    if "--compare" in sys.argv:
        from check import bounded
        check(sorted(edges) == sorted(int(w, 2) for w in bounded.physical_words(9, 150)))
        print("All forward and backward 150-words agree")
    out = {}
    rev = {}
    for z in edges:
        a, b = z >> 1, z & MASK
        out.setdefault(a, []).append(b)
        rev.setdefault(b, []).append(a)
        out.setdefault(b, [])
        rev.setdefault(a, [])
    check(len(out) == len(rev) == 157114)
    h = sha256()
    for z in sorted(edges):
        h.update(z.to_bytes(19, "big"))
    print("Backward 150-words", len(edges), "vertices", len(out))
    print("Sorted big-endian zero-padded 19-byte words SHA-256", h.hexdigest())

    # Exhibit the three cyclic classes by direct mutual reachability.
    # Then topologically process the contracted graph to rule out others.
    groups = []
    owner = {}
    for j, block in enumerate((AXIS, W, C), 1):
        cycle = cyclic(block, BITS)
        start = min(cycle)
        forward = reach(out, start)
        backward = reach(rev, start)
        comp = forward & backward
        if j < 3:
            check(comp == cycle and all(sum(a in cycle for a in out[z]) == 1 for z in cycle))
        else:
            check(cycle <= comp and cyclic(B, BITS) <= comp)
        check(not any(z in owner for z in comp))
        groups.append(comp)
        for z in comp:
            owner[z] = -j
    check(list(map(len, groups)) == [24, 104, 34712])
    standard = reach(rev, min(groups[1]))
    check(len(standard) == 925 and standard.isdisjoint(groups[2]))
    tokenize(groups[2])

    dag = {owner.get(z, z): set() for z in out}
    for u, children in out.items():
        a = owner.get(u, u)
        for v in children:
            b = owner.get(v, v)
            if a != b or a >= 0:
                dag[a].add(b)
    counts = dict.fromkeys(dag, 0)
    for children in dag.values():
        for b in children:
            counts[b] += 1
    zero = deque(x for x, n in counts.items() if not n)
    score = {x: int(x >= 0) for x in dag}
    visits = 0
    while zero:
        u = zero.popleft()
        visits += 1
        for v in dag[u]:
            score[v] = max(score[v], score[u] + (v >= 0))
            counts[v] -= 1
            if not counts[v]:
                zero.append(v)
    check(visits == len(dag) and max(score.values()) == 360)
    print("Cyclic classes", list(map(len, groups)), "ancestors of W", len(standard),
          "maximum number of acyclic vertices", max(score.values()))
    print("PASS")


if __name__ == "__main__":
    main()

