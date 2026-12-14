"""Local junctions for the growing family. All public cell pairs are (F,D)."""
from __future__ import annotations

from core import W, need, route
from growing import L, cycle, profile


TAIL = {(4, -8), (5, -7), (6, -8), (6, -6), (6, -4), (7, -3),
        (8, -8), (9, -7), (9, -5), (10, -4), (10, -2), (11, -3), (12, -4)}


def entry_black(k):
    """At low end, interrupt W at (k,16), then climb the empty gap."""
    need(k <= -16 and k % 4 == 0)
    return {(k, 16), (k, 18), (16, 18), (15, 17)} | {
        (f, 19) for f in range(k+1, 16, 2)}


def entry_word(k):
    """Read from W phase zero, (F,D,heading)=(k+9,9,W), to (13,31,E)."""
    need(k <= -16 and k % 4 == 0)
    return W[:71]+'1011'+'01'*((12-k)//2)+'01111'+L[393:]


def exit_black(m, n):
    """At high end, interrupt L[182] and seed the exact standard tail."""
    need(m >= 0 and n >= 1)
    return {(f+(20+4*m)*n, d) for f, d in TAIL | {(10, 0)}}


def exit_word(m):
    """Reads in the modified final period, ending just before W[0]."""
    need(m >= 0)
    return cycle(m)[:-257]+'10'


def end_word(m, n):
    """From (13,31,E) to the final W phase zero. Entry is two steps earlier."""
    need(m >= 0 and n >= 1)
    w = cycle(m)
    return w*(n-1)+exit_word(m)


def cells(pose, word):
    visits, end = route(pose, word)
    return [(d+2*y, d, b) for d, y, b in visits], end


def tail_check():
    """From (10,-2,N), prove W^infinity by agreement on future sites."""
    events, end = cells((10, -2, 0), W)
    need(end == (10, -6, 0))
    changed = set(TAIL)
    high = {}
    for f, d, c in events:
        need(3 <= f <= 13 and d <= -2)
        need(c == int((f, d) in changed))
        changed.symmetric_difference_update({(f, d)})
        key = f, d % 4
        high[key] = max(high.get(key, d), d)
    for f, d in TAIL ^ {(x, y+4) for x, y in changed}:
        key = f, d % 4
        need(key not in high or d > high[key])
    need(W[-2:] == '10' and L[181] != W[-3])


def local_check():
    # W at F=9,D=9,W. Its copies move by (-4,0) in (F,D).
    w, end = cells((9, 9, 3), W)
    need(end == (5, 9, 3))
    need((min(d for f, d, c in w), max(d for f, d, c in w)) == (6, 16))
    need([(i, f, b) for i, (f, d, b) in enumerate(w) if d == 16]
         == [(71, 0, 0), (89, 2, 0)])
    need(cells((9, 9, 3), W[:71])[1] == (0, 16, 2))
    # The variable number of '01' steps merely translates the pose.
    low, end = cells((0, 16, 2), '1011')
    need(low == [(0, 16, 1), (1, 17, 0), (0, 18, 1), (1, 19, 1)])
    need(end == (2, 18, 0))
    need(cells((0, 18, 0), '01') == ([(0, 18, 0), (1, 19, 1)], (2, 18, 0)))
    # Only the last few steps can be touched again by the fixed ending.
    # Start the fixed test where the already-completed pairs reach F=12.
    rest, end = cells((12, 18, 0), '01'+'01111'+L[393:])
    need(end == (13, 31, 1))
    need(cells((14, 18, 0), '01111')[1] == (15, 19, 1))
    known = {(13, 19), (15, 19), (16, 18), (15, 17)}
    for f, d, b in rest:
        if d <= 19:
            need(12 <= f <= 16 and 17 <= d <= 19)
            need(b == int((f, d) in known))
            known.symmetric_difference_update({(f, d)})
        else:
            need(20 <= d <= 30 and 12 <= f <= 19)
    # At F=2,D=30 the L field is the unshifted LEFT profile.
    last, end = cells((2, 30, 0), L)
    need(end == (13, 31, 1))
    need(cells((2, 30, 0), L[:182])[1] == (10, 0, 0))
    need([(i, f, b) for i, (f, d, b) in enumerate(last) if d == 0]
         == [(182, 10, 0)])
    need(cells((10, 0, 0), '10')[1] == (10, -2, 0))
    need((min(f for f, d, b in last), max(f for f, d, b in last)) == (0, 19))
    state = {}
    mask = profile(0)
    for f, d, b in last[393:]:
        if d < 20:
            continue
        initial = int(mask[d]) >> (((f-d)//2) % 2) & 1
        need(b == state.get((f, d), initial))
        state[f, d] = 1-b
    tail_check()


def combined_check(m, n, k):
    """Replay from the last W deviation. Its old strip is needed only high up."""
    c = profile(m)
    black = entry_black(k) | exit_black(m, n)
    w, t = entry_word(k), end_word(m, n)
    need(len(black) == 26-k//2 and len(w) == 138-k)
    need(len(t)-2 == n*(872+428*m)-257)
    to = (20+4*m)*n
    pieces = [((k, 16, 2), w[71:], (13, 31, 1)),
              ((13, 31, 1), t, (to+10, -2, 0)),
              ((to+10, -2, 0), W*4, (to+10, -18, 0))]
    for p, text, target in pieces:
        log, end = cells(p, text)
        need(target == end)
        for f, d, b in log:
            initial = 0
            if 0 <= d < len(c) and not (d <= 16 and f < 20):
                initial = int(c[d]) >> (((f-d)//2) % 2) & 1
            need((initial ^ int((f, d) in black)) == b, (m, n, k, f, d))
            black.symmetric_difference_update({(f, d)})


def main():
    local_check()
    print('Last W entry, fresh gap, L suffix and permanent W exit verified')
    cases = [(m, n, k) for m in (0, 1, 3, 10, 30) for n in (1, 2, 7)
             for k in (-16, -100, -1000)]
    for m, n, k in cases:
        combined_check(m, n, k)
    print('Combined tests', len(cases))
    print('PASS')


if __name__ == '__main__':
    main()
