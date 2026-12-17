"""Checks for ridge.md.  This is not a search for a nonstandard ant."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import product


def require(test, reason):
    if not test:
        raise ArithmeticError(reason)


def fresh_pass():
    """Both possible colours of the second class in a fresh passage."""
    for used in (0, 1):
        black = {(0, 0)}
        if used:
            black.add((1, 1))
        x, y, i, j = 0, 0, 0, -1
        visits = defaultdict(list)
        bits = []
        for t in range(11):
            require(x-y >= 0, "left half-plane")
            z = x, y
            visits[z].append(t)
            bit = int(z in black)
            bits.append(str(bit))
            if bit:
                i, j = -j, i
            else:
                i, j = j, -i
            black ^= {z}
            x, y = x+i, y+j
            if used and t == 6:
                break
        require(visits[0, 0][:2] == [0, 4], "first class")
        require(visits[1, 1] == ([6] if used else [6, 10]), "second class")
        print("second class prior black", used, "".join(bits),
              visits[0, 0], visits[1, 1])


def admitted(word):
    slope_l = min(Fraction(sum(word[6-k:6]), k) for k in range(1, 7))
    slope_r = max(Fraction(sum(word[6:6+k]), k) for k in range(1, 7))
    # The closed interval [slope_r, slope_l] must miss the open (-1,1).
    return slope_r > slope_l or slope_r >= 1 or slope_l <= -1


def slopes():
    edges = defaultdict(set)
    for word in product((-1, 1), repeat=12):
        if not admitted(word):
            continue
        if word[:-1] != word[1:]:
            edges[word[:-1]].add(word[1:])
    active = set()

    @cache
    def longest(v):
        require(v not in active, "nontrivial cycle")
        active.add(v)
        result = max(((n+1, (v[0],)+w)
                      for u in edges.get(v, ()) for n, w in [longest(u)]),
                     default=(0, v))
        active.remove(v)
        return result

    length, path = max(longest(w) for w in product((-1, 1), repeat=11))
    require(length == 69 and len(path) == 80, "longest path")
    print("nonconstant edges", sum(map(len, edges.values())),
          "maximum path length", length)
    print("one path", "".join("+" if b > 0 else "-" for b in path))


def path_check(points, vertical):
    times = Counter()
    history = defaultdict(list)
    height = {}
    for x, y, bit in points:
        history[x, y].append(bit)
        times[x-y, (x+y) % 4] += 1
        height[x-y] = max(x+y, height.get(x-y, x+y))
    require(all(v[0] == 0 for v in history.values()), "white background")
    end = points[-1][0]-points[-1][1]
    levels = gaps = 0
    for h, s in height.items():
        if abs(h) < 3 or abs(h-end) < 3 or h-1 not in height or h+1 not in height:
            continue
        if h % 2 == vertical:
            levels += 1
            for phase in (h % 4, (h+2) % 4):
                require(times[h, phase] >= 2, "twice in each class")
        if min(height[h-1], height[h+1]) < s-1:
            point = (s+h)//2, (s-h)//2
            require(h % 2 == vertical and history[point] == [0],
                    "single top visit")
            require(times[h, s % 4] >= 2, "lower copy of the top site")
            gaps += 1
    return levels, gaps


def finite_paths():
    totals = [0, 0]
    for length in (17, 50, 100, 200, 400, 800, 3200, 10000, 20000, 40000, 100000):
        black = set()
        x = y = 0
        i, j = 0, 1
        path = []
        for _ in range(length):
            z = x, y
            bit = int(z in black)
            path.append((x, y, bit))
            if bit:
                i, j = -j, i
            else:
                i, j = j, -i
            black ^= {z}
            x, y = x+i, y+j
        for rotation in range(4):
            for k, value in enumerate(path_check(path, rotation % 2)):
                totals[k] += value
            path = [(y, -x, b) for x, y, b in path]
    print("checked vertical-entry layers", totals[0],
          "height gaps with a forced lower copy", totals[1])


if __name__ == "__main__":
    fresh_pass()
    slopes()
    finite_paths()
