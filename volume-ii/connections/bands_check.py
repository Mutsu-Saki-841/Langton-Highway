"""Separate tests for multiscale first-summit charging in high_bands.md."""
from itertools import product
from random import Random


def require(test, why):
    if not test:
        raise ArithmeticError(why)


def costs(u, radii):
    """Closed integer walks, with the common endpoint outside every band."""
    require(u[0] == u[-1] and all(abs(x-y)==1 for x,y in zip(u,u[1:])),
            "not a closed nearest-neighbour walk")
    cost = {}
    seen = {}
    count = 0
    for R in radii:
        for x in range(min(u)+4*R, max(u)-4*R+1):
            if abs(x-u[0]) <= 4*R:
                continue
            inside = [i for i, y in enumerate(u) if abs(y-x)<=4*R]
            s = 0
            while s < len(inside):
                a = b = inside[s]
                s += 1
                while s < len(inside) and inside[s]==b+1:
                    b += 1
                    s += 1
                if u[a]!=u[b] or min(abs(y-x) for y in u[a:b+1])>R:
                    continue
                sign = 1 if u[a]<x else -1
                t = max(range(a,b+1), key=lambda i:sign*u[i])
                z = sign*u[t]
                seen.setdefault((t,R,sign),set()).add(x)
                count += 1
                if len(seen[t,R,sign]) > 1:
                    continue
                for height in range(z-2*R,z-R):
                    i = max(i for i in range(a,t)
                            if sign*u[i]==height and u[i+1]-u[i]==sign)
                    j = next(j for j in range(i+1,b+2) if sign*u[j]==height)
                    found = max(range(i+1,j), key=lambda k:sign*u[k])
                    require(found==t, "summit not recovered")
                    require(i not in cost, "charge repeated")
                    cost[i] = (t,R,sign)
    require(all(len(xs)<=5*R+1 for (t,R,sign),xs in seen.items()),
            "too many centres for one summit")
    require(sum(R for t,R,sign in seen)==len(cost), "duration count")
    require(count <= 6*len(cost), "total charge")
    return count, len(cost)


def walk(points):
    u = [points[0]]
    for x in points[1:]:
        y = u[-1]
        d = 1 if x>y else -1
        u.extend(range(y+d,x+d,d))
    return u


def main():
    rng = Random(841)
    paths = [walk((0,80,a,b,a,c,80,0))
             for a,b,c in product((1,15,34,62,79), repeat=3)]
    paths.extend(walk([0]+[rng.randrange(-65,66) for _ in range(12)]+[0])
                 for _ in range(60))
    pairs = charges = 0
    for points in paths:
        for sign in (-1,1):
            a,b = costs([sign*x for x in points], (1,2,4,8,16))
            pairs += a
            charges += b
    print("synthetic walks",2*len(paths),"shallow returns",pairs,
          "distinct charged steps",charges)
    for d in range(1, 200000):
        require(sum(R<=d*d and d<=R*R
                    for R in (4,16,256,65536,2**32,2**64))<=3,
                "three-scale test")
    print("first-summit recovery, no double charge, three-scale tests OK")


if __name__ == "__main__":
    main()
