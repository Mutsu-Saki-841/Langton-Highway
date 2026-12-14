"""Algebraic check independent of the case-by-case charging argument."""
from collections import deque


def check():
    # The phase-16 classification in ../baseline gives q <= -2 off
    # R,G,T_i,B_i,G*T_i. As F <= 44 q these are the only possible families.
    assert 44 < 3*15 and -2*44 <= -78
    assert 44-15*9 <= -78 and 44-15*16 <= -78  # B_i, G*T_i
    assert 26-15*6 > -78 >= 26-15*7
    assert 26-15 > 0 >= 26-30

    def edges(t):
        p, zero_index, prior, final, j = t
        # p is the previous score clipped at 7 (-1 if absent), and prior
        # says the previous turn itself has a predecessor. The final flag
        # means the current turn can only be the last one at a general cut.
        for g in range(max(0, 13-2*j)+1):
            y = 2*j+g
            gain = 26-15*j-2*g
            yield 'cut', gain
            if final:
                continue
            if p >= 0 and (y < 6 or (y == 6 and p != 0)):
                continue
            forbid = False
            if prior and p >= 6:
                if j == 0 and 7 <= y <= 11:
                    forbid = True
                if j == 1 and y == 7:
                    forbid = True
                if j == 0 and y == 12 and (p >= 7 or zero_index):
                    forbid = True
            if not forbid:
                yield 'tail', gain
            for k in range(7):
                yield (min(7, y), j == 0, p >= 0, forbid, k), gain

    height = {(-1, False, False, False, k): 0 for k in range(7)}
    queue = deque(height)
    best = {'cut': 0, 'tail': 0}
    while queue:
        i = queue.popleft()
        for j, value in edges(i):
            v = height[i]+value
            if isinstance(j, str):
                best[j] = max(best[j], v)
            elif j not in height or v > height[j]:
                assert v <= 78
                queue.append(j)
                height[j] = v
    for i in height:
        for j, value in edges(i):
            upper = best[j] if isinstance(j, str) else height[j]
            assert height[i]+value <= upper
    print('States, cut and tail caps', len(height), best)
    assert best == {'cut': 78, 'tail': 40}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    check()
    print('PASS')
