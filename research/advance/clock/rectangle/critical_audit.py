"""Independent replay of critical.json. No imports from the search program."""

from collections import defaultdict
from functools import cache
from hashlib import sha256
from math import factorial
from pathlib import Path
import json


def require(ok, *details):
    if not ok:
        raise ArithmeticError(details)


WORDS = """
111000
110011
100110
101101
1111001000
1100011011
1011100101
1000110110
10111011000101
11101110010000
11110010110000
111011101100010000
111100101110010000
1111001011101100010000
11110010111011100100010000
""".split()


def impossible(w, first_axis):
    # Realize the proposed directions, retaining the post-flip colour of
    # every visited site. A negative determinant means a right turn.
    x = y = 0
    must_be_white = {}
    dx, dy = ((0, 2*int(w[0])-1) if first_axis else (2*int(w[0])-1, 0))
    for b in w[1:]:
        u, v = (2*int(b)-1, 0) if dy else (0, 2*int(b)-1)
        white = dx*v - dy*u < 0
        if must_be_white.get((x,y), white) != white:
            return True
        must_be_white[x,y] = not white
        x, y, dx, dy = x+u, y+v, u, v
    return False


def automaton():
    # Nondeterministic union of the 50 literal tests and four regular
    # expressions A B A (. !A . A)* . !A !B !A, where . is a wildcard.
    trans = defaultdict(set)
    start, reject = set(), set()

    def arc(q, char, r):
        for bit in range(2):
            if char in (".", str(bit)):
                trans[q,bit].add(r)

    literal = set()
    for w in WORDS:
        for t in (w, w[::-1]):
            literal.add(t)
            literal.add("".join(str(1-int(c)) for c in t))
    require(len(literal) == 50)
    for w in literal:
        require(impossible(w, False) and impossible(w, True))
        start.add((w,0))
        reject.add((w,len(w)))
        for j,c in enumerate(w):
            arc((w,j), c, (w,j+1))

    for a in range(2):
        for b in range(2):
            def node(j):
                return (a,b,j)
            start.add(node(0))
            reject.add(node(8))
            for j,c in enumerate([str(a),str(b),str(a),".",str(1-a)]):
                arc(node(j), c, node(j+1))
            arc(node(5), ".", node(6))
            arc(node(6), str(a), node(3))
            arc(node(5), str(1-b), node(7))
            arc(node(7), str(1-a), node(8))

    def step(active, b):
        dest = set()
        for state in active | start:
            dest.update(trans[state,b])
        return frozenset(dest)

    nodes = [(s,step(set(),s)) for s in range(2)]
    number = {q:i for i,q in enumerate(nodes)}
    graph = []
    for i,(last,active) in enumerate(nodes):
        graph += [[], []]
        for s in range(2):
            nxt = step(active,s)
            if nxt & reject:
                continue
            key = s,nxt
            if key not in number:
                number[key] = len(nodes)
                nodes.append(key)
            j = number[key]
            for axis in (0,1):
                graph[2*i+axis].append((2*j+1-axis, 2*s-1, 1 if s == last else -1))
    return graph


def coefficient_sign(values):
    # Newton interpolation in the falling factorial basis, then convert
    # back to ordinary coefficients. Recovered coefficients must be integral.
    delta, basis, result = values, [1], [0]*len(values)
    for k in range(len(values)):
        quotient, rem = divmod(delta[0], factorial(k))
        require(rem == 0)
        for i, v in enumerate(basis):
            result[i] += quotient*v
        basis = [(x-k*y) for x,y in zip([0]+basis, basis+[0])]
        delta = [y-x for x,y in zip(delta, delta[1:])]
    if min(result) >= 0:
        return int(max(result) > 0)
    if max(result) <= 0:
        return -1
    return None


@cache
def nonnegative(diff):
    # Substitute X=u/v=4t/(1+5t). B=uv*b satisfies
    # B^2 + F B - EG = 0, where E=uv, F=u(u+3v), G=(u+2v)^2.
    # Clear v^I E^J, positive on the open parameter interval.
    if not diff:
        return 0
    I = max(i for i,j,c in diff)
    J = max(j for i,j,c in diff)
    d = I + 2*J
    pp, qq, nn = [], [], []
    for t in range(2*d+1):
        u, v = 4*t, 1+5*t
        E, F, G = u*v, u*(u+3*v), (u+2*v)**2
        bpower = [(1,0)]
        for _ in range(J):
            p, q = bpower[-1]
            bpower.append((E*G*q,p-F*q))
        P = Q = 0
        for i,j,c in diff:
            z = c*(u+v)**i * v**(I-i) * E**(J-j)
            P += z*bpower[j][0]
            Q += z*bpower[j][1]
        pp.append(P)
        qq.append(Q)
        nn.append(P*P-F*P*Q-E*G*Q*Q)
    sp, sq = coefficient_sign(pp[:d+1]), coefficient_sign(qq[:d+1])
    if sp == 0 and sq == 0:
        return 0
    if sp in (0,1) and sq in (0,1):
        return 1
    if sp == 1 and coefficient_sign(nn) == 1:
        return 1
    if sq == 1 and coefficient_sign(nn) == -1:
        return 1
    return None


def test(x, y, axis, k, g):
    # Signs for r^k y - x - g(ab-1).
    d = defaultdict(int)
    d[0,0], d[1,1] = g,-g
    for i,j,c in x:
        d[i,j] -= c
    for i,j,c in y:
        d[i+(k if not axis else 0), j+(k if axis else 0)] += c
    terms = [(i,j,c) for (i,j), c in d.items() if c]
    if not terms:
        return 0
    i0 = min(i for i,j,c in terms)
    j0 = min(j for i,j,c in terms)
    return nonnegative(tuple(sorted((i-i0,j-j0,c) for i,j,c in terms)))


def verify(graph, pool, labels):
    n = len(graph)
    require(n == len(labels) and all(labels))
    for row in labels:
        require(all(type(x) is int and 0 <= x < len(pool) for x in row))
    require(all(len(m) == 3 and all(type(x) is int for x in m)
                for polynomial in pool for m in polynomial))
    same, changed = defaultdict(set), defaultdict(set)
    strict = checks = 0
    for i, edges in enumerate(graph):
        for j,k,g in edges:
            for y in labels[j]:
                checks += 1
                tests = {x:test(pool[x],pool[y],i%2,k,g) for x in labels[i]}
                if 1 in tests.values():
                    strict += 1
                    continue
                require(0 in tests.values(), i,j,y)
                for x,value in tests.items():
                    if value == 0:
                        edges_by_colour = changed if g < 0 else same
                        edges_by_colour[i,x].add((j,y))
    # Reachability after exactly l changes, allowing arbitrarily many
    # equal-sign steps before and after every change.
    active = {(i,x) for i,row in enumerate(labels) for x in row}
    sizes = []
    for _ in range(15):
        todo = list(active)
        while todo:
            v = todo.pop()
            for w in same[v] - active:
                active.add(w)
                todo.append(w)
        sizes.append(len(active))
        if not active:
            break
        active = {w for v in active for w in changed[v]}
    require(len(sizes) == 15 and sizes[-1] == 0)
    print("NFA subset states with axis, edges", n, sum(map(len,graph)))
    print("Laurent labels, vertices", len(pool), sum(map(len,labels)))
    print("Coverage checks, strict", checks, strict)
    print("Equality edges with g=+1,-1", sum(map(len,same.values())), sum(map(len,changed.values())))
    print("Reachable vertices after 0 to 14 changes", sizes)


def main():
    data = Path(__file__).with_name("critical.json").read_bytes().strip()
    pool, labels = json.loads(data)
    print("Canonical JSON SHA-256", sha256(data).hexdigest())
    verify(automaton(), pool, labels)
    print("PASS")


if __name__ == "__main__":
    main()
