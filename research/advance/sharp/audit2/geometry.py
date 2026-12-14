"""Two-arm audit by step-by-step reversal on ordinary Cartesian coordinates.

No imports from gate.py, affine.py, optimal.py or staircase.py. The previous
audit obtains W by a blank run and reads only the short construction literals.
All complex numbers below have small integral real and imaginary parts.
"""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "audit"))
from reverse_dual import W, SOURCE, phase, factors, check

R = phase(16)
G = R + R[:93] + SOURCE["H"] + R[93:]
Y = phase(95)
Q = Y[:70] + SOURCE["middle"] + Y[-79:]
P = R * 2 + R[:7]
M, Z = Q[32:60], Q[32:177]
RIGHT, LEFT = True, False


def turn(j):
    return P + M * j + Z


def project(z):
    return int(z.real + z.imag), int(z.imag), int(-7*z.real - 5*z.imag)


def feed(board, z, h, word, right=True):
    """Append or undo all steps. Values are (first input, final output).

    A conflict leaves a partially changed board. Always pass a copy when
    the caller needs to keep the initial board. A left suffix is reversed
    from its exact terminal pose; no missing prefix is simulated.
    """
    for letter in word if right else reversed(word):
        bit = int(letter)
        if right:
            first, now = board.get(z, (bit, bit))
            if now != bit:
                return None
            board[z] = first, 1-bit
            h *= 1j if bit else -1j
            z += h
        else:
            z -= h
            h *= -1j if bit else 1j
            before, last = board.get(z, (1-bit, 1-bit))
            if before != 1-bit:
                return None
            board[z] = bit, last
    return z, h


def canonical(left, right, charge, board, depth):
    threshold = min(left.imag, right.imag) - depth
    cells = frozenset((z-left, c) for z, c in board.items() if z.imag >= threshold)
    return right-left, charge, cells


def grow(state, side, depth, stop):
    rel, charge, cells = state
    tip, heading = (rel, -1j) if side else (0j, 1j)
    choices = [turn(j) if side else turn(j)[79:] for j in range(9)] if stop else (R,G)
    for w in choices:
        c = charge + (side and w == G)
        if c > 5:
            continue
        board = dict(cells)
        out = feed(board, tip, heading, w, side)
        if out is None:
            continue
        if stop:
            yield rel, c, frozenset(board.items())
        else:
            dest, h = out
            check(h == heading and dest.imag > tip.imag, "monotonicity")
            yield canonical(0j if side else dest, dest if side else rel, c, board, depth)


def validate_margins():
    for side in (LEFT, RIGHT):
        for w in [R, G] + [turn(i) if side else turn(i)[79:] for i in range(9)]:
            board = {}
            h = -1j if side else 1j
            z, q = feed(board, 0j, h, w, side)
            check(min(p.imag for p in board) >= -4, "insufficient trimming margin")
            if w in (R,G):
                check(q == h and z.imag == (2 if w == R else 7), "leg height")
    # Undoing a suffix must agree with the corresponding suffix of the full
    # chronology for every admissible amount of initial truncation.
    for i in range(9):
        w = turn(i)
        where = feed({}, 0j, 1j, w[79:], LEFT)
        for k in range(80):
            check(feed({}, *where, w[79:]) == (0j, 1j), "suffix round trip")
            old = feed({}, 0j, 1j, w[k:], LEFT)
            check(feed({}, *old, w[k:79]) == where, "common left pose")


def two_arms(depth=4, tie_right=False):
    """Explore reciprocal visits with independent scheduling and retention."""
    queue = []
    for i in range(3):
        board = {}
        z, h = feed(board, 0j, 1j, turn(i))
        check(h == -1j and z == 18+4*i+2j, "center")
        queue.append(canonical(0j, z, 2*i, board, depth))
    seen = set(queue)
    counts = Counter()
    while queue:
        s = queue.pop()
        rel = s[0]
        side = rel.imag < 0 or (tie_right and rel.imag == 0)
        for a in grow(s, side, depth, True):
            one = [(a, 0)]
            while one:
                b, k = one.pop()
                counts[k] += 1
                check(k < 20, "one arm did not terminate")
                check(not list(grow(b, not side, depth, True)), "second stop")
                one.extend((c,k+1) for c in grow(b, not side, depth, False))
        for a in grow(s, side, depth, False):
            if a not in seen:
                seen.add(a)
                queue.append(a)
        check(len(seen) <= 10000, "unclosed state space")
    span = [project(s[0])[0] for s in seen]
    reply = len(seen), min(span), max(span), tuple(counts[k] for k in range(max(counts)+1))
    print("two arms", depth, "right tie" if tie_right else "left tie", reply)
    return reply


if __name__ == "__main__":
    validate_margins()
    check(two_arms() == (1204,16,30,(1960,1187,43,25)), "comparison")
    two_arms(5, True)
    print("PASS")
