"""Finite charge certificate for the 177-bit supporting line."""
from collections import deque


def block(minimum):
    # State before a turn. n = min(number of previous turns, 2),
    # p = 0 if the previous score was zero, 1 otherwise. If short,
    # the previous positive turn requires the present score to be <7.
    origin = (0, 0, False)

    def edges(node):
        n, p, short = node
        for y in range(7 if short else 14):
            gain = 13-y
            yield 'general', gain
            if not n or y >= 6:
                yield 'GT', gain
            if not n or y >= 6+p:
                yield 'BC', gain
            if y < (6+p if n else minimum):
                continue
            # At an ordinary continuation or infinite tail, the turn
            # must meet its lower bound. A positive turn at position
            # >=3 cannot have an infinite right leg.
            force = n == 2 and y < 13
            if not force:
                yield 'tail', gain
            yield (min(2, n+1), int(y > 0), force), gain

    h = {origin: 0}
    best = dict(tail=0, general=0, BC=0, GT=0)
    queue = deque([origin])
    while queue:
        i = queue.popleft()
        for j, f in edges(i):
            v = h[i]+f
            if isinstance(j, str):
                best[j] = max(best[j], v)
            elif j not in h or h[j] < v:
                assert v <= 39
                h[j] = v
                queue.append(j)
    for i in h:
        for j, f in edges(i):
            assert h[i]+f <= (best[j] if isinstance(j, str) else h[j])
    return best


def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    # For q <= -4, the charge is <= 11*q <= -44. All other families
    # come from the individual classification of ../baseline.
    for name, f, last in [('T', 13, 25), ('B', -18, 10),
                          ('C', -27, 5), ('GT', -32, 3)]:
        assert f-2*last > -39 >= f-2*(last+1)
    positive = [(i, s) for i in range(8) for s in range(1, 80)
                if 13-2*i-11*max(0, s-77) > 0]
    assert len(positive) == 540 and max(s for i, s in positive) == 78
    for debt, minimum in [(0, 0), (8, 7), (1, 6)]:
        bounds = block(minimum)
        print('Incoming allowance', debt, bounds)
        assert bounds['tail']+debt <= 20
        assert bounds['general']+debt <= 39
        assert bounds['BC']+debt <= 26
        assert bounds['GT']+debt <= 33
        # Maximal unpaid amounts just after the named cut.
        assert bounds['BC']+debt-18 <= 8   # B_0 through B_3
        assert bounds['BC']+debt-26 <= 0   # B_4 and higher, or C
        assert bounds['GT']+debt-32 <= 1   # GT_0
        assert bounds['GT']+debt-34 <= 0   # GT_1 and higher
    print('PASS')


if __name__ == '__main__':
    main()
