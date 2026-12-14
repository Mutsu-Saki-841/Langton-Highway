"""Rebuild the radial tables and all nonconstant templates, Python 3.10+.

The optional command line argument is a C++ executable compiled from
profiles.cpp. Without it, compare the stored headers and radial tables.
"""
from __future__ import annotations

import csv
import gzip
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
COVER = HERE.parent / "pair-audit"
CENSUS = HERE.parent / "pair" / "census.txt"
FIXED = HERE.parent / "pair" / "fixed.txt"
BASE = (0, 0)
ZERO = (0, 0, 0)
POINT = (-36, -11, -2, -58)


@cache
def fixed_groups():
    table = {}
    with FIXED.open(encoding="ascii") as f:
        for line in f:
            kind, *data = line.split()
            m, R, *z = map(int, data)
            if kind == "R":
                assert len(z) == 37 and (m, R) not in table
                table[m, R] = (z, [])
            else:
                assert kind == "L" and len(z) == 3
                table[m, R][1].append(tuple(z))
    return table


def fixed_values(group, r):
    row, lengths = group
    n, entry = row[:2]
    if r < 5:
        assert entry > 0 and row[17] == 0
        score = eq = 0
    elif r < 20:
        score, eq = row[r - 3], row[r + 12]
    else:
        score = entry - sum((L + 1 - r) * k for L, k, _ in lengths if L >= r)
        eq = n - sum(h for L, _, h in lengths if L >= r)
    return n, entry, score, eq


def norm(p):
    return max(abs(p[0]), abs(p[1]))


def move(s, axis, mask, t):
    dx = 2 * t * (1 if axis > 0 else -1)
    dy = dx if abs(axis) == 1 else -dx
    return tuple((x + dx, y + dy) if mask >> i & 1 else (x, y)
                 for i, (x, y) in enumerate(s))


def shape(p, q, a=0, b=0):
    """m, s, t. m=0 point, 1 ray, 2 coupled axes, 3 independent axes.

    A ray has fixed radius s and moving radius t. For a triangle x is
    the common shift, with bounds 2x+s<=R, 2(x+y)+t<=R.
    """
    s, t = norm(p), norm(q)
    if not a:
        return 0, max(s, t), 0
    if not b:
        if a == 1:
            return 1, t, s
        if a == 2:
            return 1, s, t
        assert a == 3
        return 1, 0, max(s, t)
    assert (a, b) in ((1, 2), (1, 3), (3, 2))
    if (a, b) == (1, 2):
        return 3, s, t
    return (2, s, t) if a == 3 else (2, t, s)


def sizes(keys, R):
    """Count points of the specified radial shape in a closed box."""
    kind, s, t = keys
    if R < max(s, t):
        return 0
    A, B = (R - s) // 2, (R - t) // 2
    if kind == 0:
        return 1
    if kind == 1:
        return B + 1
    if kind == 3:
        return (A + 1) * (B + 1)
    assert kind == 2
    k = min(A, B)
    return (k + 1) * (B + 1) - k * (k + 1) // 2


def read_plan():
    hints = []
    observed = []
    dist = Counter()
    with CENSUS.open(encoding="ascii") as f:
        for line in f:
            z = line.split()
            if z[0] == "P":
                assert int(z[1]) == len(observed)
                observed.append(tuple(map(int, z[2:])))
            if z[0] == "Q":
                assert int(z[1]) == len(hints)
                hints.append(tuple(map(int, z[2:])))
            if z[0] == "G":
                m, e, a, b, count = map(int, z[1:])
                dist[m, e, a, b] += count
    with (COVER / "parents.csv").open(encoding="ascii") as f:
        parents = list(csv.DictReader(f))
    assert len(hints) == len(parents) == len(observed) == 2058
    for row, seen in zip(parents, observed):
        st = [int(row[k]) for k in "t1 x1 y1 E U c fixed right slab".split()]
        st += [0, 22] if st[5] else [22, 0]
        st.append(int(row["fnv1a64"], 16))
        assert tuple(st) == seen
    return parents, hints, dist


def jobs(target):
    """Decode only active templates, aggregating the other seeds by radius."""
    parents, hints, dist = read_plan()
    simple, split, singles = Counter(), Counter(), Counter()
    first = Counter()
    point_count = 0

    def submit(m, p, q=BASE, a=ZERO, b=ZERO):
        print(m, *p, *q, *a, *b, file=target)
        if m == 2 and (a[1] or b[1]):
            split[shape(p, q, a[1], b[1])] += 1
        if m == 1:
            singles[shape(p, q, a[1])] += 1

    def singleton(s):
        nonlocal point_count
        point_count += 1
        split[shape(*s)] += 1
        if s[0] + s[1] == POINT:
            submit(2, *s)

    def ray(s, a, plan):
        k, c = next(plan), next(plan)
        assert 0 <= k <= 46
        for z in range(k):
            singleton(move(s, *a, z))
        submit(2, *move(s, *a, k), (*a, c))

    def corner(s, a, b, plan):
        k, c, d = next(plan), next(plan), next(plan)
        assert k in (0, 8, 16, 32)
        q = move(s, *a, k)
        submit(2, *move(q, *b, k), (*a, c), (*b, d))
        for i in range(k):
            ray(move(s, *a, i), b, plan)
        for j in range(k):
            ray(move(q, *b, j), a, plan)

    submit(0, BASE)
    with gzip.open(COVER / "children.csv.gz", "rt", encoding="ascii") as f:
        rows = csv.reader(f)
        assert next(rows) == ["t1", "t2", "x2", "y2", "code"]
        for row, h, (key, items) in zip(parents, hints, groupby(rows, key=lambda x: x[0]),
                                      strict=True):
            assert key == row["t1"]
            p = int(row["x1"]), int(row["y1"])
            c = int(row["c"])
            axis = (1 if row["dx"] == row["dy"] else 2) * (1 if int(row["dx"]) > 0 else -1)
            submit(1, p, BASE, (-1, 1, c) if c else ZERO)
            plan = iter(h)
            for _, t, x, y, code in items:
                q = int(x), int(y)
                first[int(bool(c)), code] += 1
                if not c and code == "L":
                    simple[shape(p, q)] += 1
                    singleton((p, q))
                elif not c:
                    assert code == "l"
                    simple[shape(p, q, 2)] += 1
                    ray((p, q), (axis, 2), plan)
                elif code in ("L", "R"):
                    a = 1 if code == "L" else 3
                    simple[shape(p, q, a)] += 1
                    ray((p, q), (-1, a), plan)
                else:
                    assert code in ("l", "r", "M")
                    a = (-1, 3 if code == "r" else 1)
                    b = (-1, 3) if code == "M" else (axis, 2)
                    simple[shape(p, q, a[1], b[1])] += 1
                    corner((p, q), a, b, plan)
            assert next(plan, None) is None
    assert point_count == 2274567
    assert sum(simple.values()) == 1954645 and sum(split.values()) == 2357748
    assert sum(first.values()) == sum(simple.values())
    radii = summarize(simple, split, singles)
    return radii, dist


def summarize(simple, split, singles):
    def maximum(table, kinds):
        return max(max(s, t) for k, s, t in table if k in kinds)

    end = max(maximum(table, range(4)) for table in (simple, split, singles))

    def values(table):
        return [sum(n * sizes(key, r) for key, n in table.items()) for r in range(end + 8)]

    u = values(singles)
    v = values(simple)
    assert v == values(split)
    for m, lst in ((1, u), (2, v)):
        for j in range(end, end + 4):
            assert lst[j + 4] - 2 * lst[j + 2] + lst[j] == (0 if m == 1 else 528)
    points = values({key: n for key, n in split.items() if key[0] == 0})
    return {"tail": end, "single": u, "pair": v, "fixed": points,
            "point_radius": maximum(split, [0]), "active_radius": maximum(split, [1, 2, 3]),
            "single_radius": maximum(singles, range(4)),
            "raw_radius": maximum(simple, range(4))}


def inspect(inputs, source, expected, sink=None):
    data = sha256()
    counts = Counter()
    benchmark = 0
    total = 0
    for job, line in zip(inputs, source, strict=True):
        fields = list(map(int, line.split()))
        assert fields[:11] == list(map(int, job.split()))
        m, e, i, j = fields[0], fields[11], fields[6], fields[9]
        t, size = 27, []
        for flag in (1, 2, 3):
            n = fields[t]
            size.append(n)
            t += 1 + n
        a, b = sorted((size[0] + size[2], size[1] + size[2]), reverse=True)
        assert int(bool(i)) + int(bool(j)) == int(bool(a)) + int(bool(b))
        if m == 2 and not i:
            assert tuple(fields[1:5]) == POINT and e == 267793
            benchmark += 1
        elif m:
            counts[m, e, a, b] += 1
        else:
            assert e == 9977
        total += 1
        data.update(line)
        if sink:
            sink.write(line)
    assert benchmark == 1 and total == 85241
    keep = Counter({k: v for k, v in expected.items() if k[0] == 1 or k[2] or k[3]})
    assert counts == keep
    print("profiles", total, "entry distributions checked", sum(counts.values()))
    print("uncompressed sha256", data.hexdigest())


def main():
    if not __debug__:
        raise RuntimeError("assertions disabled")
    if len(sys.argv) > 2:
        raise SystemExit("python -B build.py [path-to-profiles-executable]")
    stored = HERE / "profiles.txt.gz"
    radial = HERE / "radii.json"
    with TemporaryDirectory() as wd:
        plan, out = Path(wd) / "jobs.txt", Path(wd) / "values.txt"
        with plan.open("w", encoding="ascii", newline="\n") as f:
            sizes, expected = jobs(f)
        print("radial boundaries", {k: n for k, n in sizes.items() if isinstance(n, int)})
        if len(sys.argv) == 2:
            subprocess.run([Path(sys.argv[1]).resolve(), plan, out], check=True)
            packed = Path(wd) / "new.txt.gz"
            with plan.open("rb") as inputs, out.open("rb") as source, packed.open("wb") as f:
                with gzip.GzipFile(fileobj=f, filename="", mode="wb", compresslevel=5, mtime=0) as sink:
                    inspect(inputs, source, expected, sink)
            stored.write_bytes(packed.read_bytes())
            radial.write_text(json.dumps(sizes, separators=(",", ":")) + "\n", encoding="ascii")
        else:
            with plan.open("rb") as inputs, gzip.open(stored, "rb") as src:
                inspect(inputs, src, expected)
            assert json.loads(radial.read_text(encoding="ascii")) == sizes
    print("PASS")


if __name__ == "__main__":
    main()
