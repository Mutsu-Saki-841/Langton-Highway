"""Joint, parity-aware certificate for all finite nine-factor budgets.

Only the standard library and the nearby locality.py, bounded.py, nine.py
are used. No caches, solvers or external data are used by this verifier.
"""
from pathlib import Path
from itertools import product
from nine import (FULL, W, T, Strip, require, rotations, nine_graph, cost_types,
                  verify_graph, worst, check_eight_gap)

REWARD = 63
LIMIT = 2044
FILE = Path(__file__).with_name("nine-linear-scores.txt")


def scores():
    canon = rotations()
    raw = [{}, {}]
    for line in FILE.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        p, code, weight = map(int, line.split())
        require(p in (0, 1) and 0 < code <= FULL and code == canon[code])
        require(code not in raw[p] and 0 < weight <= LIMIT)
        raw[p][code] = weight
    table = [[r.get(q, 0) for q in canon] for r in raw]
    require(max(map(max, table)) == LIMIT and all(row[0] == 0 for row in table))
    print("Nonzero rotation classes by parity", list(map(len, raw)), flush=True)
    return table


def check_w(tables):
    """Every square intersecting the infinite W band, arbitrary exterior."""
    strip = Strip(W)
    checks = 0
    largest = []
    for level, phase in product(range(-13, 4), range(2)):
        # Lower-left corner has local x=phase, x+y=level.
        mask = new = 0
        for i, j in product(range(4), repeat=2):
            z = phase+i, level-phase+j
            a, b = strip.read(*z), strip.read(*z, after=True)
            if a is not None:
                require(a == 0)
                mask |= 1 << (4*i+j)
                new |= b << (4*i+j)
        checks += 1 << (16-mask.bit_count())
        largest.append(worst(tables[level % 2], mask, 0, new))
    require(len(largest) == 34 and max(largest) == 0)
    print("W strip: 34 positions, exterior assignments", checks,
          "largest increase", max(largest), flush=True)


def check_component(edges, tables):
    cache = {}
    raw = []
    for i, j, w in edges:
        c = 0
        for key in cost_types(w, with_parity=True):
            if key not in cache:
                p, mask, a, b = key
                cache[key] = worst(tables[p], mask, a, b)
            c += cache[key]
        raw.append((i, j, c))
    print("Nontrivial square transitions", len(cache), flush=True)
    heights = verify_graph(raw, REWARD)
    return max(heights)


def check_all():
    table = scores()
    check_w(table)
    g = nine_graph()
    gt = check_component(g["T"], table)
    gh = check_component(g["H"], table)
    b, r = LIMIT, REWARD
    # At most 149+362+2*103=717 literals for each 9-legal chunk.
    # A W block has at most 20*17 exceptional square anchors.
    require(149 + 362 + 2*103 == 717 and 20*17 == 340)
    require(16*b <= 520*r)
    c = (16*718 + 340 + 2*16*149)*b + 2*149*r + gt + gh
    print("Exact constant numerator", c, "denominator", r, flush=True)
    require(c + 718*r <= 550000*r)
    print("N_l <= 520m + (550000 + l - 1)(N_9 + 1)", flush=True)
    check_eight_gap()


if __name__ == "__main__":
    check_all()
    print("PASS")
