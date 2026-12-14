"""A pure-wake family with simultaneously growing drift and transverse span."""
from __future__ import annotations

import argparse
from collections import defaultdict

from core import HERE, certify, defects, need, route, starts, swap
from catalog import standard_profiles


def read():
    rows = {}
    for line in (HERE/'growth-pieces.txt').read_text(encoding='ascii').splitlines():
        name, mask, *words = line.split()
        rows[name] = (mask, *words)
    return rows['L'], rows['X'], rows['R']


(LEFT, L), (MIDDLE, GO, BACK), (RIGHT, R) = read()
ORIGIN = (1, 31, 1)  # F,D,heading. In square coordinates x=16,y=-15,E.


def profile(m):
    need(m >= 0)
    # The y-coordinate shift alternates because each X moves out by
    # (-14,52) in (F,D), which changes y by -33.
    return (LEFT+''.join(swap(MIDDLE) if j % 2 == 0 else MIDDLE for j in range(m))
            +(swap(RIGHT) if m % 2 == 0 else RIGHT))


def lanes(m):
    c = profile(m)
    directions = standard_profiles()
    return [(a, directions[c[a:a+11]], c[a:a+11]) for a in starts(c)]


def cycle(m):
    return GO*m+R+BACK*m+L


def check_piece(mask, lo, start, word, stop):
    a, end = route(start, word)
    need(end == stop)
    seen = set()
    levels = defaultdict(list)
    for d, y, b in a:
        need(lo <= d < lo+len(mask))
        first = int(mask[d-lo]) >> (y % 2) & 1
        need(b == (first ^ int((d, y) in seen)))
        seen.symmetric_difference_update({(d, y)})
        levels[d].append(2*y+d)
    need(len(levels) == len(mask))
    return {d: (min(seq), max(seq)) for d, seq in levels.items()}


def geometry():
    need([len(z) for z in (LEFT, MIDDLE, RIGHT)] == [31, 52, 42])
    need([len(z) for z in (L, GO, BACK, R)] == [439, 226, 202, 433])
    need(starts(LEFT, -30) == [-24, -10])
    need(starts(MIDDLE, 1) == [2, 14, 28, 42])
    need(starts(RIGHT, 1) == [2, 14, 26])
    left = check_piece(LEFT, -30, (0, 0, 0), L, (11, 1, 1))
    go = check_piece(MIDDLE, 1, (1, 1, 1), GO, (-13, 53, 1))
    back = check_piece(MIDDLE, 1, (-4, 52, 0), BACK, (14, 0, 0))
    right = check_piece(RIGHT, 1, (1, 1, 1), R, (10, 0, 0))
    spans = [max(hi-lo for lo, hi in g.values()) for g in (left, go, back, right)]
    gap = min(back[d][0]-go[d][1] for d in go)
    wrap = min(go[d][0]+24-back[d][1] for d in go)
    need((spans, gap, wrap) == ([18, 8, 8, 18], 4, 2))
    print('Single-row spans L GO BACK R', spans, 'inter-leg gaps', gap, wrap)
    # Every piece has a fixed five-letter right context, even with m=0.
    need(GO[:5] == R[:5] and BACK[:5] == L[:5])
    for k, z, next_part in [('L', L, GO), ('GO', GO, GO),
                            ('BACK', BACK, BACK), ('R', R, BACK)]:
        text = z+next_part[:5]
        print(k, 'growth', z.count('0')-z.count('1'), '01010',
              sum(text[i:i+5] == '01010' for i in range(len(z))))


def check(m):
    c, w, s = profile(m), cycle(m), 10+2*m
    need(len(c)-1 == 72+52*m and len(w) == 872+428*m)
    need(w.count('0')-w.count('1') == 52+32*m)
    need(defects(w, 5) == 22+15*m and defects(w, 6) == 95+54*m)
    need(not certify(c, ORIGIN, w, s))
    arrows = ''.join('+' if sign > 0 else '-' for a, sign, mask in lanes(m))
    need(arrows == '--'+'++--'*m+'+-+')
    volume = len(w)+52*s*len(arrows)
    need(volume == 3472+3028*m+416*m*m)
    print(m, len(w), s, len(c)-1, len(arrows), 22+15*m, 95+54*m, volume)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--show', type=int)
    args = parser.parse_args()
    geometry()
    print('m p s H lanes n5 n6 volume')
    for m in (0, 1, 2, 3, 5, 10, 40, 120):
        check(m)
    if args.show is not None:
        check(args.show)
        print('Wakes', lanes(args.show))
        print('Cycle', cycle(args.show))
    print('PASS')


if __name__ == '__main__':
    main()
