"""Independent nonintersection proof by eliminating sets of patch pairs.

Default: regenerate all five tables directly. With --compare, regenerate
and compare every bit with the output of crossing --tables on stdin.
With --verify, regard stdin as untrusted and check only the exclusions.
Python 3.10+. No compiled program or data are needed for the default run.
"""
import sys
from collections import defaultdict
from functools import cache
from hashlib import sha256
from itertools import product

from check import A, B, C, D, T, W, M, TRIPLES
from spiral import check

CODE = (A, B, C, D, T, W)
LEGAL = TRIPLES | {"DCA", "DBA"}
H = range(4)
ALL = range(6)
COORD = range(-11, 12)
ZERO = (0, 0, 0)


def rot(x, y, h):
    return ((x, y), (y, -x), (-x, -y), (-y, x))[h]


def mul(u, v):
    i, j = rot(v[0], v[1], u[2])
    return u[0]+i, u[1]+j, (u[2]+v[2]) % 4


def inv(u):
    h = (-u[2]) % 4
    i, j = rot(-u[0], -u[1], h)
    return i, j, h


def point(u, z):
    i, j = rot(z[0], z[1], u[2])
    return i+u[0], j+u[1]


def replay(w):
    x = y = h = 0
    first, last = {}, {}
    for ch in w:
        c = int(ch)
        if last.get((x, y), c) != c:
            return None
        first.setdefault((x, y), c)
        last[x, y] = 1-c
        h = (h + (-1 if c else 1)) % 4
        i, j = rot(0, 1, h)
        x, y = x+i, y+j
    return first, last, (x, y, h)


STEP = [replay(w)[-1] for w in CODE]


def frame(word):
    p = ZERO
    for a in word:
        p = mul(p, STEP[a])
    return p


def path(word):
    p = ZERO
    for a in word:
        yield a, p
        p = mul(p, STEP[a])


def short(length):
    for p in product(H, repeat=length):
        s = "".join(chr(65+i) for i in p)
        if any(s[j:j+3] not in LEGAL for j in range(length-2)):
            continue
        if replay(M + "".join(CODE[a] for a in p)):
            yield p


def domain(kinds):
    return [(a, b, (x, y, h)) for a, b, x, y, h in
            product(kinds, kinds, COORD, COORD, H) if not (x+y+h) % 2]


def encode(sets, orders):
    # One bit means allowed. Tables are concatenated, with high bit first.
    blocks = []
    for forbidden, order in zip(sets, orders):
        bits = "".join("0" if v in forbidden else "1" for v in order)
        check(len(bits) % 8 == 0)
        blocks.append(int(bits, 2).to_bytes(len(bits)//8, "big"))
    return blocks


def read(orders):
    rows = [bytes.fromhex(s[1:].strip()) for s in sys.stdin if s.startswith("@")]
    check(len(rows) == 5)
    ans = []
    for row, order in zip(rows, orders):
        check(len(row)*8 == len(order))
        bits = "".join(format(v, "08b") for v in row)
        ans.append({w for w, bit in zip(order, bits) if bit == "0"})
    check(encode(ans, orders) == rows)
    return ans


def endpoints(k, p):
    v = (1, -5) if k < 4 else (-1, -1) if k == 4 else (-4, 0)
    return [point((2*x, 2*y, h), v) for x, y, h in (p, mul(p, STEP[k]))]


def intersects(a, b, pose):
    # Separate by a coordinate axis or one of the segment normals.
    p, q = endpoints(a, ZERO), endpoints(b, pose)
    def normal(s):
        return s[0][1]-s[1][1], s[1][0]-s[0][0]
    for x, y in ((1, 0), (0, 1), normal(p), normal(q)):
        v = [x*i+y*j for i, j in p]
        w = [x*i+y*j for i, j in q]
        if max(v) < min(w) or max(w) < min(v):
            return False
    return True


# Each bit labels one five-block patch about a given center type.
# parts[a][j][k,u] records patches whose j-th letter k is at pose u.
# occ[side][a][z,c] records post-color c on side 0 (earlier patch),
# or pre-color 1-c on side 1 (later patch).
sizes = [0]*6
parts = [[defaultdict(int) for _ in range(5)] for a in ALL]
occ = [[defaultdict(int) for a in ALL] for _ in range(2)]


def patches():
    for w in list(short(5)) + [(4,)*5, (5,)*5]:
        a = w[2]
        bit = 1 << sizes[a]
        sizes[a] += 1
        origin = inv(frame(w[:2]))
        for j, (u, p) in enumerate(path(w)):
            parts[a][j][u, mul(origin, p)] |= bit
        first, last, _ = replay("".join(CODE[s] for s in w))
        for side, values in enumerate((last, first)):
            for z, c in values.items():
                occ[side][a][point(origin, z), c ^ side] |= bit
    check(sizes == [31, 127, 94, 18, 1, 1])


def subparts(indices):
    result = [defaultdict(int) for _ in ALL]
    for a in ALL:
        for j in indices:
            for block, mask in parts[a][j].items():
                result[a][block] |= mask
    return result


def incompat(holes, segments, old):
    # Shift each forbidden placement to every selected constituent.
    # Given its pose p, p*g locates the forbidden mediator. Reverse
    # the relation when this is the later patch.
    by_type = defaultdict(list)
    for a, b, g in holes:
        if old:
            by_type[a].append((b, g))
        else:
            by_type[b].append((a, inv(g)))
    result = [{} for _ in ALL]
    for a in ALL:
        target = result[a]
        for (b, p), mask in segments[a].items():
            for k, g in by_type[b]:
                key = k, mul(p, g)
                target[key] = target.get(key, 0) | mask
    return result


# Each switch index consists of a site identifier and a heading.
# Changing center frame just permutes the four consecutive headings.
switches = [[], []]
for letter, word in enumerate(CODE):
    initial, final, _ = replay(word)
    for (x, y), color in initial.items():
        if final[x, y] != color:
            switches[color].extend((letter, *rot(-x, -y, h), h) for h in H)


def line(a, b, pose, old):
    # A mediator in the same straight run is >=3 periods from its center.
    if a != b or pose[2]:
        return False
    x, y = pose[:2]
    if not old:
        x, y = -x, -y
    return (y % 2 == 0 and ((a == 4 and x == 0 and y <= -6)
                            or (a == 5 and x == -y and y >= 6)))


def menus(holes, indices, old, same):
    # For each conflicting site and each possible switch at that site,
    # the exact patch mask satisfying this side of the relation test.
    bad = incompat(holes, subparts(indices), old)
    ret = [{} for _ in ALL]
    for a in ALL:
        for (z, c), mask in occ[0 if old else 1][a].items():
            options = {}
            for j, (b, x, y, h) in enumerate(switches[c]):
                p = x+z[0], y+z[1], h
                if sum(p) % 2:
                    continue
                if same and (a >= 4 or b >= 4):
                    if not line(a, b, p, old):
                        continue
                    valid = mask
                else:
                    valid = mask & ~bad[a].get((b, p), 0)
                if valid:
                    options[j] = valid
            ret[a][z, c] = options
    return ret


# Pack all pairs p,t as one array of bits with w columns. For row
# mask k and column mask v, spread(k,w)*v is their Cartesian product.
@cache
def spread(k, w):
    if not k:
        return 0
    m = k & -k
    return (1 << ((m.bit_length()-1)*w)) | spread(k-m, w)


def shift(j, h):
    return (j//4)*4 + (j-h) % 4


def eliminate(rows, alternatives, internal_filter=None):
    # Prove impossibility by covering the entire patch-pair rectangle.
    hits = [sorted(occ[0][a].items(), key=lambda item: -item[1].bit_count())
            for a in ALL]
    proved = set()
    for a, b, g in sorted(rows):
        invg, h, width = inv(g), g[2], sizes[b]
        left = (1 << (sizes[a]*width))-1
        if internal_filter:
            old_side, reduced = internal_filter
            for (k, p), mask in old_side[a].items():
                # The earlier center tests only the first two later
                # blocks. Its two successors test the first three.
                bad = reduced[0 if p == ZERO else 1][b]
                damaged = bad.get((k, mul(invg, p)), 0)
                if damaged:
                    left &= ~(spread(mask, width)*damaged)
                if not left:
                    break
        if left:
            for (z, c), mask in hits[a]:
                y = point(invg, z)
                new = occ[1][b].get((y, c), 0)
                if not new:
                    continue
                # Only this subrectangle has the indicated color clash.
                conflict = left & (spread(mask, width)*new)
                if not conflict:
                    continue
                for post, pre in alternatives:
                    pm, tm = post[a][z, c], pre[b][y, c]
                    if not pm or not tm:
                        continue
                    # Remove every pair which might admit a witness.
                    if len(pm) <= len(tm):
                        for j, k in pm.items():
                            t = tm.get(shift(j, h), 0)
                            if t:
                                conflict &= ~(spread(k, width)*t)
                            if not conflict:
                                break
                    else:
                        for j, t in tm.items():
                            k = pm.get(shift(j, -h), 0)
                            if k:
                                conflict &= ~(spread(k, width)*t)
                            if not conflict:
                                break
                    if not conflict:
                        break
                # The remaining conflicts have no witness.
                left ^= conflict
                if not left:
                    break
        if not left:
            proved.add((a, b, g))
    return proved


def same_run(internal):
    return {t for t in internal if t[2] != STEP[t[0]]}


def base_exclusions(universe):
    initial = set(universe)
    for i in range(3, 7):
        for w in short(i):
            initial.discard((w[0], w[-1], frame(w[:-1])))
    return initial


def test_inside(holes):
    same = same_run(holes)
    p = menus(same, range(2, 5), True, True)
    q = menus(same, range(3), False, True)
    reduced = [incompat(same, subparts(range(k)), False) for k in (2, 3)]
    return eliminate(holes, [(p, q)], (subparts(range(2, 5)), reduced))


def regenerate(base, universe):
    internal = base
    while True:
        next_set = test_inside(internal)
        if next_set == internal:
            break
        internal = next_set
    same = same_run(internal)
    p = menus(same, range(5), True, True)
    q = menus(same, range(5), False, True)
    output = [internal]
    previous = set()
    for _ in range(4):
        i = menus(previous, range(5), True, False)
        k = menus(previous, range(5), False, False)
        current = previous | eliminate(universe-previous, [(p, k), (i, q)])
        output.append(current)
        previous = current
    return output


def verify(data, base, universe):
    # Treat every table as a guess, including if it came from stdin.
    internal, *stages = data
    check(internal <= base and test_inside(internal) == internal)
    print("Internal exclusions certified", len(internal))
    same = same_run(internal)
    p = menus(same, range(5), True, True)
    q = menus(same, range(5), False, True)
    m = menus(stages[-1], range(5), True, False)
    l = menus(stages[-1], range(5), False, False)
    previous = set()
    for j, current in enumerate(stages):
        check(previous <= current <= universe)
        i = menus(previous, range(5), True, False)
        k = menus(previous, range(5), False, False)
        newly_lost = current-previous
        v = eliminate(newly_lost, [(p, k), (i, q), (m, l)])
        check(v == newly_lost)
        print("Stage", j+1, "new exclusions certified", len(v))
        previous = current
    for a in ALL:
        for p in endpoints(a, ZERO):
            check(max(map(abs, p)) <= 8)
    count = 0
    for a, b, g in universe:
        if intersects(a, b, g):
            check((a, b, g) in stages[-1])
            if a < 4 and b < 4:
                check((a, b, g) in internal)
            count += 1
    print("All closed intersections excluded", count)


def main():
    check(sys.argv[1:] in ([], ["--compare"], ["--verify"]))
    patches()
    orders = [domain(H)] + [domain(ALL)]*4
    base, universe = base_exclusions(orders[0]), set(orders[1])
    given = read(orders) if sys.argv[1:] else None
    if sys.argv[1:] == ["--verify"]:
        computed = given
    else:
        computed = regenerate(base, universe)
        if given is not None:
            check(given == computed)
            print("Independent regeneration matches", sum(map(len, orders)), "bits")
    verify(computed, base, universe)
    print("Five tables SHA-256", sha256(b"".join(encode(computed, orders))).hexdigest())
    print("PASS")


if __name__ == "__main__":
    main()

