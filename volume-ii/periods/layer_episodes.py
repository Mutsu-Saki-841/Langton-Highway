"""Check the one-layer case split and the two blocking edges after a reversal.
This is a finite regression test, not a bound on arbitrary run lengths.
"""
from collections import Counter
from itertools import product


def must(ok, label):
    if not ok:
        raise RuntimeError(label)


def replay(word):
    # H-lower and H-upper edges are indexed by the lower endpoint of
    # a flat crossing on the current layer, from labels i and i+1.
    plane = {}
    first = {}
    old_black = []
    self_ink = []
    direction, i = -1, 0

    def visit(key, black):
        if plane.get(key, black) != black:
            return False
        if key not in plane:
            first[key] = black
            if black:
                old_black.append(key)
        elif black:
            self_ink.append(key)
        plane[key] = not black
        return True

    for letter in word:
        east = letter == "E"
        move = 1 if east else -1
        jump = letter == "D"
        if not visit(("V", i), direction != move):
            return None
        site = ("U", i - 1) if east else ("L", i)
        if not visit(site, jump):
            return None
        if not jump:
            direction = -move
            i -= move
    return first, plane, old_black, self_ink


def family(k):
    outputs = {"W" * k + "D", "E" * k + "D"}
    if k >= 3:
        outputs |= {"W" * (k - 1) + "ED", "W" + "E" * (k - 1) + "D"}
    return outputs


def check(k):
    found = set()
    numbers = Counter()
    for seq in product("EW", repeat=k):
        word = "".join(seq) + "D"
        trial = replay(word)
        if trial is None:
            continue
        found.add(word)
        first, final, old, self_ink = trial
        turns = word.count("WE")
        must(len(old) == k + 1 - 3 * turns, "number of old black cells")
        must(len(self_ink) == turns, "number of self-created reads")
        must(sum(final.values()) - sum(first.values()) == 4 * turns,
             "total ink change")
        writes = sum(t == "V" and value for (t, _), value in final.items())
        if not turns:
            must(writes == 1, "straight segment")
            numbers["pure"] += 1
        else:
            first_type = word.startswith("WW")
            left, right, barrier = (0, k - 1, k - 3) if first_type else (2 - k, 1, 0)
            must(final["V", left] and final["V", right], "surviving marks")
            must(final["L", barrier] and final["U", right - 1], "blocking edges")
            must(writes == (3 if first_type else 2), "surviving V marks")
            numbers["mixed"] += 1
    must(found == family(k), "class mismatch")
    return numbers


if __name__ == "__main__":
    stats = Counter()
    for k in range(15):
        numbers = check(k)
        stats.update(numbers)
        print("stays", k, "pure", numbers["pure"], "mixed", numbers["mixed"])
    print("all", sum(stats.values()), "pure", stats["pure"], "mixed", stats["mixed"])
