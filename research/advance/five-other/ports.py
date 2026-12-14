"""Independent two-end replay, Python 3.10+. No files or solver required.

The search for an eventual period is only for the displayed examples.
Success requires an exact test against the complete half-infinite field.
A failed or timed-out search classifies nothing.
"""
from bisect import bisect_right, insort
from dataclasses import dataclass, field

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
MOVES = ((0, 1), (1, 0), (0, -1), (-1, 0))
FRESH = [
    "0000111101",
    "00001000010010010011000011001111001101",
    "000010000111101111010000100001111010000101100110101101100110010000111101",
    "000010000101101011010000111101000010000111101111010000100001111010000101"
    "100110010000101101100001100001101111010110010000111101",
]


def need(test, label="verification failed"):
    if not test:
        raise ValueError(label)


def move(pose, b):
    x, y, h = pose
    g = (h + 1 - 2*b) % 4
    dx, dy = MOVES[g]
    return x + dx, y + dy, g


def route(pose, word):
    """List of poses, including the last arrival, independently of colours."""
    result = [pose]
    for c in word:
        result.append(move(result[-1], int(c)))
    return result


def factors(k):
    w = W * (2 + k // 104)
    return {w[i:i+k] for i in range(104)}


def count(word, k):
    good = factors(k)
    return sum(word[i:i+k] not in good for i in range(len(word) + 1 - k))


def check_geometry():
    need(len(W) == len(factors(20)) == 104)
    need(len(factors(5)) == 27 and "01010" not in factors(5))
    found = set()
    for r in range(104):
        word = W[r:] + W[:r]
        aligned = 0
        for face in range(4):
            log = route((face % 2, 0, face), word)
            dx = log[-1][0] - log[0][0]
            dy = log[-1][1] - log[0][1]
            need(abs(dx) == abs(dy) == 2 and log[-1][2] == face)
            if dx != dy:
                continue
            aligned += 1
            events = {}
            for i, (x, y, _) in enumerate(log[:-1]):
                events.setdefault((x - y, y % 2), []).append((-dy*y, i, int(word[i])))
            a = min(k[0] for k in events)
            need(len(events) == 22 and a % 2 == 0)
            masks = []
            for d in range(a, a + 11):
                mask = 0
                for parity in range(2):
                    bits = [b for _, _, b in sorted(events[d, parity])]
                    need(bits == [i % 2 for i in range(len(bits))])
                    mask |= (len(bits) % 2) << parity
                masks.append(str(mask))
            found.add("".join(masks))
        need(aligned == 2)
    need(found == {"32211120123", "31122210213", "32102111223", "31201222113"})
    print("aligned W phases 208, wake masks", *sorted(found))


def check_fresh():
    for i, w in enumerate(FRESH):
        need(len(w) == (10, 38, 72, 126)[i] and not count(w, 5))
        log = route((0, 0, 0), w)
        board = {(0, -1): 0}
        for (x, y, _), b in zip(log, map(int, w)):
            need(board.get((x, y), 0 if x + y >= 0 else b) == b)
            board[x, y] = 1 - b
        h = [x + y for x, y, _ in log]
        need(h[-1] == 2*i + 2 and max(h[:-1]) < h[-1])
    print("sharp fresh times through height 8", *(len(w) for w in FRESH))


@dataclass
class Port:
    # In local coordinates the finite part is XORed with each infinite ray
    # z+k*(2*sign,2*sign), k>=0. Rays in a common class are kept separately.
    sign: int
    finite: set = field(default_factory=set)
    rays: dict = field(default_factory=dict)

    def add(self, x, y):
        insort(self.rays.setdefault((x-y, y % 2), []), self.sign*(x+y))

    def read(self, x, y, finite):
        ns = bisect_right(self.rays.get((x-y, y % 2), ()), self.sign*(x+y))
        return int((x, y) in finite) ^ (ns % 2)


def verify(port, finite, pose, word):
    """Prove all copies from this pose, including nonstandard cycles.

    For each z first read in one copy, the input on copy k is the starting
    colour of z+k*delta XOR all earlier copies' flips there. The latter are
    the one-copy flips at z+j*delta, j=1,...,k.
    """
    log = route(pose, word)
    a, b, h = log[-1]
    dx, dy = a - pose[0], b - pose[1]
    if h != pose[2] or not dx and not dy:
        return False
    first, last = {}, {}
    for (x, y, _), r in zip(log, map(int, word)):
        if last.get((x, y), r) != r:
            return False
        first.setdefault((x, y), r)
        last[x, y] = 1 - r
    odd = {z for z in first if first[z] != last[z]}
    # Project onto a coordinate in which the period moves. Past the
    # finite data the unaltered colour is two-periodic or identically 0.
    if dx == dy:
        project = lambda x, y: port.sign * (x + y)
        levels = [f for fs in port.rays.values() for f in fs]
    else:
        project = lambda x, y: x - y
        levels = [d for d, _ in port.rays]
    levels.extend(project(x, y) for x, y in finite | first.keys())
    stop = (max(levels) - min(levels)) // abs(project(dx, dy)) + 1
    for (x, y), required in first.items():
        mask = 0
        for k in range(stop + 2):
            u, v = x + k*dx, y + k*dy
            if k:
                mask ^= int((u, v) in odd)
            if (port.read(u, v, finite) ^ mask) != required:
                return False
    return True


def find(port, start, periods, limit):
    finite = set(port.finite)
    pose = start
    word = bytearray()
    for t in range(1, limit+1):
        x, y, _ = pose
        bit = port.read(x, y, finite)
        finite.symmetric_difference_update({(x, y)})
        pose = move(pose, bit)
        word.append(48 + bit)
        for p in periods:
            if t < 2*p or word[-p:] != word[-2*p:-p]:
                continue
            if not verify(port, finite, pose, word[-p:].decode("ascii")):
                continue
            # The last copy agrees with the proved future. Extend backwards.
            e = t - p
            while e and word[e-1] == word[e+p-1]:
                e -= 1
            return word[:e].decode("ascii"), word[e:e+p].decode("ascii")
    raise ValueError("unclassified endpoint: no certified period within test budget")


def process(seed, periods=(104, 116, 2752), limit=300000, max_cross=12):
    ports = [Port(-1), Port(1, set(seed))]
    start = (0, 0, 0)
    pad = ""
    stages = []
    for j in range(max_cross + 1):
        here, there = ports[j % 2], ports[1 - j % 2]
        prefix, cycle = find(here, start, periods, limit)
        path = route(start, prefix)
        events = route(path[-1], cycle)
        dx = events[-1][0] - events[0][0]
        dy = events[-1][1] - events[0][1]
        row = dict(first=len(prefix), period=len(cycle), drift=(dx, dy),
                   bits=prefix, cycle=cycle, pad=pad)
        stages.append(row)
        if len(cycle) != 104 or cycle not in W+W:
            return stages
        row["N5"] = count(pad[-4:]+prefix+cycle[:4], 5)
        if (dx, dy) != (2*here.sign, 2*here.sign):
            return stages
        lanes = {x-y for x, y, _ in events[:-1]}
        need(not lanes.intersection(d for d, _ in here.rays))
        need(not lanes.intersection(d for d, _ in there.rays))
        hits = []
        for a, b in there.finite:
            if a-b not in lanes:
                continue
            for i, (x, y, h) in enumerate(events[:-1]):
                if x-y == a-b and (a-x) % 2 == 0:
                    k = (a-x)//dx
                    need(y + k*dy == b)
                    hits.append((104*k+i, a, b, h))
        if not hits:
            return stages
        alpha, a, b, h = min(hits)
        need(cycle[alpha % 104] == "0")
        row.update(alpha=alpha, interval=(min(lanes), max(lanes)), marker=(a, b))
        for x, y, _ in path[:-1]:
            here.finite.symmetric_difference_update({(x, y)})
        for x, y, _ in events[:-1]:
            here.add(x, y)
        # The previous full cycle abuts the mismatch from the incoming side.
        # Repeat it backwards by adding the rays based at its 104 read sites.
        for t in range(alpha - 104, alpha):
            k, i = divmod(t, 104)
            x, y, _ = events[i]
            there.add(x + k*dx, y + k*dy)
        k = alpha % 104
        pad = cycle[k:] + cycle[:k]
        start = (a, b, h)
    raise ValueError("unclassified ray: too many crossings for this example")


def direct_check(seed, stages, n):
    """Compare the predicted prefix with an ordinary finite-board run."""
    finite = {(x-2*n, y-2*n) for x, y in seed}
    pose = (0, 0, 0)
    for stage in stages:
        p = stage["period"]
        steps = 104*n+stage["alpha"] if "alpha" in stage else 2*p
        need(steps >= 0)
        text = stage["bits"] + (stage["cycle"] * (1 + steps//p))[:steps]
        for b in map(int, text):
            point = pose[:2]
            need(b == int(point in finite), ("finite replay", n, point))
            finite.symmetric_difference_update({point})
            pose = move(pose, b)
    if p == 104:
        need(verify(Port(-1), finite, pose, stages[-1]["cycle"]))


def main():
    check_geometry()
    check_fresh()
    cases = [
        (0, 0, 0, 0, 104, 9977, None),
        (1, -137, -119, 1, 104, 16446, 199),
        (0x597F, -140, -123, 6, 104, 174156, 3823),
        (0x453A, -145, -116, 1, 116, None, None),
        (0x4238, -146, -117, 4, 2752, None, None),
    ]
    for m, x, y, k, length, intercept, n5 in cases:
        seed = {(x + i%4, y + i//4) for i in range(16) if m >> i & 1}
        rows = process(seed)
        end = rows[-1]
        need(rows[0]["first"] == 9977 and rows[0]["cycle"] == W)
        need(len(rows) == k + 1 and end["period"] == length)
        print(f"mask {m:04x} anchor ({x},{y})")
        for i, row in enumerate(rows):
            line = f"  {i}: local onset {row['first']} period {row['period']} drift {row['drift']}"
            if "alpha" in row:
                line += f" lanes {row['interval']} alpha {row['alpha']} marker {row['marker']}"
            print(line)
        if length == 104:
            # All terminal local onsets here are positive, hence globally exact.
            need(end["first"] > 0)
            c = sum(row["first"] + row.get("alpha", 0) for row in rows)
            b = sum(row["N5"] for row in rows)
            need(c == intercept and (n5 is None or b == n5))
            print("  stable onset", 104*k, "* n +", c, "N5", b)
        else:
            w = end["cycle"]
            b = count(w + w[:4], 5)
            need(b == (1 if length == 116 else 63))
            print("  cyclic N5", b)
            if length == 116:
                last = route((0, 0, 0), w)
                a, c, face = last[-1]
                need(abs(a) == abs(c) == 2 and face == 0)
                transverse = [x-y if a == c else x+y for x, y, _ in last]
                need(max(transverse) - min(transverse) == 12)
                print("  transverse span 12")
        direct_check(seed, rows, 80)
    print("PASS")


if __name__ == "__main__":
    main()
