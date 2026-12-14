"""Finite checks for FIELD.md. Python standard library only."""

from collections import Counter
from fractions import Fraction
from itertools import product

# Bits are products g, not colours (1 for positive, 0 for negative).
PORTS = [
    (-1, "111110100101110001111"),
    ( 2, "11000"),
    (-3, "11101000101101000"),
    (-1, "111111000111010010111"),
    ( 2, "1111110001111"),
    ( 1, "1111000010111"),
    ( 3, "11101001011100011"),
    ( 1, "1111101000011"),
    (-4, "111100011"),
]


def require(ok, *details):
    if not ok:
        raise ArithmeticError(details)


def signed(points):
    """First and last points specify the two endpoint edges, with no reads."""
    board = {}
    total = Counter()
    for i in range(1, len(points)-1):
        p = x,y = points[i]
        dx,dy = x-points[i-1][0],y-points[i-1][1]
        u,v = points[i+1][0]-x,points[i+1][1]-y
        require(abs(dx)+abs(dy) == abs(u)+abs(v) == 1 and dx*u+dy*v == 0, i,p)
        white = dx*v-dy*u < 0
        require(board.get(p,white) == white, i,p,points[:i])
        board[p] = not white
        total[p] += (dx+dy)*(u+v)
    require(all(abs(c) <= 1 for c in total.values()))
    return total


def port(word):
    points = []
    x = y = 0
    vx,vy = 1,0
    for bit in word:
        require(0 <= x < 5 and 0 <= y < 4)
        points.append((x,y))
        g = 1 if bit == "1" else -1
        vx,vy = g*vy,g*vx
        x,y = x+vx,y+vy
    require((x,y,vx,vy) == (2,-1,0,-1))
    return points


def check_identity():
    require(sum(c for c,w in PORTS) == 0)
    require(sum(abs(c) for c,w in PORTS) == 18)
    delta = Counter()
    for c,w in PORTS:
        visits = signed([(-1,0)] + port(w) + [(2,-1)])
        for p,v in visits.items():
            delta[p] += c*v
    require({k:v for k,v in delta.items() if v} == {(1,0):4})
    print("Port paths", len(PORTS), "nonzero sum", [(k,v) for k,v in delta.items() if v])


LINK = [(2,-1),(3,-1),(3,-2),(4,-2),(4,-1),(5,-1),(5,0)]


def snake(cols, pairs, choose):
    width = 6*cols
    points = [(-1,2)]
    for r in range(2*pairs):
        y = 2+7*r
        east = r%2 == 0
        for j in range(cols):
            path = port(PORTS[choose(j,r)][1]) + LINK
            for a,b in path:
                x = 6*j+a
                points.append((x if east else width-1-x, y+b))
        if r+1 < 2*pairs:
            for k in range(7):
                x = width + k%2 if east else -1-k%2
                points.extend([(x,y+k), (x,y+k+1)])
    points.extend([(-1,y),(-1,y-1),(-2,y-1),(-2,y-2)])
    for k in range(y-4):
        x = -3-k%2
        points.extend([(x,y-2-k),(x,y-3-k)])
    require(points[-1][1] == 2)
    return points


def check_snakes():
    # One complete period gives the coefficient sum at any site covered
    # by every translation of the rectangular array of tiles.
    pattern, target = Counter(), Counter()
    for i,(c,w) in enumerate(PORTS):
        visits = signed([(-1,0)] + port(w) + LINK + [(6,0)])
        for (x,y),v in visits.items():
            pattern[x,y+2] += abs(c)*v
            pattern[5-x,y+9] -= abs(c)*v
    target[1,2] = target[4,9] = 1
    for x in range(6):
        for y in range(14):
            shifted = [((x-i)%6,(y-j)%14) for i in range(6) for j in range(14)]
            require(sum(pattern[t] for t in shifted) == 0)
            require(sum(target[t] for t in shifted) == 2)
    count = 0
    for cols,pairs in [(1,1),(2,1),(3,2),(7,3),(19,5)]:
        for i in range(len(PORTS)):
            for var in (False,True):
                p = snake(cols,pairs,lambda x,y:(i+2*x+3*y)%9 if var else i)
                signed(p)
                require(all(-4 <= x <= 6*cols+1 and 0 <= y < 14*pairs for x,y in p[1:]))
                count += 1
    print("Snakes", count, "periodic coefficient sum", sum(pattern.values()),
          "targets per period", sum(target.values()))


def plateau(k):
    return [(i,-i-j) for i in range(k) for j in (0,1)] + [(k,-k)]


def two_arms(path, count):
    k,y0 = path[-1]
    require(path[0] == (0,0) and k > 0 and y0 <= 0)
    left = [(-i-1,-i-j) for i in range(count) for j in (0,1)]
    right = [(k-i-j,y0-i-1) for i in range(count) for j in (0,1)]
    return left,right


def vertical(points, direction, flip_x):
    # The preceding move has been horizontal. Take at least one vertical
    # step, and stop at height zero if travelling towards it.
    x,y = points[-1]
    for j in range(max(1,-direction*y)):
        if j:
            x += flip_x if j%2 else -flip_x
            points.append((x,y))
        y += direction
        points.append((x,y))


def complete(path, X, Y, K):
    count = max(K,min(X,Y))
    left,right = two_arms(path,count)
    left = [(x+X,y+Y) for x,y in left]
    right = [(x+X,y+Y) for x,y in right]
    u,v = left[-1]
    require((u,v) == (X-count,Y-count))
    if v > 0:
        require(u == 0)
        left.append((-1,v))
        vertical(left,-1,-1)
        # One downward step is enough if the endpoint is already low.
        x,y = right[-1]
        if y > 0:
            right.append((x,y-1))
            for j in range(1,y):
                x += 1 if j%2 else -1
                right.extend([(x,y-j),(x,y-j-1)])
        else:
            right.append((x,y-1))
    elif u < 6:
        require(v == 0)
        left.append((u-1,v))
        x,y = right[-1]
        right.append((x,y-1))
    else:
        for j in range(u-4):
            if j:
                left.append((u-j,v+j%2))
            left.append((u-j-1,v+j%2))
        if left[-1][1] < 0:
            vertical(left,1,-1)
        x0,y0 = right[-1]
        for j in range(x0+4):
            right.extend([(x0-j,y0-1-j%2),(x0-j-1,y0-1-j%2)])
        vertical(right,1,-1)
    body = [(x+X,y+Y) for x,y in path]
    points = left[::-1] + body + right
    # At the initial read the previous point only supplies a heading.
    return points

def check_completions():
    count = 0
    cases = [port(w) for c,w in PORTS] + [plateau(k) for k in range(1,18)]
    for body in cases:
        for K in (1,2,7,19):
            l,r = two_arms(body,K)
            model = signed([(-K-1,-K)] + l[::-1] + body + r + [(r[-1][0],r[-1][1]-1)])
            for X in (K+6,K+17):
                for Y in range(-X//3,2*X+1):
                    points = complete(body,X,Y,K)
                    field = signed(points)
                    require(max(map(abs,points[1]+points[-1])) <= 7+len(body))
                    for (x,y),v in model.items():
                        require(field[X+x,Y+y] == v, K,X,Y,x,y)
                    count += 1
    print("Completed paths through the central region", count)


def check_symbols():
    count = 0
    for a,b in product([Fraction(1),Fraction(5,4),Fraction(3,2),Fraction(9,4)], repeat=2):
        if a*b == 1:
            continue
        for k in range(1,12):
            path = plateau(k)
            l,r = two_arms(path,7)
            field = signed([(-8,-7)] + l[::-1] + path + r + [(k-7,-k-8)])
            direct = sum(c*a**x*b**y for (x,y),c in field.items())
            tail = ((b+1)+(a+1)*(a/b)**k)/(a*b-1)
            symbol = tail - sum((a/b)**i for i in range(k+1)) - sum((a/b)**i/b for i in range(k))
            require(direct+tail*(a*b)**-7 == symbol)
            if k == 1:
                require(symbol == (4-(a-1)*(b-1)*(a+b+3))/(b*(a*b-1)))
            count += 1
    print("Rational checks of the limiting symbols", count)


if __name__ == "__main__":
    check_identity()
    check_snakes()
    check_completions()
    check_symbols()
    print("PASS")
