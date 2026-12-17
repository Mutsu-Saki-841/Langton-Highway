"""Aligned four-column first crossings. Standard library, shared integer table.

Only the slopes and potentials are imported. The crossing search uses tuples
of immutable sets of offsets and a work stack. The reference priority-queue
enumerator is not used here.
"""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "feedback"))
from ribbon import ROWS
from ribbon_three import TABLE, inspect


def check(s, direction):
    n, outside, drift, phi, flow = TABLE[s]
    c = int(direction > 0)
    p0 = int(s < 0)
    assert n % 6 == 0
    limit = n*5//6

    def potential(p, ink):
        value = 0
        for j in range(-3, 9, 2):
            i = int(j in ink)+2*int(j+1 in ink)
            value += phi[p][(j+3)//2][i]
        return value

    def height(p, i, h):
        return flow[4*c+2*p+int(h<0)][min(12, max(0, i+6))]

    def advance(p, i, h, ink):
        # Offset j = y - s*x.  Horizontal input, one vertical and one horizontal step.
        j = 2*i-p0
        side = 1 if j in ink else -1
        dy = side*h
        other = 1 if j+dy in ink else -1
        dx = -other*dy
        ink2 = ink ^ {j, j+dy}
        i2 = i+(dy-s*dx)//2
        assert 2*i2-p0 == j+dy-s*dx
        slack = F(7*n, 2)*int(dx>0) - n*dx*(3 if c else -1)
        slack += drift[c]*(i2-i)+height(p,i,h)-height(1-p,i2,dx)
        slack += potential(p,ink)-potential(p,ink2)
        for off, b, q in ((j,side,0), (j+dy,other,1)):
            if off not in ROWS[s][0][p]:
                slack += b*outside[q]
        assert slack >= 0 and slack.denominator == 1
        return slack.numerator, i2, dx, ink2

    # Outside the height interval, the first pair alone pays the full threshold.
    for i in (-8, 8):
        assert advance(p0,i,direction,frozenset())[0] >= limit

    columns = tuple(frozenset(ROWS[s][0][p0 ^ (x % 2)]) for x in range(4))
    stack = [(columns,-1,0,direction,0)]
    prices = {}
    max_depth = -1
    while stack:
        board, x, i, h, price = stack.pop()
        if price >= prices.get((board,x,i,h), limit):
            continue
        prices[board,x,i,h] = price
        max_depth = max(max_depth, x)
        if x < 0:
            for level in range(-7,8):
                stack.append((board,0,level,direction,price))
            continue
        assert 0 <= x < 4 and abs(i) <= 7
        p = p0 ^ (x % 2)
        a, i2, dx, ink2 = advance(p,i,h,board[x])
        if price+a >= limit:
            continue
        assert all(abs(y) <= 12 for y in ink2)
        changed = board[:x]+(ink2,)+board[x+1:]
        nxt = x+dx*direction
        assert nxt < 4, ("cheap crossing",s,direction,price+a)
        if nxt < 0:
            stack.append((changed,-1,0,direction,price+a))
        else:
            stack.append((changed,nxt,i2,dx,price+a))
    print("slope",s,"direction",direction,"parity",p0,
          "states", len(prices), "deepest", max_depth, "lower", limit, "/", n)


def coefficients():
    assert F(1,3)-F(8,25) >= F(5,24*25)
    beta = (48*F(7,2)+5*F(8,3))/53
    assert beta == F(544,159)
    assert 4 / beta == F(159,136)
    for k in (100,101):
        a = 4*k-2
        t = F(3*a,13)
        assert (7*t-a)/8 == t/3
        r = (t-52)/(t/3+4)
        assert r == {100:F(259,225),101:F(265,227)}[k]
        assert r < 4/beta < F(54,40)
        print("budget",k,"break",t,"r",r,"bound",1/(54+r))
    print("ribbon",beta,"max r",4/beta,"conditional bound",1/(54+4/beta))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Assertions must be enabled.")
    for s in (1,-1):
        inspect(s)
        for direction in (-1,1):
            check(s,direction)
    coefficients()
