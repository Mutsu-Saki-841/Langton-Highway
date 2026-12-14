"""A family with n6 - 7*n5 = k-121 and exact local entry/exit.

Coordinates are (F,D,heading). One cycle adds 24 to F.
The last W lane to be laid is the penultimate *target* lane, sign minus.
"""
from __future__ import annotations

import argparse
from collections import defaultdict

from catalog import standard_profiles
from core import HERE, W, certify, completion, defects, log_check, need, route, starts, swap
from connect import TAIL, tail_check


def read():
    rows = {}
    for line in (HERE/'seven-pieces.txt').read_text(encoding='ascii').splitlines():
        name, mask, *words = line.split()
        rows[name] = (mask, *words)
    return rows['L'], rows['X'], rows['R']


(LEFT, L), (MIDDLE, BACK, GO), (RIGHT, R1, R2) = read()


def profile(k):
    need(k >= 0)
    X = ''.join(swap(MIDDLE) if j % 2 else MIDDLE for j in range(k+1))
    return LEFT+X+(swap(RIGHT) if k % 2 else RIGHT)


def lanes(k):
    c = profile(k)
    directions = standard_profiles()
    return [(a, directions[c[a:a+11]], c[a:a+11]) for a in starts(c)]


def cycle(k):
    need(k >= 0)
    return R1+BACK*(k+1)+L+GO*(k+1)+R2


def entry_pose(k):
    return (-19-10*k, 179+36*k, 3)


def entry_word(k):
    need(k >= 0)
    return W[:15]+'1'


def origin(k):
    return (-23-10*k, 175+36*k, 3)


def exit_word(k):
    """Append after n full cycles. End at (38+24*n,-2,N), about to read W[0]."""
    return cycle(k)[:751+146*k]+'10'


def extra_black(k, n):
    """The trigger on the last lane, the low-D trigger, and the W^infinity seed."""
    return {(-22-10*k, 176+36*k)} | {
        (f+28+24*n, d) for f, d in TAIL | {(10, 0)}}


def geometry():
    need((len(LEFT), len(MIDDLE), len(RIGHT)) == (91, 36, 78))
    need((starts(LEFT), starts(MIDDLE, 91), starts(RIGHT, 127)) ==
         (list(range(8, 81, 12)), [92, 104, 116], list(range(128, 189, 12))))
    groups = defaultdict(list)
    need(L[:5] == BACK[:5] and GO[:5] == R2[:5])
    print('Part length Fmin Fmax growth n5 n6')
    parts = [
        ('R1', R1, BACK, 127, origin(0), (0, 126, 0)),
        ('B', BACK, BACK, 91, (0, 126, 0), (10, 90, 0)),
        ('L', L, GO, 0, (10, 90, 0), (17, 91, 1)),
        ('G', GO, GO, 91, (17, 91, 1), (7, 127, 1)),
        ('R2', R2, R1, 127, (7, 127, 1), (1, 175, 3))]
    for name, word, successor, low, start, end in parts:
        events, q = route(start, word)
        need(q == end)
        groups[low].extend(events)
        levels = [d+2*y for d, y, _ in events]
        ans = []
        for r in (5, 6):
            ok = {(W+W)[j:j+r] for j in range(104)}
            ans.append(sum((word+successor[:5])[j:j+r] not in ok for j in range(len(word))))
        print(name, len(word), min(levels), max(levels),
              word.count('0')-word.count('1'), *ans)
    for lo, mask in [(0, LEFT), (91, MIDDLE), (127, RIGHT)]:
        events = groups[lo]
        need({d for d, y, b in events} == set(range(lo, lo+len(mask))))
        g = log_check(mask, lo, events, 12)
        need(not completion(mask, lo, g, 12))
    # Neither past copies of the interrupted W nor its prefix see the
    # new black trigger. The final state above F=-19 is an undisturbed wake.
    visits, end = route(entry_pose(0), W)
    need(end == (-23, 179, 3))
    need((min(d for d, _, _ in visits), max(d for d, _, _ in visits)) == (176, 186))
    need(max(d+2*y for d, y, _ in visits) == -19)
    need([(j, d+2*y, b) for j, (d, y, b) in enumerate(visits) if d == 176]
         == [(15, -22, 0), (29, -24, 0)])
    need(min(d+2*y for d, y, _ in groups[127] if 176 <= d <= 186) == -10)
    need([(j, d+2*y, b) for j, (d, y, b) in enumerate(groups[0]) if d == 0]
         == [(414, 38, 0), (420, 36, 0), (430, 34, 0)])
    need(L[413] != W[-3] and W[-2:] == '10')
    tail_check()


def check(k):
    c, w = profile(k), cycle(k)
    need(len(w) == 2512+388*k and len(c)-1 == 204+36*k)
    need(w.count('0')-w.count('1') == 84-8*k)
    need((defects(w, 5), defects(w, 6)) == (55+7*k, 264+50*k))
    need(not certify(c, origin(k), w, 12))
    arrows = ''.join('+' if sign > 0 else '-' for a, sign, mask in lanes(k))
    need(arrows == '+--+++-'+'++-'*(k+1)+'+----+')
    need(route(entry_pose(k), entry_word(k))[1] == origin(k))
    need(route(origin(k), exit_word(k))[1] == (38, -2, 0))
    print(k, len(w), len(c)-1, len(arrows), 55+7*k, 264+50*k, k-121)


def junctions(k, n):
    """Directly test the interrupted lane, n laps, and the permanent exit."""
    from collections import Counter
    pose = entry_pose(k)
    c = profile(k)
    # Include a margin of 12 periods above the entire relevant segment.
    f, d, h = pose
    laps = 12+6*n
    p = f+4*laps, d, h
    init = {}
    for j, y, b in route(p, W*laps)[0]:
        init.setdefault((j+2*y, j), b)
    black = {q for q in init if init[q]}
    need(len(black) == 13 and not (black & extra_black(k, n)))
    black |= extra_black(k, n)
    text = W*laps+entry_word(k)+cycle(k)*n+exit_word(k)+W*4
    events, end = route(p, text)
    need(end == (38+24*n, -18, 0))
    a = 176+36*k
    # The other lanes are given by the corresponding virtual wakes.
    parity = Counter()
    for j, y, b in events:
        q = j+2*y, j
        use = 0 <= j < len(c) and not a <= j <= a+10
        given = int(c[j]) >> (y % 2) & 1 if use else 0
        need(b == (given ^ int(q in black) ^ (parity[q] % 2)), (q, k, n))
        parity[q] += 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--show', type=int)
    args = parser.parse_args()
    geometry()
    print('k p H lanes n5 n6 n6-7*n5')
    for k in (0, 1, 2, 3, 10, 120, 121, 122, 123, 300):
        check(k)
    for k in (0, 1, 2, 3, 122):
        for n in (0, 1, 2, 3):
            junctions(k, n)
    if args.show is not None:
        check(args.show)
        print('Wakes', lanes(args.show))
        print('Cycle', cycle(args.show))
    print('PASS')


if __name__ == '__main__':
    main()
