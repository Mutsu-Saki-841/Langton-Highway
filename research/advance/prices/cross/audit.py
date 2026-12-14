"""Read only the four literal seeds in cuts.py and optional reference CSV.

Usage: python audit.py [--compare path/to/coefficients.csv]
All checks are active even under python -O.
"""
from __future__ import annotations

import argparse
import csv
import itertools
from collections import Counter
from hashlib import sha256
from pathlib import Path as File

from cuts import (FIRST, H, INTERCEPT, REF, ROOTS, W, cross, language, need,
                  replay, stretches, translate)


def rotation(word):
    return min(word[i:]+word[:i] for i in range(len(word)))


def minperiod(w):
    return next(p for p in range(1, len(w)+1) if w == (w+w)[p:p+len(w)])


def history(z, t, size):
    return z.word[max(0,t-size):t]


def below(z, c, size=0):
    # Pre-read position and bearing, previous bits, current read.
    return [(pose, history(z,t,size), z.word[t])
            for t, pose in enumerate(z.poses[:z.E]) if H(pose) < c]


def terminal(z):
    board = set(z.cells)
    for pose in z.poses[:z.E-1]:
        board.symmetric_difference_update((pose[:2],))
    return board


def fingerprint(events):
    return sha256(''.join(f'{p!r} {h} {a}\n' for p,h,a in events).encode('ascii')).hexdigest()


def splice(z):
    prefix = z.word[:z.E]
    [(a,b)] = stretches(prefix, 104)
    [(u,v)] = stretches(prefix, 116)
    need(a == 9977 and b < u and v < z.E)
    need(prefix[a:a+104] == W)
    V = rotation(prefix[u:u+116])
    need(minperiod(V) == 116)
    phase = (V+V).index(prefix[u:u+116])
    need(not any((V+V)[i:i+25] in language(25) for i in range(116)))
    need(any((V+V)[i:i+24] in language(24) for i in range(116)))
    need(min(map(H,z.cells)) >= 26 and H(z.poses[0]) < 22 and H(z.poses[z.E]) < 22)

    # Classes 0,1,2,3,4 are monotone in time. All cross-cut arrivals
    # belong to W or V with their true cyclic offsets.  Storing a phase
    # permits the two variable-length words to be reconstructed exactly.
    def label(t):
        if a <= t < b:
            return (1,(t-a) % 104)
        if u <= t < v:
            return (3,(phase+t-u) % 116)
        raise ArithmeticError(f'unexpected nonperiodic departure or crossing at {t}')

    left, right = cross(z,22), cross(z,26)
    need(len(left) == len(right) == 60)
    for i,j in zip(left,right):
        need(translate(z.poses[i],-2,-2) == z.poses[j])
        need(label(i) == label(j))
        need(label(i-1)[0] == label(i)[0] == label(j-1)[0])
        need(j-i == (104 if label(i)[0] == 1 else -116))
        need(history(z,i,196) == history(z,j,196))
    if z.name == 'A':
        need((12437,12321) in zip(left,right))
        need(history(z,12437,197) != history(z,12321,197))
    slab = [t for t in range(z.E) if 22 <= H(z.poses[t]) < 26]
    need(len(slab) == 220)
    need(Counter(map(label,slab)) ==
         Counter((g,i) for g,p in ((1,104),(3,116)) for i in range(p)))
    s,t = ({z.poses[i][:2] for i in slab if label(i)[0] == r} for r in (1,3))
    need((len(s),len(t),len(s&t),len(s|t)) == (22,25,13,34))

    # The ith read is the end, not the start, of a charged factor.
    slopes = {r:sum(z.word[i-r+1:i+1] not in language(r) for i in slab)
              for r in range(5,105)}
    need(all(n == sum((V+V)[i:i+r] not in language(r) for i in range(116))
             for r,n in slopes.items()))
    print(f'{z.name} root E={z.E} W=[{a},{b}) V=[{u},{v}) rotated by {phase}')
    print(f'  first reads {z.first()}; 60 matched crossings, 34 slab sites, 13 shared')
    return V, slopes, b-a-104*REF


def finite_runs(z):
    """Run lengths of 25-good starts, expressed in sites of the matching word."""
    L = language(25)
    starts = (z.word[i:i+25] in L for i in range(z.E))
    pos = 0
    answer = {}
    for legal, g in itertools.groupby(starts):
        size = sum(1 for _ in g)
        if legal:
            answer[pos] = size+24
        pos += size
    need(z.word[z.E-1:z.E+24] not in L)
    need(len([l for l in answer.values() if l >= 104]) == 1)
    longest = answer.pop(9977)
    need(max(answer.values()) == 103 < longest)
    return longest, Counter(answer.values())


def defects(z, r):
    w = z.known(r-1)
    L = language(r)
    return sum(w[i:i+r] not in L for i in range(z.E))


def main(compare=None):
    need(len(W) == minperiod(W) == 104)
    need(all(len(language(r)) == 2**r for r in range(1,5)))
    roots = {d:replay(d,REF) for d in ROOTS}
    ref = roots['A']
    common = below(ref,12,2)
    lo26 = below(ref,26,196)
    ink = terminal(ref)
    shared = {p for p in ink if H(p)<12}
    need(len(shared) == 742 and len(common) == 10559 and len(lo26) == 11605)

    V = rates = None
    c, beta = {}, {}
    for d,z in roots.items():
        v, slopes, beta[d] = splice(z)
        if not V:
            V, rates = v, slopes
        need(V == v and rates == slopes)
        need(below(z,26,196) == lo26)
        c[d] = {r:defects(z,r)-k*REF for r,k in slopes.items()}
    print('V =', V)
    print('rates 5..10:',tuple(rates[r] for r in range(5,11)))
    print('shared 196-bit history at h<26 for all roots:',fingerprint(lo26))
    print('shared 2-bit history at h<12 for all prices:',fingerprint(common))
    records = 0
    for d,z0 in roots.items():
        _, fixed = finite_runs(z0)
        need(c[d][5] == 0 and rates[5] == 1)
        for b in range(FIRST[d],REF+1):
            z = replay(d,b)
            records += 1
            need(z.E == 220*b+INTERCEPT[d])
            need((z.phase,z.drift) == (99,(-2,2)))
            need(z.poses[z.E-1] == (-11,23,0,1) and history(z,z.E-1,9) == '100101000')
            need(max(map(H,z.poses[z.E-1:])) == -9)
            need(len(set(z.cells)) == len(z.cells) and max(z.first()) < z.E)
            need(min(z.first()) == 9977+104*b+beta[d])
            need(below(z,12,2) == common)
            need({p for p in terminal(z) if H(p)<12} == shared)
            L, other = finite_runs(z)
            need(L == 104*b+beta[d] and fixed == other)
            for r,k in rates.items():
                n = defects(z,r)
                need(n == k*b+c[d][r], (d,b,r,n))
                if r >= 25:
                    good = (L-r+1)+sum(m*max(0,i-r+1) for i,m in fixed.items())
                    need(n == z.E-good)
        near = replay(d,FIRST[d]-1)
        delta = (near.E-220*near.price,defects(near,5)-near.price)
        need(delta[0] != INTERCEPT[d] and delta[1] != 0)
        print(f'{d}: b={FIRST[d]}..{REF}: gamma={INTERCEPT[d]}, beta={beta[d]}, '
              f'Short N6,N10 offsets {c[d][6]},{c[d][10]}, '
              f'{sum(fixed.values())} fixed 25-runs (max length 103)')
        print(f'  ONE BELOW: b={near.price} E-220b={delta[0]}, N5-b={delta[1]}')
    low = replay('A',FIRST['A'])
    need(below(low,13) != below(ref,13))
    need(below(low,12,3) != below(ref,12,3))
    need(min(map(H,ink ^ terminal(low))) == 12)
    print(f'{records} finite cases checked. Cut 12 and 2 past bits are sharp for shared logs.')

    pairs = ['AX','BX','CX','CB','BA','CA']
    for d,e in pairs:
        diff = {r:c[d][r]-c[e][r] for r in range(6,105)}
        least = min(diff.values())
        att = [r for r,n in diff.items() if n == least]
        neg = [r for r,n in diff.items() if n<=0]
        lo = INTERCEPT[d]-INTERCEPT[e]
        hi = lo-beta[d]+beta[e]
        need(min(lo,hi)>0 and (least>0 or (d+e == 'BA' and neg == [8])))
        print(f'{d}-{e}: min(r=6..104)={least} at {att}, nonpositive={neg}, '
              f'long endpoints={hi},{lo}')
    if compare:
        with File(compare).open(encoding='utf-8-sig',newline='') as f:
            obs = csv.reader(f)
            header = next(obs)
            need(header == ['r','slope']+['intercept_'+d for d in ROOTS])
            rows = [list(map(int,line)) for line in obs]
        expect = [[r,k]+[c[d][r] for d in ROOTS] for r,k in rates.items()]
        need(rows == expect)
        print('Optional comparison: exact match of all 100 coefficient rows.')
    print('PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compare',help='optional CSV file read only after all calculations')
    main(**vars(parser.parse_args()))
