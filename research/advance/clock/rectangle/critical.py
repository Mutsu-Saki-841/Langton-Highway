"""Exact certificate for the full two-parameter critical curve.

Python 3.10 or newer. With --export, write the proposed label families as
compact JSON to standard output. The default run reconstructs and verifies
the certificate without input files. All quantities used for proof are exact.
"""

from collections import deque
from functools import cache
from hashlib import sha256
from math import comb
import json
import sys


RUNS = (
    "33", "222", "1221", "11211",
    "4213", "23212", "1132111", "132121",
    "113123111", "313214", "421124",
    "31312314", "42113214", "4211312314", "421131321314",
)


def require(ok, *details):
    if not ok:
        raise ArithmeticError(details)


def opposite(s):
    return s.translate(str.maketrans("01", "10"))


def check_return(w):
    # The two products at the first and last read agree. The middle
    # steps return to the first site, with no intervening return.
    q = [2*int(x)-1 for x in w]
    require(q[0]*q[1] == q[-2]*q[-1], w)
    pos = [0, 0]
    for t in range(1, len(w)-1):
        pos[t % 2] += q[t]
        require((pos == [0, 0]) == (t == len(w)-2), w, t)


def automaton():
    forbidden = set()
    for runs in RUNS:
        w = "".join(str(1-i % 2)*int(r) for i, r in enumerate(runs))
        forbidden.update([w, w[::-1], opposite(w), opposite(w[::-1])])
    require(len(forbidden) == 50)
    for w in forbidden:
        check_return(w)
    prefixes = {w[:i] for w in forbidden for i in range(1, len(w))}
    require({"00", "01", "10", "11"} <= prefixes)
    # Track the latest equal-sign pair in each axis subsequence.
    # The stored two bits are the repeated sign and the intervening one.
    # 'next_axis' is the record for the axis of the sign to be appended.
    keys = [("0", None, None), ("1", None, None)]
    ids = {key:i for i, key in enumerate(keys)}
    edges = []
    for i, (suffix, next_axis, other) in enumerate(keys):
        edges.extend([[], []])
        for d in "01":
            word = suffix+d
            if any(word.endswith(w) for w in forbidden):
                continue
            record = next_axis
            if len(suffix) >= 2 and suffix[-2] == d:
                record = d + suffix[-1]
                if next_axis == opposite(record):
                    continue
            while word not in prefixes:
                word = word[1:]
            key = (word, other, record)
            if key not in ids:
                ids[key] = len(keys)
                keys.append(key)
            for axis in (0, 1):
                # axis=0 multiplies by a^k, axis=1 by b^k.
                i2, j2 = 2*i+axis, 2*ids[key]+1-axis
                edges[i2].append((j2, 2*int(d)-1, 1 if suffix[-1] == d else -1))
    return edges


# Univariate polynomials in X=a-1 use increasing powers.
def trim(seq):
    while seq and not seq[-1]:
        seq.pop()
    return tuple(seq)


def add(p, q, scale=1):
    coeff = list(p) + [0]*max(0, len(q)-len(p))
    for i, c in enumerate(q):
        coeff[i] += scale*c
    return trim(coeff)


def multiply(p, q):
    if not p or not q:
        return ()
    coeff = [0]*(len(p)+len(q)-1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            coeff[i+j] += x*y
    return trim(coeff)


@cache
def linear_power(c, d, n):
    return trim([comb(n, j)*c**(n-j)*d**j for j in range(n+1)])


@cache
def b_power(j):
    # (X b)^j = P + Q b, since X b^2 = (X+2)^2 - X(X+3)b.
    if j == 0:
        return (1,), ()
    p, q = b_power(j-1)
    return multiply((4,4,1), q), multiply((0,1), add(p, multiply((3,1), q), -1))


@cache
def monomial(i, j, k):
    # (1+X)^i (X b)^j X^k.
    p, q = b_power(j)
    factor = (0,)*k + linear_power(1,1,i)
    return multiply(p, factor), multiply(q, factor)


def sign(p):
    # Substitute X=4t/(1+5t), multiply by (1+5t)^degree.
    # A nonzero coefficientwise nonnegative polynomial is positive for t>0.
    if not p:
        return 0
    coeff = ()
    for j, c in enumerate(p):
        coeff = add(coeff, (0,)*j + linear_power(1,5,len(p)-1-j), c*4**j)
    if min(coeff) >= 0:
        return 1
    if max(coeff) <= 0:
        return -1
    return None


@cache
def compare_positive_powers(diff):
    top = max(j for i, j, c in diff)
    p = q = ()
    for i, j, c in diff:
        u, v = monomial(i, j, top-j)
        p, q = add(p,u,c), add(q,v,c)
    sp, sq = sign(p), sign(q)
    if not p or not q:
        return sq if not p else sp
    if sp is not None and sp == sq:
        return sp
    # N=X(P+Qb)(P+Qb'), with b>0>b'.
    norm = add(multiply((0,1),multiply(p,p)),
               add(multiply((0,3,1),multiply(p,q)), multiply((4,4,1),multiply(q,q))), -1)
    sn = sign(norm)
    if sn == 1 and sp is not None:
        return sp
    if sn == -1 and sq is not None:
        return sq
    return None


# A label is a Laurent numerator in a,b, over the common denominator ab-1.
def packed(terms):
    return tuple(sorted((i,j,c) for (i,j), c in terms.items() if c))


def compare(x, y):
    if x == y:
        return 0
    d = {(i,j):c for i,j,c in x}
    for i,j,c in y:
        d[i,j] = d.get((i,j),0)-c
    diff = packed(d)
    if not diff:
        return 0
    i0, j0 = min(t[0] for t in diff), min(t[1] for t in diff)
    return compare_positive_powers(tuple((i-i0,j-j0,c) for i,j,c in diff))


@cache
def previous(label, axis, k, g):
    # Numerator of r^k h_target - g.
    terms = {(i+(1-axis)*k, j+axis*k):c for i,j,c in label}
    terms[1,1] = terms.get((1,1),0)-g
    terms[0,0] = terms.get((0,0),0)+g
    return packed(terms)


def find_labels(edges):
    # Search is optional for verification. Start from the all-negative
    # two-cycles and propagate affine upper bounds backwards.
    labels = [[] for _ in edges]
    rev = [[] for _ in edges]
    queue = deque()
    for i, row in enumerate(edges):
        for j,k,g in row:
            rev[j].append((i,k,g))
            if i//2 == j//2 and k == -1 and g == 1:
                x = packed({(1,1):-1, (i%2,1-i%2):-1})
                queue.append((i,x))
                labels[i].append(x)
    while queue:
        j, x = queue.popleft()
        if x not in labels[j]:
            continue
        for i,k,g in rev[j]:
            y = previous(x, i%2, k, g)
            signs = [compare(z,y) for z in labels[i]]
            if -1 in signs or 0 in signs:
                continue
            labels[i] = [z for z,s in zip(labels[i],signs) if s != 1] + [y]
            queue.append((i,y))
    return labels


def verify(edges, labels):
    require(len(edges) == len(labels) and all(labels))
    # Every edge, with every proposed terminal label, needs at least
    # one incoming label. Ties in a comparison are polynomial identities.
    vertices = [(i,x) for i, row in enumerate(labels) for x in row]
    ids = {v:k for k,v in enumerate(vertices)}
    tight, strict = [], 0
    for i, row in enumerate(edges):
        for j,k,g in row:
            for x in labels[j]:
                y = previous(x, i%2, k, g)
                signs = [compare(z,y) for z in labels[i]]
                if -1 in signs:
                    strict += 1
                    continue
                require(0 in signs, i, j, k, g, x)
                for z,s in zip(labels[i], signs):
                    if s == 0:
                        tight.append((ids[i,z], ids[j,x], g))
    # Integer rank increasing by at least one on every sign change,
    # weakly increasing on the other equality edges.
    rank = [0]*len(vertices)
    for _ in range(len(vertices)):
        changed = False
        for i,j,g in tight:
            v = rank[i] + int(g == -1)
            if rank[j] < v:
                rank[j] = v
                changed = True
        if not changed:
            break
    require(all(rank[j] >= rank[i]+int(g == -1) for i,j,g in tight))
    require(min(rank) == 0 and max(rank) == 13)
    require(strict > 0)
    return tight, rank, strict


def encode(labels):
    pool = sorted({x for row in labels for x in row})
    index = {x:i for i,x in enumerate(pool)}
    rows = [sorted(index[x] for x in row) for row in labels]
    return json.dumps([pool, rows], separators=(",",":"))


def main():
    require(sys.argv[1:] in ([], ["--export"]))
    edges = automaton()
    labels = find_labels(edges)
    tight, rank, strict = verify(edges, labels)
    data = encode(labels)
    if sys.argv[1:]:
        print(data)
        return
    print("Forbidden run patterns", len(RUNS))
    print("States with next axis, edges", len(edges), sum(map(len,edges)))
    print("Distinct Laurent labels", len({x for row in labels for x in row}))
    print("State-label pairs, max labels per state", sum(map(len,labels)), max(map(len,labels)))
    print("Strict comparisons used, identity edges", strict, len(tight))
    print("Rank range, length of time block", min(rank), max(rank), 2*max(rank)+1)
    print("Canonical JSON SHA-256", sha256(data.encode("ascii")).hexdigest())
    print("PASS")


if __name__ == "__main__":
    main()
