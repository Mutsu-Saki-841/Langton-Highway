"""Differential and physical regression tests of the generated offline HTML.

Requires Python >=3.10 and Node.js >=18, both with standard libraries only.
Run with assertions: python -B verify.py
"""
from __future__ import annotations
import hashlib
import json
import random
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
import build
import physical

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "global"))
from query import Table, A

ENTRY = build.entry


def require(condition, note):
    if not condition:
        raise AssertionError(note)


def compact(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def encode(obj):
    """JS BigInts are emitted as exact decimal strings. Booleans stay Boolean."""
    if type(obj) is int:
        return str(obj)
    if isinstance(obj, (list, tuple)):
        return list(map(encode, obj))
    if isinstance(obj, dict):
        return {k: encode(v) for k, v in obj.items()}
    return obj


def test_plan(table):
    cases = set()
    lengths = set(range(6, 121))
    lengths.update((153, 194, 200, 321, 989, 1887, 1888, 1889, 55000, 55979,
                    55980, 55981, 55982, 56072, 56073, 56074, 10**9, 10**24,
                    2**53+1, 10**160+1))
    for r in sorted(lengths | set(range(1, 6))):
        bs = {0, 1, 2, 17, 50, 224, 225, 226, 254, 255, 256, 279, 280, 281, 282,
              284, 285, 3821, 3822, 3823, 3824, 3826, 3827, 3828, 10**9,
              2**53-1, 2**53, 2**53+1, 10**24, 10**180+99}
        if r >= 6:
            for unique in (False, True):
                t = table.threshold(r, unique)
                bs.update((t-1, t, t+1))
        cases.update((b, r) for b in bs)
    cases.update((b, 5) for b in range(226))

    # Both sides of every short budget breakpoint and every long-table
    # segment start, including simultaneous changes in r and B.
    for r, rows in table.short.items():
        for f, _, _ in rows:
            cases.update((b, r) for b in (f-1, f, f+1) if b >= 0)
    for f, row in zip(table.levels, table.ids):
        for start, _ in row:
            cases.update((b, r) for b in (f-1, f, f+1) if b >= 0
                         for r in (start-1, start, start+1))
    rng = random.Random(1043823)
    for _ in range(3200):
        b = rng.randrange(4000)
        r = rng.randrange(1, 200_000)
        cases.add((b, r))
        if rng.randrange(10) == 0:
            r = rng.getrandbits(rng.randrange(60, 730)) + 1
            b = (5*r+163567)//116
            cases.update((b+i, r) for i in (-1, 0, 1) if b+i >= 0)
    masses = list(range(0, 515)) + [9999, 2**53-1, 2**53, 2**53+1, 10**150, 10**181+13]
    return sorted(cases), sorted(lengths), masses


def coords(row):
    mask = int(row["mask"], 16)
    return [(int(row["x"])+i, int(row["y"])+j)
            for j in range(4) for i in range(4) if mask & (1 << (4*j+i))]


def check_queries(table, plan, answer):
    cases, lengths, _ = plan
    expected = [[table.threshold(r, False), table.threshold(r, True)] for r in lengths]
    require(encode(expected) == answer["thresholds"], "sustained thresholds")
    require(len(cases) == len(answer["queries"]), "number of queries")
    histogram = Counter()
    digest = hashlib.sha256()
    for (b, r), actual in zip(cases, answer["queries"]):
        q = table.query(b, r)
        a = A(b, r) if b >= 225 and r >= 5 else None
        residual = None
        if r >= 6:
            v, f, key = table.residual(b, r)
            residual = dict(f=f, v=v, key=key)
        expected = encode([q, a, residual])
        require(actual == expected, (b, r, actual, expected))
        histogram[q["case"]] += 1
        rows = [q] + [q[k] for k in ("example_tie", "also_X") if k in q]
        if "minimum_Y_index" in q:
            rows += [dict(q, x=q["x"]-2*10**30, y=q["y"]-2*10**30)]
        for row in rows:
            digest.update(compact(encode(coords(row)))+b"\n")
    require(digest.hexdigest() == answer["points"], "all absolute black-cell lists")
    require(len(histogram) == 7, "all query branches")
    print("Queries, witnesses and residual envelope:", len(cases))
    for case, n in sorted(histogram.items()):
        print(" ", case, n)
    print("Threshold pairs:", len(lengths))
    print("Coordinate stream SHA-256:", digest.hexdigest())


def check_masses(masses, answer, word):
    checked = frames = 0
    require(len(masses) == len(answer["masses"]), "number of masses")
    for m, (info, digest) in zip(masses, answer["masses"]):
        e = ENTRY.maximum(m)
        if e is None:
            require(info is None and digest is None, ("infeasible seed", m))
            continue
        prefix, copies = ENTRY.template(m)
        expected = encode(dict(m=m, odd=bool(m % 2), E=e, prefix=prefix, copies=copies))
        require(info == expected, ("mass formula", m))
        if m > 512:
            require(digest is None, "compressed mode")
            continue
        seed = ENTRY.extremizer(m)
        read, _, _, visits = physical.trace(seed, e+208+9, logging=True)
        bits = "".join(map(str, read))
        frame_hash = hashlib.sha256(compact([seed, bits, visits])).hexdigest()
        require(frame_hash == digest, ("seed, all bits, poses and current black counts", m))
        require(read[e:e+208] == word*2 and read[e-1] != word[-1], ("entry", m))
        checked += 1
        frames += len(visits)
    expected_phases = defaultdict(list)
    digits = "".join(map(str, word))
    for i in range(104):
        expected_phases[(digits+digits)[i:i+9]].append(i)
    require(answer["phases"] == expected_phases, "all phase lists")
    print("Mass formulas:", len(masses), "materialized seeds:", checked)
    print("All poses and reads, including window lookahead:", frames)
    print("Distinct legal 9-blocks:", len(expected_phases))


def check_direct(plan, answer, word):
    print("Independent direct replay with translation certificates")
    print(" B r mask x y N5 Nr E")
    pairs = ((280, 10), (281, 10), (255, 37), (3822, 55981), (3823, 55981),
             (3824, 55981), (3827, 56073))
    count = 0
    for b, r in pairs:
        row = answer["queries"][plan[0].index((b, r))][0]
        rows = [row] + [row[k] for k in ("also_X", "example_tie") if k in row]
        if "minimum_Y_index" in row:
            rows += [dict(row, x=int(row["x"])-2, y=int(row["y"])-2)]
        for item in rows:
            n5, nr, onset = physical.witness(coords(item), r, word)
            require((n5, nr) == (int(item["N5"]), int(item["value"])), (b, r, item))
            print("", b, r, item["mask"], item["x"], item["y"], n5, nr, onset)
            count += 1
    print("Certified example replays:", count)


def main():
    if not __debug__:
        raise RuntimeError("enable Python assertions")
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js is required for the differential tests")
    content, fingerprint = build.build()
    require(content == (HERE / "langton-lab.html").read_bytes(), "rebuild HTML first")
    print("Reproducible HTML SHA-256:", hashlib.sha256(content).hexdigest())
    word = physical.white_reference()
    require("".join(map(str, word)) == ENTRY.W, "standard readout at blank time 9977")
    print("Direct versus 20-bit phase counting:", physical.test_counts(word))
    table = Table()
    plan = test_plan(table)
    request = dict(zip(("cases", "lengths", "masses"), encode(plan)))
    process = subprocess.run([node, str(HERE / "check-js.cjs")], check=True,
                             input=compact(request), stdout=subprocess.PIPE)
    answer = json.loads(process.stdout)
    require(answer["data"] == fingerprint, "embedded data digest")
    print("Embedded data SHA-256:", fingerprint)
    check_queries(table, plan, answer)
    check_masses(plan[2], answer, word)
    check_direct(plan, answer, word)
    print("PASS. Regression evidence concerns this lab and the listed samples.")


if __name__ == "__main__":
    main()
