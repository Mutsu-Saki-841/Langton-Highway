"""Check every shard report and aggregate the two independent partitions.

A report is evidence about a run, not a replacement for rerunning the C search.
Python 3.10+. No network, no external modules, no writes.
"""
import argparse
import hashlib
import re
from pathlib import Path


def require(x, why):
    if not x:
        raise ValueError(why)


def digest(v):
    return hashlib.sha256(' '.join(map(str, v)).encode('ascii')).hexdigest()


def verify(folder, budget, parts, limit):
    files = [folder / f'part{n:03d}.txt' for n in range(parts)]
    require(set(folder.glob('part*.txt')) == set(files), f'not the expected {parts} shard files')
    total, terminals, depth, high = 0, 0, 0, 0
    cost = [0] * (budget + 1)
    head = [0] * 316
    tasks = None
    active = set()
    sizes = []
    for i, path in enumerate(files):
        lines = path.read_text(encoding='ascii').splitlines()
        require(lines[:3] == [
            'forced 00001000011110100001', 'forced 00001111010000100001',
            'patch states=262364 ports=6'
        ], (path, 'preliminary tests'))
        k = re.fullmatch(r'heads=7242 locked=1 past=24759 viable=316 tasks=(\d+)', lines[-2])
        require(k, (path, 'head coverage'))
        n = int(k[1])
        require(tasks in (None, n), (path, 'inconsistent split'))
        tasks = n
        k = re.fullmatch(r'budget=(\d+) part=(\d+)/(\d+) assigned=(\d+) visits=(\d+) '
                         r'closed=(\d+) mincost=(\d+) depth=(\d+) unresolved=0', lines[-1])
        require(k, (path, 'missing exit report'))
        b, j, p, a, visits, closed, low, height = map(int, k.groups())
        require((b, j, p) == (budget, i, parts), (path, 'shard identity'))
        require(a == len(range(i, n, p)), (path, 'incorrect number of assigned tasks'))
        require(height < limit, (path, 'guard'))
        require(lines[-4].startswith('by_cost ') and lines[-3].startswith('by_head '), path)
        x = list(map(int, lines[-4].split()[1:]))
        y = list(map(int, lines[-3].split()[1:]))
        require(len(x) == budget + 1 and min(x) >= 0 and sum(x) == closed, (path, 'cost sums'))
        require(len(y) == 316 and min(y) >= 0 and sum(y) == visits, (path, 'head sums'))
        require(low == next((r for r, v in enumerate(x) if v), limit), (path, 'min cost'))
        marks = [1, 2, 3, 4, 5] + list(range(20, 301, 20))
        require(len(lines[3:-4]) == len(marks), (path, 'intermediate log'))
        last = (0, 0, 0, 0)
        for line, h in zip(lines[3:-4], marks):
            k = re.fullmatch(r'head=(\d+) assigned=(\d+) nodes=(\d+) depth=(\d+) closed=(\d+)', line)
            require(k, (path, 'progress'))
            v = tuple(map(int, k.groups()))
            require(v[0] == h and v[2] == sum(y[:h]), (path, h))
            require(all(l <= w <= r for l, w, r in zip(last, v[1:], (a, visits, height, closed))),
                    (path, h, 'monotone progress'))
            last = v[1:]
        total += visits
        terminals += closed
        depth = max(depth, height)
        high += a
        sizes.append(visits)
        active.add(j)
        for r, v in enumerate(x):
            cost[r] += v
        for r, v in enumerate(y):
            head[r] += v
    require(high == tasks and active == set(range(parts)), 'global partition')
    require(sum(head) == total and sum(cost) == terminals, 'total')
    print('budget', budget, 'shards', parts, 'tasks', tasks, 'guard', limit)
    print('visits', total, 'terminals', terminals, 'max-depth', depth, 'unresolved 0')
    print('min/max-shard', min(sizes), max(sizes), 'visited-heads', sum(v > 0 for v in head))
    print('cost:count', *(f'{i}:{v}' for i, v in enumerate(cost) if v))
    print('sha256(head histogram)', digest(head))
    return total, terminals, depth, cost, head


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory', type=Path)
    ap.add_argument('budget', type=int)
    ap.add_argument('parts', type=int)
    ap.add_argument('limit', nargs='?', type=int, default=2048)
    arg = ap.parse_args()
    verify(arg.directory, arg.budget, arg.parts, arg.limit)
