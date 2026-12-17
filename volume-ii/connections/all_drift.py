"""Small independent checks for all_drift.md.

The first part uses histories in a quotient by a translation. Synthetic
histories obey first-white alternation but need not be an ant walk.
The second part tests the discrete record argument on unrestricted words.
The only actual orbit used here is the standard highway.
"""
from collections import defaultdict
from itertools import product
from math import comb

from replay import W


def require(flag, label):
    if not flag:
        raise ArithmeticError(label)


def compare(lifts, expected=None, every_interval=True):
    """Each event is (site class, lift in copies of the main displacement)."""
    p = len(lifts)
    by_id = defaultdict(list)
    for t, (cell, height) in enumerate(lifts):
        by_id[cell].append(t - p * height)
    # At the representative site, chronological slots are sorted by
    # t - p*height; each slot knows the earlier and later same-site slot.
    before, after, bits = [None] * p, [None] * p, [0] * p
    activity = [0] * (p + 1)
    for history in by_id.values():
        history.sort()
        for i, tau in enumerate(history):
            t = tau % p
            bits[t] = i % 2
            if i:
                before[t] = t + history[i-1] - tau
            if i+1 < len(history):
                after[t] = t + history[i+1] - tau
            if i % 2:
                # Number of copies of the white->black interval crossing
                # a cut s, by counting integers in [s-t,s-before[t]).
                for s in range(p+1):
                    activity[s] += (t-s)//p - (before[t]-s)//p
    if expected is not None:
        require(bits == expected, "first-white alternation in W")

    first = [0] * (p+1)
    seen = {}
    for t in reversed(range(p)):
        first[t] = first[t+1] + bits[t] - seen.get(lifts[t], 0)
        seen[lifts[t]] = bits[t]
    b = first[0]
    crossing = [-before[t]//p + int((-before[t]) % p != 0)
                for t in range(p) if bits[t] and before[t] < 0]
    require(b == len(crossing) and sum(crossing) == activity[0], "origin")
    extra = 0
    for t in range(p+1):
        require(activity[t] == activity[0]-b+first[t]+extra, "activity")
        if t < p and not bits[t] and after[t] is not None and after[t] >= p:
            extra += 1
    require(extra == b, "bijection of cross-period white/black events")
    require(max(activity)-min(activity) <= b+max(first), "amplitude")

    n = 0
    if every_interval:
        for a in range(p):
            last = {}
            for r in range(a+1, p+1):
                last[lifts[r-1]] = r-1
                pending = [i for i in last.values()
                           if not bits[i] and after[i] is not None]
                require(all(after[i] >= r for i in pending), "next read")
                require(sum(after[i] < p for i in pending) <= first[r],
                        "observed by endpoint")
                late = [after[i] % p for i in pending if after[i] >= p]
                require(len(late) == len(set(late)) <= b, "later periods")
                require(all(bits[f] and before[f] < 0 for f in late),
                        "later periods normalised")
                n += 1
    return (b, max(first), min(activity), max(activity), n)


def real_standard():
    x, y, dx, dy = 0, 0, 1, 0
    path = []
    for bit in W:
        path.append((x,y))
        dx, dy = (dy,-dx) if bit == '0' else (-dy,dx)
        x, y = x+dx, y+dy
    require((x,y,dx,dy,len(path)) == (2,2,1,0,104), "W displacement")
    results = []
    for reps in (1,2,3):
        for initial in range(len(path)):
            lifts, bits = [], []
            d = 2*reps
            for t in range(initial,initial+len(path)*reps):
                k, i = divmod(t, len(path))
                x, y = path[i]
                h, residue = divmod(x+2*k,d)
                lifts.append(((residue, y+2*k-h*d),h))
                bits.append(int(W[i]))
            results.append(compare(lifts,bits,False))
    for i in range(3):
        data = results[i*104:(i+1)*104]
        bounds = tuple((min(q[j] for q in data),max(q[j] for q in data))
                       for j in range(4))
        print(f"W x {i+1}, 104 origins: c0, max c, min mu, max mu =",bounds)


def records(word):
    low, high = word[0], word[0]
    for i, value in enumerate(word[1:],1):
        if value < low or value > high:
            yield i
            low, high = min(low,value),max(high,value)


def pressure(word):
    return max(sum(1 for _ in records(word[i:])) for i in range(len(word)))


def crossings(word):
    return max((sum((x <= h < y) or (y <= h < x)
                    for x,y in zip(word,word[1:]))
                for h in range(min(word),max(word))),default=0)


def check_record(word):
    k, m = crossings(word), pressure(word)
    require(len(set(word)) <= comb(k+m,m), "record bound")
    if k == 0:
        return
    cuts = [0,*records(word),len(word)]
    r = len(cuts)-2
    for d, (x,y) in enumerate(zip(cuts,cuts[1:])):
        sub = word[x:y]
        require(crossings(sub) < k, "all crossed gaps lose at least one edge")
        require(pressure(sub) <= m-r+d, "reserve for future records")


def main():
    lifted = tuple(product(range(2),(-1,0,1)))
    histories = intervals = 0
    for length in range(1,6):
        for word in product(lifted, repeat=length):
            intervals += compare(word)[-1]
            histories += 1
    # One deliberately long lag. This tests the accounting formula only.
    far = compare(((0,1_000_000),(0,0)))
    require(far[:4] == (1,1,1_000_000,1_000_001), "long lag")
    print("Abstract histories:",histories, "subintervals:",intervals)
    print("Abstract million-period lag: c0, max c, min mu, max mu =",far[:4])
    real_standard()
    words = 0
    for length in range(1,9):
        for word in product(range(4), repeat=length):
            check_record(word)
            words += 1
    print("All four-symbol records through length eight:",words)
    print("OK. No nonstandard physical orbit is asserted.")


if __name__ == "__main__":
    main()
