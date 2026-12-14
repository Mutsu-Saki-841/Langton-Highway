"""Optional deterministic search and compression of the coverage witnesses.

python -B make.py POOL [--write]
POOL is the output of ./collect 330 185 100 73 58 49 40 31 20 16
The resulting seeds and runs are independently checked by verify.py.
"""
from pathlib import Path
from heapq import heapify, heappop, heappush
import argparse
import gzip
import sys
from lookup import HERE, W, EXCEPTIONS, budget

# Extra seeds first found by separate short-window searches.
EXTRA = (
    (9977, ()),
    (125, ((1,-3),(3,0),(2,1),(1,2),(1,1),(5,-2))),
    (76, ((1,-2),(2,1),(2,2),(-1,2),(-2,1),(-2,2),(-3,2))),
    (79, ((1,-1),(2,-2),(3,-3),(4,-3),(3,-5),(4,-5),(6,-5))),
    (80, ((-1,0),(-2,1),(-3,-2),(-3,-3),(1,-2),(1,-3),(2,-3))),
    (55, ((1,0),(2,1),(1,2),(0,3),(0,2),(0,1),(1,-1),(2,-1),(4,-1))),
    (78, ((1,0),(2,1),(3,2),(3,3),(5,2),(5,3),(5,5))),
    (115, ((-1,0),(-2,1),(-2,-3),(-1,-4),(0,-3),(2,-3))),
    (451, ((-2,-4),(0,-6),(1,-5))),
    (673, ((0,0),(-1,0),(0,-2))),
    (680, ((0,0),(-2,-1),(-5,-1))),
    (450, ((0,0),(-1,-2),(3,2))),
    (738, ((0,0),(2,1),(3,-6))),
    (572, ((1,0),(-4,3),(4,-1))),
    (660, ((1,0),(-5,3),(-10,4))),
    (382, ((1,0),(-1,2),(-4,-1))),
    (70, ((0,0),(-1,1),(-3,1),(-4,0),(-5,-1),(-4,-1),(-3,-1),(-2,-1),(-1,3))),
    (54, ((0,0),(-1,1),(-2,0),(-3,-1),(-2,-1),(-1,-1),(0,-1),(1,0),(1,1),(1,3))),
)
CYCLES = {(W+W)[j:j+20]:j for j in range(104)}
LANG = [{s[:r] for s in CYCLES} for r in range(21)]


def candidates(pool):
    with Path(pool).open() as src:
        for line in src:
            e, m, *v = map(int, line.split())
            yield e, tuple(zip(v[::2], v[1::2]))
    yield from EXTRA
    with gzip.open(HERE.parent/"price-bins.txt.gz", "rt") as src:
        next(src)
        for line in src:
            m, r, n, _, _, _, e, x, y, u, v = map(int, line.split())
            if n <= 210 and 5 <= r <= 10:
                yield e, ((x,y),(u,v))[:m]
    sys.path.insert(0, str(HERE.parent.parent/"spectrum"))
    from query import best
    for e in range(955):
        yield e, tuple(best(e)["sites"])


def analyse(e, sites):
    """Candidate screening. The separate verification handles infinite time."""
    board = {complex(x, y) for x, y in sites}
    z, d = 0j, 1j
    bits = []
    for j in range(e+20):
        b = z in board
        board.symmetric_difference_update({z})
        bits.append("1" if b else "0")
        d *= 1j if b else -1j
        z += d
    text = "".join(bits)
    code = phase = CYCLES[text[e:]]
    if e and W[phase-1] == text[e-1]:
        raise ValueError("incorrect entry")
    hist = [0]*232
    length = 231
    for j in range(e-1, -1, -1):
        if length >= 20 and W[code-1] == text[j]:
            code = (code-1) % 104
            length += 1
        else:
            length = min(length+1, 20)
            while text[j:j+length] not in LANG[length]:
                length -= 1
            if length == 20:
                code = CYCLES[text[j:j+20]]
        hist[min(length,231)] += 1
    vals = bytearray(232)
    n = 0
    for r in range(1,232):
        n += hist[r-1]
        vals[r] = min(n,211)
    return phase, bytes(vals)


def bank(pool):
    rows = []
    seen = set()
    for e, cells in candidates(pool):
        sites = tuple(sorted(cells))
        if sites in seen:
            continue
        seen.add(sites)
        phase, vals = analyse(e, sites)
        rows.append((len(sites), e, phase, sites, vals))
    rows.sort()
    return rows


def summarize(rows):
    scores = [[99]*232 for n in range(211)]
    for m, e, _, _, vals in rows:
        for r in range(5,232):
            n = vals[r]
            if n > 210:
                break
            if r <= n+21 and m < scores[n][r]:
                scores[n][r] = m
            if n == e and r == n+21:
                break
    missing = [(r,n) for n in range(211) for r in range(5,n+22)
               if scores[n][r] > budget(r,n)]
    if missing:
        raise ValueError(("missing",missing))
    defects = {(r,n) for n in range(62,137) for r in range(5,n+22)
               if scores[n][r] > 5}
    if defects != {(r,n) for n, rr in EXCEPTIONS.items() for r in rr}:
        raise ValueError("exception mismatch")
    return scores


def compress(rows, scores):
    targets = {(r,n) for n in range(211) for r in range(5,n+22)}
    upper = [max(row[5:n+22]) for n,row in enumerate(scores)]
    limits = [[min(upper[n],scores[n][r] if r <= 10 else budget(r,n))
               if r >= 5 else 0 for r in range(n+22)] for n in range(211)]
    def choices(row):
        m,e,_,_,val = row
        for r in range(5,232):
            n = val[r]
            if n > 210 or r > n+21:
                break
            if m <= limits[n][r]:
                yield r,n
            if n == e and r == n+21:
                break
    # At r=n+21 an exact entry at n is necessary. Start with one such
    # minimum witness per target, favouring long final intervals of coverage.
    entry = {}
    for id_,(m,e,phase,sites,val) in enumerate(rows):
        if e <= 210 and m <= upper[e]:
            key = m,val.index(e,5),id_
            if e not in entry or key < entry[e]:
                entry[e] = key
    chosen = {key[-1] for key in entry.values()}
    use = {}
    def select(id_):
        chosen.add(id_)
        for z in choices(rows[id_]):
            if z not in use:
                use[z] = id_
    for i in sorted(chosen):
        select(i)
    # Residual set covering. Packed forms with identical residual coverage
    # need only the first seed in the fixed lexicographic order.
    todo = targets-set(use)
    options = {}
    for i,row in enumerate(rows):
        meet = frozenset(z for z in choices(row) if z in todo)
        if meet:
            options.setdefault(meet,i)
    queue = [(-len(a),id_,a) for a,id_ in options.items()]
    heapify(queue)
    while todo:
        if not queue:
            raise ValueError(("uncovered",sorted(todo)))
        count,id_,a = heappop(queue)
        live = a & todo
        if not live:
            continue
        if len(live) < -count:
            heappush(queue,(-len(live),id_,live))
            continue
        select(id_)
        todo -= live
    ids = {i:j for j,i in enumerate(sorted(set(use.values())))}
    seeds, runs = [], []
    for i in ids:
        m,e,p,sites,_ = rows[i]
        seeds.append((e,p,m,*(k for pt in sites for k in pt)))
    for n in range(211):
        cutpoints = [n]
        previous = None
        for r in range(5,n+22):
            id_ = ids[use[r,n]]
            if id_ != previous:
                cutpoints.extend((r,id_))
                previous = id_
        runs.append(cutpoints)
    return seeds,runs


def encode(rows):
    return "".join(" ".join(map(str,row))+"\n" for row in rows).encode("ascii")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pool",type=Path)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    rows = bank(args.pool)
    print("Candidates",len(rows))
    scores = summarize(rows)
    seeds,runs = compress(rows,scores)
    print("Seeds",len(seeds),"runs",sum(len(row)//2 for row in runs))
    for name,data in (("seeds.txt",seeds),("runs.txt",runs)):
        if args.write:
            (HERE/name).write_bytes(encode(data))
        elif (HERE/name).read_bytes()!=encode(data):
            raise ValueError("regeneration mismatch "+name)
    print("PASS")

