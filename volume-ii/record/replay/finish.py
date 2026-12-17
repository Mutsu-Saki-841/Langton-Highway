"""Audit the 29-indexed tree and compare its projections at 25 and 26.

Run with --run <index29-binary> to fill missing reports, one at a time.
All inputs are relative to this file except for command-line arguments.
An interrupted output is never mistaken for a successful one.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse
import hashlib
import os
import subprocess
import time
from measure import check_heads, read_file, report, verify, require, HERE, HEADS

PARTS, TASKS = 1024, 5122887
OLD, GOAL = 29, 29


def name(j):
    return 'part%03d.txt' % j


def rows(path, j, cap):
    n, r = read_file(path, cap, j, PARTS)
    require(n == TASKS, (path, 'cut population must use 29 at length 128'))
    return r[:GOAL+1]


def solve(exe, j, dest):
    start = time.perf_counter()
    tmp = dest.with_suffix('.part')
    flags = (subprocess.CREATE_NO_WINDOW | subprocess.IDLE_PRIORITY_CLASS) if os.name == 'nt' else 0
    result = subprocess.run([str(exe.resolve()), str(HEADS), str(GOAL), str(j), str(PARTS)],
                            check=True, stdout=subprocess.PIPE, creationflags=flags)
    tmp.write_bytes(result.stdout.replace(b'\r\n', b'\n'))
    data = rows(tmp, j, GOAL)
    require(not dest.exists(), ('concurrent output', dest))
    tmp.replace(dest)
    print(name(j), 'seconds', round(time.perf_counter() - start, 3), 'nodes',
          sum(r[1] for r in data), 'longest', max(r[2] for r in data), flush=True)


def audit(orig, fill):
    keys = {name(i) for i in range(PARTS)}
    sets = [{p.name for p in root.glob('part*.txt')} for root in (orig, fill)]
    require(not sets[0] & sets[1], 'duplicate reports')
    require(sets[0] | sets[1] == keys, ('coverage', len(sets[0]), len(sets[1])))
    tables, checksum = [], hashlib.sha256()
    tasks = 0
    for j in range(PARTS):
        x = name(j)
        cap, origin = (OLD, orig) if x in sets[0] else (GOAL, fill)
        z = rows(origin / x, j, cap)
        tables.append(z)
        for r in z:
            checksum.update((' '.join(map(str, r)) + '\n').encode('ascii'))
        tasks += len(range(j, TASKS, PARTS))
    require(tasks == TASKS, 'tasks')
    print('index', OLD, 'cut 128 tasks', TASKS, 'old', len(sets[0]), 'filled', len(sets[1]))
    print('projected rows sha256', checksum.hexdigest())
    tbl = report(tables, GOAL)
    for b, parts, guard in [(25, 32, 2048), (26, 96, 3072)]:
        other = verify(HERE.parent / f'log{b}', b, parts, guard)
        require(other == tbl[b], ('independent search disagreement', b))
        print('All node and leaf marginals agree at budget', b)
    print('budget', GOAL, 'visits', tbl[GOAL][0], 'terminals', tbl[GOAL][1],
          'max-depth', tbl[GOAL][2], 'unresolved 0')


def main():
    global GOAL
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--orig', type=Path, default=HERE / 'full29')
    ap.add_argument('--fill', type=Path)
    ap.add_argument('--cap', type=int, choices=[27,28,29], default=29)
    ap.add_argument('--jobs', type=int, default=1)
    ap.add_argument('--run', type=Path)
    ap.add_argument('--start', type=int, default=0)
    ap.add_argument('--stop', type=int, default=PARTS)
    ap.add_argument('--inventory', action='store_true')
    args = ap.parse_args()
    check_heads()
    GOAL = args.cap
    if args.fill is None: args.fill = HERE / f'fill{GOAL}'
    require(1 <= args.jobs <= 12, 'workers')
    require(0 <= args.start < args.stop <= PARTS, 'range')
    if args.run:
        args.fill.mkdir(exist_ok=True, parents=True)
    if args.run or args.inventory:
        done = [0, 0]
        todo = []
        for j in range(args.start, args.stop):
            old, new = (f / name(j) for f in (args.orig, args.fill))
            if old.exists():
                require(not new.exists(), ('overlap', j))
                rows(old, j, OLD)
                done[0] += 1
            elif new.exists():
                rows(new, j, GOAL)
                done[1] += 1
            else:
                todo.append((j,new))
        if args.run:
            with ThreadPoolExecutor(args.jobs) as pool:
                for _ in pool.map(lambda t: solve(args.run, *t),todo):
                    done[1] += 1
        remaining = 0 if args.run else len(todo)
        print('range', args.start, args.stop, 'completed old/new', done,
              'remaining', remaining, flush=True)
        if args.inventory or (args.start, args.stop) != (0, PARTS):
            print('Inventory or partial run. No full-coverage conclusion.')
            return
    audit(args.orig, args.fill)


if __name__ == '__main__':
    main()
