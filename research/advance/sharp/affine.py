"""Secondary sharp bounds for r=175,...,178.  Python 3.10+, standard library.

Read AFFINE.md for the decomposition and the two-ended geometry.  This
script constructs both directional potentials from scratch.  No census,
pre-computed state set or floating point solver is used.
"""
from __future__ import annotations
from collections import deque
from fractions import Fraction
from gate import R, G, turn, gate
from optimal import (GOOD, graph, on, replay, simulate,
                     translated, check_fold)

# Charge a*(N_r-28K)-b*K. The maximum is C.
CASES = ((175,13,1,3), (176,13,2,6), (177,13,3,9), (178,23,8,12))
HUB = 16

def potentials(edges, cost, may_stop):
    """Maximal possible additional charge before the next visit to HUB.

    If may_stop is true we can also stop at any vertex. None denotes
    absence of a path. Check all final inequalities after relaxation.
    """
    n = len(edges)
    rev = [[] for _ in range(n)]
    for i, out in enumerate(edges):
        if i != HUB:
            for j in out:
                rev[j].append(i)
    h = [0 if may_stop or i == HUB else None for i in range(n)]
    q = deque(range(n) if may_stop else [HUB])
    todo = set(q)
    while q:
        j = q.popleft()
        todo.remove(j)
        bound = cost[j]+h[j]
        for i in rev[j]:
            if h[i] is None or bound > h[i]:
                h[i] = bound
                if i not in todo:
                    todo.add(i)
                    q.append(i)
    assert h[HUB] == 0
    for i, out in enumerate(edges):
        if may_stop:
            assert h[i] >= 0
        if i != HUB:
            for j in out:
                if h[j] is not None:
                    assert h[i] is not None and h[i] >= cost[j]+h[j]
    return h

def candidates(edges, words, bad, cost, C, may_stop):
    h = potentials(edges, cost, may_stop)
    bound = 0 if may_stop else -2*C
    stack = [(HUB, '', 0, 0)]
    while stack:
        i, s, mass, q = stack.pop()
        for j in edges[i]:
            t = q+cost[j]
            if h[j] is None or t+h[j] <= bound:
                continue
            v = words[j][0]+s
            k = mass+bad[j]
            if j == HUB:
                if not may_stop:
                    yield v, k, t
            else:
                if may_stop and t > 0:
                    yield v, k, t
                stack.append((j, v, k, t))

def near_returns(edges, words, bad, cost, a, b, C):
    # No summand of a true reading can fail replay.
    seen, rejected = {}, 0
    for s, k, t in candidates(edges, words, bad, cost, C, False):
        if replay(s) is None:
            rejected += 1
            continue
        assert s not in seen
        seen[s] = (k, t)
    need = {R:(0,0)}
    if a == 23 or b == 3:
        need[G] = 6, a*(2 if a == 23 else 1)-6*b
    for i in range(9):
        if C-i*b > -2*C:
            need[turn(i)] = (10+i, C-b*i)
    assert seen == need
    return len(seen), rejected

def initial_piece(edges, words, bad, cost, r, b, C):
    # A positive incomplete last excursion, in the backward scan, is a
    # suffix of a first turn in forward time. It misses at most 79 bits.
    seen = {}
    for s, k, t in candidates(edges, words, bad, cost, C, True):
        assert s not in seen
        seen[s] = (k, t)
    need = {turn(i)[skip:]:(10+i, C-b*i) for i in range(3)
            if C-b*i > 0 for skip in range(1,255-r)}
    assert seen == need
    return len(seen)

def low_k(edges, bad, reward):
    """Maximum reward for 0..19 bad starts on the full reverse graph.

    Check each vector of labels against every cost-zero edge and pass
    the best budget-increasing edges to the next layer.
    """
    n = len(edges)
    current = [-1]*n
    current[HUB] = 0
    for k in range(20):
        q = deque(i for i in range(n) if current[i] >= 0)
        todo = set(q)
        while q:
            i = q.popleft()
            todo.remove(i)
            for j in edges[i]:
                if bad[j] == 0 and current[i]+reward[j] > current[j]:
                    current[j] = current[i]+reward[j]
                    if j not in todo:
                        todo.add(j)
                        q.append(j)
        yield max(current)-28*k
        nxt = [-1]*n
        for i, out in enumerate(edges):
            if current[i] < 0:
                continue
            for j in out:
                if bad[j]:
                    nxt[j] = max(nxt[j], current[i]+reward[j])
                else:
                    assert current[j] >= current[i]+reward[j]
        current = nxt

def analyze(edges, words, r, a, b, C):
    bad = [int(s[:14] not in GOOD[14]) for s in words]
    reward = [int(s[:r] not in GOOD[r]) for s in words]
    cost = [a*t-(28*a+b)*d for t, d in zip(reward,bad)]
    count, excluded = near_returns(edges, words, bad, cost, a, b, C)
    short = initial_piece(edges, words, bad, cost, r, b, C)
    print(r, 'returns, rejected, positive fragments', count, excluded, short)
    vals = list(low_k(edges, bad, reward))
    print(r, 'upper excess by K=0..19', ' '.join(map(str, vals)))
    assert vals[0] == 0
    second = Fraction(r-174,11) if r < 178 else Fraction(3,8)
    assert Fraction(20*b+C,20*a) < second
    assert vals[10] == r-174 and Fraction(r-174,10) > second
    opt = [k for k in range(1,20) if k != 10 and Fraction(vals[k],k) >= second]
    assert opt == ([11] if r < 178 else [16])
    assert Fraction(vals[opt[0]],opt[0]) == second

def witness(s):
    """Prove the whole s R^infty and return its counts and initial seed."""
    (x,y,h), first, last, log = replay(s+R)
    (u,v,g), _, _, _ = replay(s)
    dx,dy = x-u,y-v
    assert g == h and abs(dx) == abs(dy) == 2
    ink = on(first)
    at_cut = ink.copy()
    for i,j,*_ in log[:len(s)]:
        at_cut.symmetric_difference_update({(i,j)})
    delta = on(last) ^ translated(at_cut,dx,dy)
    for a,b in delta:
        for i,j,*_ in log[len(s):]:
            assert (a-i)%dx or (a-i)//dx <= 0 or b != j+((a-i)//dx)*dy
    w = s+R*3
    assert simulate(ink,len(w)) == w
    counts = [sum(w[t:t+r] not in GOOD[r] for t in range(len(s)))
              for r in (14,175,176,177,178)]
    return [len(ink), *counts], sorted(ink)

def witnesses():
    literal = [
        (turn(0), [53,10,281,282,283,284]),
        (turn(1), [58,11,309,310,311,312]),
        (turn(0)+G, [64,16,448,450,452,454]),
        (turn(0)+R*3+turn(3), [107,23,646,648,650,652]),
        (turn(0)+R*25+turn(0)+G*6, [158,56,1564,1572,1580,1588])]
    for s,row in literal:
        actual,_ = witness(s)
        assert actual == row
        print('Witness mass K N175..178',*actual)

def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    check_fold()
    gate()
    witnesses()
    edges, _, words = graph(include_history=True)
    assert len(edges) == 69931 and sum(map(len,edges)) == 102357
    assert words[HUB] == (R*2)[:180]
    for i in range(104):
        assert (i-1)%104 in edges[i]
    for case in CASES:
        analyze(edges, words, *case)
    print('PASS')

if __name__ == '__main__':
    main()
