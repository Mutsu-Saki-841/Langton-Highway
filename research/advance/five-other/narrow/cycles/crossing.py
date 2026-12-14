"""Exact first crossings of a standard old lane.

D=-10,...,0 holds the lane.  D=-11 is initially white.  The four-cell
calculation over the plus lane and every forced read use only integer
positions and the turn rule.  An unspecified initial cell is an error.
"""
from __future__ import annotations

from collections import defaultdict, deque

from core import need

NEG, POS = '32211120123', '32102111223'
DF, DD = (1, 1, -1, -1), (-1, 1, 1, -1)
CELLS = ((2, 0), (0, 0), (1, -1), (1, 1))
ENTRY = {'K': (1, 1, 3), 'Q': (0, 0, 0)}


def step(p, bit):
    f, d, h = p
    h = (h+1-2*bit) % 4
    return f+DF[h], d+DD[h], h


def block(code, tag):
    state = dict(zip(CELLS, map(int, code)))
    p = ENTRY[tag]
    bits = ''
    while p[:2] in state:
        x = p[:2]
        b = state[x]
        state[x] = 1-b
        p = step(p, b)
        bits += str(b)
        need(len(bits) <= 10)
    dest = ''.join(str(state[x]) for x in CELLS)
    if p == (2, -2, 0):
        return 'Y'+dest, bits
    if p == (-1, -1, 3):
        return 'X', bits
    need(p in [(3, 1, 1), (0, 2, 2)], p)
    return dest, bits


def closure():
    q = deque(['1110', '1111'])
    seen = set(q)
    outs = set()
    print('Plus boundary: state  K / word  Q / word')
    while q:
        state = q.popleft()
        row = [state]
        for tag in 'KQ':
            target, bits = block(state, tag)
            row.extend([target, bits])
            if target.startswith('Y'):
                outs.add(target[1:])
            elif target != 'X' and target not in seen:
                seen.add(target)
                q.append(target)
        print(*row)
    need(seen == {'1110', '1111', '1000', '1101', '1100'})
    need(outs == {'0011', '0111'})


def old(mask, f, d):
    need(-11 <= d <= 0 and (f-d) % 2 == 0)
    if d == -11:
        return 0
    return int(mask[d+10]) >> (((f-d)//2) % 2) & 1


def forced(label, mask, start, known, allow):
    f0 = start[0]
    visits = defaultdict(list)
    p = start
    bits = ''
    while True:
        f, d, _ = p
        if (f, d) not in known:
            need(allow(f, d), ('missing premise', label, f, d))
            known[f, d] = old(mask, f, d)
        b = known[f, d]
        known[f, d] = 1-b
        visits[d].append(f-f0)
        bits += str(b)
        if d == -11:
            break
        p = step(p, b)
        need(len(bits) < 90)
    need(bits.endswith('01010'))
    result = [(j, min(v), max(v)) for j, v in sorted(visits.items(), reverse=True)]
    print(label, len(bits), 'end F shift', f-f0, 'D/range', result)
    print(bits)
    return bits


def main():
    closure()
    neg = lambda f, d: -11 <= d <= -3
    a = forced('M0', NEG, (1, -3, 3), {}, neg)
    # The two antecedent reads at (-1,-1),(0,-2) were 0,1.
    # The black (-2,-2) could not have been reached before the first crossing.
    b = forced('M1', NEG, (-1, -3, 3), {(-1,-1): 1, (0,-2): 0, (-2,-2): 1}, neg)
    p0 = forced('P0', POS, (0, -2, 0), {}, lambda f, d: -11 <= d <= -2)
    res = []
    for i, y in enumerate(('0011', '0111')):
        known = dict(zip(CELLS, map(int, y)))
        known[-1, -1] = known[3, -1] = 0
        res.append(forced('P'+str(i+1), POS, (2, -2, 0), known,
                          lambda f, d: -11 <= d <= -2))
    need(list(map(len, [a, b, p0, *res])) == [49, 63, 26, 36, 40])
    print('PASS')


if __name__ == '__main__':
    main()

