"""Least multiplier in N_r <= c*N_k for Langton's ant, 1 <= k <= r.

Run python -B ratio.py 21 105. Default to finite black seeds, or pass
--arbitrary to include infinite supports. Use --sites for a finite
witness. For a limiting family, --repeat n selects the number of copies.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from pathlib import Path

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
U = "0010111100001001000011110100"
B18 = "010000111101000010"
D = 13
HERE = Path(__file__).resolve().parent

# C_14, increment through 20, C_21, good 21-runs before defects.
# None represents the unbounded initial run of D.
ROWS = (
    (1, 1, 9, (1, 18)),
    (2, 1, 9, (38,)),
    (7, 1, 15, (26, 25)),
    (11, 1, 21, (8, 14, 14, 9)),
    (8, 1, 16, (43, 39)),
    (12, 1, 20, (42, 42)),
    (13, 1, 21, (43, 42)),
    (7, 1, 15, (72, 24)),
    (9, 2, 25, (19, 39, 25, 24)),
    (10, 2, 24, (58, 53)),
    (8, 2, 24, (115, 1, 18, 25)),
    (17, 3, 40, (46, 39, 45, 1, 46)),
    (12, 5, 51, (19, 39, 25, 1, 18, 1, 18, 24, 24)),
    (6, 1, 13, (None,)),
    (10, 4, 41, (258, 1, 18, 1, 18, 24, 24)),
)


def counts(k):
    if not isinstance(k, int) or k < 14:
        raise ValueError("expected an integer k >= 14")
    if k <= 20:
        return tuple(a + b * (k - 14) for a, b, _, _ in ROWS)
    return tuple(c + sum(k - 21 if g is None else min(k - 21, g)
                         for g in gaps) for _, _, c, gaps in ROWS)


def ratio(k, r):
    """For k >= 14, return the least constant and all maximizing rows."""
    if k > r:
        raise ValueError("expected k <= r")
    candidates = [Fraction(a, b) for a, b in zip(counts(r), counts(k))]
    best = max(candidates)
    return best, tuple(i for i, a in enumerate(candidates) if a == best)


def multiplier(k, r, finite=True):
    """Return an exact Fraction, or None if no finite multiplier works."""
    if not isinstance(k, int) or not isinstance(r, int) or not 1 <= k <= r:
        raise ValueError("expected 1 <= k <= r")
    if k >= 14:
        return ratio(k, r)[0]
    if r <= 4:
        return Fraction(0)
    if r == k:
        return Fraction(1)
    if (k, r) == (10, 11):
        return Fraction(2)
    if finite and r == 12 and k in (10, 11):
        return Fraction(16 if k == 10 else 9, 5)
    return None


def example12(k):
    """Exact maximizing finite seed prescription for k = 10 or 11."""
    if k not in (10, 11):
        raise ValueError("expected k = 10 or 11")
    a = "000111101000010"
    c = "1111000010010000111101000010"
    d = "1100111100110000110010110110101100001101000010"
    extra = B18 + c * 5 + d + B18 if k == 10 else ""
    return "01101000010" + a + c + d + extra + B18[:-1], 16


def finite_rows():
    for line in (HERE / "witnesses.txt").read_text(encoding="ascii").splitlines():
        i, phase, w = line.split()
        yield int(i), (w, int(phase))


def witness(i, r, repeat=None):
    """Return a prefix and the phase of the periodic tail."""
    if i == 0:
        if repeat is None or repeat < 1:
            raise ValueError("only a limiting ratio, supply --repeat n with n >= 1")
        return U * repeat, 23
    if i == D:
        return W * max(3, (r - 15 + 103) // 104) + W[:14], 0
    return dict(finite_rows())[i]


def seed(prefix, phase):
    """List the first-read black cells, with north as initial heading."""
    x = y = h = 0
    seen = {}
    for bit in prefix + (W[phase:] + W[:phase]) * 6:
        if (x, y) not in seen:
            seen[x, y] = bit
            if bit == "1":
                yield x, y
        elif seen[x, y] == bit:
            raise ValueError("inconsistent consecutive reads")
        seen[x, y] = bit
        h = (h + (1 if bit == "0" else -1)) % 4
        x += (0, 1, 0, -1)[h]
        y += (1, 0, -1, 0)[h]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("k", type=int)
    cli.add_argument("r", type=int)
    cli.add_argument("--arbitrary", action="store_true")
    cli.add_argument("--sites", action="store_true")
    cli.add_argument("--repeat", type=int)
    args = cli.parse_args()
    k, r, n = args.k, args.r, args.repeat
    if not 1 <= k <= r:
        cli.error("expected 1 <= k <= r")
    if n is not None and n < 1:
        cli.error("expected --repeat n with n >= 1")
    best = multiplier(k, r, not args.arbitrary)
    print("sharp multiplier", best if best is not None else "unbounded")
    if r <= 4:
        print("both counts vanish identically")
        return
    if k >= 14:
        _, ids = ratio(k, r)
        print("winning rows", *ids)
        print("attained", ids != (0,))
        if not args.sites:
            return
        if not ids[-1] and n is None:
            cli.error("only a limiting ratio, supply --repeat n")
        w, phase = witness(ids[-1], r, n)
        print("row", ids[-1])
    elif k == r:
        print("attained", True)
        w, phase = "0", 24
    elif k in (10, 11) and r == 12:
        if args.arbitrary:
            print("infinite example 01101000010000111101 U_26^omega")
            print("N10 = N11 = 0, N12 = 1")
            return
        print("attained", True)
        w, phase = example12(k)
    elif (k, r) == (10, 11) and args.arbitrary:
        print("attained", True)
        print("infinite example 10 U_7^omega, N10 = 1, N11 = 2")
        return
    elif k in (9, 13) or (k, r) == (10, 11):
        if best is not None:
            print("attained", False)
        print("family", "U^n W_23^omega" if k == 13 else "B^n W_17^omega")
        if not args.sites:
            return
        if n is None:
            cli.error("select a family member with --repeat n")
        w, phase = (U*n, 23) if k == 13 else (B18*n, 17)
    else:
        print("a finite example has N_k = 0 and N_r = 1")
        if k <= 8:
            w, phase = "0", (24, 83, 93, 99, 25)[max(4, k)-4]
        else:
            w, phase = "1", 0
    if not args.sites:
        return
    sites = sorted(seed(w, phase))
    print("prefix", len(w), "tail phase", phase)
    print("initial black cells", len(sites))
    for x, y in sites:
        print(x, y, sep=",")


if __name__ == "__main__":
    main()
