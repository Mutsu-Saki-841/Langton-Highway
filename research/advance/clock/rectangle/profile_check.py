"""Checks on the finite identities in PROFILES.md, with no external data."""

from collections import Counter
from math import gcd


def require(ok, *details):
    if not ok:
        raise ArithmeticError(details)


def critical_polynomial(m,n):
    # q^(m+2n) (1-q^(-m-n)) times the lag kernel at q^(-1).
    lag = Counter()
    for d in (0,n-m,n):
        lag[m+2*n-d] += 1
        lag[n-d] -= 1
    for d in (m,2*n-m,m+n,2*n):
        lag[m+2*n-d] -= 1
    actual = Counter()
    for a,u in ((m,1),(0,-1)):
        for b,v in ((n,1),(0,-1)):
            for c,w in ((m,1),(n,1),(0,3)):
                actual[a+b+c] += u*v*w
    actual[0] -= 4
    require(lag == actual, m,n,lag,actual)


def staircase(m,n,count):
    periods = 0
    poses = [(0,0),(0,1)]
    seen = [set(),set()]
    delta = Counter()
    formula = Counter()
    for j in range(count):
        w = j*m % n
        require(sorted(x*m+y*n for x,y in poses) == [w,w+n])
        if w+m >= n:
            periods += 1
            formula.update([w-n,w,w,w+n])
        for t,(x,y) in enumerate(poses):
            sign = 1 if x*m+y*n == w and w+m < n else -1
            for pair in ((x,y),(x,y+sign)):
                require(pair not in seen[t])
                seen[t].add(pair)
                delta[pair[0]*m+pair[1]*n] -= sign
            poses[t] = x+1,y+sign
    require(periods == count*m//n)
    require(delta == formula)


def tails(m,n,pairs):
    # Valley at (0,0) and first peak at (0,1). Record the signed
    # offsets below the first peak at every read of the actual path.
    positions = []
    for j in range(pairs-1,-1,-1):
        positions.extend([(-j-1,-j),(-j-1,1-j)])
    positions.extend([(0,1),(0,0),(1,0)])
    for j in range(pairs):
        positions.extend([(1-j,-j-1),(-j,-j-1)])
    require(len(set(positions)) == 4*pairs+3)
    delta = Counter()
    signs = [1]
    for a,b in zip(positions,positions[1:]):
        signs.append(sum(b)-sum(a))
    signs.append(-1)
    for (x,y),u,v in zip(positions,signs,signs[1:]):
        delta[n-(m*x+n*y)] -= u*v
    formula = Counter([0,n-m,n])
    for j in range(pairs):
        for d in (m,2*n-m,m+n,2*n):
            formula[d+j*(m+n)] -= 1
    require(delta == formula)


def translation(r,s,offsets):
    # Exact finite version of the strip sum including the edge error,
    # for heights x + sqrt(2)*y represented as the pair (x,y).
    def positive(x,y):
        if x*y >= 0:
            return max(x,y) > 0
        return (x*x > 2*y*y) == (x>0)
    def window(x,y):
        return positive(x-r,y) and not positive(x-s,y)
    def value(x,y):
        return 2+(x+3*y)%7
    for M in (4,12,47):
        def total(a,b):
            return sum(value(x-a,y-b) for x in range(-M,M+1)
                       for y in range(-M-s-15,M+s+16) if window(x-a,y-b))
        origin = total(0,0)
        for a,b in offsets:
            require(abs(origin-total(a,b)) <= 16*abs(a)*(s-r+1))


if __name__ == "__main__":
    cases = 0
    for n in range(1,33):
        for m in range(1,n+1):
            if gcd(m,n) != 1:
                continue
            critical_polynomial(m,n)
            for rounds in (1,2,7,2*n+1,4*n+7):
                staircase(m,n,rounds)
            for r in (1,6,13):
                tails(m,n,r)
            cases += 1
    translation(1,26,[(1,0),(-1,2),(3,3),(5,2)])
    print("Coprime pairs, exact kernel identities", cases)
    print("Staircase tests", 5*cases)
    print("Two-peak paths", 3*cases)
    print("Irrational strip shift tests", 12)
    print("PASS")
