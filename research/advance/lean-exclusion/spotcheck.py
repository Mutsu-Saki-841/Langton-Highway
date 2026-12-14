"""Independent short check of the mathematical guide, using only Python.

Input: the displayed word and the eighteen lines of PROOF.md.
No Lean source, JSON trace, executable checker or proof object is read.
This reconstructs exact *domain sizes* and individual witnesses. It does
not exhaust the trajectories in those finite domains. For that run check.py.
"""
from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = ((0, 1), (1, 0), (0, -1), (-1, 0))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inputs():
    text = (HERE / "PROOF.md").read_text(encoding="utf-8")
    word, = re.findall(r"^([01]{104})$", text, re.M)
    data = []
    for line in text.splitlines():
        if not line.startswith("| ") or "0x" not in line:
            continue
        i, mask, m, xy, shift, e, f, g = [v.strip(" `") for v in line.split("|")[1:-1]]
        x, y = map(int, xy.strip("()").split(","))
        data.append((int(mask, 16), int(m), (x, y), int(e), int(f), int(g)))
    require(len(data) == 18, "row count")
    return word, data


class Ant:
    def __init__(self, cells):
        self.ink = set(cells)
        self.x = self.y = self.d = 0

    def walk(self, n, positions=False):
        word, path = [], []
        ink = self.ink
        x, y, d = self.x, self.y, self.d
        for _ in range(n):
            if positions:
                path.append((x, y))
            if (x, y) in ink:
                ink.remove((x, y))
                word.append("1")
                d = (d - 1) % 4
            else:
                ink.add((x, y))
                word.append("0")
                d = (d + 1) % 4
            dx, dy = STEPS[d]
            x, y = x + dx, y + dy
        self.x, self.y, self.d = x, y, d
        return "".join(word), path


def cyclic(word, n):
    return {(word + word)[i:i+n]: i for i in range(len(word))}


def certify(ant, word):
    """Check a forward-invariant tail at the current time, in any phase.

    If a 104-step walk reads Q, moves by v and restores the heading,
    and old(x) = new(x+v) on the set of all future query sites
        {p_i + j v : 0 <= i < 104, j >= 0},
    translation transports this entire period and the same condition to
    the next one. A single label is the cross product with v and x mod 2.
    Since |vx|=|vy|=2, equal labels are exactly full v-lines. On each
    such line all sites from the earliest *spatial* departure onward
    belong to the query set. Both black supports are finite.
    """
    old = ant.ink.copy()
    x0, y0, d0 = ant.x, ant.y, ant.d
    text, path = ant.walk(104, positions=True)
    phase = cyclic(word, 104).get(text)
    require(phase is not None and d0 == ant.d, "cyclic word or heading")
    dx, dy = ant.x - x0, ant.y - y0
    require(abs(dx) == abs(dy) == 2, "period displacement")

    def label(x, y):
        return x * dy - y * dx, x % 2

    first = {}
    for x, y in path:
        k = label(x, y)
        first[k] = min(first.get(k, x * dx), x * dx)
    for x, y in old ^ {(x - dx, y - dy) for x, y in ant.ink}:
        k = label(x, y)
        require(k not in first or x * dx < first[k], f"tail disagreement at {(x,y)}")
    return phase, text, path, (dx, dy)


def counts(ant, e, word):
    prefix, _ = ant.walk(e)
    phase, block, _, _ = certify(ant, word)
    # The 20-bit words distinguish phases. An earlier onset would
    # necessarily make the preceding bit the predecessor of this phase.
    require(e == 0 or prefix[-1] != word[(phase - 1) % 104], "onset is not earliest")
    bits = prefix + block
    result = []
    for r in (5, 10):
        legal = cyclic(word, r)
        result.append(sum(bits[i:i+r] not in legal for i in range(e)))
    return tuple(result)


def blank(word):
    a = Ant([])
    bits, path = a.walk(9977, positions=True)
    phase, _, tile, v = certify(a, word)
    require(phase == 0 and v == (-2, -2) and bits[-1] != word[-1], "blank origin")
    require(min(-x-y for x, y in tile) >= 0, "height of the standard tile")
    _, rest = a.walk(71 * 104, positions=True)
    trace = path + tile + rest
    require(len(trace) == 17465, "blank prefix length")
    return set(trace)


def anchored(s):
    a = min(x for x, y in s)
    b = min(y for x, y in s)
    return frozenset((x - a, y - b) for x, y in s)


def connected():
    out = [{frozenset([(0, 0)])}]
    for _ in range(6):
        layer = set()
        for s in out[-1]:
            rim = {(x + i, y + j) for x, y in s for i, j in STEPS} - s
            layer.update(anchored(s | {q}) for q in rim)
        out.append(layer)
    require([len(s) for s in out] == [1, 2, 6, 19, 63, 216, 760], "connected layers")
    return set().union(*out[:6]), out[6]


def rectangle(w, h):
    # Bits in a row are consecutive. For w=4 this matches the displayed masks.
    left = sum(1 << (j * w) for j in range(h))
    bottom = (1 << w) - 1
    sites = [(i % w, i // w) for i in range(w*h)]
    return {frozenset(q for i, q in enumerate(sites) if m & (1 << i))
            for m in range(1, 1 << (w*h)) if m & left and m & bottom}


def candidates(shape, blank_sites):
    near, rays = set(), set()
    for i, j in shape:
        for x, y in blank_sites:
            u, v = x - i, y - j
            if -u - v < 272:
                near.add((u, v))
            else:
                k = (-u - v - 272) // 4
                rays.add((u + 2*k, v + 2*k))
    return near, rays


def census(sites):
    six, seven = connected()
    square = rectangle(4, 4)
    # Deliberately enumerate *every* admissible positive integral box.
    catalogue = square | six | seven
    for w in range(1, 13):
        for h in range(1, 12 // w + 1):
            catalogue.update(rectangle(w, h))
    offsets = set().union(*catalogue)
    # The union over local black cells commutes with both filtering
    # and normalization. Each bit is one anchor or one ray root.
    columns = {}
    indices = {}

    def pack(s):
        return sum(1 << indices.setdefault(q, len(indices)) for q in s)

    for q in offsets:
        near, rays = candidates([q], sites)
        columns[q] = pack(near), pack(rays)
    sizes = {}
    for s in catalogue:
        a = b = 0
        for q in s:
            x, y = columns[q]
            a |= x
            b |= y
        sizes[s] = a.bit_count(), b.bit_count()

    def check(name, shapes, expected):
        observed = (len(shapes), sum(sizes[s][0] for s in shapes), sum(sizes[s][1] for s in shapes))
        require(observed == expected, f"{name} {observed}")
        print(f"{name:16} {observed[0]:8,} shapes  {observed[1]:12,} direct  {observed[2]:9,} rays")

    check("connected <=6", six, (307, 1054012, 8742))
    check("connected =7", seven, (760, 2716587, 22844))
    check("square", square, (57856, 215079866, 1832960))
    check("union", catalogue, (67766, 255403993, 2192508))
    return six | seven, square


def decode(m):
    return frozenset((i % 4, i // 4) for i in range(16) if m & (1 << i))


def shifted(s, p, k=0):
    return {(x + p[0] - 2*k, y + p[1] - 2*k) for x, y in s}


def positive(word, data, sites, conn, square):
    seen, small, thin, linked = set(), set(), set(), set()
    for mask, m, p, e, f, g in data:
        s = decode(mask)
        require(s in square and len(s) == m and s not in seen, f"bad shape {mask:04X}")
        seen.add(s)
        if s in conn:
            linked.add(mask)
        if len(s) <= 5:
            small.add(mask)
        if (max(x for x, y in s)+1) * (max(y for x, y in s)+1) <= 12:
            thin.add(mask)
        require(p in candidates(s, sites)[1], f"missing ray root {mask:04X}")
        for x, y in shifted(s, p):
            a = min(f, 300)
            require(max(abs(x), abs(y)) + 425 <= 2*a, "infinity bound")
            require(abs(x) + abs(y) + 880 <= 4*a, "one-norm bound")
        if mask == 0x453A:
            x, y = p[0], p[1] + 1
            require((x, y) in shifted(s, p) and max(abs(x), abs(y)) + 425 == 2*f
                    and abs(x) + abs(y) + 880 == 4*f, "joint sharpness")
        step, de, df, dg = (10, 6912, 63, 1324) if mask == 0x4238 else (1, 220, 1, 47)
        for i in (0, 1):
            a = Ant(shifted(s, p, i*step))
            got = counts(a, e + i*de, word)
            require(got == (f + i*df, g + i*dg), f"{mask:04X}/{i*step} {got}")
    require(linked == {0x1176}, "connected witness")
    require(thin == {0x1176, 0x1437}, "area witnesses")
    require(small == {0x9602, 0x4238}, "mass witnesses")
    print("18 distinct roots and 18 further placements passed onset, N5, N10 and infinite-tail checks.")


def ledger(word):
    a = Ant(shifted(decode(0x1176), (-42, -15)))
    bits, path = a.walk(22880, positions=True)
    path.append((a.x, a.y))
    require(path[21752] == (-22, 0) and bits[21743:21748] == "01010", "paid window")

    def crossings(c, shift):
        log = []
        for i, ((x, y), (u, v)) in enumerate(zip(path, path[1:])):
            if (-x-y < c) != (-u-v < c):
                log.append((u+shift, v+shift, u-x, v-y, bits[i-8:i+1]))
        return log

    low = crossings(22, -2)
    require(low == crossings(26, 0) and len(low) == 60, "crossing logs")
    phase, _, tile, (dx, dy) = certify(a, word)
    require(phase == 0 and dx+dy >= 0 and max(-x-y for x, y in tile) < 22, "safe final side")
    print("Connected witness passed the 22880-step ledger, the paid window and both 60-entry logs.")


def main():
    word, data = inputs()
    require(len(cyclic(word, 20)) == 104, "phase ambiguity")
    require(len(cyclic(word, 4)) == 16 and "01010" not in cyclic(word, 5), "short factors")
    sites = blank(word)
    conn, square = census(sites)
    positive(word, data, sites, conn, square)
    ledger(word)
    print("PASS  Geometry and witnesses only. Run check.py for the exclusion proofs.")


if __name__ == "__main__":
    main()
