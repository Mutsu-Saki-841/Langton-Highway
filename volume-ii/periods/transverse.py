"""Finite checks for TRANSVERSE.md."""
from collections import Counter
from layer_episodes import replay, family, must


def test_word(w):
    first, final, _, _ = replay(w)
    west, east = Counter(), Counter()
    i = 0
    for c in w:
        if c == "W":
            west[i] += 1
            i += 1
        elif c == "E":
            i -= 1
            east[i] += 1
    a, b = min(i, 0), max(i, 0)
    n = b-a
    mixed = ("WE" in w)
    if mixed and i > 0:
        left, right = "0"+"1"*n+"0", "1"+"0"*(n-1)+"11"
    elif mixed:
        left, right = "0"+"1"*(n-1)+"00", "1"+"0"*n+"1"
    else:
        left, right = "0"+"1"*n, "1"+"0"*n
    for board, expected in ((first, left), (final, right)):
        real = "".join(str(int(board["V", j])) for j in range(a, b+1+mixed))
        must(real == expected, (w, real, expected))
    for j in range(a-1, b+3):
        diff = sum(int(final[k])-int(first[k]) for k in first if k[1] <= j)
        predicted = 2*west[j] + east[j] + 4*int(mixed and b < j)
        must(diff == predicted, (w, j, diff, predicted))
    return b-a+4


def test_front(mode):
    # One period in pass number, shift -1. On one representative of
    # each transverse class, collect all reads induced by this pass.
    words = {}
    start = 0
    history = {}
    for d in range(20, -21, -1):
        w = mode if mode != "bend" else ("WD" if d > 0 else "ED" if d < 0 else "D")
        words[d] = w
        q = -1
        for c in w:
            go = 1 if c == "E" else -1
            # A cell with base index i is visited on pass i at index 0.
            history.setdefault(("V", d), []).append((start, q != go))
            h, j = (d+1, start-1) if c == "E" else (d, start)
            history.setdefault(("H", h), []).append((j, c == "D"))
            if c != "D":
                start -= go
                q = -go
    count = 0
    for (axis, d), times in history.items():
        if abs(d) >= 20:
            continue
        times.sort()
        must(len({t for t, _ in times}) == len(times), (mode, d, times))
        must(all(color == bool(n % 2) for n, (_, color) in enumerate(times)),
             (mode, axis, d, times))
        must(axis == "V" or len(times) % 2 == 0, (mode, d, times))
        count += 1
    return count


if __name__ == "__main__":
    docs = [w for k in range(61) for w in family(k)]
    print("one-layer words", len(docs), "index cuts", sum(map(test_word, docs)))
    for kind in ("WD", "ED", "bend"):
        print("front", kind, "interior cell classes", test_front(kind))
