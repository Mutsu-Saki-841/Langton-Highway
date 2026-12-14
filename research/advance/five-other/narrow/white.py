"""The white, 01010-free case at span 16. See WHITE.md."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess

from verify import HERE, blank_cycle, jobs, need, read, rerun, upper


def small_tests(binaries, h, row):
    # These regression tests allow every listed background at the given
    # width. They compare the two *arbitrary re-entry* models, resetting
    # the guard on a lower return in both, never at the central cut.
    tasks = [(*v[:-1], 1) for v in jobs(h, row)]
    source = ''.join(' '.join(map(str, task))+'\n' for task in tasks)
    tables = []
    for i, binary in enumerate(binaries):
        text = subprocess.run([str(binary.resolve())], input=source, text=True,
                              stdout=subprocess.PIPE, check=True).stdout
        table, stats = read(text, tasks, bool(i))
        tables.append(table)
        print('Small span', h, 'direct' if i else 'product', stats)
    need(tables[0] == tables[1])
    print('Agreement at', h, len(tasks), 'profiles,',
          sum(map(len, tables[0].values())), 'upper projections')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', type=Path)
    parser.add_argument('--direct', type=Path)
    parser.add_argument('--small-only', action='store_true')
    args = parser.parse_args()
    if (args.direct and not args.run) or (args.small_only and not args.direct):
        parser.error('Small tests need both --run and --direct')
    word, row = blank_cycle()
    if args.direct:
        for h in (12, 13):
            small_tests((args.run, args.direct), h, row)
    task = ('0'*17, 0, 0, 32, 8, 1)
    text = (HERE/'white16.txt').read_text(encoding='ascii')
    if args.run and not args.small_only:
        rerun(args.run, [task], text)
    arrivals, stats = read(text, [task], False)
    need(stats == dict(products=33071481, lower=5261732, local_steps=47962013028,
                       epochs=42))
    need(len(arrivals[task]) == 12)
    for d, bits in arrivals[task]:
        need(upper(task, d, bits, {'W': word}) == ('W', 0, 0))
    print('White span 16, forbidden factor 01010', stats)
    print('All 12 upper projections enter W permanently')
    print('PASS')


if __name__ == '__main__':
    main()
