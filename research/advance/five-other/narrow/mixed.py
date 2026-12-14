"""Reachable top states with old wakes. See MIXED.md."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from verify import HERE, blank_cycle, jobs, need, process, profiles, read, rerun, upper


def earlier_word(params, lane, image):
    """Run backward within the certified 16 levels until 01010 is read."""
    c, b, t, L, _, _ = params
    top = t+L
    cells = iter(image)
    board = {(f, d): int(next(cells)) for f in range(-16, 0)
             for d in range(b, b+len(c)) if (f+top-d) % 2 == 0}
    need(next(cells, None) is None)
    f, d, h = 0, b+lane, top % 2
    word = ""
    log = []
    for i in range(1, 74):
        f -= (1, 1, -1, -1)[h]
        d -= (-1, 1, 1, -1)[h]
        need((f, d) in board, ("reverse left known rows", params))
        board[f, d] ^= 1
        color = board[f, d]
        h = (h-1+2*color) % 4
        word += str(color)
        log.append(f)
        if word.endswith("01010"):
            mark = max(log[-5:])
            need(-7 <= mark <= -4)
            need(6 <= L+mark+1 and L+mark+4+16-(len(c)-1) <= 33)
            return i, mark
    raise ValueError(("no reverse witness", params, lane))


def check(h, cycles, row, binary):
    prefix = "mixed" if h >= 16 else "width"
    saved = (HERE / f"{prefix}{h}.txt").read_text(encoding="ascii")
    tasks = []
    for line in saved.splitlines():
        if line.startswith("C "):
            fields = line.split()
            tasks.append((fields[1], *map(int, fields[2:7])))
    all_profiles, selected = profiles(h, row)
    need([v[:2] for v in tasks] == selected)
    if h < 16:
        need(tasks == jobs(h, row))
    for c, b, t, L, split, guard in tasks:
        need(L == (24 if h <= 13 else 32) and 0 <= t <= 3 and split == (h+1)//2)
        need(guard in (0, 1))
        if h == 16 and guard:
            need(b == 0 and t % 2 == 0)
        if h == 17:
            need(guard == 1)
    if binary:
        rerun(binary, tasks, saved)
    projections, stats = read(saved, tasks, False)
    outcomes = Counter()
    witnesses = Counter()
    for params, rows in projections.items():
        for lane, bits in rows:
            result = upper(params, lane, bits, cycles)
            outcomes[result] += 1
            if result[0] == 'V':
                need(h != 17)
                witnesses[earlier_word(params, lane, bits)] += 1
    print("Span", h, "all", all_profiles, "selected", len(tasks),
          "guarded", sum(t[-1] for t in tasks))
    print("Products", stats)
    print("Arrivals", sorted(outcomes.items()))
    print("V reverse witnesses", sorted(witnesses.items()))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run", type=Path)
    args = cli.parse_args()
    word, row = blank_cycle()
    seed = {(-145+i%4, -116+i//4) for i in range(16) if (0x453A >> i) & 1}
    other = process(seed)[1]["cycle"]
    need(sum((other+other)[i:i+5] == "01010" for i in range(len(other))) == 1)
    for h in range(12, 18):
        check(h, {"W": word, "V": other}, row, args.run)
    print("PASS", "full replay" if args.run else "stored arrivals only")


if __name__ == "__main__":
    main()
