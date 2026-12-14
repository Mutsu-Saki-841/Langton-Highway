"""One extra positive lane costs one 5-defect and creates ten 6-defects.

The interfaces mirror seven.py. The parameter here is h, not k. Both
families agree at zero. All poses are in (F,D,heading).
"""
from __future__ import annotations

import argparse

from core import W, need, route, certify, defects, swap
from catalog import standard_profiles
from seven import LEFT, MIDDLE, RIGHT, L, R1, R2, BACK, GO, TAIL


B0, B1 = BACK[:100], BACK[100:]
G0, G1, G2 = GO[:88], GO[88:142], GO[142:]


def profile(h):
    need(h >= 0)
    # Each positive lane, including its preceding white row, has length 12.
    A = MIDDLE[:12]
    return (LEFT+''.join(swap(A) if i % 2 else A for i in range(h+2))
            +(swap(MIDDLE[24:]+RIGHT) if h % 2 else MIDDLE[24:]+RIGHT))


def lanes(h):
    c = profile(h)
    directions = standard_profiles()
    return [(a, directions[c[a:a+11]], c[a:a+11]) for a in range(8, 189+12*h, 12)]


def cycle(h):
    need(h >= 0)
    return R1+B0+B1*(h+1)+L+G0+G1*(h+1)+G2+R2


def entry_pose(h):
    return -19-2*h, 179+12*h, 3


def entry_word(h):
    need(h >= 0)
    return W[:15]+'1'


def origin(h):
    return -23-2*h, 175+12*h, 3


def exit_word(h):
    """Append after n full cycles, reaching (38+24*n,-2,N)."""
    return cycle(h)[:751+46*h]+'10'


def extra_black(h, n):
    return {(-22-2*h, 176+12*h)} | {
        (f+28+24*n, d) for f, d in TAIL | {(10, 0)}}


def table():
    need(MIDDLE[12:24] == swap(MIDDLE[:12]) and G1[:5] == G2[:5])
    print('Part len Dmin Dmax Fmin Fmax growth')
    for key, start, word, end in [
        ('B0', (0, 126, 0), B0, (8, 102, 0)),
        ('B1', (8, 102, 0), B1, (10, 90, 0)),
        ('G0', (17, 91, 1), G0, (9, 103, 1)),
        ('G1', (9, 103, 1), G1, (7, 115, 1)),
        ('G2', (7, 115, 1), G2, (7, 127, 1))]:
        events, q = route(start, word)
        ds = [d for d, y, b in events]
        fs = [d+2*y for d, y, b in events]
        need(q == end)
        print(key, len(word), min(ds), max(ds), min(fs), max(fs),
              2*word.count('0')-len(word))
    # All five parts exceed the necessary overlap length. An additional
    # copy creates precisely one B1->B1 and one G1->G1 right context.
    need((defects(B1, 5), defects(B1, 6), defects(G1, 5), defects(G1, 6))
         == (1, 5, 0, 5))


def check(h):
    c, w = profile(h), cycle(h)
    need(len(w) == 2512+100*h and len(c)-1 == 204+12*h)
    need(2*w.count('0')-len(w) == 84)
    need((defects(w, 5), defects(w, 6)) == (55+h, 264+10*h))
    need(not certify(c, origin(h), w, 12))
    arrows = ''.join('+' if sign > 0 else '-' for a, sign, mask in lanes(h))
    need(arrows == '+--+++-'+'+'*(h+2)+'-+----+')
    need(route(entry_pose(h), entry_word(h))[1] == origin(h))
    need(route(origin(h), exit_word(h))[1] == (38, -2, 0))
    print(h, len(w), len(c)-1, len(arrows), 55+h, 264+10*h, 3*h-121)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--show', type=int)
    args = parser.parse_args()
    table()
    print('h p H lanes n5 n6 n6-7*n5')
    for h in (0, 1, 2, 3, 10, 40, 41, 42, 286, 287, 999):
        check(h)
    if args.show is not None:
        check(args.show)
        print('Wakes', lanes(args.show))
        print('Cycle', cycle(args.show))
    print('PASS')


if __name__ == '__main__':
    main()
