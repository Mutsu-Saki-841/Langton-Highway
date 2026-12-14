"""Audit the fixed histograms, the saturation window and finite-box moments."""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
import json
from random import Random
import sys

from build import CENSUS, fixed_groups, fixed_values, move, norm
from density import HERE, RADIAL, profiles, unconditional
from law import Stats, contribution, static

sys.path.insert(0, str(HERE.parent / "normal"))
from gaps import trace, starts, phase


def finite_matches(seed, require_sites=False):
    prefix, p = trace(seed, limit=2_000_000)
    w = prefix + phase(p, 8 * 104)
    # Directly find runs of phase-consistent 20-starts, one start at a time.
    e = len(prefix)
    F = starts(20)
    prev = -2
    run = 0
    lengths = Counter()
    for i in range(e):
        j = F.get(w[i:i+20], -1)
        if j >= 0 and run and j == (prev + 1) % 104:
            run += 1
        else:
            if run:
                lengths[run + 19] += 1
            run = int(j >= 0)
        prev = j
    if run:
        lengths[run + 19] += 1
    if require_sites:
        # A site not yet visited cannot first be read black a whole eight
        # periods into the highway, since the mature first contacts are white.
        pos, face = 0j, 1j
        todo = {complex(*z) for z in seed}
        for c in w:
            todo.discard(pos)
            face *= 1j if c == "1" else -1j
            pos += face
        if todo:
            return None
    return e, lengths, w


def small_boxes():
    # Exhaust the unrestricted box of radius 2 without parent/child splitting.
    sites = [(x, y) for x in range(-2, 3) for y in range(-2, 3)]
    seen = Counter()
    stats = defaultdict(lambda: [0, 0, 0])
    for m in (1, 2):
        for seed in combinations(sites, m):
            y = finite_matches(seed, True)
            if y is None:
                continue
            R = max(map(norm, seed))
            seen[m, R] += 1
            e, lengths, w = y
            for r in (5, 10, 20, 21, 104):
                if r < 20:
                    d = sum(w[i:i+r] not in starts(r) for i in range(e))
                else:
                    d = e - sum(k * max(0, l + 1 - r) for l, k in lengths.items())
                row = stats[m, R, r]
                row[0] += e
                row[1] += d
                row[2] += int(e == d)
    for m in (1, 2):
        for R in range(3):
            assert sum(seen[m,x] for x in range(R+1)) == unconditional(m,R)
            if not seen[m,R]:
                continue
            g = fixed_groups()[m,R]
            for r in (5, 10, 20, 21, 104):
                assert tuple(stats[m,R,r]) == fixed_values(g,r)[1:]
    print("independent unrestricted radius-2 shells", sorted(seen.items()))


def check_sample(z, rng):
    p, q = z.z[:2], z.z[2:]
    a, ma, _, b, mb, _ = z.gates
    R = max(z.shape[1:]) + 4
    r = max(l for g in z.grow for l in g) + rng.randrange(-300,350)
    expected = contribution(z, r, R)
    direct = Stats()
    found = False
    for i in range(R + 2):
        s = move((p, q), a, ma, i)
        if max(map(norm,s)) > R:
            break
        for j in range(R + 2 if mb else 1):
            u, v = move(s, b, mb, j)
            if max(norm(u), norm(v)) > R:
                break
            pairs = list(zip(z.grow,(i,j,i+j)))
            e = z.e + 104 * sum(k * len(group) for group, k in pairs)
            length = max([z.fixed[-1][0]] + [l + 104*k for g,k in pairs for l in g])
            score = z.value(r,i,j)
            direct.add(Stats(1, e, score, int(e==score), length, u+v))
            if expected.witness == u+v:
                assert length == expected.longest
                found = True
    assert found
    direct.witness = expected.witness
    assert direct == expected


def stage():
    rng = Random(12)
    table = fixed_groups()
    fixed_n = Counter()
    fixed_e = Counter()
    base_max = Counter()
    total = Counter()
    field_count = Counter()
    witnesses = Counter()
    for (m,R),(row,freq) in table.items():
        n,e = row[:2]
        assert sum(k for l,h,k in freq) == n
        assert all(l >= 20 and h >= k >= 0 for l,h,k in freq)
        assert max(l for l,h,k in freq if k) == row[32]
        assert sum(row[17:32]) == 0
        assert row[16] <= fixed_values((row,freq),20)[2] <= e
        assert max(map(abs,row[33:])) == R
        fixed_n[m] += n
        fixed_e[m] += e
        base_max[m,R] = row[32]
        if m == 2:
            assert RADIAL["fixed"][R] - (RADIAL["fixed"][R-1] if R else 0) == n
        for l,h,k in freq:
            field_count[m,R,l] = h
            witnesses[m,R,l] = k
    with CENSUS.open(encoding="ascii") as f:
        for line in f:
            if not line.startswith("G "):
                continue
            _,m,e,a,b,n=map(int,line.replace("G ", "0 ", 1).split())
            if not a and not b:
                total[m] += n
                total[m,1] += n*e
    assert fixed_n == {1:2036, 2:2274567}
    assert all(fixed_n[m] == total[m] and fixed_e[m] == total[m,1] for m in (1,2))
    print("fixed count", sorted(fixed_n.items()), "sum E", sorted(fixed_e.items()))
    print("max fixed matches", [max(row[32] for (m,R),(row,_) in table.items() if m==m0)
                                 for m0 in (1,2)])
    assert max(row[32] for (m,R),(row,_) in table.items() if m==2) == 8808
    # Re-simulate the m=2 longest-match witness selected for every occupied shell.
    for (m,R),(row,_) in table.items():
        if m != 2:
            continue
        seed = tuple(row[33:35]), tuple(row[35:37])
        _, freq, _ = finite_matches(seed, True)
        assert max(freq) == row[32]
    print("fixed pair witnesses", sum(m==2 for m,_ in table))
    single_stats = defaultdict(lambda: [0] * 17)
    samples = Counter()
    weights = {m: [0]*22 for m in (1, 2)}
    weighted_lengths = {m:Counter() for m in (1,2)}
    leading = defaultdict(lambda: -10**9)
    last_static = []
    full_beats = Counter()
    for z in profiles():
        if z.m == 0:
            continue
        k,s,t = z.shape
        R = max(s,t)
        m = z.m
        if m == 1 and not k:
            totals = single_stats[R]
            totals[0] += 1
            totals[1] += z.e
            for i in range(5,20):
                totals[i-3] += z.short[i]
            for length,count in z.fixed:
                field_count[m,R,length] -= count
            witnesses[m,R,z.fixed[-1][0]] -= 1
        if not k:
            continue
        if m == z.dim:
            w = 2 if k == 3 else 1
            a = weights[m]
            a[0] += w
            for i in range(5,20):
                a[i] += w*z.short[i]
            a[20] += w*z.base
            a[21] += w*z.slope
            for l,n in z.fixed:
                weighted_lengths[m][l] += w*n
        case = (k, z.gates[1], z.gates[4], *map(len,z.grow))
        if z.dim == 2 or samples[case] < 3:
            check_sample(z,rng)
            samples[case] += 1
        longest = max(l for l,n in z.fixed)
        base_max[m,R] = max(base_max[m,R], longest)
        # Unchanged matches in active templates must not tie the winner.
        for e in (0,1):
            top = (-742 if m==1 else 384) + 52*e
            j = (longest+1-top)//52
            if j >= max(R,23 if m==1 else 55) and j%2==e and 52*j+top==longest+1:
                last_static.append(z.z)
        x, y, c = z.grow
        if z.gates[1] == 1 and z.gates[4] == 3:
            x,y = y,x
        forms = ([(x,t)] if k==1 else [(x,s),(y,t)] if k==3 else
                 [(x,max(s,t)),(y,t),(c,t)])
        for group,offset in forms:
            if not group:
                continue
            for e in (0,1):
                val = max(group)+1-52*(offset+((e-offset)&1))
                leading[m,R,e] = max(leading[m,R,e],val)
                top = (-742 if m==1 else 384) + 52*e
                assert val <= top
                if val == top:
                    full_beats[m,e,R] += 1
    assert all(n == 0 for (m,R,l),n in field_count.items() if m == 1)
    assert all(n == 0 for (m,R,l),n in witnesses.items() if m == 1)
    assert all(tuple(row[:17])==tuple(single_stats[R])
               for (m,R),(row,_) in table.items() if m==1)
    assert not last_static
    assert full_beats == {(1,e,75):1 for e in (0,1)} | {(2,e,69):1 for e in (0,1)}
    print("direct profile-box sums", sum(samples.values()), "classes", len(samples))
    assert weights[1][20:] == [402296, 23] and weights[2][20:] == [16279878,1123]
    assert (max(weighted_lengths[1]),max(weighted_lengths[2])) == (106,1305)
    for m in (1,2):
        print("weight",m,weights[m], "fixed-length maximum",max(weighted_lengths[m]))
    rows = {}
    for m in (1,2):
        offsets = [-10**9,-10**9]
        fixed = 0
        seq = []
        for R in range(275):
            e = R%2
            fixed = max(fixed,base_max[m,R])
            for p in (0,1):
                offsets[p] = max(offsets[p],leading[m,R,p])
            y = max(fixed+1,52*R+offsets[e])
            seq.append(y if m==1 or R else 0)
            if R >= (23 if m==1 else 55):
                assert y == 52*R + (-742 if m==1 else 384) + 52*e
                n = sum(witnesses[m,r,y-1] for r in range(R+1)) if m==2 else 0
                if m == 1:
                    n = sum(count for (mm,t),(row,ls) in table.items() if mm==1 and t<=R
                            for l,n0,count in ls if l+1==y)
                n += int(R >= (75 if m==1 else 69))
                assert n == (2 if m==1 and R<=24 else 1)
                if R%2 and R < (75 if m==1 else 69):
                    key = [-R,18-R,0,0] if m==1 else [-12,3,-R,19-R]
                    assert table[m,R][0][33:] == key
        cut = 23 if m==1 else 55
        assert seq[cut-1] != 52*(cut-1) + offsets[(cut-1)%2]
        rows[m] = seq[:cut]
        print("saturation changes",m,[(i,y) for i,y in enumerate(seq[:cut]) if not i or y!=seq[i-1]])
    return {"weights":[[m,weights[m],sorted(weighted_lengths[m].items())] for m in (1,2)],
            "early_saturation":[rows[1],rows[2]]}


def main():
    small_boxes()
    data = stage()
    path = HERE / "limits.json"
    if sys.argv[1:] == ["--write"]:
        path.write_text(json.dumps(data,separators=(",",":"))+"\n",encoding="ascii")
    else:
        assert not sys.argv[1:]
        assert json.loads(path.read_text(encoding="ascii")) == json.loads(json.dumps(data))
    print("PASS")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    main()
