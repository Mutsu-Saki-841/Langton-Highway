"""Direct finite check of TWO-ROWS.md using previously unseen cell colours."""
from collections import Counter
from sys import argv


def step(x, y, dx, dy, b):
    u, v = (-dy, dx) if b else (dy, -dx)
    return (x+u, y+v, u, v)


def verify(initial, final, steps):
    word = ''.join('+' if dx == 1 else '-' for dx, _ in steps if dx)
    m = abs(sum(dx for dx, _ in steps))
    a = min(0, sum(dx for dx, _ in steps))
    plus = word[0] == '+'
    s, r = ('+', '-') if plus else ('-', '+')
    assert m > 0 and m % 2 == 1
    assert word in (s*m, s*m+r*m+s*m)
    triple = len(word) == 3*m
    assert len(steps) == 2*len(word)
    assert {x for x, y in initial} == set(range(a, a+m+1))
    for j in range(m+1):
        for y in (-1, 0):
            key = (a+j, y)
            # Bottom-row V at x=0; V has x+y odd on this board.
            if y == 0 and not triple and j in (0, m):
                assert key not in initial
                continue
            assert key in initial
            if 0 < j < m:
                assert initial[key] == ((y == -1) == plus)
            elif y == -1:
                assert initial[key] == (not plus if j == (0 if plus else m)
                                         or not triple else plus)
            else:
                assert initial[key] == plus
    # Assign zero to unvisited endpoints in the top row.
    for y in (-1, 0):
        left = [initial.get((x,y),0) ^ int((x+y) % 2 == 0) for x in range(a, a+m+1)]
        right = [final.get((x,y),0) ^ int((x+y) % 2 == 0) for x in range(a, a+m+1)]
        main = (y == 0) == triple
        if main:
            assert left == [0] + [0,1]*(m//2) + [1]
        elif triple:
            assert left[0] == left[-1] == (not plus)
        assert left[1:-1] == [0,1]*(m//2)
        counts = []
        for j in range(1, m, 2):
            assert left[j:j+2] == [0,1]
            left[j:j+2] = [1,0]
        if main:
            for j in range(0, m, 2):
                assert left[j:j+2] == [0,1]
                left[j:j+2] = [1,0]
            for j in range(1,m,2):
                assert left[j:j+2] == [0,1]
                left[j:j+2] = [1,0]
        assert left == right
        for j in range(m):
            counts.append(j % 2 + int(main))
        if main:
            for d in range(2,m,2):
                bits = [0] + [0,1]*(m//2) + [1]
                assert counts[d-1] > d//2-sum(bits[:d]) == 1
                assert counts[m-d] > sum(bits[-d:])-d//2 == 1
    return (m, s, triple)


def enumerate_inputs(limit):
    checked = Counter()
    def explore(initial, board, position, trace):
        x,y,dx,dy = position
        if y < -1:
            assert y == -2 and dy == -1
            checked[verify(initial, board, trace)] += 1
            return
        if y > 0 or len(trace) >= limit:
            return
        for b in ((board[x,y],) if (x,y) in board else (0,1)):
            init, end = initial.copy(), board.copy()
            init.setdefault((x,y),b)
            end[x,y] = b ^ 1
            new = step(x,y,dx,dy,b)
            explore(init,end,new,trace+[new[2:]])
    explore({}, {}, (0,-1,0,1), [])
    expected = {(m, s, t) for t in (False,True) for s in '+-'
                for m in range(1,limit//(6 if t else 2)+1,2)}
    assert set(checked) == expected and set(checked.values()) == {1}
    print(f"limit={limit}, completed profiles={sum(checked.values())}, all checks passed")


def third():
    cells = {(1,-2),(-1,0),(-2,-1),(-1,-2)}
    before = set(cells)
    trace = []
    x,y,dx,dy = 0,-2,0,1
    for _ in range(30):
        assert -2 <= y <= 0
        old = x,y
        x,y,dx,dy = step(x,y,dx,dy,old in cells)
        cells.symmetric_difference_update({old})
        if dx and old[1] == -2:
            trace.append(dx)
    assert (x,y,dx,dy) == (-3,-3,0,-1)
    assert trace == [1,-1]*3
    diff = sum((-1)**i * (int((i,-2) in cells)-int((i,-2) in before))
               for i,j in cells | before if j == -2)
    assert diff != 0
    print("three-row example, occupancy change in the lowest row", diff)


if __name__ == '__main__':
    enumerate_inputs(int(argv[1]) if argv[1:] else 200)
    third()
