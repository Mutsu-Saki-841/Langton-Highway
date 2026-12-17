"""Consistency checks for *complete* single-shard DIRECT receipts.

These tests concern the format and necessary identities of the three
traversals. They do not rerun a walk or authenticate the producer.
The caller also checks the input hashes, the main shard, and every H
record against the corresponding deferred input digest.
"""
from contact_check import require as check

COMMON = "roots points strips deferred base rate steps".split()
NEAR = "minheight longest candidates sampled oracle".split()
LINE = "prefix suffix extensions trials min_height".split()
HIGH = ("sims reuse stopped dim0 dim1 dim2 dim3 "
        "split1 sent1 split2 sent2 split3 sent3 hash").split()


def controls(f, j, src, raw):
    """The shared contact checker can emit many groups. Here there is one."""
    u = src['unresolved']
    lines = raw.decode('ascii').splitlines()
    check(len(lines) == u + 2 and all(x.startswith('H ') for x in lines[:u]),
          'expected H* A OK', f, j)
    a, ok = (line.split() for line in lines[-2:])
    check(len(a) == 8 and a[:3] == ['A', str(f), str(j)] and len(ok) == 6
          and ok[0] == 'OK', 'aggregate target or completion shape', f, j)
    rows, pre, outside, slab, far = map(int, a[3:])
    parents, total, size, reads, last = map(int, ok[1:])
    # pair_trace stops after at least three periods plus the extra one.
    check(parents == rows == src['rows'] and size == u and total == pre
          and 416 * rows <= pre <= 3_000_000 * rows
          and min(outside, slab, far) >= 0, 'inconsistent A and OK totals', f, j)
    if u:
        # Each of the three distinct sites needs a read. Indexing starts at 0.
        check(2 <= last < 100_000_000 and last+1 + 3*(u-1) <= reads <= (last+1)*u,
              'impossible contact counts', f, j)
    else:
        check((reads, last) == (0, -1), 'contact without a handoff', f, j)


def counters(f, j, src, row, source):
    keys = COMMON + (NEAR if f == 0 else LINE if f < 3 else HIGH)
    check(set(row) == set(keys), 'missing or unrecognized DIRECT field',
          f, j, sorted(set(row) ^ set(keys)))
    check(all(v >= 0 for k, v in row.items() if k not in ('minheight', 'min_height')),
          'negative counter', f, j)
    roots, pts, strips, u, base, rate, steps = (row[k] for k in COMMON)
    check(roots > 0 and 0 < base <= 971_194 and rate <= min(base, 1460),
          'time or slope outside range', f, j)
    if f == 0:
        # Only an initial odd-time read can precede the 32-step blocks.
        h, longest, candidates, sampled, oracle = (row[k] for k in NEAR)
        check(pts == roots and strips == rate == u == 0 and -2098 <= h <= 0,
              'point counts or height', j)
        check(32 <= longest <= base and longest % 32 == base % 2 == 0
              and candidates >= roots and 32*candidates <= steps <= (longest+1)*roots
              and 1 <= sampled <= roots and oracle >= 136*sampled,
              'near block or scalar sample counts', j)
    elif f < 3:
        pre, suffix, extensions, trials, height = (row[k] for k in LINE)
        # A handed-off root tests exactly degrees 0,...,degree-1. Others
        # stop on or before degree 64, with at most ten trial degrees.
        degrees = [int(s.split()[3]) for s in source if s.startswith('U ')]
        check(len(degrees) == u and all(0 <= d <= 64 for d in degrees),
              'ray handoff degrees', f, j)
        pending, q = sum(degrees), pts + strips
        check(strips + u == roots and pending <= pts <= pending + 64*strips
              and strips <= trials <= min(10*strips, q-pending),
              'ray count, trial or degree mismatch', f, j)
        check(-2098 <= height <= 3071 and steps == pre+suffix
              and suffix % 32 == extensions % 104 == 0
              and 32*q <= suffix <= (base+32)*q
              and 0 < pre <= base*min(65*src['rows'], q),
              'ray prefix, suffix, extension or height mismatch', f, j)
    else:
        # Node conservation for the two- and three-parameter forests.
        l = [row[f'dim{d}'] for d in range(4)]
        split = [0] + [row[f'split{d}'] for d in range(1, 4)]
        sent = [0] + [row[f'sent{d}'] for d in range(1, 4)]
        r2, r3 = src['slab'] + src['outer'], 0
        if f == 4:
            r2, r3 = src['near'], r2
        check(l[3]+sent[3] == r3 and l[2]+sent[2] == r2+split[3]
              and l[1]+sent[1] == split[2] and l[0] == split[1] == pts
              and sum(sent) == u and sum(l[1:]) == strips,
              'surface node conservation', f, j)
        sims, stopped = row['sims'], row['stopped']
        check(row['reuse'] == split[2]+split[3]
              and sims == roots + sum(split) == pts + strips + u
              and stopped <= u and row['hash'] < 2**64, 'surface counters', f, j)
        # Stopped walks may run longer than the largest *completed* base.
        n = sims - stopped
        check(n > 0 and 312 <= base <= 800_000
              and base + 312*(n-1) <= steps <= base*n + 800_000*stopped,
              'surface clocks', f, j)
        dims = source[-6:-2]
        check(len(dims) == 4, 'missing dimension rows', f, j)
        for d, line in enumerate(dims):
            tag, *v = line.split()
            t = l[d] + sent[d] if d else 0
            check(tag == 'dim' and list(map(int, v)) == [d, t, split[d], l[d], sent[d]],
                  'independent high-dimensional branch counts', f, j, d)


def smoke_body(f, j, raw, selected, expected):
    """Check the origin and H records on a partial run; never make a receipt."""
    head, rest = raw.split(b'\n', 1)
    h = head.decode('ascii').split()
    check(h[:3] == ['DIRECT', str(f), str(j)] and len(h) % 2 == 1,
          'smoke target', f, j)
    row = dict(zip(h[3::2], map(int, h[4::2]), strict=True))
    keys = COMMON + (NEAR if f == 0 else LINE if f < 3 else HIGH)
    check(set(row) == set(keys) and len(h) == 2*len(keys)+3
          and row['deferred'] == len(expected), 'smoke header', f, j)
    controls(f, j, dict(rows=selected, unresolved=len(expected)), rest)
    seen = set()
    for line in rest.decode('ascii').splitlines()[:-2]:
        data = line.split()
        check(data[:3] == ['H', str(f), str(j)], 'smoke handoff', f, j)
        ordinal, d, *v = map(int, data[3:])
        check(ordinal in expected and ordinal not in seen
              and 0 <= d <= 3 and len(v) == 6+3*d, 'smoke H shape', f, j)
        seen.add(ordinal)
