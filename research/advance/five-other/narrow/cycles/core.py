"""Checks for positive-diagonal motion over standard old wakes."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
WAKES = ('32211120123', '31122210213', '32102111223', '31201222113')
DELTA = ((0, 1), (1, 0), (0, -1), (-1, 0))


def need(test, detail='failed check'):
    if not test:
        raise ValueError(detail)


def swap(field):
    return field.translate(str.maketrans('12', '21'))


def starts(field, first=0):
    """Parse complete, pairwise disjoint wakes. Empty rows are allowed."""
    j, offsets = 0, []
    while j < len(field):
        if field[j] == '0':
            j += 1
            continue
        need((first+j) % 2 == 0 and field[j:j+11] in WAKES, ('profile', field, j))
        offsets.append(first+j)
        j += 11
    return offsets


def route(pose, word):
    """Return all read events and the departure pose in F,D,heading."""
    F, D, h = pose
    need(F % 2 == D % 2 == h % 2)
    x, y = (F+D)//2, (F-D)//2
    visits = []
    for c in word:
        bit = int(c)
        need(bit in (0, 1))
        visits.append((x-y, y, bit))
        h = (h+1-2*bit) % 4
        dx, dy = DELTA[h]
        x += dx
        y += dy
    return visits, (x+y, x-y, h)


def log_check(profile, first, events, stride):
    """Check each class (D, y mod stride), preserving time ties."""
    need(stride > 0 and stride % 2 == 0)
    groups = defaultdict(list)
    for t, (d, y, b) in enumerate(events):
        need(first <= d < first+len(profile))
        groups[d, y % stride].append((-y, t, b))
    for (d, p), a in groups.items():
        color = int(profile[d-first]) >> (p % 2) & 1
        for i, (_, _, b) in enumerate(sorted(a)):
            need(b == (color ^ (i % 2)), ('orbit', d, p, i))
    return groups


def completion(profile, first, groups, stride):
    """Finite XOR correction before lap zero. Fill holes in each orbit."""
    flips = set()
    for (d, _), a in groups.items():
        bits = {}
        for neg, _, b in a:
            bits.setdefault(-neg, b)
        for y in range(min(bits), max(bits)+1, stride):
            if y in bits:
                required = bits[y]
            if required != (int(profile[d-first]) >> (y % 2) & 1):
                flips.add((d+y, y))
    return flips


def replay(profile, first, events, groups, stride, flips):
    """One lap from the correction, then the exact infinite footprint test."""
    after = set(flips)
    for d, y, bit in events:
        pos = d+y, y
        original = int(profile[d-first]) >> (y % 2) & 1
        need((original ^ int(pos in after)) == bit)
        after.symmetric_difference_update({pos})
    changes = flips ^ {(x-stride, y-stride) for x, y in after}
    low = {key: min(-x for x, _, _ in a) for key, a in groups.items()}
    for x, y in changes:
        key = x-y, y % stride
        need(key not in low or y < low[key], ('future footprint', x, y))


def certify(profile, pose, word, stride):
    need(word and (word+word).find(word, 1) == len(word), 'nonprimitive word')
    starts(profile)
    events, end = route(pose, word)
    F, d, h = pose
    need(end == (F+2*stride, d, h))
    lanes = [x for x, _, _ in events]
    need((min(lanes), max(lanes)) == (0, len(profile)-1))
    groups = log_check(profile, 0, events, stride)
    flips = completion(profile, 0, groups, stride)
    replay(profile, 0, events, groups, stride, flips)
    return flips


def defects(word, r):
    need(1 <= r <= len(W) and len(word) >= r)
    ok = {(W+W)[i:i+r] for i in range(len(W))}
    text = word+word[:r-1]
    return sum(text[i:i+r] not in ok for i in range(len(word)))


def canonical(word):
    """Least rotation. A 32-character prefix only accelerates comparisons."""
    text = word+word
    prefix = min(text[i:i+32] for i in range(len(word)))
    start = text.find(prefix)
    result = word
    while 0 <= start < len(word):
        result = min(result, text[start:start+len(word)])
        start = text.find(prefix, start+1)
    return result
