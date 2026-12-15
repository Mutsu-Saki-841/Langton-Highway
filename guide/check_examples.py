"""Recompute selected examples from the book, using only Python 3.

Run with python -B guide/check_examples.py. No files, caches or libraries
are needed. These are proofs of entry for the listed placements only.
"""

STEP = ((0, 1), (1, 0), (0, -1), (-1, 0))  # North, east, south, west.
START = (0, 0, 0)
PERIOD = 104


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def walk(black, pose, steps, sites=None):
    """Mutate the finite set of black cells. The first read has index zero."""
    x, y, d = pose
    bits = bytearray()
    for _ in range(steps):
        p = x, y
        if sites is not None:
            sites.append(p)
        b = p in black
        bits.append(b)
        d = (d + 1 - 2 * b) % 4
        if b:
            black.remove(p)
        else:
            black.add(p)
        x += STEP[d][0]
        y += STEP[d][1]
    return (x, y, d), bits


def repeats(black, pose, cycle):
    """Certify a perpetual cycle by induction on the future footprint F."""
    after, sites = black.copy(), []
    end, bits = walk(after, pose, PERIOD, sites)
    dx, dy = end[0] - pose[0], end[1] - pose[1]
    if bits != cycle or end[2] != pose[2] or abs(dx) != 2 or abs(dy) != 2:
        return False

    # F is the union of the rays p + n*(dx,dy), p in sites, n >= 0.
    # Reflect axes to make the drift (2,2). A ray then has fixed x-y and
    # x parity, and covers every such point from its smallest x onward.
    def ray(x, y):
        x, y = x * (dx // 2), y * (dy // 2)
        return (x - y, x % 2), x

    first = {}
    for p in sites:
        key, x = ray(*p)
        first[key] = min(x, first.get(key, x))

    def footprint(board, sx, sy):
        for x, y in board:
            p = x - sx, y - sy
            key, a = ray(*p)
            if key in first and a >= first[key]:
                yield p

    # The translated-back board agrees on F, whites included. The next lap
    # therefore makes identical flips, and F + (dx,dy) is a subset of F.
    return set(footprint(black, 0, 0)) == set(footprint(after, dx, dy))


def factors(w, r):
    return {(w + w)[i:i+r] for i in range(PERIOD)}


def entry(seed, w):
    """Probe at powers of two, independently of all expected entry times."""
    black, pose, reads = set(seed), START, bytearray()
    for power in range(7, 21):
        pose, block = walk(black, pose, 2**power - len(reads))
        reads.extend(block)
        cycle = reads[-PERIOD:]
        if cycle not in w + w or not repeats(black, pose, cycle):
            continue
        # At this point reads is followed by cycle forever. Peel off every
        # matching prior bit. Distinct 20-factors make the phase unique.
        e = len(reads)
        while e and reads[e-1] == cycle[(e-1-len(reads)) % PERIOD]:
            e -= 1
        if e:
            check(bytes(reads[e-1:e+20]) not in factors(w, 21), "earlier entry")
        return e, bytes(reads[:e+20])  # Keep the seam for overlapping windows.
    raise RuntimeError("No entry certificate within probe limit. Result unknown.")


def defects(reads, e, w, r):
    check(1 <= r <= 21 and len(reads) >= e+r-1, "insufficient seam for window")
    legal = factors(w, r)
    return (i for i in range(e) if reads[i:i+r] not in legal)


def main():
    # Book, Ch. 1. Obtain phase zero directly from the all-white orbit.
    black = set()
    pose, _ = walk(black, START, 9977)
    end, bits = walk(black.copy(), pose, PERIOD)
    w = bytes(bits)
    check(end == (pose[0]-2, pose[1]-2, pose[2]) and repeats(black, pose, w),
          "white-board translation")
    check(len(factors(w, 20)) == PERIOD and entry(set(), w)[0] == 9977, "white entry")
    counts = [len(factors(w, r)) for r in range(1, 6)]
    check(counts == [2, 4, 8, 16, 27], "cyclic factors")
    print("White board: E=9977, drift=(-2,-2). Cyclic factors at r=1..5:", counts)

    # A remote flip leaves the observed cycle unchanged but invalidates induction.
    altered = black ^ {(pose[0]-2000, pose[1]-2000)}
    check(walk(altered.copy(), pose, PERIOD)[1] == w and not repeats(altered, pose, w),
          "missed a remote obstruction")
    print("Negative test: rejected a matching period with a remote obstruction.")

    # Ch. 9, H_3 in the even construction (Lean Entry.seed 16).
    h = {(-6, 2), (-5, 2), (-5, 3), (-4, 2), (-4, 4),
         (-3, 4), (-2, 3), (0, 2), (0, 4)}
    for _ in range(2):
        h = {(0, 2), (-2, 3)} | {(x, y+2) for x, y in h}
    seed = {(x+1, y+1) for x, y in h | {(-2, 1), (0, -1), (0, 0)}}
    e, reads = entry(seed, w)
    ns = [sum(1 for _ in defects(reads, e, w, r)) for r in range(9, 13)]
    check(len(seed) == 16 and e == 86 and reads[e:e+20] == w[:20]
          and ns == [0, 0, 0, 0], "16-cell nine-legal example")
    print(f"16 cells, nine-legal example: E={e}, phase=0, N9..N12={ns}")

    # Chs. 9 and 14. Five fixed cells and a translating eleven-cell patch.
    fixed = {(-2, 1), (-1, -3), (-1, 0), (0, -3), (2, -3)}
    patch = {(3, 1), (3, 5), (3, 6), (3, 7), (4, 1), (4, 2),
             (4, 3), (4, 6), (5, 1), (5, 4), (5, 5)}
    for n in (0, 1, 1000):
        seed = fixed | {(x+2*n, y+2*n-3) for x, y in patch}
        e, reads = entry(seed, w)
        bad = list(defects(reads, e, w, 9))
        check(len(seed) == 16 and e == 78+104*n and not list(defects(reads, e, w, 8))
              and bad == [41, 49, 54, 77+104*n], f"delay n={n}")
        print(f"16 cells, n={n}: E={e}, N8=0, N9={len(bad)}, starts={bad}")
        if n == 1000:
            word = reads[e-1:e+8]
            left, right = word[:8], word[1:]
            phases = [[i for i in range(PERIOD) if (w+w).startswith(part, i)]
                      for part in (word, left, right)]
            digits = "".join(map(str, word))
            check(digits == "001101101" and phases == [[], [6], [97]], "nine-bit seam")
            print(f"  At {e-1}: {digits} absent from W. Its 8-bit factors "
                  f"{digits[:8]} and {digits[1:]} start at cyclic phases "
                  f"{phases[1][0]} and {phases[2][0]} (zero-based).")

    # Appendix A. Mask bit x + 4*y, anchored at (min x, min y).
    def placement(mask, a, b, expected):
        seed = {(a+i%4, b+i//4) for i in range(16) if mask & (1 << i)}
        e, reads = entry(seed, w)
        ns = [sum(1 for _ in defects(reads, e, w, r)) for r in (5, 6, 10)]
        check((e, *ns) == expected, f"{mask:#06x} at {(a,b)}: got {(e, *ns)}")
        print(f"0x{mask:04X} at ({a},{b}): E={e}, N5={ns[0]}, N6={ns[1]}, N10={ns[2]}")
        return ns[1]

    placement(0x1176, -42, -15, (22875, 466, 2021, 10308))
    placement(0x1176, -44, -17, (23095, 467, 2028, 10355))
    other = placement(0xB2F3, -92, -75, (320197, 8605, 34715, 173750))
    for r, expected, delta in [(1663, (692076, 8654, 34714, 179849), -1),
                               (1664, (698988, 8717, 34964, 181173), 249)]:
        q = (r - 164) // 20  # Chapter 5, X_{9,q}
        diff = placement(0x4238, -164-20*q, -135-20*q, expected) - other
        check(diff == delta, f"N6 comparison at R={r}")
        print(f"R={r}: N6(0x4238) - N6(0xB2F3) = {diff:+d}")
    print("PASS: permanent tails, with a bad 21-window at each E-1.")
    print("Only these placements. No claim of optimality, uniqueness or general convergence.")


if __name__ == "__main__":
    main()
