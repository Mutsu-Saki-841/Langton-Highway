"""Check the optional longer-window certificate with integer arithmetic alone."""
import argparse
from fractions import Fraction
from hashlib import sha256
from functools import lru_cache
from pathlib import Path
from verify import M, TOKEN, SQUARE, eliminate, factors_at, language, possible, replay, rotate, text, turn


def contexts(triples, length):
    live = set(triples)
    levels = [len(live)]
    while len(next(iter(live))) < length:
        live = {s+t[-1] for s in live for t in triples if s[-2:] == t[:2]
                and possible(s+t[-1])}
        levels.append(len(live))
    print("Physical extensions", *levels)
    pruning = [len(live)]
    while True:
        heads = {s[:-1] for s in live}
        tails = {s[1:] for s in live}
        nxt = {s for s in live if s[:-1] in tails and s[1:] in heads}
        if nxt == live:
            break
        live = nxt
        pruning.append(len(live))
    print("Pruning", *pruning)
    assert live
    return sorted(live)


def directed_heights(edges):
    vertices = {x for a, b, w in edges for x in (a, b)}
    height = {x: 0 for x in vertices}
    for i in range(len(vertices)):
        changed = False
        for a, b, w in edges:
            if height[b] < height[a]+w:
                height[b] = height[a]+w
                changed = True
        if not changed:
            break
    assert all(height[b] >= height[a]+w for a, b, w in edges)
    print("Oriented states", len(vertices), "inequalities", len(edges),
          "height bound", max(height.values()))
    return height


@lru_cache(None)
def observed_cells(token):
    flips = set()
    for q, _ in replay(TOKEN[token])[0]:
        flips.symmetric_difference_update((q,))
    return tuple(sorted({(x+i, y+j) for x, y in flips
                         for i in range(-2, 3) for j in range(-2, 3)}))


def local_key(s, center):
    past, (x, y, heading) = replay(M+text(s[:center]))
    after, _ = replay(text(s[center:]))
    board = {}
    for (u, v), b in past:
        board[turn((u-x, v-y), -heading % 4)] = 1-b
    for q, b in after:
        board.setdefault(q, b)
    return (s[center-1:center+2], tuple(board.get(q) for q in observed_cells(s[center])))


def check(path, direct=False):
    raw = list(map(int, Path(path).read_text(encoding="ascii").split()))
    length, center, scale = raw[:3]
    assert (length, center, scale) == (9, 4, 20000)
    credit = raw[3:12]
    weight = raw[12:]
    assert min(credit) >= 0 and len(weight) == 512
    assert min(weight) == weight[0] == 0
    for m in range(512):
        assert weight[m] == weight[rotate(rotate(m))]
        assert weight[m] <= sum(v for j, v in enumerate(credit) if m >> j & 1)
    for p in (0, 1):
        assert sum(credit[3*i+j if (p+i+j) % 2 == 0 else 3*j+2-i]
                   for i, j in SQUARE) == sum(credit)
    tables = [weight, [weight[rotate(m)] for m in range(512)]]
    directed = []
    width = tests = steps = 0
    cache = {}
    digest = sha256()
    evaluated = 0
    for s in contexts(language(), length):
        key = local_key(s, center)
        if direct or key not in cache:
            terms = [(u, f) for p, u, f in factors_at(s, tables, center=center)]
            evaluated += 1
            value, (w, n, k) = eliminate(terms)
            assert cache.setdefault(key, value) == value
            width, tests, steps = max(width, w), tests+n, steps+k
        top = cache[key]
        digest.update(f"{s} {top}\n".encode('ascii'))
        dx, dy, e = replay(TOKEN[s[center]])[1]
        for h in range(4):
            x, y = turn((dx, dy), h)
            directed.append(((s[:-1], h), (s[1:], (h+e) % 4), top+1+scale*x))
    print("Distinct local keys", len(cache), "local tests", evaluated)
    print("SHA256 of sorted word/maximum pairs", digest.hexdigest())
    print("Eliminated bits", steps, "maximum joint scope", width, "assignment tests", tests)
    directed_heights(directed)
    bound = Fraction(scale, sum(credit))
    print("Scale", scale, "single-cell credit", sum(credit))
    print("Nonstandard nine-legal tails have lower radial density at least", min(Fraction(1, 2), bound))
    return min(Fraction(1, 2), bound)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", action="store_true", help="Disable local-context reuse")
    args = parser.parse_args()
    assert check(Path(__file__).with_name("sparse.txt"), args.direct) == Fraction(4000, 22817)
    print("PASS")

