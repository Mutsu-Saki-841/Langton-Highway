"""Independent coverage check for an arbitrary pair of black sites.

Only W is imported. The first-return scan, infinite-tail certificate,
cut selection, family accounting and sample expansions use direct
plane coordinates, not the extremal-search code. Python 3.10+.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import gzip
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "normal"))
from gaps import W

P = len(W)
assert P == 104
T = 9977 + 30 * P
V = -2 - 2j
FNV0, PRIME = 14695981039346656037, 1099511628211
MASK64 = (1 << 64) - 1
WORD, MASK = int(W, 2), (1 << P) - 1
GOOD = {(W * 2)[i:i + 21].encode() for i in range(P)}


def h(z: complex) -> int:
    return int(-z.real - z.imag)


def xy(z: complex) -> tuple[int, int]:
    return int(z.real), int(z.imag)


def height(delta):
    dx, dy = xy(delta)
    assert abs(dx) == abs(dy) == 2
    return lambda z: int(z.real * (dx // 2) + z.imag * (dy // 2))


def footprint():
    z, face = 0j, 1j
    sites = []
    for c in W:
        sites.append(z)
        face *= 1j if c == "1" else -1j
        z += face
    f = height(z)
    assert z == -2 + 2j and face == 1j
    assert (min(map(f, sites)), max(map(f, sites))) == (0, 10)
    # An equal site in an earlier period can be at most two periods back.
    seen = {u - q * z: W[i] for q in (2, 1) for i, u in enumerate(sites)}
    fresh = []
    for i, u in enumerate(sites):
        if u not in seen:
            fresh.append(i)
            assert W[i] == "0"
        else:
            assert W[i] != seen[u]
        seen[u] = W[i]
    assert len(fresh) == 22
    return fresh


FRESH = footprint()


@dataclass
class Trace:
    pos: list[complex]
    reads: bytes
    entry: int
    phase0: int
    delta: complex
    upper: int

    def extend(self, end):
        a = self.phase0
        while len(self.pos) < end:
            k, r = divmod(len(self.pos) - a, P)
            self.pos.append(self.pos[a + r] + k * self.delta)

    def fresh(self, end):
        self.extend(end)
        times = {}
        for t in range(end):
            times.setdefault(self.pos[t], t)
        return times


def certify(point=None, hit=-1):
    """Continue until a proved periodic suffix, then compute its minimal U.

    At a candidate phase-zero time s, old black sites lie among the
    positions before s and the seed. Let H0 be their upper height bound.
    Period k lies in [f(P_s)+4k, f(P_s)+4k+10]. From
    k=max(2,1+floor((H0-f(P_s))/4)) on it encounters neither an old
    black site nor any period more than two copies back. Observing that
    copy therefore proves the induction step. No occurrence of W alone
    certifies a tail.
    """
    z, face = 0j, 1j
    board = set() if point is None else {point}
    pos, reads = [], bytearray()
    rolling = 0
    last = -P - 1
    while True:
        pos.append(z)
        if z in board:
            board.remove(z)
            face *= 1j
            bit = 1
        else:
            board.add(z)
            face *= -1j
            bit = 0
        reads.append(48 + bit)
        z += face
        rolling = ((rolling << 1) | bit) & MASK
        t = len(pos)
        if t > 2_000_000:
            raise RuntimeError("unresolved candidate, no cut-off conclusion")
        if t <= hit or rolling != WORD or t < P:
            continue
        if last + P != t:
            s = t - P
            delta = z - pos[s]
            f = height(delta)
            top = max(map(f, pos[:s]), default=0)
            if point is not None:
                top = max(top, f(point))
            required = max(2, (top - f(pos[s])) // 4 + 1)
        last = t
        if t >= s + (required + 1) * P:
            break
    assert reads[s:] == W.encode() * ((t - s) // P)
    e = s
    while e and reads[e - 1] == reads[e - 1 + P]:
        e -= 1
    a = e + ((s - e) % P)
    assert e <= a < e + P and pos[a + P] - pos[a] == delta
    assert reads[a:a + P] == W.encode()
    # The phase-zero footprint is in heights 0..10. For k >= 7 the
    # completed periods through U-729, if present, end at copy k-8.
    # Their maximum relative height is at most -32+10 = -22.
    top = max(map(f, pos[:a]), default=0)
    top = max(top, 0 if point is None else f(point), 0)
    k = max(7, 1 + (top - f(pos[a]) + 20) // 4)
    u = a + k * P
    out = Trace(pos, bytes(reads), e, a, delta, u)
    out.extend(u + P)
    assert u >= e + 728 and u > hit
    assert top - f(pos[u]) < -20
    assert k == 7 or top - f(pos[u - P]) >= -20
    if point is not None:
        assert pos[hit] == point and point not in pos[:hit]
        assert reads[hit] == 49
    return out


def crossings(trace, p):
    """Return the least clear cut and the sides of all pieces."""
    w = trace.reads
    e = trace.entry
    marks = [0] + [i + 2 for i in range(e) if w[i:i + 21] not in GOOD]
    assert e == 0 or marks[-1] == e + 1
    levels = [h(trace.pos[t]) for t in marks]
    cut = next(c for c in range(11, h(p) - 3)
               if all(z <= c - 11 or z >= c + 14 for z in levels))
    assert h(p) - (cut + 3) > 9
    sides = [int(z > cut) for z in levels]
    sides.append(int(h(trace.delta) > 0) if h(trace.delta) else sides[-1])
    return cut, marks, sides


def family_side(z, c):
    if not c or h(z) < c:
        return "L"
    return "R" if h(z) >= c + 4 else "M"


def sample_expansion(t1, p, trace, cut, marks, sides, children, n):
    """Directly check all lifted first hits and their times on one expansion."""
    q1 = p + n * V
    t1v = t1 + P * n
    x = certify(q1, t1v)
    finite = sum(a != b for a, b in zip(sides[:-2], sides[1:-1]))
    full = finite + int(sides[-1] != sides[-2])
    assert x.entry == trace.entry + P * n * finite and x.delta == trace.delta
    u = trace.upper + P * n * full
    actual = {z: t for z, t in x.fresh(u + P).items() if t > t1v}
    assert [t - u for t in actual.values() if t >= u] == FRESH
    predicted = {}
    i = passed = 0
    for z, t in children:
        while i + 1 < len(marks) and t >= marks[i + 1]:
            passed += int(sides[i] != sides[i + 1])
            i += 1
        crossing = sides[i + 1] - sides[i]
        side = family_side(z, cut)
        for j in (range(n + 1) if side == "M" else [n if side == "R" else 0]):
            shift = j if crossing > 0 else n - j if crossing < 0 else 0
            q = z + j * V
            assert q not in predicted
            predicted[q] = t + P * (n * passed + shift)
    assert predicted == actual
    return len(actual)


def audit(emit=None, expansions=(1, 4)):
    blank = certify()
    assert blank.entry == blank.phase0 == 9977 and blank.delta == V
    assert T >= blank.upper
    parents = blank.fresh(T + P)
    assert [t - T for t in parents.values() if t >= T] == FRESH
    print("fresh", *FRESH)
    head = ("t1,x1,y1,E,A,U,dx,dy,c,fixed,right,slab,"
            "tail_fixed,tail_right,tail_slab,fnv1a64,sha256\n")
    rows = [head]
    totals = {False: Counter(), True: Counter()}
    orientation, cuts = Counter(), Counter()
    emax, umax, checked = 0, 0, 0
    for p, t1 in parents.items():
        far = t1 >= T
        trace = certify(p, t1)
        u, e = trace.upper, trace.entry
        emax, umax = max(emax, e), max(umax, u)
        c = 0
        if far:
            c, marks, sides = crossings(trace, p)
            cuts[c] += 1
            assert c == (36 if t1 - T == 72 else 32)
        born = trace.fresh(u + P)
        children = [(z, t) for z, t in born.items() if t > t1]
        assert [t - u for z, t in children if t >= u] == FRESH
        tally = Counter()
        data = bytearray()
        for z, t in children:
            side = family_side(z, c)
            code = side if t < u else side.lower()
            tally[code] += 1
            x, y = xy(z)
            data.extend(f"{t} {x} {y}\n".encode("ascii"))
            if emit is not None:
                emit.write(f"{t1},{t},{x},{y},{code}\n".encode("ascii"))
        if far:
            direction = h(trace.delta)
            expected = "r" if sides[-1] else "l"
            assert tally[expected] == 22 and tally["m"] == 0
            assert sum(a != b for a, b in zip(sides, sides[1:])) == (2 if c == 36 else 1)
            assert sides[-2] == sides[-1]
            assert not direction or ((direction > 0) == bool(sides[-1]))
            if c == 36:
                assert (tally["L"], tally["M"], tally["l"]) == (1130, 22, 22)
            else:
                assert not tally["L"] and not tally["M"] and tally["r"] == 22
            for n in expansions:
                checked += sample_expansion(t1, p, trace, c, marks, sides,
                                            children, n)
        orientation[far, xy(trace.delta)] += 1
        totals[far].update(tally)
        digest = FNV0
        for b in data:
            digest = ((digest ^ b) * PRIME) & MASK64
        row = [t1, *xy(p), e, trace.phase0, u, *xy(trace.delta), c]
        row.extend(tally[key] for key in "LRMlrm")
        row.extend((f"{digest:016x}", sha256(data).hexdigest()))
        rows.append(",".join(map(str, row)) + "\n")
    print("T", T, "parents", len(parents), "far", sum(cuts.values()))
    print("max E", emax, "max U", umax, "far cuts", sorted(cuts.items()))
    for far in (False, True):
        print("far" if far else "near", "parents",
              sorted((d, n) for (b, d), n in orientation.items() if b == far))
        print("families", [(key, totals[far][key]) for key in "LRMlrm"],
              "total", sum(totals[far].values()))
    print("sample n", *expansions, "checked contacts", checked)
    groups = [totals[False]["L"] + totals[True]["L"], totals[True]["R"],
              totals[True]["M"], totals[False]["l"],
              totals[True]["l"] + totals[True]["r"]]
    assert groups == [1884450, 24897, 22, 44792, 484]
    print("five groups", *groups, "total", sum(groups))
    output = "".join(rows).encode("ascii")
    print("parents.csv sha256", sha256(output).hexdigest())
    return output


def compare_map(output, path):
    """Optional comparison with the main program's map, in decimal."""
    rows = list(csv.DictReader(output.decode("ascii").splitlines()))
    actual = [list(map(int, line.split())) for line in
              path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    assert len(actual) == len(rows) == 2058
    for i, row in enumerate(rows):
        fields = "t1 x1 y1 E U c fixed right slab".split()
        expected = [int(row[field]) for field in fields]
        total = sum(int(row[field]) for field in ("tail_fixed", "tail_right", "tail_slab"))
        expected += [0, total] if expected[5] else [total, 0]
        expected.append(int(row["fnv1a64"], 16))
        assert expected == actual[i], (i, expected, actual[i])
    print("primary map matched", len(rows))


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit", type=Path, help="write all child bases as CSV.gz")
    parser.add_argument("--write", type=Path, help="write parent summary CSV")
    parser.add_argument("--map", type=Path, help="also check the main pair map")
    args = parser.parse_args()
    if args.emit:
        with args.emit.open("wb") as f, gzip.GzipFile(
                filename="", fileobj=f, mode="wb", compresslevel=1, mtime=0) as stream:
            stream.write(b"t1,t2,x2,y2,code\n")
            output = audit(stream)
    else:
        output = audit()
    if args.write:
        args.write.write_bytes(output)
    elif output.splitlines() != (HERE / "parents.csv").read_bytes().splitlines():
        raise AssertionError("parent summary mismatch")
    if args.map:
        compare_map(output, args.map)
    print("PASS")


if __name__ == "__main__":
    main()
