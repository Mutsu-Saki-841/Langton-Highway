"""Continuation catalogue, from the actual closing leaves.

Read-only. First run ../connections/replay.py on the same budget, to verify
the leaves including the frontier and all prehistory clearance conditions.
This script measures the resulting infinite words and their sharp examples.
"""
import gzip
import sys
import hashlib
import re
from pathlib import Path
from collections import defaultdict, Counter
from reverse_limit import W, check

FOLDER = Path(__file__).resolve().parents[1] / 'connections'
TWO = W * 2
GOOD = {r: {TWO[i:i+r] for i in range(104)} for r in (8, 9, 20, 21)}
C = W[64:] + W * 40
STEP = (10000, 1, -10000, -1)  # all positions stay within ±5000 on both axes


def phase_costs():
    out = []
    for i in range(104):
        z = h = 0
        marked = set()
        expense = []
        for j, b in enumerate((W * 6)[i:i+416]):
            if z not in marked and b == '1':
                expense.append(j)
            marked.add(z)
            h = (h + (1 if b == '0' else -1)) % 4
            z += STEP[h]
        out.append((len(expense), max(expense)))
    check((len(GOOD[20]), min(x for x, y in out), max(x for x, y in out),
           sum(x for x, y in out), max(y for x, y in out)) == (104, 11, 22, 1676, 115),
          'phase costs')
    return out


def cuts(word):
    # Finite first-black costs c(i,len(word)), as a reverse scan.
    z = h = 0
    sites = []
    for b in word:
        sites.append(z)
        h = (h + (1 if b == '0' else -1)) % 4
        z += STEP[h]
    cost = peak = 0
    seen = {}
    for z, b in zip(reversed(sites), reversed(word)):
        v = b == '1'
        old = seen.get(z)
        if old is not None:
            check(old != v, 'repeat')
            cost -= old
        cost += v
        seen[z] = v
        peak = max(peak, cost)
    return cost, peak


def metrics(phase, word):
    # Translate time by one complete period so the last incoming phase
    # zero has index 104 here. Time of the first difference is j.
    v = W + W[:phase] + word
    j = 104 + phase
    t = len(v) - 728
    check(v[t:] == W * 7 and W[phase] == '0' and v[j] == '1', 'first change')
    e = t
    while e > 0 and v[e-1] == W[(e-1-t) % 104]:
        e -= 1
    check(e >= j - 19 and e > 0, 'insufficient left context')
    bad = {}
    for r in (8, 9, 21):
        bad[r] = sum(v[k:k+r] not in GOOD[r] for k in range(j-r+1, t))
    check(bad[8] == 0 and bad[9] > 0 and bad[21] > 0, 'defects')
    return e-j, bad[9], bad[21]


def compute(budget, deep):
    check(20 <= budget <= 24, 'budget')
    src = (FOLDER if budget <= 21 else Path(__file__).resolve().parent) / f'q{budget}'
    print('phase census (cost, last first-black offset) phase 64:', phase_costs()[64])
    records = defaultdict(list)
    witness = {}
    phase_hist = Counter()
    sample = {}
    leaf_count = 0
    depth = low = 0
    signature = hashlib.sha256()
    for shard in range(3):
        report = (src / f'run-{shard}.txt').read_text(encoding='ascii')
        d, f = map(int, re.search(r'max length (\d+).*lower bound f (-?\d+)', report).groups())
        depth = max(d, depth)
        low = min(f, low)
        with gzip.open(src / f'leaves-{shard}.txt.gz', 'rt', encoding='ascii') as stream:
            for line in stream:
                p, u, c, t, word = line.split()
                j, h, q, n = map(int, (p, u, c, t))
                check(len(word) == n < 3500, 'length')
                e, n9, n21 = metrics(j, word)
                peak = -1
                if deep:
                    initial, peak = cuts(C + W[:j] + word)
                    check(initial == 22 + q and peak >= initial, 'seed')
                records[q].append((e, n9, n21, peak))
                phase_hist[j] += 1
                for label, v in [('delay', e), ('nine', n9), ('twenty-one', n21)]:
                    if label not in witness or v > witness[label][0]:
                        witness[label] = (v, j, q, h, word[:-728])
                sample.setdefault(q, (j, h, word[:-728]))
                leaf_count += 1
                signature.update(f'{q} {j} {h} {word[:-728]} {e} {n9} {n21}\n'.encode('ascii'))
    print('extra  count  min(E-j) max(E-j) max N9  max N21  peaks if --all-cuts')
    for c, entries in sorted(records.items()):
        check(11 <= c <= budget, 'terminal cost')
        print(c, len(entries), min(v[0] for v in entries), *(max(v[k] for v in entries) for k in (0,1,2)),
              dict(sorted(Counter(v[-1] for v in entries).items())) if deep else '')
    print('leaves', leaf_count, 'max-depth', depth, 'low f >=', low)
    print('first difference phases', dict(sorted(phase_hist.items())))
    for label, (v, j, c, h, b) in witness.items():
        print(label, v, 'phase', j, 'extra', c, 'heading', h, 'before W^7:', b or '(empty)')
    print('sha256 of canonical rows in search order', signature.hexdigest())


if __name__ == '__main__':
    compute(int(sys.argv[1]) if len(sys.argv)>1 else 20, '--all-cuts' in sys.argv)
