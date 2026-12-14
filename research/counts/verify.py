"""Independent incidence counts for translated patches. Python >= 3.10."""
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
import argparse
import csv
import hashlib

HERE = Path(__file__).resolve().parent
H = 256
SLIM = ('1x12', '12x1', '2x6', '6x2')
SEVEN = ('3x5', '5x3')


def mask_if(box, predicate):
    return sum(1 << i for i, (x, y) in enumerate(box) if predicate(x, y))


def domain(group):
    """Required subsets all have to meet the shape."""
    w, h = map(int, group.split('x'))
    box = [(x, y) for y in range(h) for x in range(w)]
    required = [mask_if(box, lambda x, y: x == 0), mask_if(box, lambda x, y: y == 0)]
    if h > 4:
        required += [mask_if(box, lambda x, y: x == w-1), mask_if(box, lambda x, y: y >= 4)]
    if w > 4:
        required += [mask_if(box, lambda x, y: y == h-1), mask_if(box, lambda x, y: x >= 4)]
    return box, required


@cache
def polyominoes():
    """Grow fixed polyominoes by adjoining one edge-neighbor at a time."""
    shapes = {frozenset({(0, 0)})}
    family = set(shapes)
    for _ in range(6):
        grown = set()
        for s in shapes:
            boundary = {(x+u, y+v) for x, y in s
                        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))} - s
            for q in boundary:
                points = s | {q}
                x0, y0 = map(min, zip(*points))
                grown.add(frozenset((x-x0, y-y0) for x, y in points))
        shapes = grown
        family.update(shapes)
    return family


def growing_sevens(width, height):
    return {sum(1 << (x + width*y) for x, y in s) for s in polyominoes()
            if len(s) == 7 and tuple(map(max, zip(*s))) == (width-1, height-1)}


def check(ok, why):
    if not ok:
        raise ValueError(why)


@cache
def blank_support(cutoff):
    """Check a proposed turn word by visit parity, including its infinite tail."""
    word = ''.join((HERE / 'blank.txt').read_text(encoding='ascii').split())
    check(len(word) == 9977 + 104 and set(word) == {'0', '1'}, 'bad word')
    x = y = 0
    dx, dy = 0, 1
    path = []
    for c in word:
        if len(path) == 9977:
            pose = x, y, dx, dy
        path.append((x, y))
        dx, dy = (dy, -dx) if c == '0' else (-dy, dx)
        x, y = x + dx, y + dy
    check((x + 2, y + 2, dx, dy) == pose, 'wrong displacement')
    prefix, tile = path[:9977], path[9977:]
    pre, block = Counter(), Counter(tile)
    for q, c in zip(prefix, word):
        check(pre[q] % 2 == int(c), 'bad prefix parity')
        pre[q] += 1

    top = max(-x - y for x, y in path)
    check(top < H and cutoff - 4 > top, 'cut too early for tail stabilization')
    support = set(prefix)
    for j, (x, y) in enumerate(tile):
        earlier = tile[:j].count((x, y))
        # At p_j + n v the earlier complete blocks contribute the sum
        # of block[p_j + d v] over 1 <= d <= n. It stabilizes past top.
        while -x - y < cutoff:
            q = x, y
            check((pre[q] + earlier) % 2 == int(word[9977 + j]), 'bad tail parity')
            support.add(q)
            x, y = x - 2, y - 2
            earlier += block[x, y]
    return support, set(tile)


def incidences(box):
    """One record per anchor, then one record per possible transverse offset."""
    mx, my = box[-1]
    cutoff = H + mx + my
    support, tile = blank_support(cutoff)
    xs, ys = zip(*support)
    anchors = []
    for x in range(min(xs) - mx, max(xs) + 1):
        for y in range(min(ys) - my, max(ys) + 1):
            if -x - y >= cutoff:
                continue
            hit = mask_if(box, lambda i, j: (x + i, y + j) in support)
            if hit:
                near = mask_if(box, lambda i, j: -x - y - i - j < H)
                anchors.append((x, y, hit, near))

    # The tile contains both x parities at each transverse offset.
    offsets = {x - y for x, y in tile}
    check({(x - y, x % 2) for x, y in tile} ==
          {(d, r) for d in offsets for r in (0, 1)}, 'missing parity')
    lanes = [mask_if(box, lambda i, j: d + i - j in offsets)
             for d in range(min(offsets) - mx, max(offsets) + my + 1)]
    print(f'blank cells={len(support)} anchors={len(anchors)} '
          f'hit masks={len({r[2] for r in anchors})}')
    return anchors, lanes


def transpose(n, masks):
    """For each box site, a bit vector of records containing it."""
    return [sum(1 << j for j, m in enumerate(masks) if m & (1 << i))
            for i in range(n)]


def counts(box, required, anchors, lanes, sevens):
    n = len(box)
    # Inclusion-exclusion over all ways to miss a required subset.
    terms = [(1, 0)]
    for req in required:
        terms += [(-sign, mask | req) for sign, mask in terms]

    def avoiding(forbidden):
        if sevens is not None:
            return sum(not (m & forbidden) for m in sevens)
        return sum(sign * (1 << (n - (mask | forbidden).bit_count())) for sign, mask in terms)

    # Count first by anchor. Contact and the near-height condition may
    # be witnessed by DIFFERENT sites. Incorporate both by inclusion-exclusion.
    total = avoiding(0)
    layers = Counter()
    for x, y, a, b in anchors:
        layers[max(H - 1, -x - y)] += total - avoiding(a) - avoiding(b) + avoiding(a | b)
    expected_rays = 2 * sum(total - avoiding(m) for m in lanes)

    # Count a second time by shape. Bit j names exactly the j-th anchor.
    hit = transpose(n, [a for x, y, a, b in anchors])
    near = transpose(n, [b for x, y, a, b in anchors])
    lane = transpose(n, lanes)
    result = {}
    digest = hashlib.sha256()
    for m in range(1, 1 << n):
        if not all(m & req for req in required):
            continue
        if sevens is not None:
            if m.bit_count() != 7 or components([s for i, s in enumerate(box) if m >> i & 1], 1) != 1:
                continue
        a = b = c = 0
        for i in range(n):
            if m & (1 << i):
                a |= hit[i]
                b |= near[i]
                c |= lane[i]
        direct = a & b
        digest.update(direct.to_bytes((len(anchors) + 7) // 8, 'little'))
        result[m] = direct.bit_count(), 2 * c.bit_count()
    check(len(result) == total, 'shape total')
    if sevens is not None:
        check(result.keys() == sevens, 'grown and filtered heptominoes differ')
    check(sum(t[0] for t in result.values()) == layers.total(), 'direct total')
    check(sum(t[1] for t in result.values()) == expected_rays, 'ordinary ray total')
    print(f'shapes={total} direct={layers.total()} ordinary rays={expected_rays}')
    print('anchor layers (first includes lower layers):', sorted(layers.items()))
    print('direct incidence SHA-256:', digest.hexdigest())
    return result


def check_stats(root, counts, partial):
    """Read only completed chunks if a run is still in progress."""
    seen = set()
    subtotal = 0
    for p in sorted(root.rglob('stats-*.csv')):
        if partial and not (p.parent / 'summary.txt').exists():
            continue
        with p.open(newline='', encoding='ascii') as f:
            for r in csv.DictReader(f):
                m = int(r['mask'])
                n = int(r['direct']) - int(r['extra'])
                check(m not in seen and m in counts and not int(r['missing'])
                      and counts[m][0] == n, f'{p} mask {m} got {n}, expected {counts.get(m)}')
                seen.add(m)
                subtotal += n
    check(partial or len(seen) == len(counts), 'incomplete direct census')
    print(f'direct CSV matched={len(seen)}/{len(counts)} subtotal={subtotal}')


def components(sites, radius_squared):
    left = set(sites)
    n = 0
    while left:
        n += 1
        stack = [left.pop()]
        while stack:
            x, y = stack.pop()
            add = {(a, b) for a, b in left if (a-x)**2 + (b-y)**2 <= radius_squared}
            left -= add
            stack.extend(add)
    return n


def exceptional(root, counts, box):
    """Classify positive defect slopes in supplied data. No dynamical check."""
    groups = defaultdict(list)
    rows = Counter()
    paths = sorted(root.glob('rays-*.csv'))
    check(paths, 'missing ray tables')
    for p in paths:
        with p.open(newline='', encoding='ascii') as f:
            data = csv.reader(f)
            check(next(data) == 'mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k'.split(','),
                  f'unexpected columns in {p}')
            for r in data:
                m = int(r[0])
                rows[m] += 1
                if r[10] == '0' and r[13] == '1':
                    continue
                x, y, delay, extra, k = (int(r[i]) for i in (1, 2, 9, 10, 13))
                groups[m, x-y, x % 2].append((x, y, delay, extra, k))
    print(f'subdivided rows={rows.total()}')
    table = []
    for (m, d, parity), parts in sorted(groups.items()):
        k = len(parts)
        rows[m] -= k - 1
        check(all(row[-1] == k for row in parts) and
              len({x % (2*k) for x, *_ in parts}) == k, f'incomplete subdivision at {m}')
        check(len({row[2:] for row in parts}) == 1, f'unlike increments at {m}')
        x, y, delay, extra, _ = max(parts)
        if extra == 0:
            continue
        sites = [s for i, s in enumerate(box) if m & (1 << i)]
        w, h = (max(axis) + 1 for axis in zip(*sites))
        table.append((f'0x{m:04X}', x, y, k, delay, extra, w, h, len(sites),
                      components(sites, 1), components(sites, 2)))
    check(rows == Counter({m: pair[1] for m, pair in counts.items()}), 'ray counts by mask')
    print(f'positive rays={len(table)} distinct shapes={len({r[0] for r in table})}')
    if not table:
        return table
    for label, column in [('box', slice(6, 8)), ('cells', 8), ('components4', 9), ('components8', 10)]:
        print(label, sorted(Counter(row[column] for row in table).items()))
    return table


def write_table(path, header, rows):
    with path.open('w', encoding='ascii', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header.split(','))
        writer.writerows(rows)


def audit(group, out, direct, rays, partial):
    print(f'[{group}]')
    box, required = domain(group)
    anchors, lanes = incidences(box)
    sevens = growing_sevens(*map(int, group.split('x'))) if group in SEVEN else None
    by_mask = counts(box, required, anchors, lanes, sevens)
    if direct:
        check_stats(direct, by_mask, partial)
    if out:
        out.mkdir(parents=True, exist_ok=True)
        write_table(out / 'anchors.csv', 'bx,by,hit,near', anchors)
        write_table(out / 'by-mask.csv', 'mask,direct,ordinary_rays',
                    ((m, *pair) for m, pair in by_mask.items()))
    if rays:
        table = exceptional(rays, by_mask, box)
        if out:
            write_table(out / 'exceptional.csv',
                        'mask,bx,by,k,delay,extra,width,height,mass,components4,components8', table)
    return by_mask


def totals(tables):
    """Summarize the combined domain and check that all small polyominoes occur."""
    groups = defaultdict(Counter)
    connected = set()
    for group, table in tables.items():
        box, _ = domain(group)
        for m, (direct, rays) in table.items():
            sites = frozenset(s for i, s in enumerate(box) if (m >> i) & 1)
            w, h = (max(axis) + 1 for axis in zip(*sites))
            tags = ['all']
            for size in (11, 12):
                if w*h <= size:
                    tags.append(f'area <= {size}')
            if len(sites) <= 7 and components(sites, 1) == 1:
                check(sites not in connected, 'repeated polyomino')
                connected.add(sites)
                tags += ['connected <= 7', f'connected = {len(sites)}']
            for tag in tags:
                groups[tag].update(shapes=1, direct=direct, rays=rays)
    check(connected == polyominoes(), 'missing polyomino')
    for tag, data in sorted(groups.items()):
        print(tag, dict(data))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--direct', type=Path, help='tree containing direct stats-*.csv files')
    p.add_argument('--partial', action='store_true', help='allow a subset of completed chunks')
    p.add_argument('--rays', type=Path, help='directory with rays-*.csv')
    p.add_argument('--out', type=Path, help='optional output directory for CSV tables')
    p.add_argument('--slim', nargs='?', const='', metavar='ROOT',
                   help='include four narrow boxes, optionally checking CSV files under ROOT')
    p.add_argument('--seven', nargs='?', const='', metavar='ROOT',
                   help='include tight 3x5 and 5x3 heptominoes, optionally checking CSV files')
    opt = p.parse_args()
    tables = {'4x4': audit('4x4', opt.out, opt.direct, opt.rays, opt.partial)}
    for groups, supplied in ((SLIM, opt.slim), (SEVEN, opt.seven)):
        if supplied is None:
            continue
        root = Path(supplied) if supplied else None
        for group in groups:
            tables[group] = audit(group, opt.out / group if opt.out else None,
                                  root / (group + '-direct') if root else None,
                                  root / (group + '-rays') if root else None, opt.partial)
    if len(tables) == 7:
        totals(tables)


if __name__ == '__main__':
    main()
