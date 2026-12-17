"""First return through a standard wake. Reproduce with python -B opposite.py."""
from ribbon import ROWS, check_ink, require
from fractions import Fraction as F


NE = ROWS[1][0]


def V(d, z):
    require(z % 2 == 1)
    return z in NE[(d - (z-1)//2) % 2]


def H(d, z):
    require(z % 2 == 0)
    return z in NE[(d + 1 - z//2) % 2]


def first(d, z, direction):
    """While no backward jump is paid, a query at the rear edge must be white."""
    q = direction
    seen = {}
    for step in range(1, 13):
        a = seen.get((0, z), V(d, z))
        seen[0, z] = not a
        t = -q if a else q
        j = z-t
        natural = H(d-int(t < 0), j) if t == direction else False
        b = seen.get((t, j), natural)
        seen[t, j] = not b
        if b:
            return (z if t == direction else None), step
        q = -t
        z -= 2*t
    raise AssertionError(('unresolved', d, z, direction))


def direct(d, incoming, direction):
    """Same test using actual (x,y) coordinates, no precomputed row colors."""
    x = d - (incoming-1)//2
    y = x+incoming
    q = direction
    flipped = set()
    for step in range(1, 13):
        require(x+y == 2*d+1)
        point = x, y
        a = (y-x in NE[x % 2]) != (point in flipped)
        flipped.symmetric_difference_update([point])
        t = -q if a else q
        x += t
        point = x, y
        b = (t == direction and y-x in NE[x % 2]) != (point in flipped)
        flipped.symmetric_difference_update([point])
        q = t if b else -t
        y += q
        if x+y != 2*d+1:
            return (y-x if q == direction else None), step
    raise AssertionError(('unresolved', d, incoming, direction))


def main():
    check_ink(1, NE)
    require(sum(H(d,z) for z in range(-4, 10, 2) for d in (0,1)) == 4)
    for direction in (1, -1):
        possible = []
        for d in (0,1):
            accepted = []
            maximum = 0
            for z in range(-11, 12, 2):
                end, steps = first(d, z, direction)
                require(direct(d, z, direction) == (end, steps))
                if abs(z) >= 11:
                    require(end is None and steps == 5)
                if end is not None:
                    accepted.append((z, end))
                maximum = max(maximum, steps)
            possible.append(accepted)
            print('direction', direction, 'row', d, 'max_pairs', maximum,
                  'forward_without_reverse', accepted)
        require({out for _,out in possible[0]}.isdisjoint(
                {entry for entry,_ in possible[1]}))
    require(168**4 < 8*100**4)
    require(F(100,168) < F(60,100))
    require(F(1,5)/F(12,25)+2 == F(29,12))
    require(F(48,29)*28 < 54)
    require(F(1,1)/(54+F(48,29)) == F(29,1614))
    print('both directions, including the exterior, passed')


if __name__ == '__main__':
    main()
