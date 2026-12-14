"""Finite checks for LONGWINDOWS.md. Python 3.10+, standard library only.

Run without flags to recompute and compare data/long-law.csv. Pass --save
to regenerate just that file. --at R r evaluates both simultaneous maxima.
"""
import argparse
from collections import Counter
from dataclasses import dataclass
import csv
import gzip
import io
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
OUT = DATA / 'long-law.csv'
R0 = 26484
W = ('1011000011011000011000011010000101111000010010000111'
     '1010000100001111010000101100111100110000110010110110')
PHASE = {(W+W)[i:i+20]: i for i in range(104)}
MOTION = ((0, 1), (1, 0), (0, -1), (-1, 0))
E0 = (142388, 125481, 141339, 128776, 125320,
      143616, 137776, 149312, 138972, 180588)
BASE_LENGTHS = (5229, 5989, 6005, 6565)
LO, WIDTH = 65, 40


def check(ok, why):
    if not ok:
        raise ValueError(why)


def words_and_bounds():
    """Check the published inputs. No attempt to rerun the entire census."""
    def read(name):
        with (DATA/name).open(encoding='ascii', newline='') as stream:
            return list(csv.DictReader(stream))

    words = {int(a['length']): a['least_rotation'] for a in read('cyclic-words.csv')}
    check(len(W) == 104 and len(PHASE) == 104, '20 letters must identify a phase')
    growth = {}
    for r in range(5, 105):
        good = {(W+W)[i:i+r] for i in range(104)}
        growth[r] = tuple(sum((z+z)[i:i+r] not in good for i in range(len(z)))
                          for z in (words[116], words[2752]))
    check(growth[5] == (1, 63) and growth[6][1] == 250 and growth[10] == (47, 1324)
          and growth[45] == (116, 2752), 'cyclic factors')
    check(min(g-10*v for v, g in growth.values()) == 53, 'slope difference')
    check(growth[11][1] == 1509, 'eleven-letter slope')

    with gzip.open(DATA/'shapes.csv.gz', 'rt', encoding='ascii') as stream:
        finite = [(int(row['max_base_E']), int(row['max_base_D']))
                  for row in csv.DictReader(stream) if row['group'] == '4x4']
    check(len(finite) == 57856 and tuple(map(max, zip(*finite))) == (320197, 173750),
          'finite bounds')
    profiles = Counter()
    for row in read('cycles.csv'):
        if row['group'] != '4x4':
            continue
        k, a, z, length, p, b, u, v, num = map(int, list(row.values())[1:])
        if u == v == 0:
            check(k == 1 and z == 0 and a <= length == (p+b)*104 <= 624,
                  'ordinary profile')
        elif u:
            check((k, a, z, length, p, b, u, v) == (1, 220, 47, 220, 1, 0, 1, 0),
                  'short profile')
        else:
            check((k, a, z, length, p, b, u, v) == (10, 6912, 1324, 6912, 2, 2, 0, 1),
                  'long profile')
        profiles[u, v] += num
    check(profiles == {(0, 0): 1832942, (1, 0): 17, (0, 1): 10}, 'branch counts')

    long_roots, short = {}, []
    for row in read('exceptional-branches.csv'):
        m, x, y, e, d, c, k = (int(row[t]) for t in ('mask', 'bx', 'by', 'E', 'D', 'c', 'k'))
        if m != 0x4238:
            short.append((e, d))
            continue
        t = (-146-x)//2
        q, j = divmod(t, 10)
        check((x, y) == (-146-2*t, -117-2*t) and q == int(j == 7), 'long anchor')
        check(e == E0[j] + 6912*q and c == LO and k == 10 and j not in long_roots,
              'long branch root')
        long_roots[j] = d
    check(len(short) == 17 and tuple(map(max, zip(*short))) == (49799, 20978),
          'short bounds')
    check(len(long_roots) == 10, 'missing long residue')
    return words[2752], growth, long_roots


@dataclass
class Trace:
    word: str                          # first E + 104 reads
    copies: list                       # (time, local state) for each strip departure
    arcs: dict                         # root entry -> (exit, shift, event range)


def replay(j, q):
    """Integer replay. Check the infinite suffix and the one-strip crossings."""
    t = 10*q+j
    e = E0[j]+6912*q
    copies = [[] for _ in range(q+1-int(j == 7))]   # empty only for the isolated seed
    hi = LO + WIDTH*len(copies)
    ink = {(i % 4-146-2*t, i//4-117-2*t) for i in range(16) if 0x4238 >> i & 1}
    check(all(-x-y >= hi for x, y in ink), 'initial ink touches a strip')
    x = y = direction = history = 0
    word, tile, arcs = [], set(), {}
    crossings = [[], []]
    entry = None
    for time in range(e+104):
        if time == e:
            old, start = ink.copy(), (x, y, direction)
        if time >= e:
            tile.add((x, y))
        h = -x-y
        if copies and time >= e-1:
            check(h >= hi, 'terminal crossing')
        b = int((x, y) in ink)
        inside = LO <= h < hi
        if inside:
            i = (h-LO)//WIDTH
            copies[i].append((time, (x+20*i, y+20*i, direction, history, b)))
        word.append('01'[b])
        ink.symmetric_difference_update({(x, y)})
        history = (history*2+b) & 511
        direction = (direction+1-2*b) % 4
        dx, dy = MOTION[direction]
        x, y = x+dx, y+dy
        if len(copies) == 1 and inside != (LO <= -x-y < hi):
            upper = int(max(h, -x-y) == hi)
            idx = len(crossings[upper])
            crossings[upper].append((x-y, direction, history))
            if not inside:
                check(entry is None and idx % 2 == upper, 'entry')
                entry, first = idx, len(copies[0])
            else:
                check(entry is not None and idx % 2 != upper and entry not in arcs, 'exit')
                arcs[entry] = idx, 2*upper-1, range(first, len(copies[0]))
                entry = None
    if len(copies) == 1:
        check(crossings[0] == crossings[1] and len(arcs) == len(crossings[0]) == 145,
              'root crossing records')

    word = ''.join(word)
    dx, dy = x-start[0], y-start[1]
    check(word[e:] in W+W and word[e-1] != word[e+103], 'onset or preceding mismatch')
    check(abs(dx) == abs(dy) == 2 and direction == start[2] and
          (not copies or dx+dy <= 0), 'tail displacement')
    # On every future read ray compare the two translated fields at E and E+104.
    diff = old ^ {(u-dx, v-dy) for u, v in ink}
    for x, y in tile:
        check(not any((u-x) % 2 == 0 and (u-x)*dx >= 0 and (u-x)*dy == (v-y)*dx
                      for u, v in diff), 'tail certificate')
    return Trace(word, copies, arcs)


@dataclass
class Circuit:
    bits: str
    shift: int
    events: list                       # (partial shift, index in the root strip)


def circuits(root, wave):
    """Start each orbit at its least entry label, as in cycles.cpp."""
    todo = root.arcs.copy()
    result = []
    while todo:
        first = idx = min(todo)
        shift = 0
        events = []
        while True:
            idx, step, block = todo.pop(idx)
            events.extend((shift, t) for t in block)
            shift += step
            if idx == first:
                break
        offsets = [s for s, _ in events]
        check(abs(shift) == 1 and max(offsets)-min(offsets) == 1, 'winding or span D')
        bits = ''.join(root.word[root.copies[0][t][0]] for _, t in events)
        if len(bits) == 1040:
            check(bits in W*11, 'standard circuit')
        else:
            check(len(bits) == 2752 and bits in wave+wave, 'nonstandard circuit')
        result.append(Circuit(bits, shift, events))
    check(Counter((len(c.bits), c.shift) for c in result) ==
          {(1040, -1): 2, (1040, 1): 2, (2752, 1): 1}, 'circuit profile')
    return result


def factor(trace, root, rings, matches):
    """Locate the complete lifted periods in their actual chronological order."""
    m = len(trace.copies)-1
    check(m >= 1, 'no full periods')
    for copy in trace.copies:
        check([event for _, event in copy] == [event for _, event in root.copies[0]],
              'strip log changed')
    blocks = []
    for ident, ring in enumerate(rings):
        offsets = [s for s, _ in ring.events]
        first = -min(offsets) if ring.shift == 1 else max(offsets)-m
        start = trace.copies[ring.shift*first + offsets[0]][ring.events[0][1]][0]
        end = start
        for z in range(first, first+m):
            for s, event in ring.events:
                i = ring.shift*z+s
                check(0 <= i <= m and trace.copies[i][event][0] == end, 'broken lifted path')
                end += 1
        check(trace.word[start:end] == ring.bits*m, 'wrong core word')
        blocks.append((start, end, ident))

    anchors = set()
    gaps = []
    last = 0
    for a, b, ident in sorted(blocks):
        check(last <= a, 'overlapping cores')
        gaps.append((trace.word[last:a], ident))
        last = b
        if len(rings[ident].bits) == 1040:
            owners = [(x, y) for x, y in matches if x <= a and b <= y]
            check(len(owners) == 1, 'standard core has no unique maximal extension')
            anchors.add(owners[0])
    check(len(anchors) == 4 and min(y-x for x, y in anchors) >= 5229,
          'the four cores must extend to different long matches')
    return gaps, trace.word[last:-104]


def short_lookup():
    """For each 19-bit prefix, record its longest matching length in 5..19."""
    table = bytearray(1 << 19)
    for r in range(5, 20):
        size = 1 << (19-r)
        for i in range(104):
            a = int((W+W)[i:i+r], 2)*size
            table[a:a+size] = bytes([r])*size
    return table


def measure(word, lookup):
    """Maximal matches beginning before E, including any overlap with the tail."""
    e = len(word)-104
    prev = start = None
    matches = []
    hist = [0]*20
    code = int(word[:18], 2)
    for i in range(e+1):
        if i < e:
            code = ((code << 1) | (word[i+18] == '1')) & ((1 << 19)-1)
            hist[lookup[code]] += 1
        phase = PHASE.get(word[i:i+20])
        if start is not None and phase != (prev+1) % 104:
            matches.append((start, i+19))
            start = None
        if phase is not None and start is None:
            start = i
        prev = phase
    check(start == e, 'infinite match should begin at E')
    counts = {r: sum(hist[:r]) for r in range(5, 20)}
    lengths = Counter(y-x for x, y in matches)
    for r in range(20, 105):
        counts[r] = e-sum(num*max(0, n-r+1) for n, num in lengths.items())
    return [(x, y) for x, y in matches if y-x >= 104], counts


def tails(j, q, r):
    """Exact count on residue j at lengths r >= 104."""
    losses = sum(max(0, a+104*(10*q+j)-r+1) for a in BASE_LENGTHS)
    return E0[j] + 6912*q - losses - (max(0, 242-r) if j == 2 else 0)


def verify_residue(j, wave, growth, d_root, lookup):
    base, signature = None, None
    for q in range(7):
        trace = replay(j, q)
        matches, counts = measure(trace.word, lookup)
        expected = [a+104*(10*q+j) for a in BASE_LENGTHS]
        if j == 2:
            expected.insert(0, 241)
        check(sorted(y-x for x, y in matches) == expected, ('maximal matches', j, q))
        check(counts[104] == tails(j, q, 104), 'formula at r=104')
        if q == 0:
            base = counts
        check(all(counts[r] == base[r] + q*g for r, (_, g) in growth.items()),
              ('affine counts through 104', j, q))
        if len(trace.copies) == 1:
            root = trace
            rings = circuits(root, wave)
            check(counts[10] == d_root, 'root defect count')
        elif len(trace.copies) > 1:
            current = factor(trace, root, rings, matches)
            if signature is not None:
                check(current == signature, 'order or exterior gap word changed')
            signature = current
        if q == 5:
            q5_lengths = sorted(y-x for x, y in matches)
    print(f'j={j}: root span D=1, q=0..6 verified, q=5 lengths', q5_lengths)
    return base


def verify_maximum(base, growth):
    """Integer endpoint checks for the half-line inequalities in LONGWINDOWS.md."""
    q0 = (R0-164)//20
    check(q0 == 1316 and base[9][5]+63*q0 == 86900 > (173750+1)//2,
          'finite and ordinary five-letter bound')
    check(base[9][6]+250*q0 > 173750, 'six through ten')
    check(53*R0-183*1324 > 20*20978, 'short branches through ten')
    check(1509*(R0-183) > 20*(320197+104*624+6*103), 'ordinary through 103')
    check((1509-10*116)*R0-183*1509 > 20*(49799+104**2+103), 'short through 103')
    check(E0[9]-sum(a+936+1 for a in BASE_LENGTHS) == 153052, 'long lower bound')
    check(20*153052 - 6912*183 > 20*89807, 'radius correction')
    check((2752-20*104)*R0+20*89807 > 20*(320197+104*624), 'ordinary at large r')
    check(2752 > 10*220 and 89807 > 49799, 'short at large r')
    check((6912-20*312)*R0 + 20*E0[9]-6912*183 > 20*320197, 'onset')
    check(E0[9]-max(E0[:9])-6912 == 24364 > 0, 'long residue comparison')
    check(6912-4*1040 == 2752, 'positive growth at large r')

    data = io.StringIO()
    table = csv.writer(data, lineterminator='\n')
    table.writerow(['r','d_V','d_G'] + [f'N_j{j}_q0' for j in range(10)] + ['margin'])
    margins = []
    for r, (v, g) in growth.items():
        row = [a[r] for a in base]
        margin = row[9]-max(row[:9])-g
        margins.append((margin, r))
        table.writerow([r, v, g, *row, margin])
    check(min(margins) == (746, 5), 'small-window residue comparison')
    return data.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', action='store_true', help='regenerate data/long-law.csv')
    parser.add_argument('--at', nargs=2, type=int, metavar=('R', 'r'),
                        help='evaluate H(R) and F_r(R) for R >= 26484 and r >= 5')
    args = parser.parse_args()
    if args.at and (args.at[0] < R0 or args.at[1] < 5):
        parser.error('the simultaneous theorem applies to R >= 26484 and r >= 5')
    wave, growth, roots = words_and_bounds()
    lookup = short_lookup()
    base = [verify_residue(j, wave, growth, roots[j], lookup) for j in range(10)]
    data = verify_maximum(base, growth)
    if args.save:
        OUT.write_bytes(data.encode('ascii'))
    else:
        check(OUT.read_text(encoding='ascii') == data, 'saved long-law.csv differs')
    print('PASS: ten long roots, 70 finite replays, 100 window lengths, simultaneous bounds.')
    if args.at:
        R, r = args.at
        q = (R-164)//20
        value = base[9][r]+growth[r][1]*q if r < 104 else tails(9, q, r)
        print(f'R={R} r={r} q={q} mask=0x4238 anchor=({-164-20*q},{-135-20*q})')
        print(f'H(R)={E0[9]+6912*q} F_r(R)={value}')


if __name__ == '__main__':
    main()
