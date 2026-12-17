"""Small all-white cap closures for shadow_cap.md.

The table is always the 5-by-5 window centred at the chosen point.
Bits are fixed row-major cells, not compact indices into admissible cells.
Every allowed entrance into that window is tried after every legal return.
"""
from collections import Counter
from hashlib import sha256
from itertools import product

from replay import W


def require(condition, msg):
    if not condition:
        raise ArithmeticError(msg)


def allowed(case, x, y):
    if (x,y)==(-2,-2):
        return False
    if case == "X":
        return x < 0 or (x == 0 and y <= 0) or x+y < 0
    if case == "Y":
        return y < 0 or (y == 0 and x <= 0) or x+y < 0
    omit = (-1,1) if case=="NW" else (-3,-1)
    return x+y<=0 and (x,y)!=omit


def closure(case):
    points = {(x,y):1<<((y+2)*5+x+2)
              for x,y in product(range(-2,3),repeat=2)
              if allowed(case,x,y)}
    entries = []
    for x,y in points:
        for dx,dy in (((0,1),(0,-1)) if (x+y)%2 else ((1,0),(-1,0))):
            if (x-dx,y-dy) not in points and allowed(case,x-dx,y-dy):
                entries.append((x,y,dx,dy))
    frontier = [0]
    visited = {0}
    result = Counter()
    for original in frontier:
        for x,y,dx,dy in entries:
            state = original
            local = set()
            at_centre = False
            while (x,y) in points:
                pos = state,x,y,dx,dy
                require(pos not in local,"finite region cycle")
                local.add(pos)
                at_centre |= (x,y)==(0,0)
                flag = points[x,y]
                if state & flag:
                    dx,dy = -dy,dx
                else:
                    dx,dy = dy,-dx
                state ^= flag
                x,y = x+dx,y+dy
            if not allowed(case,x,y):
                result["blocked"]+=1
                continue
            require(not at_centre,"legal entry and exit through centre")
            result["returned"]+=1
            if state not in visited:
                frontier.append(state)
                visited.add(state)
    payload = "".join("%08x\n"%z for z in sorted(visited))
    signature = sha256(payload.encode("ascii")).hexdigest()
    print(case,len(points),len(entries),len(visited),
          result["returned"],result["blocked"],signature)


def check_standard():
    x=y=0
    dx,dy=1,0
    path=[]
    for bit in map(int,W):
        path.append((x,y))
        dx,dy = (dy,-dx) if not bit else (-dy,dx)
        x,y=x+dx,y+dy
    require((x,y,dx,dy)==(2,2,1,0),"W displacement")
    p=len(path)
    def at(t):
        k,i=divmod(t,p)
        x,y=path[i]
        return x+2*k,y+2*k
    counts=[]
    for dx,dy in product((-2,2),repeat=2):
        supported={at(t) for t in range(-6*p,7*p)}
        losses=[]
        for i in range(p):
            x,y=at(i)
            if W[i]=='0' and all(at(t)!=(x,y) for t in range(i+1,i+6*p)):
                losses.append((x-dx,y-dy) in supported)
        require(len(losses)==12 and any(losses),"one-copy conflict in W")
        counts.append((dx,dy,sum(losses)))
    print("W, one-step shifted intersections (vx,vy,losses out of 12):",counts)


if __name__ == "__main__":
    print("case cells entrances boards returned blocked SHA256(sorted boards)")
    for case in ("X","Y","NW","SW"):
        closure(case)
    check_standard()
