"""Finite potential check for 21 X/(r-174) - K <= 23 at r=175,176."""
from collections import deque
from neighbor import R, T
from direct import concrete


FREE = 11  # all indices >= 11 represented by 11
LOW = -1   # the score, including a virtual G if present, is <= 6


def block(minimum):
    # A state records (previous score, position count, pending restriction,
    # two-turn exception, previous right leg pure R). Scores >=21 are equal
    # for the future tests. n is the number of preceding turns capped at two.
    origin = (-1, 0, FREE, 0, False)

    def edges(node):
        p, n, bound, exception, pure = node
        for j in range((3 if bound == LOW else bound)+1):
            for g in range(22):  # replace g >= 21 by 21
                y = 2*j+g
                if bound == LOW and y > 6:
                    continue
                cost = 11-j-6*g
                yield 'general', cost
                need = 6+int(p > 0)
                if (not n or y+1 >= need) and (bound != LOW or y+1 <= 6):
                    yield 'GT', cost
                if not n or y >= need:
                    yield 'BC', cost
                    # If marked, B_0 or B_1 must be followed by a G
                    # before the next turn of a nonempty segment.
                    full = n == 2 or minimum > 0
                    if not (full and p >= 6 and j == 4 and g == 0):
                        yield 'unmarked', cost
                if y < (need if n else minimum):
                    continue
                limit = FREE
                if n == 2 or (n == 1 and minimum >= 6):
                    assert p >= 6 and y >= 7
                    if y <= 12:
                        limit = LOW
                    elif (7 <= j <= 10 and g == 0
                          and (p >= y-5 or (j == 10 and exception))):
                        limit = j-4
                if limit == FREE:
                    yield 'tail', cost
                flag = pure and ((j == 7 and g == 0) or
                                 (p == 20 and j == 6 and g == 1))
                yield (min(y, 21), min(2, n+1), limit, flag, g == 0), cost

    labels = {origin: 0}
    best = dict(tail=0, general=0, BC=0, unmarked=0, GT=0)
    queue = deque([origin])
    while queue:
        i = queue.popleft()
        for j, fee in edges(i):
            value = labels[i]+fee
            if isinstance(j, str):
                best[j] = max(best[j], value)
            elif j not in labels or labels[j] < value:
                assert value <= 44
                labels[j] = value
                queue.append(j)
    for i in labels:
        for j, fee in edges(i):
            assert labels[i]+fee <= (best[j] if isinstance(j, str) else labels[j])
    print('Minimum, states, bounds', minimum, len(labels), best)
    return best


def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    # Double the cut fees to keep all classification checks integral.
    for tag, twice_fee, last in [('T', 22, 54), ('B', -39, 24),
                                 ('C', -58, 14), ('GT', -53, 17)]:
        assert twice_fee-2*last > -88 >= twice_fee-2*(last+1)
    for debt, minimum in [(0, 0), (12, 7), (9, 6), (4, 5)]:
        bounds = block(minimum)
        for tag, limit in dict(tail=23, general=44, BC=33, unmarked=31, GT=35).items():
            assert debt+bounds[tag] <= limit
    # Unmarked B_0,B_1 or arbitrary B_2,...,B_13 lead to debt <=12.
    assert 2*31-39 <= 2*12 and 2*33-39-2*2 <= 2*12
    assert 2*33-39-2*14 <= 0
    # A marked B_0,B_1 offers debt <=14. An empty next segment either
    # ends the word below 23 or pays a cut of at least 19.5. Otherwise
    # it has to pay for a G before its first turn.
    assert 2*33-39 <= 2*14 and 14 < 19 and 14-6 <= 12
    assert 33-29 <= 4 and 33-29-4 <= 0
    # GT_0 with a leading G in the next segment can use the C row.
    assert 2*35-53 <= 2*9 and 9-6 <= 4
    assert 2*35-53-2 <= 2*12 and 2*35-53-2*9 <= 0
    prefix = T(0)+T(3)+R*2+T(7)
    for word, target in [(prefix, (181, 40, 1123, 1126, 1129, 1132)),
                         (prefix+R*4+T(11), (275, 61, 1712, 1716, 1720, 1724))]:
        row = concrete(word)
        print('Witness mass, K, N175..178', *row)
        assert row == target
        for d in (1, 2):
            assert 21*(row[1+d]-28*row[1]) == d*(row[1]+23)
    for lo, hi, start, offset, count, first_mass in [
            (10, 22, '', 10, 1, 53),
            (23, 39, T(0)+R*3, 20, 2, 107),
            (40, 60, T(0)+T(3)+R*2, 33, 3, 181),
            (61, 81, prefix+R*4, 50, 4, 275)]:
        for k in range(lo, hi+1):
            mass, actual, n, m, _, _ = concrete(start+T(k-offset))
            assert (actual, mass) == (k, first_mass+5*(k-lo))
            assert (n-28*k, m-28*k) == (count, 2*count)
        print('Witness range, excesses', lo, hi, count, 2*count)
    print('PASS')


if __name__ == '__main__':
    main()
