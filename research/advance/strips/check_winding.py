"""Check the two-cut order theorem and canonical copy span in WINDING.md."""
from __future__ import annotations
from bisect import bisect_left
from collections import Counter
from itertools import combinations, groupby
from math import comb
from pathlib import Path
import argparse
import gzip
import check_strips as cs

def need(x, info):
    if not x:
        raise ArithmeticError(info)

def inspect(left, right):
    """Both arguments list increasing crossing times, starting with a right move."""
    n = len(left)
    events = sorted((t, side, i) for side, seq in enumerate((left, right))
                    for i, t in enumerate(seq))
    need(n == len(right) and len(set(t for t, _, _ in events)) == 2 * n, "cut times")
    nxt = {}
    length = {}
    entry = {}
    for (t, side, i), (u, other, j) in zip(events[::2], events[1::2]):
        need(side == i % 2 and other == 1 - j % 2, "temporal orientation")
        nxt[i] = j
        length[i] = u - t
        entry[i] = t
    need(set(nxt) == set(nxt.values()) == set(range(n)), "permutation")
    sign = [1 if b > a else -1 for a, b in zip(left, right)]
    result = []
    for sigma, items in groupby(range(n), key=sign.__getitem__):
        ids = list(items)
        r, z = ids[0], ids[-1]
        m = z - r + 1
        need(m % 2 == 1 and sigma == (-1) ** len(result), "odd blocks")
        a, b = (left, right) if sigma == 1 else (right, left)
        # Build the actual cycle as a comparison for the timing formulas.
        at, step, slots = r, 0, {}
        while at not in slots:
            slots[at] = step
            at = nxt[at]
            step += (-1) ** at
        need(at == r and sorted(slots) == ids and step == sigma, "cycle or winding")
        depth = [-sigma * slots[i] for i in sorted(ids, key=entry.__getitem__)]
        need(depth == sorted(depth) and depth[0] == 0, "chronological copy depths")
        D = depth[-1]
        actual_length = sum(length[i] for i in ids)
        need(actual_length == sum((right[i]-left[i]) * (-1)**i for i in ids), "length")
        cur = r
        jumps = 0
        while cur < z:
            new = bisect_left(a, b[cur], r, z + 1) - 1
            need(cur < new <= z and (new - cur) % 2 == 0, "forward jump")
            cur = new
            jumps += 1
        need(jumps == D and D <= (m-1)//2, "canonical span")
        lifted = list(slots.values())
        doubled = lifted + [v + sigma for v in lifted]
        spans = [max(doubled[j:j+m])-min(doubled[j:j+m]) for j in range(m)]
        need(min(spans) == D and max(spans) <= D + 1, "all rotations")
        # Extract the Dyck word directly from the ordered endpoints in the block.
        merge = sorted([(a[i], 1) for i in ids] + [(b[i], -1) for i in ids])
        bits = [x for _, x in merge]
        need(bits[0] == 1 and bits[-1] == -1 and bits[1:-1:2] == bits[2:-1:2],
             "paired crossing times")
        h = 0
        children = [[]]
        level = [0]
        v = 0
        for val in bits[1:-1:2]:
            h += val
            need(h >= 0, "Dyck prefix")
            if val == 1:
                children[v].append(len(children))
                children.append([])
                level.append(level[v]+1)
            else:
                v += 1
        need(h == 0 and v+1 == len(children), "Dyck endpoint")
        need(max(level) == D, "tree height")
        sizes = Counter(level)
        need(Counter(depth) == {i:sizes[i]+sizes[i+1] for i in range(D+1)}, "layer counts")
        # Cycle order must equal the depth-first contour of the same tree.
        contour = []
        def walk(v):
            contour.append((r+2*v-1 if v else r, -sigma * level[v]))
            for k in children[v]:
                walk(k)
                contour.append((r+2*k, -sigma * level[v]))
        walk(0)
        need(contour == list(slots.items()), "depth-first order")
        chronological = []
        for j, kids in enumerate(children):
            chronological.append(r+2*j-1 if j else r)
            chronological.extend(r+2*k for k in kids)
        need(chronological == sorted(ids, key=entry.__getitem__), "breadth-first order")
        result.append((r+1, z+1, sigma, actual_length, D))
    return result

def patterns(n):
    # All abstract merged histories have n-1 intermediate exits. The next
    # entry after each such exit uses the same side.
    for s in combinations(range(n-1), (n-1)//2):
        starts = set(s)
        merged = [0]
        for j in range(n-1):
            merged += [int(j not in starts)] * 2
        merged.append(n % 2)
        yield ([i for i, v in enumerate(merged) if v == 0],
               [i for i, v in enumerate(merged) if v == 1])

def abstract(last_n):
    total = 0
    for n in range(1, last_n + 1):
        counts = Counter()
        for a, b in patterns(n):
            counts[len(inspect(a, b))] += 1
        expected = {p: p * comb(n, (n-p)//2) // n for p in range(1, n+1) if not (n-p) % 2}
        need(counts == expected and counts.total() == comb(n-1, (n-1)//2), "Catalan counts")
        total += counts.total()
    print(f"PASS. All {total:,} merged chronological orders with 1 to {last_n} crossings per cut.")

def actual(record):
    n = len(record.arcs)
    cuts = [[None]*n for _ in range(2)]
    visits = record.copies[0]
    for label, (out, sign, interval) in record.arcs.items():
        cuts[(label-1) % 2][label-1] = visits[interval[0]][0]
        cuts[int(sign > 0)][out-1] = visits[interval[-1]][0] + 1
    return inspect(*cuts)

def examples():
    cs.reference()
    roots = (
        ("X", cs.run(0x453A, -145, -116, 25047, 22, 1, 1)),
        ("G", cs.run(0x4238, -146, -117, 142388, 65, 10, 1)),
        ("Y", cs.run(0x597F, -140, -123, 174156, 80, 1, 1, 624, 158)),
        ("Z", cs.run(0x32B7, -139, -121, 164677, 71, 1, 1, 520, 151, low=False)),
    )
    print("Each tuple gives the first and last index, winding, word length and span.")
    for name, rec in roots:
        data = actual(rec)
        rings = cs.cycles(rec, 10 if name == "G" else 1, ordinary=(name in ("Y","Z")))
        need([(r, s, length, span) for r, _, s, length, span in data] ==
             [(v.first, v.shift, len(v.word), v.span()) for v in rings], name)
        print(name, data)
        if name == "Z":
            need([s[-1] for s in data]==[3,2,3,2,3], "three deep cycles")

def standard():
    # Orient W to move in the positive x+y direction.  Its phase-zero
    # start is horizontal, hence at odd x+y on the actual grid.
    h, d, height = 0, 1, [0]
    for b in map(int, cs.W * 13):
        d = (d+1-2*b) % 4
        h += 1 if d < 2 else -1
        height.append(h)
    need(all(height[i+104] == height[i]+4 for i in range(len(height)-104)), "W drift")
    out = []
    for i in range(104,208):
        if max(height[i-104:i]) >= height[i]:
            continue
        drop = height[i] - min(height[i:i+104])
        crossings = 0
        for k in (1,2,3,10):
            width = 4*k
            vals = [(v-height[i])//width for v in height[i:i+104*k+1]]
            edges = sum(x != y for x,y in zip(vals, vals[1:]))
            if k == 1:
                crossings = edges
            need(edges == crossings and max(vals[:-1]) == 0 and vals[-1] == 1 and
                 -min(vals) == (drop+width-1)//width, "standard span")
        out.append((i%104, (i+1)%2, drop, crossings))
    need(out == [(45,0,6,21),(46,1,7,19),(55,0,8,31),(56,1,9,33)], "W records")
    print("W record phase, starting height parity, fall, crossing count", out)

def census(folder):
    roots = Counter()
    cycles = Counter()
    with gzip.open(folder/"branches.csv.gz", "rb") as handle:
        need(handle.readline().strip().endswith(b",c,delay,extra,cross,all,k"), "input columns")
        for row in handle:
            if not row.startswith(b"4x4,"):
                continue
            c, delay, extra, cross, mass, k = map(int, row.rsplit(b",",6)[1:])
            if extra:
                continue
            q = mass//104
            p = delay//104
            need(k==1 and 1<=p<=q<=6 and delay==104*p and mass==104*q, "ordinary row")
            even = (q+1-c%2)//2
            odd = q-even
            remainder = cross-21*even-19*odd
            y = (3*(remainder//2))%5
            x = (remainder-14*y)//10
            need(0<=x<=even and 0<=y<=odd and 10*x+14*y==remainder,
                 ("impossible crossing total", c, q, cross))
            roots[y] += 1
            if y==3:
                need(row.startswith(b'4x4,12983,-139,-121,'), "three-deep witness")
            cycles[19] += odd-y
            cycles[21] += even-x
            cycles[31] += x
            cycles[33] += y
    need(roots=={0:1796336,1:29320,2:7285,3:1} and roots.total()==1832942, "ordinary coverage")
    need(cycles=={19:76844,21:46143,31:1818349,33:43893}, "cycle histogram")
    print("Ordinary roots by number of span-three cycles", dict(sorted(roots.items())))
    print("All standard cycles by crossing count", dict(sorted(cycles.items())))
    print("All standard cycles", cycles.total())

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--through", type=int, default=17)
    p.add_argument("--census", type=Path, help="optional folder holding branches.csv.gz")
    args = p.parse_args()
    examples()
    abstract(args.through)
    standard()
    if args.census:
        census(args.census)
