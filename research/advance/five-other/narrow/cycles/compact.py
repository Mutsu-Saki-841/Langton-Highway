"""Short end pieces for the slope-ten construction.

This independent assembly uses 2h+5 long W segments, h-1 of them
auxiliary. Only a fixed-size cap is shifted when n increases.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from core import HERE, W, need, route, starts, swap, certify, defects
from connect import TAIL, tail_check
from ten import B1, G1
from independent import actual, matches, initial_offsets


DATA = dict(row.split() for row in (HERE/'compact-pieces.txt').read_text(encoding='ascii').splitlines())
BASE, A, L, T, R = [DATA[x] for x in ('MASK', 'A', 'L', 'T', 'R')]
NEG, POS = '32211120123', '32102111223'
ENTRY = W[:15]+'1'


def origin(h):
    return -1-2*h, 53+12*h, 3


def profile(h):
    need(h >= 0)
    v = BASE[29:41]
    return BASE[:29]+''.join(swap(v) if j % 2 else v for j in range(h+1))+(
        swap(BASE[41:]) if h % 2 else BASE[41:])


def cycle(h):
    need(h >= 0)
    return '0'+A+B1*h+L+G1*h+T+R


def last(h):
    return cycle(h)[:273+46*h]+'10'


def stripe_test(h):
    text, field = cycle(h), profile(h)
    need(len(text) == 920+100*h and len(field) == 83+12*h)
    need(starts(field) == list(range(6, 67+12*h, 12)))
    need(defects(text, 5) == 18+h and defects(text, 6) == 92+10*h)
    need(text.count('0')-text.count('1') == 36)
    need(not certify(field, origin(h), text, 8))
    need(route((3-2*h, 57+12*h, 3), ENTRY)[1] == origin(h))
    need(route(origin(h), last(h))[1] == (16, -2, 0))
    need(last(h)[-3] != W[-3])
    events, end = route(origin(h), text)
    rows = defaultdict(list)
    for d, y, b in events:
        rows[d].append((d+2*y, b))
    need(rows[0] == [(16, 0)])
    need((min(f for r in rows.values() for f, b in r),
          max(f for r in rows.values() for f, b in r)) == (-5-2*h, 23))
    need(min(f for j in range(54+12*h, 65+12*h) for f, b in rows[j]) == 4-2*h)
    need(max(max(r)[0]-min(r)[0] for r in rows.values()) == 14)
    return rows


def geometry():
    need([len(z) for z in (A, B1, L, G1, T, R)] == [54, 46, 469, 54, 100, 296])
    for start, word, lo, hi, end in [
        ((0, 52, 0), A, 41, 52, (6, 40, 0)),
        ((4, 52, 0), B1, 41, 54, (6, 40, 0)),
        ((6, 40, 0), L, 0, 42, (7, 41, 1)),
        ((7, 41, 1), G1, 38, 52, (5, 53, 1)),
        ((7, 41, 1), T, 38, 52, (7, 53, 1)),
        ((7, 53, 1), R, 52, 82, (15, 53, 3))]:
        events, actual_end = route(start, word)
        ds = {d for d, y, b in events}
        need(min(ds) == lo and max(ds) == hi and actual_end == end)
    for h in range(3):
        stripe_test(h)
    ref = stripe_test(3)
    for h in (4, 6, 12, 100):
        rows = stripe_test(h)
        for d, visits in rows.items():
            j = (d-29)//12
            off = 0 if j < 2 else j-2 if j < h else h-3
            need([(f+2*off, b) for f, b in visits] == ref[d-12*off])
    tail_check()


def schedule(h):
    """Chronological order of the straight segments, counted from zero."""
    need(h >= 1)
    rev = [h+4, h+5, h+3, h+2]
    for j in range(h-1):
        rev += [h+6+j, h+1-j]
    rev += [0, 2, 1]
    order = rev[::-1]
    need(sorted(order) == list(range(2*h+5)))
    return order


def design(h, n):
    need(h >= 1 and n >= 0)
    lo, hi = -24-4*((h+1)//2), 40+16*n
    field, order = profile(h), schedule(h)
    lane, turns = [], []
    for k, i in enumerate(order):
        s = 1 if k % 2 else -1
        a = 6+12*i+6*(i >= h+6)
        d = a+5+2*s
        mask = field[a:a+11] if i < h+6 else NEG
        base = POS if s == 1 else NEG
        need(mask in (base, swap(base)))
        rho = (d+2*(mask != base)) % 4
        start, end = (lo, hi) if s == 1 else (hi, lo)
        p, q = (start+rho, d, 2-s), (end+rho, d, 2-s)
        if i == h+4:
            q = (3-2*h, 57+12*h, 3)
        need((q[0]-p[0]) % 4 == 0 and s*(q[0]-p[0]) > 0)
        lane.append((p, q, s, i))
    # Nesting height. At equal D parity the outward shift is 0 or sigma.
    height = {}
    for dist, k in sorted((abs(i-j), k) for k, (i, j) in enumerate(zip(order, order[1:]))):
        p, q, s, i = lane[k]
        r, _, _, j = lane[k+1]
        sig = s if j > i else -s
        l, u = sorted([i, j])
        C = 12
        for (side, a, b), (c, oldsig) in height.items():
            if side != s or b < l or u < a:
                continue
            need(l < a < b < u)
            C = max(C, c+2+2*(sig < oldsig))
        height[s, l, u] = C, sig
        t = (hi if s > 0 else lo)+s*C
        U, V, Y = abs(t-q[0])-1, abs(r[1]-q[1]), abs(t-r[0])
        need(U >= 8 and V >= 8 and Y >= 7 and U % 2 == V % 2 == 0 and Y % 2 == 1)
        turns.append((k, t, U, V, Y, sig))
    return lane, sorted(turns)


def seed(h, n):
    lanes, turns = design(h, n)
    black = set()
    def add(f, d):
        need((f-d) % 2 == 0 and (f, d) not in black)
        black.add((f, d))
    for p, q, s, i in lanes:
        for f, d in initial_offsets((s, 0)):
            add(p[0]+f, p[1]+d)
    for k, t, U, V, Y, sig in turns:
        p, q, s, i = lanes[k]
        r = lanes[k+1][0]
        z = s*sig
        for j in range(3, U, 2):
            add(q[0]+s*(j+1), q[1]+2*s)
        for j in range(0 if sig < 0 else 2, V, 2):
            add(t, q[1]+s+z*j)
        if sig < 0:
            add(t, r[1]+s)
        for j in range(1, Y, 2):
            add(t-s*j, r[1])
    add(-2*h, 54+12*h)
    for f, d in TAIL | {(10, 0)}:
        add(f+6+16*n, d)
    f0, d0, h0 = lanes[0][0]
    need(h0 == 3)
    return {((f-f0-d+d0)//2, (f0-f+d0-d)//2) for f, d in black}


@lru_cache(None)
def extras(h):
    ans = []
    for r in (5, 6):
        good = {(W+W)[i:i+r] for i in range(104)}
        text = W+ENTRY+last(h)+W
        ans.append(sum(text[j:j+r] not in good for j in range(len(text)-r+1)))
    return ans


def values(h, n):
    lanes, turns = design(h, n)
    length = sum(11+U+V+Y for k, t, U, V, Y, sig in turns)
    signed = sum(sig for k, t, U, V, Y, sig in turns)
    M = 13*len(lanes)+length//2-7*len(turns)-signed+15
    T = sum(26*abs(p[0]-q[0]) for p, q, s, i in lanes)
    E = T+length+16+(920+100*h)*n+273+46*h
    a, b = extras(h)
    N5 = length//2-11*len(turns)+signed+a+(18+h)*n
    N6 = length-21*len(turns)+3*signed+b+(92+10*h)*n
    e = h % 2
    need((length, signed, a, b) == (28*h*h+104*h+210+2*e, 2*h-6, 9+h, 37+5*h))
    need((M, E, N5, N6) == closed(h, n))
    return M, E, N5, N6


def closed(h, n):
    need(h >= 1 and n >= 0)
    e = h % 2
    return (14*h*h+62*h+163+e,
            132*h*h+3738*h+8195+(104*h+158)*e+(932*h+3000)*n,
            14*h*h+33*h+64+e+(18+h)*n,
            28*h*h+73*h+145+2*e+(92+10*h)*n)


def radius(h, n):
    need(h >= 1 and n >= 0)
    return 14*h+57+h%2+8*n


def verify(h, n):
    black = seed(h, n)
    M, E, a, b = values(h, n)
    need(M == len(black))
    text = actual(black, E+2)
    need(matches(text)[1] == E)
    for r, target in ((5, a), (6, b)):
        good = {(W+W)[i:i+r] for i in range(104)}
        need(sum(text[j:j+r] not in good for j in range(E)) == target)
    rad = max(max(abs(x), abs(y)) for x, y in black)
    need(rad == radius(h, n))
    return M, rad, E, a, b, b-7*a


def first(h):
    need(h >= 12)
    _, _, a, b = closed(h, 0)
    return max(0, (7*a-b)//(3*h-34)+1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', nargs=2, type=int, metavar=('H', 'N'))
    parser.add_argument('--save', type=Path)
    parser.add_argument('--replay', action='store_true', help='Run all steps of the requested case')
    args = parser.parse_args()
    if args.case:
        h, n = args.case
        black = seed(h, n)
        M, E, a, b = values(h, n)
        need(M == len(black))
        need(max(max(abs(x), abs(y)) for x, y in black) == radius(h, n))
        print('h n mass E N5 N6 N6-7*N5')
        print(h, n, M, E, a, b, b-7*a)
        if args.save:
            args.save.write_text(''.join(f'{x} {y}\n' for x, y in sorted(black)), encoding='ascii')
        if args.replay:
            print('Actual mass radius E N5 N6 difference', *verify(h, n))
    else:
        geometry()
        print('Replay h n mass radius E N5 N6 N6-7*N5')
        for h in (1, 2, 3, 4, 11, 12, 13, 18):
            for n in (0, 1, 3):
                print(h, n, *verify(h, n))
        print('Formula h smallest_n mass E N5 N6 N6-7*N5')
        for h in (12, 13, 14, 15, 16, 18, 20, 24, 30, 40, 60):
            n = first(h)
            M, E, a, b = values(h, n)
            print(h, n, M, E, a, b, b-7*a)
    print('PASS')


if __name__ == '__main__':
    main()
