"""Checker for a finite-support nine-factor attraction certificate.

Requires only Python 3.10+, locality.py, bounded.py and the score file.
All inequalities are exact integer ones. No LP package is used.
"""
from __future__ import annotations
import sys
from pathlib import Path
from collections import Counter, defaultdict, deque
from itertools import product
from bounded import W, T, Strip, physical_words, digraph, components
from locality import factors, replay, require, certify_period, on, simulate

SIZE = 4
GAP = 20
CENTER = 125
FULL = (1 << 16) - 1


def rotations():
    """Map every mask to the minimum among the four rotations."""
    indices = [4*y+3-x for x, y in product(range(4), repeat=2)]
    rot = [0]*(FULL+1)
    for n in range(1, FULL+1):
        bit = n & -n
        rot[n] = rot[n-bit] | (1 << indices[bit.bit_length()-1])
    return [min(n, rot[n], rot[rot[n]], rot[rot[rot[n]]]) for n in range(FULL+1)]


def scores(path):
    canon = rotations()
    raw = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        value, weight = map(int, line.split())
        require(0 < value <= FULL and value == canon[value])
        require(value not in raw and weight > 0)
        raw[value] = weight
    table = [raw.get(z, 0) for z in canon]
    require(raw and table[0] == 0)
    return table


def nine_graph():
    """Derive the cycling components of the physical 149/150-word graph."""
    words = list(physical_words(9, 150))
    out, rev = digraph(words)
    parts = list(components(out, rev))
    index = {v: i for i, comp in enumerate(parts) for v in comp}
    require(len(words) == 164283 and len(out) == 157114 and len(parts) == 122277)
    require(sorted(len(c) for c in parts if len(c) > 1) == [24, 104, 34712])
    require(not any(z in out[z] for z in out))
    print("9-legal graph: edges / vertices / SCCs", len(words), len(out), len(parts), flush=True)
    depth = [0]*len(parts)
    graphs = {}
    for i, comp in enumerate(parts):
        for z in comp:
            for u in out[z]:
                j = index[u]
                if i != j:
                    require(i < j)
                    depth[j] = max(depth[j], depth[i]+1)
        if len(comp) == 1:
            continue
        idx = {v: j for j, v in enumerate(sorted(comp))}
        edges = [(idx[z], idx[u], z+u[-1]) for z in sorted(comp) for u in out[z] if u in comp]
        if len(comp) == 34712:
            require(len(edges) == 36277)
            graphs["H"] = edges
            print("Cycling component H:", len(comp), len(edges))
        else:
            rotor = T if len(comp) == 24 else W
            require(comp == factors(rotor, 149))
            require({w for a, b, w in edges} == factors(rotor, 150))
            graphs["T" if rotor == T else "W"] = edges
            print("Cycling component", "T:" if rotor == T else "W:", len(comp), len(edges))
    require(max(depth) == 362)
    print("condensation depth", max(depth), flush=True)
    # Vertices of paths that can eventually reach W.
    active = set(factors(W, 149))
    todo = list(active)
    while todo:
        v = todo.pop()
        for u in rev[v]:
            if u not in active:
                active.add(u)
                todo.append(u)
    legal10 = factors(W, 10)
    require(len(active) == 925)
    require(not active.intersection(max(parts, key=len)))
    require(all(v[i:i+10] in legal10 for v in active for i in range(140)))
    print("W predecessors, all 10-legal:", len(active), flush=True)
    return graphs


def cost_types(word, with_parity=False):
    """Collect square-cluster changes whose last visit is at CENTER."""
    path = replay(word)[3]
    x0, y0, _, _ = path[CENTER]
    result = []
    for x, y in product(range(x0-3, x0+1), range(y0-3, y0+1)):
        hits = [(i, 4*(a-x)+(b-y), bit)
                for i, (a, b, h, bit) in enumerate(path) if x <= a <= x+3 and y <= b <= y+3]
        if any(CENTER < i <= CENTER+GAP for i, j, bit in hits):
            continue
        first = CENTER
        for i, j, bit in reversed(hits):
            if i >= CENTER:
                continue
            if i+GAP < first:
                break
            first = i
        require(first >= GAP)
        before, after = {}, {}
        for i, j, bit in hits:
            if i < first:
                before[j] = 1-bit
            else:
                before.setdefault(j, bit)
            if i <= CENTER:
                after[j] = 1-bit
            else:
                after.setdefault(j, bit)
        if before != after:
            mask = sum(1 << j for j in before)
            a = sum(v << j for j, v in before.items())
            b = sum(v << j for j, v in after.items())
            result.append(((x+y) % 2, mask, a, b) if with_parity else (mask, a, b))
    return result


def worst(table, mask, a, b):
    """Maximum score change over all assignments of unseen cells."""
    free = FULL ^ mask
    cost = table[b] - table[a]
    z = free
    while z:
        cost = max(cost, table[b | z]-table[a | z])
        z = (z-1) & free
    return cost


def weighted_edges(edges, table):
    raw, cache = [], {}
    for i, j, w in edges:
        c = 0
        for triple in cost_types(w):
            if triple not in cache:
                cache[triple] = worst(table, *triple)
            c += cache[triple]
        raw.append((i, j, c))
    print("Distinct nonzero local change specifications", len(cache), flush=True)
    return raw


def verify_graph(raw, reward=1):
    """Produce and check vertex heights certifying every edge inequality."""
    out = defaultdict(list)
    for i, j, c in raw:
        out[i].append((j, c+reward))
    vals = [0]*len(out)
    queue, queued = deque(out), set(out)
    count = 0
    while queue:
        i = queue.popleft()
        queued.remove(i)
        for j, diff in out[i]:
            if vals[j] < vals[i]+diff:
                vals[j] = vals[i]+diff
                count += 1
                require(count < 20000000, "no graph certificate found")
                if j not in queued:
                    queue.append(j)
                    queued.add(j)
    require(all(vals[j] >= vals[i]+c+reward for i, j, c in raw))
    print("Maximum graph height", max(vals), "reward", reward, "relaxations", count, flush=True)
    return vals


def pristine_masks():
    """All local 4x4 masks from one or two nonoverlapping parallel W strips."""
    w = Strip(W)
    shapes = []
    for left, turn, phase in product(range(-10, 7), (1, -1), range(2)):
        code = 0
        for x, y in product(range(4), repeat=2):
            h = -7+(x+y-left) if turn == 1 else 3-(x+y-left)
            code |= w.after.get((h, (x+phase) % 2), 0) << (4*x+y)
        shapes.append((left, code))
    return ({0} | {q for i, q in shapes}
            | {p | q for i, p in shapes for j, q in shapes if i+10 < j})


def check_w(table):
    canon = rotations()
    patterns = {canon[z] for z in pristine_masks()}
    require(len(patterns) == 102)
    require(not any(table[z] for z in patterns))
    t = Strip(T)
    codes = {canon[sum(t.read(x-2, y+p) << (4*x+y)
                       for x, y in product(range(4), repeat=2))] for p in range(2)}
    require(codes == {1290, 2565} and not codes.intersection(patterns))
    print("Parallel-strip masks with zero score:", len(patterns), flush=True)
    print("Incompatible interior T input masks:", sorted(codes))


def check_eight_gap():
    """A one-step transient separates 8- and 9-legality from finite support."""
    v = W[103:]+W[:103]
    initial, _ = certify_period(v)
    require(replay(v)[0] == (2, 2, 0))
    require(all(1+y >= 1 for x, y in initial))
    seed = {(1+y, -x) for x, y in on(initial)}
    require(seed == {(1, -3), (1, -2), (1, -1), (2, -2), (3, -2), (3, 0),
                     (4, -3), (4, 0), (5, -3), (5, -1), (6, -2), (6, -1), (7, -1)})
    word = "0"+v
    require((W+W)[72:80] == word[:8] and word[:9] not in factors(W, 9))
    require(v[-1] == "1" and simulate(seed, 1+4*104) == "0"+v*4)
    print("E=1 eight/legal nine/illegal witness, first nine reads:", word[:9])


if __name__ == "__main__":
    fn = Path(__file__).with_name("nine-scores.txt")
    v = scores(sys.argv[1] if len(sys.argv) > 1 else fn)
    print("Highest square score", max(v), flush=True)
    g = nine_graph()
    raw = weighted_edges(g["H"], v)
    heights = verify_graph(raw)
    check_w(v)
    require(max(v) <= 3356 and max(heights) <= 27722)
    require(149 + 362 + 2*(23+103) == 763)
    require(3356 * 81**2 == 22018716)
    require(16 * 149 * 3356 + 27722 + 149 == 8028575)
    print("H length <= 22018716 * |E| + 8028575")
    check_eight_gap()
    print("PASS")
