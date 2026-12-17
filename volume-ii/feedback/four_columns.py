"""No four-column first crossing on a standard ribbon can have slack < 1/2.

The flow table is shared with ribbon_three.py.  The search itself uses the
actual colors of four columns, not a sequence of independently chosen pairs.
Only Python's standard library is required.  Run with python -B four_columns.py.
"""
from fractions import Fraction as F
from heapq import heappop, heappush

from ribbon import ROWS, require
from ribbon_three import TABLE, inspect

SHIFT = 24


def bit(y):
    require(-21 <= y <= 21)
    return 1 << (y + SHIFT)


def pair(s, c, p, i, h, old):
    """Return integer slack, the updated column, outgoing layer and heading."""
    n, ink_cost, drift, potential, flow = TABLE[s]
    ink = ROWS[s][0][p]

    def price(parity, layer, dx):
        idx = 6 + min(6, max(-6, layer))
        return flow[4*c + 2*parity + int(dx < 0)][idx]

    def value(mask):
        return sum(row[(mask >> (SHIFT - 3 + 2*z)) & 3]
                   for z, row in enumerate(potential[p]))

    j = 2*i - int(s == -1)
    b = 1 if old & bit(j) else -1
    e = h*b
    a = 1 if old & bit(j+e) else -1
    t = -e*a
    new = old ^ bit(j) ^ bit(j+e)
    nxt = i + (e-s*t)//2
    cost = (7*n//2)*int(t == 1) + price(p, i, h) - price(1-p, nxt, t)
    cost += drift[c]*(nxt-i)
    cost += ink_cost[0]*b*int(j not in ink)
    cost += ink_cost[1]*a*int(j+e not in ink)
    cost += value(old)-value(new)
    cost -= n*(-t if c == 0 else 3*t)
    require(cost >= 0, s, c, p, i, h, old, cost)
    return cost, new, nxt, t


def first_crossing(s, c, first):
    """Take four previously untouched post-highway columns in order.

    A departure through the entrance side can be followed by arbitrary
    re-entry there, at zero cost.  Reaching the far side must cost >= n/2.
    """
    direction = -1 if c == 0 else 1
    n = TABLE[s][0]
    target = n//2
    require(2*target == n)
    columns = tuple(sum(bit(y) for y in ROWS[s][0][first ^ (x & 1)])
                    for x in range(4))
    core = sum(bit(y) for y in range(-12, 13))
    # At |i| >= 8 both reads are outside [-12,12]. All height terms
    # are saturated, including the possible one-layer displacement.
    for outer in (-8, 8):
        require(pair(s, c, first, outer, direction, 0)[0] >= target)

    dist = {}
    queue = []

    def relax(state, price):
        if price < dist.get(state, target):
            dist[state] = price
            heappush(queue, (price, state))

    relax((columns, -1, 0, direction), 0)
    seen = entries = active = 0
    while queue:
        paid, state = heappop(queue)
        if paid != dist[state]:
            continue
        seen += 1
        paint, x, i, h = state
        require(all((col & ~core) == 0 for col in paint))
        if x == -1:
            entries += 1
            for layer in range(-7, 8):
                relax((paint, 0, layer, direction), paid)
            continue
        step, col, j, t = pair(s, c, first ^ (x & 1), i, h, paint[x])
        price = paid+step
        if price >= target:
            continue
        active += 1
        require(abs(i) <= 5, s, c, first, "outer departure", state)
        new = paint[:x]+(col,)+paint[x+1:]
        nx = x + direction*t
        require(nx != 4, s, c, first, "cheap crossing", state)
        if nx == -1:
            relax((new, nx, 0, direction), price)
        else:
            require(0 <= nx < 4 and abs(j) <= 7)
            relax((new, nx, j, t), price)
    require(seen == len(dist))
    print("slope", s, "class", c, "parity", first, "states", seen,
          "entrance states", entries, "cheap pairs", active, "crossings", 0)


def algebra():
    for s in (1, -1):
        for ink in ROWS[s][0]:
            # For s=+1 charge the horizontal-entry cells, for s=-1
            # the vertical-entry cells. Both have even offsets.
            require(sum(y % 2 == 0 for y in ink) == 2)
    require(F(1, 3)-F(8, 25) >= F(1, 25)/8)
    require(F(2, 3)*F(12, 25) == F(8, 25))
    beta = (16*F(7, 2)+F(8, 3))/17
    require(beta == F(176, 51))
    require(4/beta == F(51, 44))
    crossing = F(1194, 13)
    require((7*crossing-398)/8 == crossing/3)
    gain = (crossing-52)/(crossing/3+4)
    require(gain == F(259, 225) < 4/beta < F(54, 40))
    require(1/(54+gain) == F(225, 12409))
    require(1/(54+4/beta) == F(44, 2427))
    require((gain-F(8, 7))*(crossing/3+4) == F(2, 7))
    print("coefficients", beta, gain, F(225, 12409), F(44, 2427))


if __name__ == "__main__":
    for slope in (1, -1):
        inspect(slope)
        for category in (0, 1):
            for parity in (0, 1):
                first_crossing(slope, category, parity)
    algebra()

