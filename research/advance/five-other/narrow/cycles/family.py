"""A freely concatenable family on disjoint, complete standard wakes."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import product

from core import HERE, W, canonical, certify, defects, log_check, need, route, starts, swap


def pieces():
    raw = {}
    for row in (HERE/'pieces.txt').read_text(encoding='ascii').splitlines():
        name, mask, *words = row.split()
        raw[name] = (mask, *words)
    need(set(raw) == set('LABR'))
    return raw


TILES = pieces()
L, R = TILES['L'], TILES['R']
WIDTH = {'A': 12, 'B': 48}
SHIFT = {'A': -4, 'B': -14}


def geometry():
    # The left boundary separates D=40 and 41. The common outward and
    # inward interface poses are E at (F,D)=(1,41), N at (18,40).
    left, right = (1, 41, 1), (18, 40, 0)
    for name in 'LABR':
        mask, *words = TILES[name]
        first = 0 if name == 'L' else 41
        if name == 'L':
            legs = [(right, words[0], (21, 41, 1))]
        elif name == 'R':
            legs = [(left, words[0], right)]
        else:
            s, t = WIDTH[name], SHIFT[name]
            need(len(mask) == s)
            legs = [(left, words[0], (1+t, 41+s, 1)),
                    ((18+t, 40+s, 0), words[1], right)]
        offsets = starts(mask, first)
        events = []
        for start, word, stop in legs:
            visits, end = route(start, word)
            need(stop == end)
            events.extend(visits)
        lanes = [d for d, _, _ in events]
        need((min(lanes), max(lanes)) == (first, first+len(mask)-1))
        log_check(mask, first, events, 10)
        print(name, 'rows', len(mask), 'wakes', offsets, 'legs', list(map(len, words)),
              'growth', sum(w.count('0')-w.count('1') for w in words))
    need(len(L[0]) == 41 and len(R[0]) == 114)
    need(TILES['A'][1][:24] == TILES['B'][1][:24] and
         TILES['A'][1][24] != TILES['B'][1][24])


def join(code):
    need(set(code) <= {'A', 'B'})
    plus, minus, field = [], [], [L[0]]
    flip = 0
    for z in code:
        mask, go, back = TILES[z]
        plus.append(go)
        minus.append(back)
        field.append(swap(mask) if flip else mask)
        flip ^= ((SHIFT[z]-WIDTH[z])//2) % 2
    field.append(swap(R[0]) if flip else R[0])
    word = ''.join(plus)+R[1]+''.join(reversed(minus))+L[1]
    return ''.join(field), word


def histograms():
    # The shared prefix of the next piece is long enough for every start.
    east = TILES['A'][1][:24]
    north = TILES['A'][2][:28]
    need(all(x.startswith(east) for x in (TILES['A'][1], TILES['B'][1], R[1])))
    need(all(x.startswith(north) for x in (TILES['A'][2], TILES['B'][2], L[1])))
    hist = {k: Counter() for k in 'CAB'}
    for k, w, after in [('C', L[1], east), ('C', R[1], north)] + [
            (z, TILES[z][index], after) for z in 'AB'
            for index, after in [(1, east), (2, north)]]:
        text = w+after
        for i in range(len(w)):
            last = i
            while last < len(text) and text[i:last+1] in W+W:
                last += 1
            need(last < len(text) and last-i < 104)
            hist[k][last-i] += 1
    need([max(h) for h in hist.values()] == [44, 17, 17])
    for k, h in hist.items():
        print(k, 'longest matches', dict(sorted(h.items())))
    return hist


def coefficients(hist, r):
    return tuple(sum(n for i, n in h.items() if i < r) for h in hist.values())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--code', help='Show one explicit code, e.g. ABBA')
    args = parser.parse_args()
    geometry()
    hist = histograms()
    need(coefficients(hist, 5) == (52, 6, 13))
    need(coefficients(hist, 6) == (177, 15, 65))
    need(coefficients(hist, 45) == (1448, 64, 452))
    seen = set()
    for size in range(6):
        for letters in product('AB', repeat=size):
            code = ''.join(letters)
            a, b = code.count('A'), code.count('B')
            field, w = join(code)
            need(len(field)-1 == 154+12*a+48*b)
            need(len(w) == 1448+64*a+452*b)
            need(w.count('0')-w.count('1') == 92+4*a-4*b)
            certify(field, (1, 41, 1), w, 10)
            rotation = canonical(w)
            need(rotation not in seen)
            seen.add(rotation)
            for r in range(1, 47):
                x, y, z = coefficients(hist, r)
                need(defects(w, r) == x+y*a+z*b)
    print('Direct tests', len(seen), 'distinct primitive periods, r=1..46')
    if args.code is not None:
        field, w = join(args.code)
        flips = certify(field, (1, 41, 1), w, 10)
        print('Field', field)
        print('First pose x,y,heading', (21, -20, 'E'))
        print('XOR changes', sorted(flips))
        print('Cycle', w)
    print('PASS')


if __name__ == '__main__':
    main()
