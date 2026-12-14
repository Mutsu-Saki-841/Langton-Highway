"""Independent simulation of representative extremizers in the offline lab.

No placement evaluator, lookup table, or compressed recurrence is used here.
Input: reported black cells plus a window length. The caller compares counts.
"""
from __future__ import annotations
from random import Random

P = 104
V = ((0, 1), (1, 0), (0, -1), (-1, 0))


def require(value, message):
    if not value:
        raise ValueError(message)


def trace(seed, steps, logging=False, initial=(0, 0, 0)):
    board = set(seed)
    bits = bytearray()
    frames = []
    x, y, d = initial
    for _ in range(steps):
        b = int((x, y) in board)
        if logging:
            frames.append((x, y, d, b, len(board)))
        bits.append(b)
        board.symmetric_difference_update({(x, y)})
        d = (d + (3 if b else 1)) % 4
        dx, dy = V[d]
        x += dx
        y += dy
    return bytes(bits), board, (x, y, d), frames


def tile(board, pose, cycle):
    """Does this input certify repetition of one translated standard tile?

    F is the set of positions in a tile plus their nonnegative translates.
    If the current field and the output shifted back by the displacement agree
    on F, both read the same first tile. Updating its cells leaves agreement
    on F. Shifting back again preserves it, since F + displacement lies in F.
    This translates the agreement indefinitely. The test below groups rays
    by diagonal and x parity, and compares their first longitudinal position.
    """
    read, after, (xx, yy, dd), frames = trace(board, P, True, pose)
    x, y, d = pose
    if read != cycle:
        return False
    u, v = xx-x, yy-y
    require(dd == d and abs(u) == abs(v) == 2, "unexpected standard displacement")
    changed = board ^ {(a-u, b-v) for a, b in after}
    rays = {}
    for a, b, *_ in frames:
        key = (a*v-b*u, a % 2)
        distance = a*u+b*v
        rays[key] = min(rays.get(key, distance), distance)
    for a, b in changed:
        first = rays.get((a*v-b*u, a % 2))
        if first is not None and a*u+b*v >= first:
            return False
    return True


def white_reference():
    read, board, pose, _ = trace([], 9977)
    word = trace(board, P, initial=pose)[0]
    require(read[-1] != word[-1] and tile(board, pose, word), "blank onset")
    return word


def cyclic(word, r):
    long = word*(r//P+2)
    return {long[i:i+r] for i in range(P)}


def defects(bits, word, r):
    """N_r for the infinite readout bits + word^infinity, raw 0/1 bytes."""
    n = len(bits)
    full = bits + (word*(r//P+1))[:r-1]
    if r < 20:
        valid = cyclic(word, r)
        return sum(full[i:i+r] not in valid for i in range(n))
    # Every cyclic 20-block of W has just one phase. A run of k consecutive
    # advancing phases is a legal block of length k+19, and conversely.
    phase = {(word+word)[i:i+20]: i for i in range(P)}
    require(len(phase) == P, "20-bit uniqueness")
    count, run, prev = n, 0, None
    for i in range(len(full)-19):
        j = phase.get(full[i:i+20])
        if j is None:
            run = 0
        elif prev is not None and j == (prev+1) % P:
            run += 1
        else:
            run = 1
        if run >= r-19:
            count -= 1
        prev = j
    return count


def test_counts(word):
    rng = Random(1507)
    tries = 0
    for _ in range(16):
        k = rng.randrange(P)
        w = (word+word)[k:k+P]
        prefix = bytes(rng.getrandbits(1) for _ in range(15))
        bits = prefix + w*3 + prefix + w[:rng.randrange(P)]
        for r in (1, 4, 5, 9, 19, 20, 21, 103, 104, 105, 225, 390):
            factors = cyclic(w, r)
            full = bits+w*5
            brute = sum(full[i:i+r] not in factors for i in range(len(bits)))
            require(defects(bits, w, r) == brute, "phase/direct disagreement")
            tries += 1
    return tries


def witness(seed, r, word):
    """Uncompressed ant, certified suffix, exact two defect counts and onset.

    The three-million step guard applies only to these finite regression tests.
    Reaching it fails the test and makes no assertion of nonconvergence.
    """
    require(1 <= r <= 100_000, "direct replay covers moderate lengths only")
    bits = bytearray()
    board = set(seed)
    pose = (0, 0, 0)
    rotations = cyclic(word, P)
    for _ in range(150):
        more, board, pose, _ = trace(board, 20_000, initial=pose)
        bits.extend(more)
        w = more[-P:]
        if w in rotations and tile(board, pose, w):
            bits = bytes(bits)
            onset = len(bits)
            full = bits+w
            while onset and full[onset-1] == full[onset+P-1]:
                onset -= 1
            return defects(bits, w, 5), defects(bits, w, r), onset
    raise ValueError("no translation certificate before replay guard")
