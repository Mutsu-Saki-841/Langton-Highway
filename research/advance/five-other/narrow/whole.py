"""Complete standard wakes in a narrow interval. See WHOLE.md."""
from __future__ import annotations

import argparse
from pathlib import Path

from verify import HERE, blank_cycle, need, profiles, read, rerun
from ports import process, route


def cases():
    _, row = blank_cycle()
    swap = lambda r: tuple((0, 2, 1, 3)[j] for j in r)
    wakes = [''.join(map(str, r)) for r in (row, row[::-1], swap(row), swap(row[::-1]))]
    out = []
    for h in range(10, 18):
        _, all_cases = profiles(h, row)
        block = [(c, b, b, 32, (h+1)//2, 0)
                 for c, b in all_cases if any(w in c for w in wakes)]
        need(len(block) == (0, 0, 0, 0, 2, 8, 28, 56)[h-10])
        out.extend(block)
    return out


def example():
    # Locate the transverse interval in the two-end coordinates.
    stages = process({(-146+i%4, -117+i//4) for i in range(16) if 0x4238 >> i & 1})
    pose = (0, 0, 0)
    for stage in stages[:-1]:
        start = route(pose, stage['bits'])[-1]
        lap = route(start, stage['cycle'])
        pose = *stage['marker'], lap[stage['alpha'] % 104][2]
    final = stages[-1]
    need((final['period'], final['drift']) == (2752, (-20, -20)))
    p = route(pose, final['bits'])[-1]
    d = [x-y for x, y, _ in route(p, final['cycle'])]
    covered = [s['interval'] for s in stages[:-1]
               if min(d) <= s['interval'][0] and s['interval'][1] <= max(d)]
    need((min(d), max(d)) == (2, 62) and covered == [(40, 50), (8, 18), (24, 34)])
    print('0x4238 final interval', (min(d), max(d)), 'covered lanes', covered)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', type=Path)
    parser.add_argument('--input', action='store_true')
    args = parser.parse_args()
    tasks = cases()
    if args.input:
        for task in tasks:
            print(*task)
        return
    text = (HERE/'whole.txt').read_text(encoding='ascii')
    if args.run:
        rerun(args.run, tasks, text)
    table, stats = read(text, tasks, False)
    need(not any(table.values()))
    print('Complete wake, compatible extremes, zero upper records', len(tasks), stats)
    example()
    print('PASS')


if __name__ == '__main__':
    main()
