"""Seven seam witnesses and the upper envelope of attainable costs.

Run with Python 3.10+ and assertions enabled. This script also checks a
finite inductive invariant for every infinite standard continuation.
"""
from functools import cache

W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110"
BRIDGES = (
 (11,14,"",0),
 (10,28,"",2),
 (9,32,"11",0),
 (2,27,"",31),
 (1,89,"100001111010000100001111010000101100",93),
 (9,15,"101111000010010000111101000010000111101000010000111101000010010000111101000010110101100001101",16),
 (8,60,"111010000100100001111010000100001111010000101100111100110000110010000101",0),
)

V = -2+2j
START = -32*V


def f(z):
    return int(z.imag-z.real)


def on_road(z):
    return (z.real <= 0 and z.imag >= 0) or z in (-3-1j, -2-1j)


def replay(w, z=0j):
    h = 1j
    last, required, trail = {}, set(), []
    for c in w:
        if z in last:
            assert c != last[z]
        elif c == "1":
            required.add(z)
        last[z] = c
        trail.append(z)
        h *= 1j if c == "1" else -1j
        z += h
    black = {q for q in last if last[q] == "0"}
    return required, trail, black, z, h


def check_road(black, origin, reference):
    assert {z-origin for z in black if on_road(z-origin)} == reference


def verify_physics():
    initial, path, end, z, h = replay(W)
    assert len(W) == 104 and (z, h) == (V, 1j)
    assert len(initial) == 13 and all(map(on_road, path))
    assert max(map(f, path)) - 33*f(V) < -116
    check_road(end, V, initial)
    mandatory, _, _, z, h = replay(W*32, START)
    assert mandatory == {q+START for q in initial} and (z, h) == (0j, 1j)
    for t, p, a, q in BRIDGES:
        s = W*32 + W[:p] + a + W[q:] + W*6
        required, trial, black, z, h = replay(s, START)
        extra = required - mandatory
        assert mandatory <= required and len(extra) == t
        j = 32*104+p
        assert s[j] == "1" and W[p] == "0" and trial[j] in extra
        assert not (extra & set(trial[:j]))
        assert min(map(f, trial[32*104:])) >= -2
        assert h == 1j and f(z) >= 0
        check_road(black, z, initial)
        sites = sorted((int(b.real),int(b.imag)) for b in extra)
        print("t", t, "start", p, "added cells", sites)


@cache
def factors(k):
    w = W*(2+k//104)
    return {w[i:i+k] for i in range(104)}


def bit(i, p, a, q):
    if i < p:
        return W[i % 104]
    if i < p+len(a):
        return a[i-p]
    return W[(i+q-p-len(a)) % 104]


def right_start(p, a, q):
    assert bit(p,p,a,q) != W[p]
    b = p+len(a)
    while bit(b-1,p,a,q) == W[(b-1+q-p-len(a)) % 104]:
        b -= 1
        assert b >= p-19
    return b


def charge(k, p, a, q):
    # Starts earlier than p+1-k or at least p+len(a) are standard.
    segment = "".join(bit(i,p,a,q) for i in range(p+1-k, p+len(a)+k))
    return sum(segment[i:i+k] not in factors(k) for i in range(len(a)+k-1))


def goal(t, k):
    if k <= 6:
        return 0
    if k == 7:
        return 4 if t == 1 else 2 if t <= 7 else 1 if t == 8 else 0
    if k == 8:
        return 8 if t == 1 else 4 if t <= 7 else 2 if t <= 9 else 1 if t == 10 else 0
    if t == 1:
        return 3*k-16 if k <= 12 else min(2*k-4, k+35)
    if t == 11:
        return k-8
    if t == 10:
        return k-7
    if t == 9 and k == 9:
        return 5
    return k-3 if k <= 12 else 11 if k == 13 else k-1


def verify_costs():
    assert len(factors(20)) == 104
    offsets = [right_start(p,a,q)-p for _,p,a,q in BRIDGES]
    assert offsets == [-7,-6,2,0,36,93,72]
    end = max(39, max(offsets)+39)
    for k in range(1,end+2):
        costs = [charge(k,p,a,q) for _,p,a,q in BRIDGES]
        for cost, gap in zip(costs, offsets):
            if k >= gap+39:
                assert cost == k+gap-1
        for t in range(1,12):
            best = min(c for c,(m,*_) in zip(costs,BRIDGES) if m <= t)
            assert best == goal(t,k)
        if k in (6,7,8,9,10,11,12,13,14,39,end):
            print("k", k, "bridge costs", costs)
    print("Gaps", offsets, "all affine from k =", end)
    print("PASS. Seven bridges attain the target envelope for t=1..11.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    verify_physics()
    verify_costs()
