"""Independent small-certificate audit of the square N5-budget laws.

No imports from the reduction, frontier or runner-up solvers. The optional
--replay switch also checks every published optimizer by a plain Python
trajectory from time zero with a set of black cells.
"""
from __future__ import annotations
from pathlib import Path
from collections import defaultdict
import argparse
import gzip
import sys
import json
import csv


def check(flag, label):
    if not flag:
        raise ValueError(label)


def table(path):
    op = gzip.open if path.name.endswith('.gz') else open
    with op(path, 'rt', newline='', encoding='ascii') as f:
        it = csv.reader(f)
        next(it)
        yield from it


def windows(word, e, w):
    answer = []
    for r in range(5, 11):
        legal = {(w+w)[j:j+r] for j in range(104)}
        answer.append(sum(word[j:j+r] not in legal for j in range(e)))
    return tuple(answer)


def coefficient(z, r):
    return z[r-1]


def describe(z):
    m, x, y, e, *values = z
    n, k, delay = values[:6], values[6], values[7]
    name = 'I' if m == 0 else 'P' if k == 0 else 'O' if values[8] == 0 else 'V' if k == 1 else 'G'
    return name, f'0x{m:04X}', str(x), str(y), str(e), *map(str, n), str(delay)


def level(z, t):
    a = list(z)
    a[1] -= 2*z[10]*t
    a[2] -= 2*z[10]*t
    a[3] += z[11]*t
    for k in range(6):
        a[k+4] += z[k+12]*t
    return tuple(a)


def target(n):
    return 0x453A, 425-2*n, 454-2*n


def trace_all(cases, w, data):
    sys.path.insert(0, str(Path('tools').resolve()))
    from placement import trace
    # Optional cross-checks from the full trajectory review.
    extras = defaultdict(list)
    if (data/'exact-winners.csv').exists():
        for r, b, v, kind, m, x, y, e, *tail in table(data/'exact-winners.csv'):
            key=(int(m,16),int(x),int(y))
            raw=(int(e),*map(int,tail[:6]))
            check(raw[1]==int(b) and raw[int(r)-4]==int(v), 'exact winner schema')
            check(cases.setdefault(key,raw)==raw, 'exact winner record')
    if (data/'onset-frontier.csv').exists():
        for B, H, _, b, m, x, y in table(data/'onset-frontier.csv'):
            extras[int(m), int(x), int(y)].append((int(b), 0, int(H)))
    if (data/'stability.csv').exists():
        for r, B, best, v, gap, count, m, x, y in table(data/'stability.csv'):
            extras[int(m), int(x), int(y)].append((None, int(r), int(v)))
    if (data/'alternates.csv').exists():
        for b, r, v, count, m, x, y in table(data/'alternates.csv'):
            extras[int(m), int(x), int(y)].append((int(b), int(r), int(v)))
    for key in sorted(set(cases)|set(extras)):
        m, x, y = key
        seed = {(x+j%4, y+j//4) for j in range(16) if m & (1<<j)}
        s, e, dx, dy, bits, _ = trace(seed)
        check(bytes(bits[s:s+104]) == w, 'highway phase')
        costs = windows(bytes(bits), e, w)
        if key in cases:
            check((e, *costs) == cases[key], ('optimizer replay', key))
        for b, r, value in extras[key]:
            check((b is None or b == costs[0]) and (e if r==0 else costs[r-5]) == value,
                  ('additional replay', key))
    print('PASS. Plain Python trajectory checks:', len(set(cases)|set(extras)), 'distinct placements.')


def audit(data, replay):
    raw = ''.join(Path('counts/blank.txt').read_text(encoding='ascii').split())
    bits = bytes(map(int, raw))
    check(len(bits) == 10081, 'blank length')
    w = bits[9977:]
    costs = windows(bits, 9977, w)
    check(costs[0]==199 and costs[-1]==4542, 'blank checks')
    fixed = [(0, 0, 0, 9977, *costs, *(0,)*8)]
    positive = []
    for row in table(data/'representatives.csv.gz'):
        z = tuple(map(int, row))
        check(len(z)==18 and z[0] and z[0]&15 and z[0]&0x1111, 'representative fields')
        if z[12]:
            check(min(z[12:]) > 0 and z[10] in (1,10), 'positive increments')
            positive.append(z)
        else:
            check(not any(z[12:]) and z[10] in (0,1), 'constant increments')
            fixed.append(z)
    check(len(positive)==27, 'number of positive rays')
    root, = [z for z in positive if z[0]==0x453A]
    check(root[:3]==target(285) and root[4]==285 and root[12]==1 and
          root[10:12]==(1,220), 'winning root')
    laws = {int(row[0]): tuple(map(int,row[1:])) for row in table(data/'laws.csv')}
    check(set(laws)==set(range(6,11)), 'lengths')
    facts = json.loads((data/'thresholds.json').read_text(encoding='ascii'))
    advertised = {}
    tied = defaultdict(list)
    for row in table(data/'frontier.csv'):
        i = tuple(map(int, row[:2]))
        check(i not in advertised, 'duplicate budget')
        advertised[i] = tuple(row[2:])
    for row in table(data/'winners.csv'):
        i = tuple(map(int,row[:2]))
        check(row[2]==advertised[i][0], 'published score')
        tied[i].append(tuple(row[3:]))
    end = max(u[3] for u in laws.values())
    check(end>0, 'nontrivial simultaneous cutoff')
    joint = []
    all_cases = {}
    def record(z):
        check(all_cases.setdefault(z[:3], z[3:10]) == z[3:10], 'disagreeing coordinates')
    for r, (v, c, eq, t, h) in laws.items():
        check(t==eq and v>0 and t>0 and root[r+7]==v and
              coefficient(root,r)==v*root[4]+c, 'stated affine law')
        universal = max(coefficient(z,r)-v*z[4] for z in fixed + positive)
        check(h==universal and h==facts[str(r)]['optimal_global_additive_constant'],
              'global additive constant')
        for z in fixed + positive:
            if coefficient(z,r)-v*z[4]==universal:
                record(z)
        # Beyond the claimed threshold a fixed competitor is closest to
        # the proposed winner at its FIRST feasible budget in the tail.
        coverage = set()
        for z in fixed:
            n = max(t,z[4])
            score = coefficient(z,r)
            if score == v*n+c:
                check(z[:3]==target(n) and z[4]==n and z[10]==0 and n<285,
                      ('unexpected fixed tie',r,n))
                coverage.add(n)
                record(z)
            else:
                check(score < v*n+c, ('fixed overrun',r,n))
        check(coverage==set(range(t,285)), 'early winner coverage')
        for z in positive:
            if z==root:
                continue
            check(z[r+7]<=v*z[12] and coefficient(z,r)<v*z[4]+c, 'positive dominance')
        # Direct optimization independently for each budget. Only the
        # last feasible point of a positive family can maximize the score.
        possible = [z for z in fixed if z[4]<=t]
        strict = 0
        previous = -1
        for b in range(t+1):
            candidates = [z for z in possible if z[4]<=b]
            candidates.extend(level(z,(b-z[4])//z[12]) for z in positive if z[4]<=b)
            score = max(coefficient(z,r) for z in candidates)
            best = sorted(z for z in candidates if coefficient(z,r)==score)
            if b==t-1:
                check(score>v*b+c, 'threshold not sharp')
            if b==t:
                check(score==v*b+c and len(best)==1 and best[0][:3]==target(b), 'tail start')
            if b==end-1:
                joint.append({z[:3] for z in best})
            if b==t and t<=end-1:
                # In this case the joint cutoff was reached at or after
                # this length's tail, so the optimizer at end-1 is known.
                if t<end-1:joint.append({target(end-1)})
            for z in best:
                record(z)
            check(tied.pop((r,b))==list(map(describe,best)), ('tie list',r,b))
            kinds = [describe(z)[0] for z in best]
            rec = tuple(map(str,(score,int(score>previous),int(b==t),
                sum(s not in 'IO' for s in kinds),kinds.count('O'),int('I' in kinds),
                f'0x{best[0][0]:04X}',*best[0][1:3])))
            check(advertised.pop((r,b))==rec, ('frontier',r,b))
            strict+=score>previous
            previous=score
        record(level(root, max(t,285)+63-285))
        print('PASS. r',r,'inclusive endpoints 0..',t,'Pareto records',strict,
              'universal offset',h)
    check(not tied and not advertised, 'unexpected rows')
    check(len(joint)==5 and not set.intersection(*joint), 'joint cutoff')
    print('PASS. No simultaneous optimizer at B=',end-1,'unique common optimizer thereafter.')
    if replay:
        trace_all(all_cases, w, data)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=Path(__file__).resolve().parent/'data')
    p.add_argument('--replay',action='store_true')
    args=p.parse_args()
    audit(args.data, args.replay)
