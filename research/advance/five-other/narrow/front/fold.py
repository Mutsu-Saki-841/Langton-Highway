"""Recheck the vertex statistics or rerun the folded white-front proof."""
from __future__ import annotations

import argparse
from pathlib import Path
from random import Random
import subprocess

from check8 import HERE, need, standard

MASK64 = (1 << 64) - 1
BOTTOM = (1 << 11) - 1
BUCKET = (1 << 24) - 1


def mix(n):
    n = ((n ^ (n >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    n = ((n ^ (n >> 27)) * 0x94D049BB133111EB) & MASK64
    return n ^ (n >> 31)


def address(lo, hi):
    return ((lo >> 11) ^ mix((lo >> 35) | ((hi << 29) & MASK64))) & BUCKET


def compact_check():
    # Compare the split-64-bit reconstruction with one 100-bit integer.
    rng = Random(104)
    samples = [0, (1 << 100)-1] + [1 << k for k in range(100)]
    samples += [rng.getrandbits(100) for _ in range(4096)]
    for board in samples:
        lo, hi = board & MASK64, board >> 64
        bucket = address(lo, hi)
        low = ((lo >> 24) | (hi << 40)) & MASK64 & ~BOTTOM
        high = hi >> 24
        need(0 <= high < 32768)
        saved = low | (lo & BOTTOM) | (high << 64)
        need(saved == ((board >> 35) << 11) | (board & BOTTOM))
        r = (low << 24) & MASK64 | (saved & BOTTOM)
        s = (high << 24) | (low >> 40)
        r |= (bucket ^ address(r, s)) << 11
        need((r | (s << 64)) == board)
    print("Round-trip samples", len(samples))


def finite(B, w, c):
    return c, (3*w-2)*c+2*B, 3*w*c+B


def constants():
    need(finite(7, 18, 87+12) == (99, 5162, 5353))
    need((79*123+6, 120*123+7) == (9723, 14767))
    need(finite(8, 17, 93+8) == (101, 4965, 5159))
    need(224*9*5353+341 == 10791989 < 3286**2)
    need(finite(8, 25, 173+4) == (177, 12937, 13283))
    need(finite(8, 25, 213+4) == (217, 15857, 16283))


def check(name, binary, filtered, unfiltered):
    archive = (HERE / (name+"8.txt")).read_text(encoding="ascii").splitlines()
    records = [tuple(map(int, row.split())) for row in archive]
    if name == "wall":
        n = 3
        need([u[:n] for u in records] == [(-1, 1, 0), (1, 0, 5), (1, 0, 0)])
        for sign, base, guard, work, keys, pages, ups, attempts, depth in records:
            need(sign in (-1, 1) and base in (0, 1) and guard in (0, 5))
            need(0 < keys <= work <= keys+ups <= keys*12)
            need(pages <= keys <= 4*pages and attempts > 0 and 1 <= depth <= 22)
    else:
        n = 2
        need([u[:4] for u in records] == [(16, 5, 16, 16), (20, 0, 18, 16)])
        for limit, guard, rows, finish, work, hits, peak in records:
            need(12 <= rows <= limit <= 20 and 16 <= finish <= 20)
            need(guard in (0, 5) and work >= peak > 0 and hits > 0)
            c0 = 80 + (rows-12)*20 + 13
            c1 = finish-12
            print("Guard", guard, "C-", c0, "C+", c1,
                  "coefficients", finite(8, 25, c0+c1))
    use = [i for i, row in enumerate(records)
           if (not filtered or row[n-1] == 5 or (name == "wall" and row[0] == -1))
           and (not unfiltered or row[n-1] == 0)]
    if binary:
        rows = [" ".join(map(str, records[i][:n])) for i in use]
        result = subprocess.run([str(binary.resolve())], input="\n".join(rows)+"\n",
                                text=True, stdout=subprocess.PIPE, check=True)
        need(result.stdout.splitlines() == [archive[i] for i in use])
    print(name, len(use), "jobs", "rerun verified" if binary else "stored statistics only")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--wall", type=Path)
    cli.add_argument("--edge", type=Path)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--filtered", action="store_true", help="only jobs needed for N5")
    mode.add_argument("--unfiltered", action="store_true", help="only jobs without a word filter")
    args = cli.parse_args()
    standard()
    compact_check()
    constants()
    check("wall", args.wall, args.filtered, args.unfiltered)
    check("edge", args.edge, args.filtered, args.unfiltered)
    print("PASS")


if __name__ == "__main__":
    main()
