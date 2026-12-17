"""Reverse diagonal records in the last 8-legal sweep; see anti_axis.md.

Enumerates physical windows at one northward record, not periods.
"""
from collections import Counter
from axis3 import W, MOVES


def test(axis, past, future, period=4):
    inverse = W[::-1].translate(str.maketrans("01", "10"))
    current, initial = {}, {}
    nodes = Counter()
    sols = []

    def compatible(x, y, b):
        """For any candidate first black z with s(z)>=0, forbid z-j(2,2).

        Another visited site can be translated by all multiples of the
        displacement, horizontally for axis=0 and vertically for axis=1.
        """
        p = x, y
        for q, c in initial.items():
            diff = p[1 - axis] - q[1 - axis]
            if not diff or diff % 2 or (p[axis] - q[axis] - diff) % period:
                continue
            if diff > 0 and b and x + y >= 0:
                return False
            if diff < 0 and c and sum(q) >= 0:
                return False
        return True

    def prepend(x, y, h, word, left):
        nodes["past"] += 1
        if not left:
            sols.append(word)
            return
        dx, dy = MOVES[h]
        x, y = x - dx, y - dy
        if x + y >= 0:
            return
        b0 = initial.get((x, y))
        for b in ((1 - b0,) if b0 is not None else (0, 1)):
            s = str(b) + word
            if s[:8] not in inverse:
                continue
            if b0 is None and not compatible(x, y, b):
                continue
            initial[x, y] = b
            prepend(x, y, (h - 1 + 2 * b) % 4, s, left - 1)
            if b0 is None:
                del initial[x, y]
            else:
                initial[x, y] = b0

    def append(x, y, h, word):
        nodes["future"] += 1
        if len(word) == future:
            nodes["heads"] += 1
            prepend(0, 0, 0, word, past)
            return
        b0 = current.get((x, y))
        for b in ((b0,) if b0 is not None else (0, 1)):
            s = word + str(b)
            if s[-8:] not in inverse:
                continue
            if b0 is None:
                if not compatible(x, y, b):
                    continue
                initial[x, y] = b
            current[x, y] = 1 - b
            g = (h + 1 - 2 * b) % 4
            dx, dy = MOVES[g]
            append(x + dx, y + dy, g, s)
            if b0 is None:
                del initial[x, y], current[x, y]
            else:
                current[x, y] = b0

    append(0, 0, 0, "")
    print("axis", "HV"[axis], "displacement", period, "past", past,
          "future", future, "nodes", nodes["future"], nodes["past"],
          "heads", nodes["heads"], "survivors", len(sols))
    return sols


if __name__ == "__main__":
    assert not test(0, 26, 30)
    assert not test(1, 18, 22)
