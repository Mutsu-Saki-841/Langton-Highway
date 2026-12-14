"""Independent weight check and finite max-plus proof for entire strings.

The exact individual-word classification is proved in ../baseline.
Here it replaces the third-line threshold scan.  The only extra hypotheses
used in the string bound are explicitly listed in the transition rules.
"""
from __future__ import annotations
from collections import deque
from itertools import product

CASES = [(175, 17, 1, 21, 11), (176, 17, 2, 42, 22),
         (177, 5, 1, 13, 7), (178, 41, 14, 70, 36)]


def individual(r, a, b, theta, terminal):
    # a X - b K <= a Q_r <= a q. A needed full word has q > -3.
    assert 6*b >= a*max(0, r-176) and theta <= 3*a
    c = a*(r-174)-10*b
    e = 6*b-a*(r-176)
    # All remaining families have q <= -4. Each variable adds one to K.
    classes = [('T', 10, 2), ('B', 9, -1), ('GT', 16, -1), ('C', 8, -2)]
    n = {word: max(0, (a*(q+r-176)-b*mass+theta-1)//b+1)
         for word, mass, q in classes}
    assert not n['GT'] and not n['C']
    assert n['B'] == (4 if r in (176, 177) else 0)
    assert n['T'] in range(1, 29)
    complete = 1+int(e < theta)+sum(n.values())
    positive = set()
    for i, z in product(range((c-1)//b+1), range(1, 80)):
        if c-b*i-a*max(0, z+r-254) > 0:
            positive.add((i, z))
    assert positive == set(product(range((c-1)//b+1), range(1, 255-r)))
    assert (complete, len(positive)) == \
        [(29, 553), (34, 546), (24, 385), (9, 152)][r-175]
    print(r, 'individual returns, positive starts', complete, len(positive))
    return c, e, n['T'], bool(n['B'])


def certificate(r, a, b, theta, terminal):
    c, e, count, allow_bend = individual(r, a, b, theta, terminal)
    assert e > 0
    # State just before evaluating the current turn and its following leg.
    # p = min(previous score, 7), or -1 when there is no previous turn.
    # prior means the previous turn itself has a predecessor and is full.
    # tower means the previous two were T_0, T_3 with no G in either leg.
    # short enforces score below six, when required by descent.
    initial = [(-1, False, False, False, j) for j in range(count)]

    def edges(state):
        p, prior, tower, short, j = state
        # At score >=13 all tests are unchanged by still more G's,
        # and the fee decreases. A split G at r=175 cannot be in a leg.
        for g in range(1+(max(0, 13-2*j) if e < theta else 0)):
            y = 2*j+g
            if short and y >= 6:
                continue
            gain = c-b*j-e*g
            yield 'cut', gain
            if allow_bend and (p < 0 or y >= 6):
                yield 'B', gain
            if p >= 0 and (y < 6 or (y == 6 and p)):
                continue
            cap = count
            if p >= 6 and y <= 10:
                cap = min(cap, 1)
            if p >= 7 and y <= 12:
                cap = min(cap, 2)
            if tower and j == 6 and g == 0:
                cap = min(cap, 2)
            descent = r == 178 and prior and p >= 6 and j == 0 and 7 <= y <= 11
            if descent:
                cap = min(cap, 2)
            if cap == count:
                yield 'tail', gain
            for k in range(min(count, cap+1)):
                yield (min(y, 7), p >= 0, p == 0 and j == 3 and g == 0,
                       descent, k), gain

    values = {state: 0 for state in initial}
    pending = deque(initial)
    peaks = {'cut': 0, 'tail': 0, 'B': 0}
    while pending:
        i = pending.popleft()
        for j, gain in edges(i):
            q = values[i]+gain
            if isinstance(j, str):
                peaks[j] = max(peaks[j], q)
            elif j not in values or values[j] < q:
                values[j] = q
                pending.append(j)
                assert q <= theta
    for i in values:
        for j, gain in edges(i):
            label = peaks[j] if isinstance(j, str) else values[j]
            assert label >= values[i]+gain
    assert peaks['cut'] <= theta and peaks['tail'] <= terminal
    if allow_bend:
        assert peaks['B'] <= 9*b-a*(r-177)
    print(r, 'states, cut/B/tail caps', len(values), peaks['cut'], peaks['B'], peaks['tail'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    for case in CASES:
        certificate(*case)
    print('PASS')
