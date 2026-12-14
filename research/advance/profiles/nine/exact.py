"""Exact one-resource levels in nine-resources.tex. Standard library only.

Verify the four finite prefix tables and replay exact integer targets in
all three ensembles. The long common straight part in the examples can
be replaced by the isolated spiral used in the asymptotic proof.
"""
from functools import cache
from box import G
from grammar import GOOD, NINE
from mass import cost
from spiral import AXIS, B, C, I, J, P, S, W, check


def prefix(long, parity, i):
    """Initial string before the first long C buffer."""
    if long:
        return (W*16+J)[parity+2*i:]
    return G[len(G)-2*i:]+(C*32+G)*parity


@cache
def residues(long, parity):
    # For growing the prefix by two bits adjust B,C counts by (3,-2).
    sign = -1 if long else 1
    words = [prefix(long, parity, i)+C*16 for i in range(52 if long else 31)]
    m, v = cost(words[0])
    full = words[0]+C*112
    mf, vf = cost(full)
    if not long:
        corner = C*128+G+(C*32+G)*parity+C*128
        cost(corner)
        check(all(corner[j:j+9] in NINE for j in range(len(corner)-8)))
        check(all(corner[j:j+149] not in GOOD for j in range(len(corner)-148)))
    seen = [{}, {}]
    for i, w in enumerate(words):
        check(len(w) == len(words[0])+sign*2*i)
        check(all(w[j:j+9] in NINE for j in range(len(w)-8)))
        nr = sum(w[j:j+149] in GOOD for j in range(len(w)-148))
        check(nr == (len(w)-16*28-148 if long else 0))
        a, b = cost(w)
        check(cost(w+C*112) == (mf+a-m, vf+b-v))
        seen[0].setdefault((a-m-4*sign*i) % 17, i)
        seen[1].setdefault((b-v+2*sign*i) % 14, i)
    check(len(seen[0]) == 17 and len(seen[1]) == 14)
    return seen


def observe(w, b, d, whole):
    if not b:
        return cost(w)
    n = len(w)-7*(b > 1)
    body = w+W*4
    check(body[n:n+149] in GOOD and body[n-1:n+148] not in GOOD)
    check(sum(body[i:i+9] not in NINE for i in range(n)) == b)
    check(sum(body[i:i+149] in GOOD and body[i+1:i+150] not in GOOD
              for i in range(n)) == d)
    m, v = cost(body[:n])
    later, _ = cost(body)
    return (later if whole else m), v


def one_level(n, b, d, whole, axis, target):
    """Return (B count, C count, adjustment index) for one exact target.

    b=0 represents the finite nine-legal language in this example.
    b>0 uses the specified entry stratum. For axis=0 use mass, else area.
    """
    long = b > 0 and d == b
    core = C*128+(B+C)*32+C*128
    suffix = C*16
    cut = 0
    if b:
        t = d-int(long)
        suffix += S+AXIS*16+I+(W+P)*(b-1-t)+(W*16+P)*t
        cut = 7*(b > 1)
    parity = (n-len(core)-len(suffix)+cut-int(long)) % 2
    left = prefix(long, parity, 0)+core
    length = n+cut-len(left)-len(suffix)
    check(length % 2 == 0)
    start = observe(left+suffix, b, d, whole)[axis]
    # The nonnegative solution is needed only after the final adjustment.
    r, s = -3*(length//2), 2*(length//2)
    a, c, delta = ((2, 5, -17), (10, 14, 14))[axis]
    rec = residues(long, parity)[axis]
    i = rec[(target-start-a*r-c*s) % abs(delta)]
    shift = -i if long else i
    r += 3*shift
    s -= 2*shift
    left = prefix(long, parity, i)+core
    base = observe(left+suffix, b, d, whole)[axis]
    j, rem = divmod(target-base-a*r-c*s, delta)
    check(rem == 0)
    r, s = r+14*j, s-9*j
    check(min(r, s) >= 0)
    for filler in (B*r+C*s, C*s+B*r):
        w = left+filler+suffix
        check(len(w)-cut == n)
        if not b:
            check(all(w[k:k+9] in NINE for k in range(n-8)))
        check(observe(w, b, d, whole)[axis] == target)
    return r, s, i


def main():
    for long in (False, True):
        for parity in (0, 1):
            seen = residues(long, parity)
            print("W start", int(long), "parity", parity, "largest first indices",
                  *(max(x.values()) for x in seen))
    total = 0
    for b, d in ((0, 0), (1, 0), (1, 1), (3, 1), (3, 3)):
        for n in (50000, 50001):
            for whole in ((False, True) if b else (False,)):
                for axis, target in enumerate((7357, 25300)):
                    result = one_level(n, b, d, whole, axis, target)
                    if n == 50000 and b == 3 and whole:
                        print("E", n, "b", b, "d", d, "target", target,
                              "B,C,i", result)
                    total += 1
    print("PASS", total, "exact targets, two orders each")


if __name__ == "__main__":
    main()
