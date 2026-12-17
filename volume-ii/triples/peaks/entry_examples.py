"""Check the attaining examples on the entry staircase with integer walks.

Run next to entry.txt, with Python 3.11+ and no third-party packages.
Covers the origin, all 39 finite breakpoints, and three points on the
infinite staircase. No claims of optimality or parameter coverage are
made by this script. See Chapter 10 for the corresponding upper bounds.
"""
from pathlib import Path


def need(ok, *diagnostic):
    if not ok:
        raise ValueError(diagnostic)


class Ant:
    def __init__(self, cells):
        self.black = set(cells)
        self.pos = (0, 0)
        self.heading = (0, 1)

    def read(self):
        p = self.pos
        x, y = p
        a, b = self.heading
        ink = p in self.black
        if ink:
            self.black.remove(p)
            a, b = -b, a
        else:
            self.black.add(p)
            a, b = b, -a
        self.pos = x+a, y+b
        self.heading = a, b
        return ink


def verify(cells, t, standard):
    ant = Ant(cells)
    prev = None
    for _ in range(t):
        prev = ant.read()
    initial = ant.black.copy()
    x, y = ant.pos
    heading = ant.heading
    period = []
    word = bytearray()
    for _ in range(104):
        period.append(ant.pos)
        word.append(ant.read())
    dx, dy = ant.pos[0]-x, ant.pos[1]-y
    need(ant.heading == heading and abs(dx) == abs(dy) == 2, 'drift', t)
    need(prev != word[-1], 'an earlier entry is possible', t)
    if standard is not None:
        need(word in standard+standard, 'wrong cycle', t)
    # The height increases by four under the translation. Pick k so all
    # of copy k is strictly above both the initial black cells at t and
    # copy zero. Its starting colours therefore depend only on copies
    # 1,...,k-1. For copy k+1 the same input translates by (dx, dy).
    # Induction gives every subsequent copy. Within a copy, all revisits
    # are simulated, including reads across a period boundary.
    def height(p):
        return (dx*p[0]+dy*p[1])//2
    lo = min(map(height, period))
    hi = max(max(map(height, period)), max(map(height, initial), default=lo))
    k = (hi-lo)//4 + 1
    need(lo+4*k > hi, 'clearance')
    for j in range(1, k+1):
        need(ant.pos == (x+j*dx, y+j*dy) and ant.heading == heading, 'boundary', t, j)
        need(bytearray(ant.read() for _ in range(104)) == word, 'tail mismatch', t, j)
    return bytes(word), k+1


def examples():
    yield 0, 9978, [(0, 0)]
    table = Path(__file__).with_name("entry.txt").read_text(encoding="ascii").splitlines()
    need(len(table) == 39 and table[-1].startswith("1088 983498 "), 'breakpoint table')
    for line in table:
        r, t, *coords = map(int, line.split()[:8])
        need(len(coords) == 6, 'incorrect row', line)
        yield r, t, list(zip(coords[::2], coords[1::2]))
    for n in (15, 16, 34):
        r = 399+46*n
        yield r, 504386+33580*n, [(-r, 19-r), (21-r, 10-r), (-21, 38)]


def main():
    w, _ = verify([], 9977, None)
    need(len({w[i:]+w[:i] for i in range(104)}) == 104, 'nonprimitive blank word')
    print("radius entry phase checked_periods seeds")
    rows = list(examples())
    before = (-1, -1)
    for r, t, cells in rows:
        need(r > before[0] and t > before[1], 'staircase order')
        need(len(set(cells)) == (3 if r else 1), 'seed count', r)
        need(max(max(abs(x), abs(y)) for x, y in cells) == r, 'radius', r)
        phase, copies = verify(cells, t, w)
        print(r, t, (w+w).index(phase), copies, *cells)
        before = r, t
    need(max((t-730*r, r) for r, t, _ in rows) == (631910, 178), 'intercept')
    print("Verified exact entry for", len(rows), "examples after checking the blank orbit.")
    print("These are lower witnesses. Upper bounds and uniqueness require the proof.")


if __name__ == '__main__':
    main()
