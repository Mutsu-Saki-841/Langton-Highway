"""Build the normalized initial board without constructing the long word.

The inverse test takes an unlabelled list of black (x,y) cells, recovers
both parameters, runs the ant from north at (0,0), certifies the periodic
tail from its actual board and measures all long matches. Only the
optional --compare path imports the independent long-word construction.
"""
from __future__ import annotations

import argparse
from functools import lru_cache
from pathlib import Path
import sys

from core import W, need
from growing import GO, BACK, L, R


def layout(m):
    """Each triple is a first row, a direction sign and a parity switch."""
    v = [(6, -1, 0), (20, -1, 0)]
    for j in range(m):
        a, u = 32+52*j, j % 2
        v.extend([(a, 1, u), (a+12, 1, u), (a+26, -1, 1-u), (a+40, -1, 1-u)])
    a, u = 32+52*m, m % 2
    return v+[(a, 1, u), (a+12, -1, 1-u), (a+24, 1, 1-u)]


def arcs(m):
    """Disjoint or nested pairs at bottom and top, listed spatially."""
    if m == 0:
        return [(1, 2), (3, 4)], [(2, 3), (4, 0)]
    bottom = [(1, 4*m+2), (4*m+1, 2), (4*m, 3), (4*m+3, 4*m+4)]
    top = [(4*m+4, 0), (4*m+2, 4*m+3), (2, 1), (3, 5)]
    for j in range(1, m):
        bottom += [(4*j, 4*j+3), (4*j+1, 4*j+2)]
        top += [(4*j+3, 4*j+4), (4*j+2, 4*j+5)]
    return bottom, top


@lru_cache(None)
def initial_offsets(heading):
    x = y = 0
    u, v = heading
    first = {}
    for bit in W*4:
        first.setdefault((x+y, x-y), bit)
        u, v = (v, -u) if bit == '0' else (-v, u)
        x += u
        y += v
    offsets = {(f, d) for (f, d), c in first.items() if c == '1'}
    need(len(offsets) == 13)
    return offsets


def seed(m, n):
    """Direct list of initial black cells, linear in m, independent of n in size."""
    need(m >= 0 and n >= 1)
    k, hi = -128-16*m, (20+4*m)*n+128
    low = k+8
    spec = layout(m)
    d = [a+5+2*sign for a, sign, _ in spec]
    rho = [(x+2*u) % 4 for x, (_, _, u) in zip(d, spec)]
    black = set()

    def add(f, j):
        need((f, j) not in black and (f-j) % 2 == 0, ('collision', f, j))
        black.add((f, j))

    for i, (_, sign, _) in enumerate(spec):
        start = (low if sign == 1 else hi)+rho[i]
        for df, dd in initial_offsets((sign, 0)):
            add(start+df, d[i]+dd)
    for side, turns in zip((-1, 1), arcs(m)):
        t = low if side < 0 else hi
        for i, j in turns:
            need(spec[i][1] == side and spec[j][1] == -side)
            z = 1 if i < j else -1
            direction = side
            length = 36+4*abs(j-i)
            f = t+direction*length
            left, right = d[i]+direction, d[j]+direction
            U = length-direction*rho[i]-1
            V = abs(right-left)
            Y = length-direction*rho[j]
            need((U % 2, V % 2, Y % 2) == (0, 0, 1))
            for q in range(3, U, 2):
                add(t+rho[i]+direction*(q+1), left+direction)
            for q in range(0 if z != side else 2, V, 2):
                add(f, left+z*q)
            if z != side:
                add(f, right)
            for q in range(1, Y, 2):
                add(f-direction*q, right-direction)
    for point in [(k, 16), (k, 18), (16, 18), (15, 17)]:
        add(*point)
    for f in range(k+1, 16, 2):
        add(f, 19)
    finish = hi-128+10
    add(finish, 0)
    for df, dd in initial_offsets((0, 1)):
        add(finish+df, -2+dd)
    f0, d0 = hi+3, 61 if m else 23
    return {((f-f0-d+d0)//2, (f0-f+d0-d)//2) for f, d in black}


def formulas(m, n):
    s = 10+2*m
    arm = 26*(248+16*m+2*s*n)
    if m == 0:
        return 369, s*n+165, 3472*n+32729, 22*n+262, 95*n+518, arm
    radius = s*n+(181 if m == 1 else 134+42*m)
    E = (3472+3028*m+416*m*m)*n+1664*m*m+28720*m+32535
    return 448*m+270, radius, E, (22+15*m)*n+380*m+167, (95+54*m)*n+764*m+330, arm


def decode(S):
    size = len(S)
    if size == 369:
        m = 0
    else:
        m, rem = divmod(size-270, 448)
        need(not rem and m > 0, 'unrecognized mass')
    radius = max(max(abs(x), abs(y)) for x, y in S)
    n, rem = divmod(radius-formulas(m, 0)[1], 10+2*m)
    need(not rem and n >= 1, 'unrecognized radius')
    need(S == seed(m, n), 'board differs from the normalized construction')
    return m, n


def actual(S, time):
    """No prescribed words in the simulation. Certify the last 104 steps."""
    b = set(S)
    x = y = 0
    u, v = 0, 1
    digits = bytearray()
    for j in range(time+104):
        p = x, y
        if j == time:
            start = x, y, u, v
            before = set(b)
            used = set()
        if j >= time:
            used.add(p)
        if p in b:
            b.remove(p)
            u, v = -v, u
            digits.append(49)
        else:
            b.add(p)
            u, v = v, -u
            digits.append(48)
        x += u
        y += v
    text = digits.decode('ascii')
    need(text[-104:] == W)
    dx, dy = x-start[0], y-start[1]
    need((u, v) == start[2:] and abs(dx) == abs(dy) == 2)
    # Projection onto translated footprint classes in the original lattice.
    key = lambda a, b: (dy*a-dx*b, a % abs(dx))
    first = {}
    for a, z in used:
        k = key(a, z)
        first[k] = min(first.get(k, dx*a), dx*a)
    for a, z in before ^ {(x-dx, y-dy) for x, y in b}:
        k = key(a, z)
        need(k not in first or dx*a < first[k], 'tail not certified')
    return text


def matches(text):
    """Maximal intervals of at least 20 matching letters, measured forward."""
    table = {(W+W)[i:i+20]: i for i in range(104)}
    need(len(table) == 104)
    result = []
    active = last = None
    for i in range(len(text)-19):
        h = table.get(text[i:i+20])
        if last is not None and h != (last+1) % 104:
            result.append((active, i+19))
            active = None
        if h is not None and active is None:
            active = i
        last = h
    need(active is not None)
    return result, active


def local():
    """Finite tables for all connector lengths and all m,n."""
    ok = {j: {(W+W)[p:p+j] for p in range(104)} for j in (5, 6, 20, 45)}
    need(len(ok[20]) == 104 and '01010' not in ok[5])
    need(not {'010101', '101010'} & ok[6])
    def bad(text, j):
        return sum(text[i:i+j] not in ok[j] for i in range(len(text)-j+1))
    def legal45(text):
        return {i for i in range(len(text)-44) if text[i:i+45] in ok[45]}
    for sigma in (-1, 1):
        b = '1' if sigma < 0 else '0'
        # Shorten only alternating factors, retaining at least six bits.
        U, V, Y = 8, 8, 7
        z = W[:11]+'11'+'01'*3+b+'01'*3+'0'+b+'10'*3
        length = 11+U+V+Y
        need(len(z) == length and z[13:18] == '01010')
        need(z[13:].count('1') == length//2-7-sigma)
        need(bad(W+z+W, 5) == length//2-11+sigma)
        need(bad(W+z+W, 6) == length-21+3*sigma)
        need(legal45(W+z+W) == set(range(104+14-44)) |
             set(range(104+length-2, 208+length-44)))
    entry = W[:71]+'1011'+'01'*70+'01111'+L[393:]
    for first in (R, GO):
        for j, target in [(5, 72), (6, 150)]:
            need(bad(W+entry+first[:j-1], j) == target)
        need(legal45(W+entry+first) == set(range(104+71-44)))
        for j, saving in [(5, 4), (6, 22)]:
            need(bad(L+first[:j-1], j)-bad(L[:182]+('10'+W)[:j-1], j) == saving)
    for a, b in [(GO, GO), (GO, R), (R, BACK), (R, L), (BACK, BACK),
                 (BACK, L), (L, GO), (L, R), (R, L[:182]), (BACK, L[:182])]:
        need(not legal45(a+b))
    need(legal45(L[:182]+'10'+W) == set(range(182, 182+106-44)))


def verify(S):
    m, n = decode(S)
    size, radius, expected, n5, n6, T = formulas(m, n)
    text = actual(S, expected+2)
    intervals, E = matches(text)
    need(E == expected)
    long = [b-a for a, b in intervals if b-a >= 104]
    need(long == [T+14]+[T+16]*(4*m+3)+[T+73])
    def measured(r):
        if r < 20:
            good = {(W+W)[i:i+r] for i in range(104)}
            return sum(text[i:i+r] not in good for i in range(E))
        return E-sum(max(0, b-a-r+1) for a, b in intervals)
    need((measured(5), measured(6)) == (n5, n6))
    need(measured(m+18) >= 4*m*(m+1))
    for r in (104, T, T+15, T+16, T+17, T+73, T+74):
        lhs = E-max(0, T+15-r)-(4*m+3)*max(0, T+17-r)-max(0, T+74-r)
        need(lhs == measured(r))
    return m, n, size, radius, E, n5, n6, measured(m+18)


def compare(S, m, n):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'link'))
    import construction
    r = construction.make(m, n)
    original = {construction.cartesian(z, r.base) for z in construction.replay(r)}
    need(original == S)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--compare', action='store_true')
    p.add_argument('--board', type=Path, help='Whitespace-separated x y, north at (0,0)')
    p.add_argument('--case', type=int, nargs=2, metavar=('M', 'N'))
    p.add_argument('--save', type=Path)
    args = p.parse_args()
    local()
    if args.board:
        b = {tuple(map(int, row.split())) for row in
             args.board.read_text(encoding='utf-8-sig').splitlines() if row.strip()}
        cases = [decode(b)]
    elif args.case:
        cases = [args.case]
    else:
        cases = [(0, 1), (0, 2), (1, 1), (1, 3), (2, 1), (2, 2), (3, 1),
                 (4, 1), (5, 2), (8, 1), (12, 1)]
    if args.save:
        need(len(cases) == 1, 'use --case M N with --save')
    print('m n mass radius E N5 N6 N_(m+18)')
    for m, n in cases:
        S = b if args.board else seed(m, n)
        if args.save:
            args.save.write_text(''.join(f'{x} {y}\n' for x, y in sorted(S)), encoding='ascii')
        if args.compare:
            compare(S, m, n)
        print(*verify(S), flush=True)
    print('PASS')


if __name__ == '__main__':
    main()
