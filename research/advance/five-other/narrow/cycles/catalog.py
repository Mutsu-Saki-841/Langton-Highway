"""Replay a witness catalogue. No completeness or probability claim."""
from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
import gzip

from core import HERE, W, WAKES, canonical, certify, defects, need, route, starts, swap


def standard_profiles():
    """Reconstruct both directions of a white-input W passage."""
    direction = {}
    for head, sign in ((1, 1), (3, -1)):
        events, end = route((1, 1, head), W)
        need(end == (1+4*sign, 1, head))
        a = min(d for d, _, _ in events)
        need(a % 2 == 0 and max(d for d, _, _ in events) == a+10)
        groups = defaultdict(list)
        for t, (d, y, bit) in enumerate(events):
            groups[d-a, y % 2].append((-sign*y, t, bit))
        need(len(groups) == 22)
        masks = [0]*11
        for (i, parity), log in groups.items():
            for j, (_, _, b) in enumerate(sorted(log)):
                need(b == j % 2)
            masks[i] |= (len(log) % 2) << parity
        mask = ''.join(map(str, masks))
        direction[mask] = direction[swap(mask)] = sign
    need(set(direction) == set(WAKES))
    return direction


def rows():
    with gzip.open(HERE/'periods.txt.gz', 'rt', encoding='ascii') as src:
        for index, line in enumerate(src, 1):
            s, d, c, w = line.split()
            yield index, int(s), int(d), c, w


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--show', type=int, help='Display a single row by its 1-based index')
    args = parser.parse_args()
    signs = standard_profiles()
    print('Standard directions', dict(sorted(signs.items())))
    seen = set()
    results = []
    shared = {}
    for i, s, d, c, w in rows():
        if args.show is not None and i != args.show:
            continue
        key = canonical(w)
        need(key not in seen, ('duplicate cyclic word', i))
        seen.add(key)
        changes = certify(c, (0, d, 0), w, s)
        z = starts(c)
        n_minus = sum(signs[c[j:j+11]] == -1 for j in z)
        n_plus = len(z)-n_minus
        n5, n6 = defects(w, 5), defects(w, 6)
        need(n5 > 0 and n5 == sum((w+w[:4])[j:j+5] == '01010' for j in range(len(w))))
        p, h = len(w), len(c)-1
        total = p+52*s*len(z)
        results.append((i, p, s, h, n5, n6, n_minus, n_plus, total))
        if p in (1780, 2388) and h in (42, 44):
            a = z[0]
            two = c[a:a+23]
            mask = '31122210213'+'0'+'31201222113'
            need(len(z) == 2 and two in (mask, swap(mask)))
            shared[p] = i, -a, h-a
        if args.show is not None:
            print('Witness', *results[-1])
            print('Motion starts at (x,y,heading)', d//2, -d//2, 'N')
            print('Input rows', c)
            print('XOR changes', sorted(changes))
            print('Cycle', w)
    need(seen)
    if args.show is None:
        need(set(shared) == {1780, 2388})
        print('Distinct primitive cycles', len(seen))
        print('Same two lanes at 0 and 12 after translation', shared)
        print('Columns: index p s H N5 N6 negative positive p+52sk')
        print('Least span', *min(results, key=lambda r: r[3]))
        print('Shortest period', *min(results, key=lambda r: r[1]))
        print('Fewest five-bit defects', *min(results, key=lambda r: r[4]))
        for label, pos in [('p/N5', 1), ('N6/N5', 5)]:
            v = max(results, key=lambda r: Fraction(r[pos], r[4]))
            print('Largest', label, Fraction(v[pos], v[4]), 'at', *v)
            need(v[pos] < (116 if pos == 1 else 7)*v[4])
        eligible = [r for r in results if r[6]-r[7] in (0, 1) and r[8] > 220*r[4]]
        print('Over 220 after formal standard passages, alternating signs possible', len(eligible))
        for v in sorted(eligible, key=lambda r: Fraction(r[8], r[4]), reverse=True)[:5]:
            print('With standard passages', Fraction(v[8], v[4]), 'at', *v)
    print('PASS')


if __name__ == '__main__':
    main()
