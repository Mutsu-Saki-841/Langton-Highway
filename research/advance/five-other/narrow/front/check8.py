"""Check the white-front certificate. --run also reruns the C++ search."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cycles"))
from core import W, need


def words(k):
    return {(W+W)[i:i+k] for i in range(len(W))}


def missing(k):
    short = words(k-1)
    valid = words(k)
    return sorted(w for b in product("01", repeat=k) if (w := "".join(b)) not in valid
                  and w[1:] in short and w[:-1] in short)


def standard():
    need(len(words(4)) == 16)
    need(missing(5) == ["00000", "01010", "01110", "10001", "11111"])
    need(missing(6) == ["010011", "101001", "110111", "111011"])
    height = record = 1
    h = 1
    periods = []
    for _ in range(4):
        values = []
        old = height
        for c in W:
            values.append(record-height)
            h = (h+1-2*int(c)) % 4
            height += (1, 1, -1, -1)[h]
            record = max(record, height)
        need(height == old+4 and h == 1)
        periods.append(values)
    need(periods[1] == periods[2] == periods[3])
    counts = Counter(periods[-1])
    need(max(counts) == 9 and counts[9] == 2)
    print("Minimal forbidden words", missing(5), missing(6))
    print("W cyclic drawdowns", sorted(counts.items()))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run", type=Path)
    args = cli.parse_args()
    standard()
    need(17*93+8 == 1589)
    need(4*17*1589 == 108052)
    need(9+17*8+33*1589-1 == 52581)
    records = (HERE / "white8.txt").read_text(encoding="ascii").splitlines()
    jobs = ["V 14 1 6", "V 13 -1 6", "H 12 1 6"]
    need([" ".join(row.split()[:4]) for row in records] == jobs)
    total = steps = 0
    for line in records:
        mode, width, _, _, end, deepest, nodes, work, peak = line.split()
        need(1 <= int(deepest) <= int(width))
        need(0 < int(peak) <= int(nodes) and int(work) > 0)
        need((mode == "V" and int(end) == 0) or (mode == "H" and 0 < int(end) <= 20))
        total += int(nodes)
        steps += int(work)
    if args.run:
        data = "".join(job+"\n" for job in jobs)
        result = subprocess.run([str(args.run.resolve())], input=data, text=True,
                                stdout=subprocess.PIPE, check=True)
        need(result.stdout.splitlines() == records)
    print("States", total, "read attempts", steps)
    print("PASS", "full replay" if args.run else "parameters and stored statistics only")


if __name__ == "__main__":
    main()
