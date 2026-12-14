"""Read independent exact-cost results, expose supports and check their ties.

Python 3.10+, standard library only.  No project modules are imported.
See README.md for the scope of the optional --global-tables comparison.
"""
from __future__ import annotations
import argparse
import csv
import io
import subprocess
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
Z = (0x1955, -7, -7, 678)
C = (0xCEEB, -5, 0, 1330)
COUNT = (409, 3196, 20084, 41465)
E = (678, 717, 911, 1330)
COST = range(4)
END = 100


def check(ok, item):
    if not ok:
        raise ValueError(item)


def replay(program):
    p = subprocess.run([str(program.resolve())], text=True, encoding="ascii",
                       capture_output=True, check=True)
    check(p.stdout == (HERE / "records.csv").read_text(encoding="ascii"),
          "direct replay differs from the owner table")
    check(p.stderr == (HERE / "run.txt").read_text(encoding="ascii"),
          "direct replay differs from the work log")
    print("Independent scan matches records.csv and run.txt")


def load():
    best = {}
    owners = defaultdict(set)
    with (HERE / "records.csv").open(encoding="ascii", newline="") as stream:
        data = csv.reader(stream)
        check(next(data) == "kind N5 r value ties runner_up mask x y E".split(), "header")
        for kind, *fields in data:
            f, r, value, ties, second, mask, x, y, e = map(int, fields)
            owner = (mask, x, y, e)
            key = f, r
            check(mask < 65536 and mask & 15 and mask & 0x1111, key)
            check(0 <= value <= e <= E[f] and -1 <= second < value, key)
            if kind == "best":
                check(key not in best and 1 <= ties <= COUNT[f], key)
                best[key] = (value, ties, second, owner)
            else:
                check(kind == "owner" and owner not in owners[key] and
                      best[key][:3] == (value, ties, second), key)
                owners[key].add(owner)
    check(set(best) == {(f, r) for f in COST for r in range(105)}, "coverage")
    for (f, r), (value, ties, second, owner) in best.items():
        if r >= 6 or (f == 0 and r in (1, 5)):
            check(len(owners[f, r]) == ties and min(owners[f, r]) == owner, (f, r))
        if 1 <= r <= 5:
            check((value, ties, second) == (f if r == 5 else 0, COUNT[f], -1), (f, r))
        if r >= 2:
            check(best[f, r-1][0] <= value, (f, r))
    check(owners[0, 1] == owners[0, 5] and Z in owners[0, 1], "free placements")
    for f in COST:
        e, ties, _, k = best[f, 0]
        check((e, ties) == (E[f], 1), ("E", f))
        first = min(r for r in range(1, 105) if best[f, r][0] == e)
        final = 1 + max(r for r in range(1, 105)
                        if best[f, r][1] != 1 or best[f, r][3] != k)
        check((first, final) == ((79, 79, 79, 100)[f], (9, 22, 8, 18)[f]), f)
    d = (0xB2BD, 3, -4, 1083)
    l = (0xBEB9, 3, -4, 1079)
    for r in range(7, 105):
        expected = ({d, l} if r in (7, 11) else {l} if 8 <= r <= 10
                    else {d} if r <= 17 else {C})
        check(owners[3, r] == expected, ("cost-three exact owners", r))
    return {k: v[0] for k, v in best.items()}, owners


def height(values, f, start, beta):
    return max(values[f, r] - beta*r for r in range(start, END+1))


def interval(values, f, start, r):
    """Closed beta interval where length r wins at fixed f. None = +infinity."""
    w = values[f, r]
    low = max([Q(6)] + [Q(values[f, t]-w, t-r) for t in range(r+1, END+1)])
    high = min((Q(w-values[f, t], r-t) for t in range(start, r)), default=None)
    return low, high


def winning_pairs(values, start, alpha, beta):
    scores = {(f, r): values[f, r] - alpha*f - beta*r
              for f in COST for r in range(start, END+1)}
    top = max(scores.values())
    return top, sorted(k for k, score in scores.items() if score == top)


def audit(values, owners, start):
    def h(f, b):
        return height(values, f, start, b)

    def delta(b):
        return h(3, b) - h(0, b) - 348

    for f, gap in [(1, 74), (2, 34)]:
        minimum = min(max(values[0, s] - 6*s for s in range(start, r+1))
                      - values[f, r] + 116*f + 6*r for r in range(start, END+1))
        check(minimum == gap, (start, f, "smaller costs"))
    intervals = {}
    breaks = {Q(6)}
    for f in (0, 3):
        for r in range(start, END+1):
            lo, hi = interval(values, f, start, r)
            if hi is not None and lo > hi:
                continue
            intervals[f, r] = (lo, hi)
            breaks.add(lo)
            if hi is not None:
                breaks.add(hi)
    b = sorted(breaks)
    # On the final interval both winning lengths equal start.
    check(intervals[0, start][1] is None and intervals[3, start][1] is None,
          "infinite beta tail")
    check(delta(b[0]) == 124 and delta(b[-1]) < 0, "switch endpoints")
    cuts = set()
    for left, right in zip(b, b[1:]):
        a, d = delta(left), delta(right)
        check(a >= d and (a or d), (left, right, "slope order or flat zero"))
        if a >= 0 >= d:
            cuts.add(left + a*(right-left)/(a-d))
    check(cuts == {Q(585, 22) if start == 1 else Q(198, 7)}, "switch")
    cut, = cuts
    rows = []
    for (f, r), (lo, hi) in sorted(intervals.items()):
        if f == 3:
            hi = cut if hi is None else min(hi, cut)
        if hi is not None and lo > hi:
            continue
        strict = hi is None or lo < hi
        beta = lo+1 if hi is None else (lo+hi)/2
        alpha = Q(200) if f == 0 else Q(116) + delta(beta)/6
        top, pairs = winning_pairs(values, start, alpha, beta)
        check(alpha >= 116 and (f, r) in pairs, (start, f, r, "contact"))
        if strict:
            check(alpha > 116 and beta > 6 and pairs == [(f, r)], (f, r, "exposure"))
        owner = Z if f == 0 else C
        expected = owners[0, 1] if r == start else {owner}
        check(owners[f, r] == expected and owner in expected, (f, r, "owners"))
        rows.append([start, f, r, values[f, r], int(strict), str(lo),
                     "" if hi is None else str(hi), len(expected), f"0x{owner[0]:04X}",
                     *owner[1:3], str(alpha), str(beta), str(top)])
    unique = sum(row[4] for row in rows)
    check((unique, len(rows)) == ((21, 38) if start == 1 else (25, 42)), "plane counts")
    print(f"First length {start}. {unique} necessary, {len(rows)-unique} tie-only. "
          f"Last beta for cost three {cut}. Free endpoint from {intervals[0,start][0]}.")
    return rows


def compare_global(values):
    """Optional arithmetic on compact curves and the positive-ray tables."""
    root = HERE.parent / "global" / "data"
    strips = HERE.parent / "strips"

    def table(path, header=True):
        with path.open(encoding="ascii", newline="") as file:
            reader = csv.reader(file)
            if header:
                next(reader)
            for row in reader:
                yield list(map(int, row))

    raw = defaultdict(list)
    for f, r, w, *_ in table(root / "short.csv"):
        raw[r].append((f, w))
    intercept = [None]*7
    witness = [None]*7
    for uid, f, m, x, y, n, a, p, *knots in table(root / "profiles.csv", False):
        pairs = list(zip(knots[::2], knots[1::2]))
        check(len(pairs)*2 == len(knots) and all(j >= 20 and t > 0 for j, t in pairs),
              ("knots", uid))
        check(p in range(7), ("p", uid))
        if intercept[p] is None or a-116*f > intercept[p]:
            intercept[p] = a-116*f
            witness[p] = (f, m, x, y, n, max(knots[::2], default=0))
        for r in range(20, 105):
            w = a+p*r-sum(t*max(0, j+1-r) for j, t in pairs)
            raw[r].append((f, w))
    check(intercept == [982, -12580, -14672, -21103, -36649, -106005, -294390],
          "long intercepts")
    check(all(witness[p][-1] <= 104 for p in (3, 4, 5, 6)), "ray saturation")
    cross = Q(982 + 21103, 3)
    check(all(p*cross+a < 982 for p, a in ((1, -12580), (2, -14672), (1, -14489))),
          "domination by the outer two slopes")
    check(all(z+(p-6)*100 <= 382 for p, z in enumerate(intercept)), "long high costs")
    check(min(max(values[0, r], values[3, r]-348)-w+116*f
              for r in range(6, 101) for f, w in raw[r] if f >= 4) == 156,
          "retained high-cost rows")
    for r in range(6, 101):
        for b in COST:
            check(max(w for f, w in raw[r] if f <= b) ==
                  max(values[f, r] for f in range(b+1)), (b, r, "prefix agreement"))
    coeff = list(table(strips / "budget-coefficients.csv"))
    check([row[0] for row in coeff] == list(range(6, 105)), "length coverage")
    special = [33, 74, 173, 221, 258, 289, 325, 356, 381, 406, 433, 452]
    high_gaps, low_gaps = [], []
    for r, d, g, w, c, runner, long_upper, *_ in coeff:
        check(0 < d <= 116 and 0 < g < 63*d and max(runner, long_upper) < c < 0,
              (r, "positive-ray comparison"))
        optimum = max(y-d*f for f, y in raw[r])
        exact = special[r-6] if r < 18 else values[3, r]-3*d
        check(optimum == exact, (r, "least-slope intercept"))
        if r >= 7:
            check(exact == values[3, r]-3*d, (r, "cost three"))
            high_gaps.append(exact - max(y-d*f for f, y in raw[r] if f >= 4))
            low_gaps.append(exact - max(values[f, r]-d*f for f in range(3)))
    check((min(high_gaps), min(low_gaps)) == (15, 20), "fixed-length gaps")
    check(coeff[-1][1] == 116 and coeff[-1][4] == 104-14489, "junction")
    print("Compact tables match all low-budget prefixes. Retained high-cost gap 156.")
    print("All seven asymptotic intercepts and the real crossing test agree.")
    print("At the least slope for each length 7..104 the two gaps are at least 15 and 20.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, help="rerun the supplied scan executable")
    parser.add_argument("--global-tables", action="store_true")
    parser.add_argument("--write-planes", action="store_true")
    parser.add_argument("--slopes", nargs=2, type=Q, metavar=("ALPHA", "BETA"))
    parser.add_argument("--start", choices=(1, 5), default=1, type=int)
    args = parser.parse_args()
    if args.run:
        replay(args.run)
    values, owners = load()
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow("start N5 r Nr essential min_beta max_beta owners example_mask x y "
                 "sample_alpha sample_beta sample_value".split())
    for start in (1, 5):
        out.writerows(audit(values, owners, start))
    target = HERE / "planes.csv"
    if args.write_planes:
        target.write_text(buf.getvalue(), encoding="ascii", newline="\n")
    check(target.read_text(encoding="ascii") == buf.getvalue(), "planes.csv")
    if args.global_tables:
        compare_global(values)
    for a, b, k, lengths in [(Q(116), Q(6), 1, list(range(41, 47))),
                              (Q(472, 3), Q(6), 2, [29]+list(range(41, 47))),
                              (Q(200), Q(40), 409, [1]),
                              (Q(361, 3), Q(26), 410, [1, 23])]:
        top, pairs = winning_pairs(values, 1, a, b)
        check([r for f, r in pairs] == lengths and
              len(set().union(*(owners[t] for t in pairs))) == k, ("example", a, b))
        if a == 116:
            check(top == 559 and all(owners[t] == {C} for t in pairs), "sharp equality")
    print("PASS. At (116, 6) the unique seed is 0xCEEB (-5, 0), lengths 41 through 46.")
    if args.slopes is not None:
        a, b = args.slopes
        if a < 116 or b < 6:
            parser.error("this finite audit covers alpha >= 116 and beta >= 6")
        value, pairs = winning_pairs(values, args.start, a, b)
        who = set().union(*(owners[u] for u in pairs))
        print("Maximum", value, "pairs (N5, r)", pairs, "distinct placements", len(who))
        if len(who) <= 2:
            for m, x, y, e in sorted(who):
                print(f"0x{m:04X} ({x}, {y}), E={e}")
        else:
            print("All 409 free placements in records.csv" +
                  (" and 0xCEEB (-5, 0)" if len(who) == 410 else ""))


if __name__ == "__main__":
    main()

