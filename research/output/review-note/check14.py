"""Finite checks for the 14-window bound. Python 3.10+, standard library only."""
from itertools import product

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")


def require(ok):
    if not ok:
        raise ValueError("verification failed")


def factors(n):
    return {(W + W)[i:i+n] for i in range(len(W))}


def physical(word):
    # Translation and quarter-turn symmetry allow a north-facing start at 0.
    colours = {}
    x, y, heading = 0, 0, 0
    for ch in word:
        colour = int(ch)
        if colours.get((x, y), colour) != colour:
            return False
        colours[x, y] = 1 - colour
        heading = (heading + 1 - 2*colour) % 4
        dx, dy = ((0, 1), (1, 0), (0, -1), (-1, 0))[heading]
        x, y = x + dx, y + dy
    return True


def check():
    require(len(W) == len(factors(20)) == 104)
    require(len(factors(19)) == 103)
    # All ways for standard prefix and suffix to form a nonstandard word.
    for n in range(15, 22):
        prev = factors(n-1)
        joined = {a+b[-1] for a in prev for b in prev if a[1:] == b[:-1]}
        missing = joined - factors(n)
        print(n, len(factors(n)), sorted(missing))
        if n < 21:
            require(not missing)
    expect = {"000100001111010000100": 26, "100100001111010000101": 50}
    require(missing == set(expect))
    good = factors(20)
    for centre in sorted(missing):
        require(physical(centre))
        words = {centre}
        for radius in range(1, 51):
            # Every inner 20-window was checked in the previous iteration.
            words = {a+s+b for s in words for a,b in product("01", repeat=2)
                     if a+s[:19] in good and s[-19:]+b in good
                     and physical(a+s+b)}
            if not words:
                break
        print(centre, "first empty radius", radius)
        require(not words and radius == expect[centre])
    print("PASS: every physical 121-word with all 14-windows standard has a standard central 21-word.")


if __name__ == "__main__":
    check()
