"""Local proof tables for axial displacement four. Python 3.10+, no libraries.

A passage starts at the bottom of h rows, moving north. A word ends
just after its first step to the next row down. Only the three obstructions
quoted in AXIAL-THREE are needed. Bound a prefix rather than assuming all
passages fit. The period is greater than the cut; no cadence is assumed.
"""
from cycle_remainders import sample
from collections import Counter
from hashlib import sha256

D = ((0, 1), (1, 0), (0, -1), (-1, 0))
P = sample()[1] * 2
GOOD = {P[j:j+8] for j in range(104)}
OUTLIERS = {"01000010110110", "0110110101", "101111000010110110"}
CUT = 96


def require(b):
    if not b:
        raise ValueError("incomplete or inconsistent table")


def occ(x, y, c):
    return c ^ ((x+y) & 1)


def capacity(row):
    return all(sum(row.get(x-d, 0) for d in range(4)) <= 2 for x in row)


def data(path):
    initial = {}
    for x, y, h, c in path:
        initial.setdefault((x, y), occ(x, y, c))
    return initial


def row_change(path, row=-2):
    out = Counter()
    for x, y, h, c in path:
        if y == row:
            out[x] += 1-2*occ(x, y, c)
    q = 0
    profile = []
    for x in range(min(out), max(out)+1):
        q += out[x]
        profile.append(q)
    return q, min(profile), tuple(profile)


def passages(path, n):
    start = None
    for i, (x, y, h, c) in enumerate(path):
        if y != 1-n:
            continue
        if h == 0:
            require(start is None)
            start = i
        if (h+1+2*c) % 4 == 2:
            require(start is not None)
            yield path[start:i+1]
            start = None


def text(path):
    return ''.join(str(e[3]) for e in path)


def valid(path, height):
    # At every cut outside the top two rows. The unobserved cells can all
    # be set to occupation zero when testing a necessary upper bound.
    s = data(path)
    for y in (0, -1):
        r = {i: b for (i, j), b in s.items() if j == y}
        if not capacity(r):
            return False
        for seg in passages(path, 2):
            for i, j, h, c in seg:
                if j == y:
                    r[i] ^= 1
            if not capacity(r):
                return False
    if height == 3:
        return True
    # Conditional branch: W excursions are of the short two-turn kind.
    # Hence every complete three-row excursion has a conservative third row.
    base = {i: b for (i, j), b in s.items() if j == -2}
    if not capacity(base):
        return False
    changes = Counter()
    for seg in passages(path, 3):
        if text(seg) in OUTLIERS:
            return False
        for i, j, h, c in seg:
            if j == -2:
                changes[i] += 1-2*occ(i, j, c)
        q = 0
        for i in range(min(base), max(base)+1):
            q += changes[i]
            if q < 0 or q+sum(base.get(i-d, 0) for d in range(4)) > 2:
                return False
        require(q == 0)
    return True


def run(height):
    cells = {}
    path = []
    rows = {}
    visits = Counter()
    def rec(x, y, h, w):
        visits['nodes'] += 1
        if y > 0:
            return
        if y == -height or len(w) == CUT:
            if valid(path, height):
                require(y == -height)
                require(w not in rows)
                rows[w] = tuple(path)
            return
        old = cells.get((x, y))
        for c in (0, 1) if old is None else (old,):
            word = w+str(c)
            if len(word) >= 8 and word[-8:] not in GOOD:
                continue
            cells[x, y] = 1-c
            path.append((x, y, h, c))
            g = (h+1+2*c) % 4
            dx, dy = D[g]
            rec(x+dx, y+dy, g, word)
            path.pop()
        if old is None:
            cells.pop((x, y), None)
        else:
            cells[x, y] = old
    rec((height-1) & 1, 1-height, 0, '')
    print('height', height, 'nodes', visits['nodes'], 'words', len(rows),
          'longest', max(map(len, rows)), 'open', 0)
    print('sorted words SHA-256', sha256(''.join(w+'\n' for w in sorted(rows)).encode()).hexdigest())
    return rows


def main():
    small = run(3)
    exceptional = set()
    print('word | top-step | third-row total and prefix sums (from left)')
    for w, path in sorted(small.items()):
        d, least, profile = row_change(path)
        if d or least < 0:
            exceptional.add(w)
        label = ''.join('W' if c else 'E' for x, y, h, c in path if not y and h == 0)
        print(w, label or '-', d, *profile)
    require(exceptional == OUTLIERS and len(small) == 16)
    large = run(4)
    hist = Counter()
    print('four rows in the absence of the three stated exceptions')
    for w, path in sorted(large.items()):
        blocks = [text(seg) for seg in passages(path, 3)]
        require(all(s in small for s in blocks))
        print(w, *blocks)
        hist.update(blocks)
    print('subwords', sorted(hist.items()))
    require(len(large) == 28)
    for w in hist:
        for seg in passages(small[w], 2):
            if len(seg) == 2 and seg[0][-1] == 0:
                require(w == '100001')
        require(row_change(small[w])[0:2] == (0, 0))


if __name__ == '__main__':
    main()
