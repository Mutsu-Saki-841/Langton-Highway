"""Check the article's numerical transcription against the archived calculation.

Standard library, Python 3.11+. Does not invoke C++ or re-audit direct acceptances.
Run with --examples to recompute every row of the worked example.
"""
from pathlib import Path
import argparse
import re
import subprocess
import sys
from fractions import Fraction

HERE = Path(__file__).resolve().parent
A = HERE.parent / "triples" / "all"
KEYS = ["near", "outer", "inner", "planes", "spaces"]


def need(b, *why):
    if not b:
        raise ValueError(why)


def recalc(name):
    return subprocess.check_output([sys.executable, "-B", str(A/(name+".py"))],
                                   cwd=A, text=True, encoding="utf-8")


def tex(name):
    return (HERE/(name+".tex")).read_text(encoding="utf-8")


def archive(name):
    return (A/(name+".txt")).read_text(encoding="utf-8")


def small(s):
    return re.sub(r"[\s$]|\\,", "", s)


def read_cells(s):
    for t in s.splitlines():
        if "&" in t and t.endswith(r"\\"):
            yield [re.sub(r"\\(?:textbf|file)\{([^{}]*)\}", r"\1", small(x))
                   for x in t[:-2].split("&")]


def table(s, header):
    start = s.index(header)
    return list(read_cells(s[start:s.index(r"\bottomrule", start)]))[1:]


def record(pattern, text):
    """Read one labelled numerical record, rejecting missing or duplicate rows."""
    rows = list(re.finditer(pattern, text, re.M))
    need(len(rows) == 1, "ambiguous/missing record", pattern)
    return tuple(map(int, rows[0].groups()))


def direct_table():
    """Compare both the aggregate and the worked shard to the paper."""
    folder = A.parent / "replay"
    saved = (folder / "full.txt").read_text(encoding="ascii").splitlines()
    audit = tex("audit")
    chart = table(audit, "Family & Point regions")
    need(len(chart)==len(KEYS), "direct families")
    for i,k in enumerate(KEYS):
        tag = saved[2*i].split()
        need(tag[0]==k and tag[1]==tag[3], "incomplete traversal", k)
        entry = dict(z.split("=") for z in saved[2*i+1].split())
        need(chart[i]==[k]+[entry[q] for q in ("points","strips","base","rate")],
             "counts or maxima for direct traversal", k)
    key = Path("inner/0720.txt")
    row = (folder/"direct"/key).read_text(encoding="ascii").splitlines()[2].split()
    d = dict(zip(row[3::2],row[4::2],strict=True))
    m = dict(re.findall(r"(\w+)=(\d+)",(A/key).read_text(encoding="ascii").splitlines()[-1]))
    text = small(audit.split(r"\term{Direct receipts}",1)[1].split(r"\begin{center}",1)[0])
    need(int(m["cases"])-int(m["roots"])==int(d["points"]) and m["closed"]==d["strips"]
         and f"{d['points']}pointsand{d['strips']}strips" in text
         and f"{m['worst']}and{d['base']}" in text, "inner/0720 direct example")
    print("Direct table: five families and the worked shard match the archived receipts.")


def pair_cover():
    saved = (A.parent / "replay" / "pair" / "full.txt").read_text(encoding="utf-8")
    need("\nOK all\n" in saved, "full pair audit")
    g, audit = tex("geometry"), small(tex("audit"))
    blank, fixed, rays, origins, single, cut, one_cross = record(
        r"^blank E=(\d+) fixed=(\d+) rays=(\d+) one-site origins=(\d+) "
        r"largest E=(\d+) largest U=(\d+) finite crossings=(\d+)$", saved)
    need(origins == fixed+rays and rays == 22 and one_cross == 2, "one-cell cover")
    need(all(str(n) in small(g) for n in (blank, fixed, origins, single, cut)), "one-cell bounds")
    chart = table(g, "First parent &")
    counts = record(r"^chart types: " + " ".join([r"(\d+)"]*7) + "$", saved)
    need(tuple(int(row[4]) for row in chart) == counts, "seven pair families")
    dims = tuple(int(row[3]) for row in chart)
    need(dims == (0, 1, 1, 1, 2, 2, 2), "pair parameters")
    by_dim = tuple(sum(n for d, n in zip(dims, counts) if d == i) for i in range(3))
    need(by_dim == record(r"^original dimensions: (\d+) (\d+) (\d+)$", saved), "original pairs")
    sizes = record(r"^covered input rows: (\d+) (\d+) (\d+)$", saved)
    need(counts[1] == fixed*rays and counts[5]+counts[6] == rays*rays, "second contact rays")
    main_rows = re.findall(r"^main (.+)$", archive("results"), re.M)
    need(len(main_rows) == 5, "five primary families")
    # Only these three families use the unextended pair prefix.
    contact_clocks = [record(r"\bpre=(\d+)\b", main_rows[i])[0] for i in (0, 3, 4)]
    steps = cap = crossings = 0
    for d, size in enumerate(sizes):
        row, work, entry, n = record(
            rf"^d{d} rows=(\d+) steps=(\d+) max E=(\d+) at \d+ max finite crossings=(\d+) at \d+$", saved)
        need(row == size and str(size) in small(g), "pair rows", d)
        need(f"d{d}: {20*size} bytes sha256 " in saved and str(20*size) in audit, "pair bytes", d)
        need(contact_clocks[d] - work == 104 * size, "pair/contact clock difference", d)
        steps += work
        cap, crossings = max(cap, entry), max(crossings, n)
    need(max(blank, single) <= cap and one_cross <= crossings, "smaller cases fit pair bound")
    need(str(steps) in small(g), "pair audit step count")
    parents, pair_steps = record(r"^parents (\d+)  pair steps (\d+)  U contacts", archive("contact_check"))
    need(sum(contact_clocks) == pair_steps and sum(sizes) == parents
         and str(pair_steps-steps) in audit, "pair/contact clock totals")
    need(rf"E(S)\le{cap}+{52*crossings}R" in small(g), "pair entry bound")
    return sizes


def theorem_bounds(reports, worked):
    """Relate the displayed inequalities to the reports and the explicit family."""
    upper = max(x[4] for x in reports)
    rate = max(x[5] for x in reports) / 2
    early = max(x[4] for x in reports[:3])
    main, ex = small(tex("three-black-cells")), small(tex("consequences"))
    need(rf"E(S)\le{upper}+{rate}R(S)" in main, "three-cell theorem")
    need(rf"\tau_4<{upper}+{rate}r+52s" in main, "fourth contact theorem")
    need(f"{upper}+{rate+52}R-1" in main, "integer observation horizon")
    late = early + 103 + 26*(2098+9)
    need(late < upper and 103 < 26*5, "strict fourth-contact deadlines")
    need(f"{early}+103+26(2098+9)={late}<{upper}" in ex, "low tail estimate")
    fourth = archive("fourth")
    entry, gain = record(r" E=(\d+)\+(\d+)n$", fourth)
    radius, step, slope, last, const = record(
        r"^R3=(\d+)\+(\d+)n; odd s>=115; tau4=(\d+) R3\+(\d+) s\+(\d+)$", fourth)
    start, offset = record(r" T (\d+) terminal \(-(\d+), 25\) shift \(-2, 2\)$", fourth)
    need(worked[28][2] == gain == rate*step and rate == slope, "strip coefficient")
    need(entry + 16*104 == start and last == 52, "terminal time")
    need(start-last*offset+15-rate*radius == const, "sharp fourth-contact constant")
    need(rf"E(G_n)={entry}+{gain}n={rate}r+{entry-rate*radius}" in ex, "entry family")
    need(rf"J_3(R)\ge{rate}R+{entry-rate*(radius+step-1)}" in ex, "rounded entry bound")
    need(f"&={rate}r+{last}s+{const}." in ex and f"{rate+last}r+{const}" in ex,
         "fourth contact family")


def report(sizes=None):
    if sizes is None:
        sizes = pair_cover()
    s = archive("results")
    need("guarded leaves 0\nglobal 971194 1460" in s)
    need("Deferred roots checked against parent plans." in s)
    need("All partitions and all deferred regions verified (phase 0, height >= 5)." in s,
         "endpoint replay report")
    out = []
    for key, dim in zip(KEYS, (0, 0, 1, 1, 2), strict=True):
        m = re.search(r"^ "+key+r" (\d+) of (\d+) digest \d+ ([0-9a-f]{64})\n"
                      r"main (.*)\ndeferred(.*)\nmaximum base (\d+) maximum sum of visits per unit (\S+)", s, re.M)
        need(m, key)
        shards, full, digest, main, defer, T, D = m.groups()
        need(shards == full)
        def vals(r):
            return {w.split("=")[0]: int(w.split("=")[1]) for w in r.split()}
        a, b = vals(main), vals(defer)
        need(a["shards"] == int(full), key, "shard accounting")
        need(a["rows"] == sizes[dim], key, "parent rows")
        if key == "near":
            n = a["finite"]
        elif key in ("outer", "inner"):
            n = a["roots"]
        elif key == "planes":
            n = a["outer"] + a["slab"]
        else:
            n = a["near"] + a["outer"] + a["slab"]
        if key in ("outer", "planes", "spaces"):
            frontier = n if key == "outer" else a["outer"]
            need(frontier == 22*sizes[dim], key, "frontier rays")
        if key == "planes":
            need(str(a["slab"]) in small(tex("certificates")), "pair strip splits")
        p, q = b.get("P", 0), b.get("B", 0)
        need(p+q == b.get("replayed", 0) == b.get("endpoint", 0), key, "point/strip regions")
        out.append((key, int(full), n, a.get("unresolved", 0), int(T),
                    Fraction(D), p, q, digest))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--examples", action="store_true")
    args = ap.parse_args()
    inv = recalc("inventory")
    need(inv == archive("inventory"), "archived inventory")
    word = recalc("word").splitlines()[0].split()[-1]
    need(len(word) == 104 and "".join(re.findall("[01]{52}", tex("geometry"))) == word, "W")
    print("Matched the phase-zero word and all five archive inventories.")
    s = tex("certificates")
    sizes = pair_cover()
    r = report(sizes)
    t = table(s, "Archive &")
    need(len(t) == 6 and [w[0] for w in t[:-1]] == KEYS)
    u = table(s, "Family & Bound")
    need(len(u) == 5 and [w[0] for w in u] == KEYS)
    need(table(tex("audit"), "Family & SHA-256") == [[x[0], x[-1]] for x in r], "family digests")
    for x, y, z in zip(r, t[:-1], u, strict=True):
        need(tuple(map(int, y[3:])) == x[1:4], x[0], "root counts")
        need(tuple(map(Fraction, z[1:])) == x[4:8], x[0], "terminal records")
    totals = tuple(sum(x[i] for x in r) for i in range(1, 4))
    need(tuple(map(int, t[-1][3:])) == totals, "totals")
    d = table(s, "Dimension & Original")
    columns = [list(map(int,y.split()[3:7])) for y in inv.splitlines() if " by dimension " in y]
    need([[int(k) for k in z] for z in d] == [[i, *w] for i, w in enumerate(zip(*columns, strict=True))],
         "dimensions")
    roots_by_dim, main_by_dim, forest_by_dim, final_by_dim = columns
    need(sum(roots_by_dim) == totals[1], "roots by dimension")
    need(all(m+f == total for m, f, total in zip(main_by_dim, forest_by_dim, final_by_dim, strict=True)),
         "terminal counts by dimension")
    need(forest_by_dim[0] == sum(x[6] for x in r) and sum(forest_by_dim[1:]) == sum(x[7] for x in r),
         "point and strip totals")
    need(str(sum(final_by_dim)) in small(s) and str(sum(forest_by_dim)) in small(tex("audit")),
         "final and transferred regions")
    print("Shards, original roots, transferred roots:", *totals)
    print("Replayed regions:", sum(x[6]+x[7] for x in r))
    o = archive("contact_check")
    need("COMPLETE / all pair parents" in o)
    m = re.search(r"parents (\d+)  pair steps (\d+)  U contacts (\d+)  three-site reads to contact (\d+)", o)
    need(m and all(n in small(tex("audit")) for n in m.groups()), "contact counts")
    need(int(m[1]) == sum(sizes) and int(m[3]) == totals[2], "contact rows and roots")
    headers, roots, splits = record(r"^deferred trees (\d+) roots (\d+) splits (\d+)$", inv)
    need(roots == totals[2] and str(splits) in small(s), "tree totals")
    need(f"matched deferred input headers {headers}" in o and str(headers) in small(tex("audit")),
         "tree input headers")
    need(all(str(n) in small(tex("audit")) for n in record(r"^work fields (\d+) (\d+)$", inv)),
         "work counters")
    ex = tex("consequences")
    rows = {}
    for w in table(ex, "$j$ & $c$"):
        for y in [w[:5], w[5:]]:
            if not y[0]:
                need(y == [""]*5)
                continue
            j, cut, time, length, count = map(int, y)
            need(j not in rows)
            rows[j] = (cut, time, length, count)
    a = {}
    for line in archive("case").splitlines():
        if line.startswith("band "):
            j, res, cut, time, e, length, count = map(int, line.split()[1:])
            need(res == j%23 and 0 < e <= time)
            a[j] = (cut, time, length, count)
    need(rows == a and set(a) == set(range(23)) - {5} | {28}, "worked example")
    need("point 5 371730 370066" in archive("case"))
    need(all(w in small(ex) for w in ["371730","370066"]), "exceptional point")
    theorem_bounds(r, rows)
    direct_table()
    print("Matched the seven pair families, base bounds and the entry and fourth-contact formulas.")
    if args.examples:
        for script in ["case", "fourth"]:
            need(recalc(script) == archive(script), script)
        print("Also regenerated case.txt and fourth.txt from the small scripts.")
    print("Matched all 23 progressions, the exceptional point, the dimensional counts and the fingerprints.")
    print("Transcription checks only. See README.md for geometric replay and full regeneration.")


if __name__ == "__main__":
    main()
