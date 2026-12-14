"""Two facing panels of old wakes. No forbidden-factor filter is used."""
from __future__ import annotations

import argparse
from itertools import product

from core import WAKES, need

DF, DD = (1, 1, -1, -1), (-1, 1, 1, -1)


def rectangle(gap, i, j, u):
    a, b = -2, gap+3
    profile = WAKES[i][8:] + "0"*gap + WAKES[j][:3]
    cap = 16
    masks = {}
    original = 0
    for f in range(cap):
        for d in range(a, b+1):
            if (f+u-d) % 2:
                continue
            site = 1 << len(masks)
            masks[f, d] = site
            if int(profile[d-a]) >> (((f+u-d)//2) % 2) & 1:
                original |= site
    todo, seen = [original], {original}
    high = left = right = -1
    steps = 0
    while todo:
        state = todo.pop()
        for entrance in range(a+u%2, b+1, 2):
            board = state
            f, d, h = 0, entrance, u % 2
            for _ in range(100000):
                if f < 0:
                    if board not in seen:
                        todo.append(board)
                        seen.add(board)
                    break
                if not a <= d <= b:
                    break
                need(f < cap, ("unresolved upper excursion", gap, i, j, u))
                high = max(high, f)
                if d == a:
                    left = max(left, f)
                if d == b:
                    right = max(right, f)
                steps += 1
                z = masks[f, d]
                h = (h-1 if z & board else h+1) % 4
                board ^= z
                f += DF[h]
                d += DD[h]
            else:
                raise ValueError("unfinished excursion")
    return high, left, right, len(seen), steps


def pulses():
    """Relaxed one-side re-entry into P. External connectors are unspecified."""
    changed = {(-1, -1)}
    for j in range(3):
        start = 4*j
        fresh = []
        for x, y, word in [(1, 2, "0111100"), (1, -2, "01000010110"), (3, 2, "1")]:
            f, d, h = start+x, 1, 3
            for letter in word:
                need(-2 <= d <= 1 and start-2 <= f <= start+3)
                if d == -2:
                    fresh.append((f, d))
                    need((f, d) not in changed)
                bit = 0 if d == 1 else int(WAKES[2][d+10]) >> (((f-d)//2) % 2) & 1
                bit ^= int((f, d) in changed)
                need(str(bit) == letter)
                changed.symmetric_difference_update({(f, d)})
                h = (h+1-2*bit) % 4
                f += DF[h]
                d += DD[h]
            need((f, d, h) == (start+y, 2, 2) and "01010" not in word)
        need(fresh == [(start+2, -2)])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--gap", type=int, choices=(1, 3), default=1)
    cli.add_argument("--full", action="store_true")
    args = cli.parse_args()
    pulses()
    maxima = {}
    states = steps = 0
    for i, j, u in product(range(4), repeat=3):
        result = rectangle(args.gap, i, j, u)
        if args.full:
            print(args.gap, i, j, u, *result)
        states += result[3]
        steps += result[4]
        key = "MP"[i//2] + "MP"[j//2]
        maxima[key] = tuple(map(max, maxima.get(key, (-1,)*3), result[:3]))
    print("gap", args.gap, "states", states, "steps", steps)
    for k, row in sorted(maxima.items()):
        print(k, *row)


if __name__ == "__main__":
    main()
