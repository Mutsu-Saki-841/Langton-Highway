"""Check input coverage and recorded output. Add --run ./front to redo the searches."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
SWAP = str.maketrans("12", "21")
NEG = "32211120123"
WAKES = (NEG, NEG[::-1], NEG.translate(SWAP), NEG[::-1].translate(SWAP))


def check(ok, *why):
    if not ok:
        raise ValueError(*why)


def profiles(width):
    """Every set of disjoint wakes meeting the observed transverse interval."""
    all_rows = set()
    for a in (0, 1):
        def extend(low, cells):
            all_rows.add((a, cells))
            for b in range(low, a+width, 2):
                for wake in WAKES:
                    new = list(cells)
                    for j, bit in enumerate(wake, b-a):
                        if 0 <= j < width:
                            new[j] = bit
                    extend(b+12, "".join(new))
        extend(-10+2*a, "0"*width)
    return all_rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run", type=Path)
    args = cli.parse_args()
    raw = (HERE / "jobs.txt").read_text(encoding="ascii")
    jobs = [tuple(s.split()) for s in raw.splitlines()]
    recorded = (HERE / "certificate.txt").read_text(encoding="ascii").splitlines()
    check(len(recorded) == len(jobs) == len(set(jobs)) == 53, "number of jobs")
    check(jobs[:3] == [
        ("V", "0", "1", "0", "0"*15),
        ("V", "0", "-1", "0", "0"*16),
        ("E", "0", "1", "0", "0"*11),
    ], "white jobs")
    selected = {}
    for i, (mode, filt, sign, base, mask) in enumerate(jobs[2:], 2):
        check(mode in "EL" and sign == "1" and filt == str(int(i != 2)), i)
        check(len(mask) <= 14 and (int(base), mask) in profiles(len(mask)), mask)
        selected[int(base), mask] = 0

    all_rows = profiles(14)
    feasible = 0
    for a, row in sorted(all_rows):
        if row[0] == ("3" if a == 0 else "0"):
            continue
        feasible += 1
        matches = [(b, s) for b, s in selected
                   if b == a and row.startswith((s, s.translate(SWAP)))]
        check(len(matches) == 1, (a, row), matches)
        selected[matches[0]] += 1
    check(min(selected.values()) > 0, "unused prefix")
    print("Fourteen rows", len(all_rows), "compatible at the left edge", feasible)
    print("Tested prefixes by length", sorted(Counter(len(c) for _, c in selected).items()))

    total = [0, 0]
    largest = 0
    for i, (job, line) in enumerate(zip(jobs, recorded)):
        fields = line.split()
        check(tuple(fields[:5]) == job, i, fields)
        q, testrows, visits, steps, peak = map(int, fields[5:])
        check(min(visits, steps, peak) > 0 and peak <= visits, i)
        if i < 2:
            check(q == (28, 24)[i] and not testrows & 1, i)
        else:
            check(17 <= q <= 24, i, q)
        total[0] += visits
        total[1] += steps
        largest = max(largest, peak)
    print("States processed", total[0], "read attempts", total[1], "largest set", largest)
    if args.run:
        exe = args.run.resolve()
        for i, (job, expected) in enumerate(zip(jobs, recorded), 1):
            actual = subprocess.run([str(exe)], input=" ".join(job)+"\n",
                                    check=True, text=True, stdout=subprocess.PIPE)
            check(actual.stdout.split() == expected.split(), i, actual.stdout, expected)
            print(i, "of", len(jobs), "replayed", flush=True)
    print("PASS", "full replay" if args.run else "coverage and recorded totals only")


if __name__ == "__main__":
    main()
