"""Every cyclic phase, its minimal seed, and one more arbitrary black site.

Python 3.10+. Run python -B phase_profiles.py ./scattering[.exe]
All finite checks are fail-closed. No file in the research archive is read.
"""
from pathlib import Path
import subprocess
import sys
from pristine import W, HEADS, S, I, V, SHIFT
from pristine import check, add, rot, replay, in_guard


def solve(c_verifier):
    stable = {}
    for q in HEADS:
        for n in range(1, 65):
            _, safe = replay(add(q, V, n))
            if safe:
                stable[q] = n
                break
        check(q in stable, "missing anchor", q)

    p, h = [(0, 0)], [0]
    for bit in W*4:
        g = (h[-1]+(-1 if bit == '1' else 1)) % 4
        p.append(add(p[-1], SHIFT[g]))
        h.append(g)
    check(h[104] == 0 and p[104] == V)

    jobs, sizes, horizons = {}, [], []
    rows = []
    for i in range(104):
        # All black reads beyond the initial 116 steps have a preceding read.
        earlier = {}
        for t in range(i, i+116):
            earlier.setdefault(p[t], t)
        first = {q: t for q, t in earlier.items() if W[t%104] == '1'}
        need = set(first)
        r = max(first.values()) - i + 1
        sizes.append(len(need))
        horizons.append(r)
        clean = need.copy()
        for t in range(i, 104):
            check((p[t] in clean) == (W[t] == '1'), "phase prefix", i, t)
            clean.symmetric_difference_update([p[t]])
        residual = {add(q, V, -1) for q in clean} ^ I
        check(all(in_guard(q) for q in residual), "residual", i)
        # This also verifies the whole clean ray and hence that no later
        # first-black site is required.
        check(need == {q for q, j in earlier.items() if j < i+r and W[j%104] == '1'})
        near = set(p[i:104]) | {add(q, V) for q in S}
        for q in HEADS:
            for depth in range(1, stable[q]):
                near.add(add(q, V, 1+depth))
        # Check that no ray part delegated to an anchor hits the old prefix.
        for q in HEADS:
            first_far = add(q, V, 1+stable[q])
            for a in set(p[i:104]):
                # a = first_far + k V, k >= 0, would violate shielding.
                if sum(a) == sum(first_far):
                    dy = a[1]-first_far[1]
                    check(dy < 0 or dy % 2 != 0, i, a, q)
        phase_jobs = []
        for z in sorted(near-need):
            coords = tuple(sorted(rot(add(q, p[i], -1), -h[i]) for q in need | {z}))
            num = jobs.setdefault(coords, len(jobs))
            phase_jobs.append(num)
        rows.append((i,len(need),r,len(residual),phase_jobs))
    check((min(sizes), max(sizes), sum(sizes), max(horizons)) == (11,22,1676,116))
    records = []
    for coords, num in jobs.items():
        s = " ".join(f"{x} {y}" for x, y in coords)
        records.append(f"{num} {len(coords)} {s}\n")
    result = subprocess.run([str(Path(c_verifier).resolve())],
                            input="".join(records), text=True,
                            stdout=subprocess.PIPE, check=True)
    times = {}
    for s in result.stdout.splitlines():
        num,t = map(int,s.split())
        check(num not in times and t>0)
        times[num] = t
    check(set(times) == set(jobs.values()), "coverage")
    print("phase first_black required_length old_residue near_cases max_time")
    for i, cost,r, residue,ids in rows:
        print(i, cost, r, residue, len(ids), max(times[j] for j in ids))
    print("verified phases, insertions, distinct seeds, max time, total steps:",
          104,sum(len(row[4]) for row in rows),len(jobs),max(times.values()),sum(times.values()))


if __name__ == "__main__":
    solve(sys.argv[1])
