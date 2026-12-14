"""Check the profile list, the projected upper records, and optional reruns."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from corridor_check import blank_cycle, need, step
from ports import process


PHASE12 = ('0022022220022200002000002021111313333330000000000000000000002000020'
           '220200200220021311111330000000000000031311333330000200200200000031111333133313')
SECOND = {14: {'000000000000311', '113000000000000'},
          15: {'0000000000311222', '0000000000312012', '0000003112221021',
               '1112230000000000', '1223000000000000', '1300000000000000'}}


def profiles(h, row):
    swap = lambda r: tuple((0, 2, 1, 3)[x] for x in r)
    masks = {row, row[::-1], swap(row), swap(row[::-1])}
    need(len(masks) == 4)
    seen = set()
    for b in (0, 1):
        starts = [i for i in range(-10, b+h+1, 2) if i+10 >= b]
        for n in range(2+(h+10)//12):
            for offsets in combinations(starts, n):
                if any(v-u < 12 for u, v in zip(offsets, offsets[1:])):
                    continue
                for chosen in product(masks, repeat=n):
                    val = tuple(sum(r[j-a] for r, a in zip(chosen, offsets)
                                    if a <= j <= a+10) for j in range(b, b+h+1))
                    seen.add((val, b))
    out = []
    for val, b in sorted(seen):
        if val > swap(val):
            continue
        if any(all((val[j] >> p) % 2 != (b+j) % 2 for p in (0, 1)) for j in [0, h]):
            continue
        out.append((''.join(map(str, val)), b))
    return len(seen), out


def jobs(h, row):
    total, selected = profiles(h, row)
    expected = {12: (449, 145), 13: (532, 158), 14: (629, 187), 15: (740, 206)}
    need((total, len(selected)) == expected[h])
    out = []
    for i, (c, b) in enumerate(selected):
        t = int(PHASE12[i]) if h == 12 else b+2*int(c in SECOND.get(h, set()))
        L = 24 if h <= 13 else 32
        out.append((c, b, t, L, (h+1)//2, 0))
    return out


def upper(params, lane, text, cycles):
    """Decide a projected arrival by one cycle and exact future footprints."""
    c, b, t, L, split, guard = params
    h = len(c)-1
    start = t+L
    need(0 <= lane <= h and (lane+b-start) % 2 == 0)
    need(len(text) == 8*(h+1) and set(text) <= {'0', '1'})
    earlier = {}
    stream = iter(text)
    for f in range(start-16, start):
        for d in range(b, b+h+1):
            if (d-f) % 2 == 0:
                earlier[(f+d)//2, (f-d)//2] = int(next(stream))

    def initial(p):
        x, y = p
        j = x-y-b
        need(0 <= j <= h and x+y >= start-16, ('unknown earlier color', params, lane, p))
        if x+y < start:
            return earlier[p]
        return (int(c[j]) >> (y % 2)) & 1

    d = lane+b
    origin = ((start+d)//2, (start-d)//2, start % 2, 1-start % 2)
    for name, ref in cycles.items():
        pose = origin
        letters, heights, visited, changed = [], [], set(), set()
        for _ in ref:
            pos = pose[:2]
            x, y = pos
            if not (0 <= x-y-b <= h and x+y >= start-16):
                break
            color = initial(pos) ^ int(pos in changed)
            letters.append(str(color))
            heights.append(x+y-start)
            visited.add(pos)
            changed.symmetric_difference_update({pos})
            pose = step(pose, color)
        if len(letters) != len(ref) or ''.join(letters) not in ref+ref:
            continue
        if pose != (origin[0]+2, origin[1]+2, *origin[2:]):
            continue
        # The initial board and the board after one lap shifted back by (2,2)
        # have to agree throughout the union of all future footprints.
        high = max(x+y for x, y in visited)
        ok = True
        for x, y in visited:
            while x+y <= high:
                point = x+2, y+2
                ok &= initial((x, y)) == (initial(point) ^ int(point in changed))
                x, y = point
        if ok:
            if name == 'V':
                end = ''.join(letters).find('01010')+5
                need(5 <= end <= len(ref))
                return name, end, max(heights[:end])
            return name, 0, 0
    raise ValueError(('uncertified upper event', params, lane, text))


def read(text, tasks, direct):
    result = {}
    pending = set()
    stats = Counter()
    for line in text.splitlines():
        a = line.split()
        if a[0] == 'A':
            need(len(a) == 3)
            k = int(a[1]), a[2]
            need(k not in pending)
            pending.add(k)
            continue
        need(a[0] == ('D' if direct else 'C'))
        params = a[1], *map(int, a[2:7])
        need(params == tasks[len(result)] and params not in result)
        if direct:
            boards, steps, hits, count = map(int, a[7:])
            need(boards > 0 and steps > 0 and hits >= count)
            stats.update(boards=boards, steps=steps, hits=hits)
        else:
            boxes, lower, steps, count, epochs = map(int, a[7:])
            need(0 < lower <= boxes and steps > 0 and epochs >= 1)
            stats.update(products=boxes, lower=lower, local_steps=steps, epochs=epochs)
        need(count == len(pending))
        result[params] = pending
        pending = set()
    need(not pending and len(result) == len(tasks))
    return result, dict(stats)


def rerun(binary, tasks, expected):
    text = ''.join(' '.join(map(str, a))+'\n' for a in tasks)
    got = subprocess.run([str(binary.resolve())], input=text, text=True,
                         stdout=subprocess.PIPE, check=True).stdout
    need(got.splitlines() == expected.splitlines(), 'rerun differs')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', type=Path)
    parser.add_argument('--direct', type=Path)
    parser.add_argument('--width', choices=[12, 13, 14, 15], type=int)
    parser.add_argument('--input', action='store_true')
    args = parser.parse_args()
    word, row = blank_cycle()
    seed = {(-145+i%4, -116+i//4) for i in range(16) if (0x453A >> i) & 1}
    other = process(seed)[1]['cycle']
    need(len(word) == 104 and len(other) == 116)
    need(sum((other+other)[i:i+5] == '01010' for i in range(len(other))) == 1)
    cycles = {'W': word, 'V': other}
    for h in ([args.width] if args.width else [12, 13, 14, 15]):
        tasks = jobs(h, row)
        if args.input:
            for task in tasks:
                print(*task)
            continue
        text = (HERE/f'width{h}.txt').read_text(encoding='ascii')
        if args.run:
            rerun(args.run, tasks, text)
        arrivals, stats = read(text, tasks, False)
        counts = Counter()
        bad = Counter()
        for params, data in arrivals.items():
            kinds = set()
            for d, bits in data:
                name, end, peak = upper(params, d, bits, cycles)
                if name == 'V':
                    bad[end, peak] += 1
                kinds.add(name)
            need(len(kinds) <= 1)
            if kinds:
                kind, = kinds
                print('Admits', *params[:3], len(data), kind)
                counts[kind] += len(data)
        print('Span, selected profiles, records', h, len(tasks), dict(counts))
        if bad:
            print('V first bad word (end, peak)', dict(sorted(bad.items())))
        print('Product closure', stats)
        if h <= 13:
            ref = (HERE/f'direct{h}.txt').read_text(encoding='ascii')
            if args.direct:
                rerun(args.direct, tasks, ref)
            check, counts = read(ref, tasks, True)
            need(check == arrivals)
            print('Direct agreement', counts)
    if not args.input:
        print('PASS')


if __name__ == '__main__':
    main()
