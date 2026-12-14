"""Exact constants for the finite-prefix escape alternative, standard library only."""
from __future__ import annotations
from collections import Counter

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
P = len(W)
STEP = ((0,1),(1,0),(0,-1),(-1,0))


def check(ok):
    if not ok:
        raise ArithmeticError("constant check failed")


def extend(box, p):
    x0, x1, y0, y1 = box
    x, y = p
    return min(x0,x), max(x1,x), min(y0,y), max(y1,y)


def span(box):
    x0, x1, y0, y1 = box
    return x1-x0+y1-y0


def main():
    check(P == 104 and len(set((W*2)[i:i+20] for i in range(P))) == P)
    check(sum(1-2*int(b) for b in W) == 12)
    v = (-2,2)
    x = y = h = 0
    pos = []
    for b in W:
        pos.append((x,y))
        h = (h+1-2*int(b))%4
        dx,dy = STEP[h]
        x += dx
        y += dy
    check((x,y) == v and h == 0)
    X,Y = zip(*pos)
    check((min(X),max(X),min(Y),max(Y)) == (-8,0,-1,4))

    # Build the two-sided standard path by translation. On a site with
    # abscissa x only periods k with -8 <= x+2k <= 0 can visit it.
    def point(j):
        k,r = divmod(j,P)
        a,b = pos[r]
        return a-2*k,b+2*k

    delays = []
    for j,b in enumerate(W):
        prev = [k for k in range(-4*P,j) if point(k) == point(j)]
        if prev:
            check(W[prev[-1]%P] != b)
        if b == "1":
            check(bool(prev))
            delays.append(j-prev[-1])
    check(max(delays) == 116)
    deficit = 0
    for i in range(P):
        z = 0
        for j in range(i,i+P):
            z += 3-26*(1-2*int(W[j%P]))
            deficit = max(deficit,z)
        check(z == 0)
    check(deficit == 237)

    # A_t is the enclosing box of the first L+1 poses. K_t encloses
    # the start and the sites first read black in the first L readings.
    # At a possible first mismatch, add its site iff the predicted bit is 0.
    caps = Counter()
    max_radius = max_east = max_south = 0
    witness = None
    for i in range(P):
        x,y = point(i)
        actual = known = (x,x,y,y)
        seen = set()
        for length in range(7*P):
            p = point(i+length)
            bit = int(W[(i+length)%P])
            actual = extend(actual,p)
            if length < 116:
                max_radius = max(max_radius,abs(p[0]-x),abs(p[1]-y))
            if length < P:
                max_east = max(max_east,p[0]-x)
                max_south = max(max_south,y-p[1])
            if p not in seen:
                if length:
                    required = known if bit else extend(known,p)
                    c = span(actual)-span(required)
                    check(0 <= c <= 7)
                    caps[c] += 1
                    if c == 7 and witness is None:
                        witness = (i,length)
                if bit:
                    check(length < 116)
                    known = extend(known,p)
                seen.add(p)
    check((max_radius,max_east,max_south) == (9,7,5) and witness is not None)
    check([caps[i] for i in range(8)] == [1242,3176,4185,3329,2607,2670,1063,20])
    print("104 distinct 20-letter factors. Displacement (-2,2). Mass gain 12.")
    print("Largest delay to a black read 116. Largest cyclic deficit",deficit)
    print("Short radius",max_radius,"reverse excursions",max_east,max_south)
    print("Fresh mismatch cases by box increment",sorted(caps.items()))
    print("A local increment of seven at phase and length",witness)


if __name__ == "__main__":
    main()

