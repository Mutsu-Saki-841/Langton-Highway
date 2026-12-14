"""Check the per-token upper charges and tilted identities in MASS.md."""
from fractions import Fraction
from itertools import product
from grammar import trace
from spiral import A, AXIS, B, C, D, W, check


def cost(w):
    board = {}
    mass = 0
    for _, x, y, _, b in trace(w):
        if b is None:
            break
        if (x, y) not in board:
            mass += b
        else:
            check(board[x, y] == b)
        board[x, y] = 1-b
    return mass, len(board)


def added(w, z):
    before = cost(w)
    after = cost(w+z)
    return tuple(y-x for x, y in zip(before, after))


def local():
    pieces = dict(A=A, B=B, C=C, D=D, T="000011011000011000011011", W=W)
    check(AXIS in pieces["T"]*2)
    charges = dict(A=(0, 6), B=(2, 10), C=(5, 14), D=(13, 24), T=(2, 8), W=(0, 22))
    for a, b in product("ABCD", repeat=2):
        if a+b in ("AC", "AD", "DA", "DD"):
            continue
        check(added(pieces[a], pieces[b]) == charges[b])
    for t, span in (("T", 1), ("W", 2)):
        z = pieces[t]
        steps = list(trace(z))
        dy = steps[-1][2]
        check(steps[-1][3] == 0)
        ys = [a[2] for a in steps[:-1]]
        check(max(ys)-min(ys) < (span+1)*abs(dy))
        check(added(z*span, z) == charges[t])
    weighted = [14*m+17*v-11*len(pieces[t]) for t, (m, v) in charges.items()]
    check(weighted == [-63, 0, 0, 84, -100, -770])
    check(added(C*128, D+B*128) == (13+2*128, 24+10*128))
    print("Resource charges A,B,C,D,T,W", weighted)


def arithmetic():
    a, b = Fraction(1031119645691, 10**12), Fraction(1031119645692, 10**12)
    check(a**-18 + a**-28 > 1 > b**-18 + b**-28)
    pm, px = b**-18, a**-18
    def means(p):
        q = 1-p
        length = 18*p+28*q
        return (2*p+5*q)/length, (10*p+14*q)/length
    for p in (pm, px):
        m, v = means(p)
        check(14*m+17*v == 11)
        check(Fraction(14712098, 10**8) < m < Fraction(14712099, 10**8))
        check(Fraction(52590036, 10**8) < v < Fraction(52590037, 10**8))
    print("Typical mass and area densities", *(f"{float(q):.8f}" for q in means(pm)))
    for x, y, width in ((2, 5, 17), (10, 14, 14)):
        check(abs(14*x-9*y) == width)
        # Work with formal coefficients of log(p) and log(q) separately.
        for lp, lq in ((1, 0), (0, 1)):
            t = Fraction(28*lp-18*lq, 28*x-18*y)
            root = (t*x-lp)/18
            check(t*x-18*root == lp and t*y-28*root == lq)
            for p, q in ((1, 0), (0, 1)):
                check(root*(18*p+28*q)-t*(x*p+y*q) == -p*lp-q*lq)
    print("Mass and area congruence widths 17, 14")


if __name__ == "__main__":
    local()
    arithmetic()
    print("PASS")

