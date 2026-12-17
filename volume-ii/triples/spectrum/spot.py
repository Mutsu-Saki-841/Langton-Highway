"""Read-only checks of the published inverse tables, with no project imports.

Assume the certified triple images, the individual missing fractions and the
first-volume results on U. Check the arithmetic consequences independently.
Run with Python 3.11+ in the two sibling checkouts. No orbit search.
"""
import gzip
import hashlib
import heapq
from fractions import Fraction
from math import gcd, isqrt, lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[2] / 'research/advance'
GAPS = '552e57bf1013e2af58f6f91e6e9f489eaca307ad1e988798696bf145fe6c1e3c'
SITES = '66125e35078120a763464539995d33c336c70fb26a2566590b9e249248996e07'
DENSITY = 'b25f8c7f07a300a755ac42ba05335507c416b068e88e000689c82030a17761fc'
TOTAL = '2bba9595bc4f1524a685b305dfa8094ee649f902e0ffb76195a9ac2738366a5c'


def check(ok, *msg):
    if not ok:
        raise ValueError(msg)


def data(path, digest):
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    check(hashlib.sha256(raw).hexdigest() == digest, 'wrong edition', path)
    return raw.splitlines()


def main():
    parents = [tuple(map(int, s.split())) for s in data(OLD / 'prescribe/triple/gaps.txt', GAPS)]
    check(len(parents) == 297 and len({r for r, a, p in parents}) == 161)
    for j, (r, a, p) in enumerate(parents):
        check(all((a-b) % gcd(p, q) for _, b, q in parents[:j]), 'overlap', j)

    classes = [{} for _ in parents]
    sha = hashlib.sha256()
    with gzip.open(HERE / 'sites.txt.gz', 'rb') as f:
        header = next(f)
        sha.update(header)
        check(header.split() == [b'full', GAPS.encode()])
        for row in f:
            sha.update(row)
            j, h, d = map(int, row.split(None, 3)[:3])
            check(0 <= j < len(parents) and 0 <= h < d, 'delayed or isolated', j)
            group = classes[j].setdefault(d, set())
            check(h not in group, 'duplicate', j, h, d)
            group.add(h)
    check(sha.hexdigest() == SITES, 'wrong sites')

    # No delayed starts. This test is exact for index t >= 0 and defines
    # the periodic extension for negative t.
    def missing(j, t):
        return all(t % d not in residues for d, residues in classes[j].items())

    def A(n):
        for j, (_, a, p) in enumerate(parents):
            t, rem = divmod(n-a, p)
            if rem == 0:
                return missing(j, t)
        return False

    lines = data(HERE / 'density.txt', DENSITY)
    check(len(lines) == 299 and lines[0] == b'FULL')
    period, total, hits = 1, Fraction(), 0
    starts, widths, heap = [], set(), []
    for j, (r, a, p) in enumerate(parents):
        fields = lines[2+j].decode('ascii').split()
        count = sum(map(len, classes[j].values()))
        hits += count
        L = lcm(*classes[j])
        check(count and list(map(int, fields[:-1])) == [j, r, a, p, count, count, 0, L], j)
        q = Fraction(fields[-1])
        check(0 <= q <= 1 and (L*q).denominator == 1, 'fraction', j)
        total += q / p
        if 1 in classes[j]:
            check(count == 1 and q == 0, 'complete row', j)
            continue
        check(q > 0)
        widths.add(r)
        period = lcm(period, p*L)
        # Give an actual missing index for every positive row. The bound
        # is a guard only. Exceeding it cannot establish full coverage.
        t = next((x for x in range(100001) if missing(j, x)), None)
        check(t is not None, 'increase search bound', j)
        if t == 0:
            starts.append((a, r, j))
        heap.append((a+p*t, r, j, t))
    check(hits == 217580 and len(heap) == 261 and len(widths) == 142)
    check(sorted(starts) == [(716254, 1203, 236), (1385300, 1086, 200)])
    print('rows', hits, 'parents', len(parents), 'first hits', len(parents)-len(starts),
          'complete', len(parents)-len(heap), 'incomplete', len(heap), 'widths', len(widths))
    # Merge in n order. A second miss on the same parent may come earlier
    # than the first miss on another one.
    heapq.heapify(heap)
    first = []
    while len(first) < 10:
        n, r, j, t = heapq.heappop(heap)
        first.append((n, r, j, t))
        _, a, p = parents[j]
        t += 1
        while not missing(j, t):
            t += 1
        heapq.heappush(heap, (a+p*t, r, j, t))
    check([n for n, r, j, t in first] == [716254, 1385300, 5529302, 8934498, 8939268,
                                          11617074, 12348702, 12350228, 12907366, 13770622])
    print('first ten missing triples on the parent progressions (n,r,j,t)', first)
    check(hashlib.sha256(str(total).encode('ascii')).hexdigest() == TOTAL)
    check(period % total.denominator == 0)
    print('sum of supplied row fractions divided by parent steps', total, float(total))
    print('period / reduced denominator', period // total.denominator)

    # For positive t and t=0 the stored congruences already apply exactly.
    # Check every extension to nonnegative n coming from a negative t.
    earlier = [a+p*t for _, a, p in parents for t in range(-(a//p), 0)]
    check(len(earlier) == 40 and not any(map(A, earlier)))
    two_rows = data(OLD / 'prescribe/two.txt',
                    '93b81ce5fcda219642f6665adaa561fd16e13cdc8352e7f68be332af13b5e91a')
    two = set(map(int, b' '.join(two_rows).split()))
    point = data(OLD / 'prices/small/pointwise.txt',
                 '2a22a58415213b96bb47c282829982d7cd230f5601336f795ed0ac234dd606bb')[-1]
    check(tuple(map(int, point.split())) == (210, 4, 4, 231) and not A(210))
    check(len(two) == 3354 and min(two) >= 211 and max(two) == 7501 and not A(7501))

    cert = (HERE / 'witnesses.txt').read_bytes().splitlines()
    check(cert[0].split() == [b'full', str(period).encode()])
    rest = period
    for row in cert[1:]:
        prime, n = map(int, row.split())
        check(prime >= 2 and rest % prime == 0, 'missing or duplicate factor', prime)
        check(all(prime % u for u in range(2, isqrt(prime)+1)), 'not prime', prime)
        while rest % prime == 0:
            rest //= prime
        check(n > 7501 and A(n) and not A(n + period//prime), 'bad separator', prime)
    check(rest == 1 and len(cert) == 208 and len(str(period)) == 634)
    print('least period digits', len(str(period)), 'distinct prime shifts checked', len(cert)-1)
    print('negative indices checked', len(earlier), 'A(210)=0 U(210)=4 A(7501)=0 U(7501)=2')
    print('least onsets for [U=4] and U', 211, 7502)
    print('PASS conditional on the images, row fractions and first-volume results')


if __name__ == '__main__':
    main()
