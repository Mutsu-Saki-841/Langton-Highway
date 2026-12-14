from itertools import product
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
step = [(0, 1), (1, 0), (0, -1), (-1, 0)]

def physical(word):
    x = y = d = 0
    last = {}
    for bit in word:
        if last.get((x, y)) == bit:
            return False
        last[x, y] = bit
        d = (d + 1 - 2 * int(bit)) % 4
        dx, dy = step[d]
        x, y = x + dx, y + dy
    return True

for r in range(1, 11):
    F = {(W + W)[i:i+r] for i in range(104)}
    P = {''.join(w) for w in product('01', repeat=r)
         if physical(w)}
    assert F <= P
    if r <= 4:
        assert P == F
    if r == 5:
        assert P - F == {'01010'}
    print(r, len(P), len(F), len(P - F))