"""Merge exact-N5 onset maxima produced by the full-from-zero verifier.

For e(b) the cost is exactly N5=b.  For H(B) the cost is at most B.
This module is invoked by review.py after the full pointwise audit.
"""
from __future__ import annotations
import csv
import gzip
import io
import json


def require(test, label):
    if not test:
        raise ValueError(label)


def emit(data, name, table, write):
    raw = table.encode('ascii')
    dest = data / name
    if name.endswith('.gz'):
        if write:
            with dest.open('wb') as g, gzip.GzipFile(filename='', mode='wb', fileobj=g,
                                                    mtime=0, compresslevel=6) as out:
                out.write(raw)
        else:
            with gzip.open(dest, 'rb') as f:
                require(f.read() == raw, name)
    elif write:
        dest.write_bytes(raw)
    else:
        require(dest.read_bytes() == raw, name)


def csvtext(rows):
    f = io.StringIO(newline='')
    csv.writer(f, lineterminator='\n').writerows(rows)
    return f.getvalue()


class Onsets:
    def __init__(self):
        self.tops = {'E': {}, 'A': {}}

    def offer(self, kind, b, e, m, x, y):
        store = self.tops[kind]
        if b not in store or e > store[b][0]:
            store[b] = (e, [(m, x, y)])
        elif e == store[b][0]:
            store[b][1].append((m, x, y))

    def audit(self, data, write):
        single, roots = self.tops['E'], self.tops['A']
        with gzip.open(data/'counts.csv.gz', 'rt', encoding='ascii', newline='') as f:
            groups = {int(row['N5']): tuple(int(row[k]) for k in
                      ('singletons', 'ordinary', 'positive')) for row in csv.DictReader(f)}
        require(set(single) == {b for b, h in groups.items() if h[0]}, 'singleton bins')
        require(set(roots) == {b for b, h in groups.items() if h[1]+h[2]}, 'root bins')
        require(min(single) == 0 and min(roots) == 199, 'onset lower endpoint')
        cohorts = [('group', 'N5', 'E', 'mask', 'x', 'y')]
        for key, store in self.tops.items():
            for n, (e, points) in sorted(store.items()):
                require(0 < len(points) <= (groups[n][0] if key=='E' else sum(groups[n][1:])),
                        'onset ties')
                points.sort()
                for p in points:
                    cohorts.append((key, n, e, *p))
        emit(data, 'onset-bins.csv.gz', csvtext(cohorts), write)

        flat = {}
        positive = []
        with gzip.open(data/'representatives.csv.gz', 'rt', encoding='ascii', newline='') as f:
            lines = csv.reader(f)
            next(lines)
            for row in lines:
                m, x, y, e, b, *z = map(int, row)
                k, delay, d = z[5:8]
                if k and d:
                    positive.append((m, x, y, e, b, k, delay, d))
                elif k:
                    flat.setdefault(b, (m, x, y, e, delay))
        require(set(flat) == {b for b, h in groups.items() if h[1]} and len(positive) == 27,
                'infinite families')
        m0, x0, y0, E0, b0, k0, v, d0 = next(z for z in positive if z[0] == 0x453A)
        C = E0 - v*b0
        require((b0, k0, v, d0, C) == (285, 1, 220, 1, -37653), 'target onset law')
        for m, x, y, e, b, k, delay, d in positive:
            if m != m0:
                require(e-v*b < C and delay <= v*d, 'growth competitor')
        # At an exact budget there are two alternatives. An ordinary ray
        # is already unbounded. Otherwise all positive levels can be
        # inspected by one divisibility test per base.
        cutoff = max(groups)+1
        require(cutoff > b0 and min(flat) == 199, 'exact onset support')
        full = [('N5', 'isolated_E', 'iso_mask', 'iso_x', 'iso_y',
                 'root_E', 'root_mask', 'root_x', 'root_y',
                 'base_E', 'base_mask', 'base_x', 'base_y',
                 'actual_E', 'type', 'mask', 'x', 'y', 'delay', 'ordinary_rays')]
        exact = {}
        bounded = [('B', 'H', 'strict_record', 'N5', 'mask', 'x', 'y')]
        best = -1
        co = []
        failures = []
        for n in range(cutoff+1):
            cols = [n]
            joined = []
            choices = []
            for key, store in self.tops.items():
                if n not in store:
                    cols.extend(['']*4)
                    continue
                e, pts = store[n]
                cols.extend([e, *pts[0]])
                joined.append((e, pts[0]))
                if key == 'E':
                    choices.extend((e, p, 'P', 0) for p in pts)
            if joined:
                e, p = min(joined, key=lambda a: (-a[0], a[1]))
                cols.extend([e, *p])
            else:
                cols.extend(['']*4)
            if n < 199:
                old = best
                for e, p, _, _ in choices:
                    if e > best:
                        best, co = e, [(n, *p)]
                    elif e == best:
                        co.append((n, *p))
                require(co, 'infeasible at-most budget')
                for point in co:
                    bounded.append((n, best, int(best>old), *point))
            if n in flat:
                m, x, y, e, delay = flat[n]
                cols.extend(['inf', 'O', m, x, y, delay, groups[n][1]])
                exact[n] = 'inf'
            else:
                for m, x, y, e, b, k, delay, d in positive:
                    t, rem = divmod(n-b, d)
                    if t >= 0 and rem == 0:
                        choices.append((e+t*delay, (m, x-2*k*t, y-2*k*t),
                                        'V' if k == 1 else 'G', delay))
                require(choices, 'infeasible exact budget')
                e, p, kind, delay = min(choices, key=lambda a: (-a[0], a[1]))
                cols.extend([e, kind, *p, delay, 0])
                exact[n] = e
            if exact[n] != v*n+C or n in flat or p != (m0, 425-2*n, 454-2*n) or \
               sum(e == exact[n] for e, *_ in choices) != 1:
                failures.append(n)
            full.append(cols)
        t = max(failures)+1
        require(t == 1+max(flat) and b0 <= t <= cutoff, 'sharp exact onset threshold')
        emit(data, 'onset-exact.csv.gz', csvtext(full), write)
        emit(data, 'onset-frontier.csv', csvtext(bounded), write)
        summary = dict(at_most_infinite_from=min(flat), at_most_H198=best,
                       at_most_H198_winner_count=len(co),
                       at_most_H198_first_N5_mask_x_y=co[0],
                       exact_infinite_at=len(flat), exact_last_infinite=max(flat),
                       exact_tail_from=t, exact_tail_slope=v, exact_tail_intercept=C,
                       exact_tail_mask=m0, exact_tail_anchor_at_threshold=[425-2*t, 454-2*t],
                       exact_table_through=cutoff)
        emit(data, 'onset-thresholds.json', json.dumps(summary, sort_keys=True, indent=2)+'\n', write)
        print('PASS. H(198)=', best, ', H(199)=inf. Sharp exact-cost onset law from', t)
