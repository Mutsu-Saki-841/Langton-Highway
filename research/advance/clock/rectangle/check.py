"""Independent finite tests for the two-row proof, or: python check.py N H."""

from math import comb
import sys


def require(flag, *details):
    if not flag:
        raise ArithmeticError(details)


def polys(k, d):
    terms = [0, 0]
    for _ in range(k):
        terms.append(1 + terms[-1] + d * terms[-2])
    return terms[1:]


def bound(n, height):
    if min(n, height) < 1:
        raise ValueError("Both dimensions must be positive")
    if min(n, height) == 1:
        return 1 if max(n, height) == 1 else 2
    d = 2 * (n - 2)
    a = (n * n) // 2 + 2 * d + 2
    p = polys(height // 2, d)
    return 2 + 2 * a * sum(p[min(i + 1, height - 1 - i)] for i in range(height - 1))


def band(limit):
    """Branch on every first read with a vertical entrance from below."""
    known = {}
    ends = [0, 0]
    words = set()

    def dfs(x, y, u, horiz):
        if horiz:
            require(horiz[0] * x >= 0, x, y, horiz)
        if y < 0:
            ends[0] += 1
            words.add(horiz)
            return
        if y > 1:
            ends[1] += 1
            return
        if len(horiz) == limit:
            return
        a = x, y
        old_a = known.get(a)
        for h in (1, -1):
            if old_a == u * h:
                continue
            known[a] = u * h
            b = (x + h, y)
            old_b = known.get(b)
            for v in (1, -1):
                if old_b == h * v:
                    continue
                known[b] = h * v
                dfs(x + h, y + v, v, horiz + (h,))
                if old_b is None:
                    del known[b]
                else:
                    known[b] = old_b
            if old_a is None:
                del known[a]
            else:
                known[a] = old_a

    dfs(0, 0, 1, ())
    allowed = set()
    for h in (1, -1):
        for ell in range(1, limit + 1, 2):
            allowed.add((h,) * ell)
            if 3 * ell <= limit:
                allowed.add((h,) * ell + (-h,) * ell + (h,) * ell)
    require(words == allowed, words ^ allowed)
    print("Band", limit, "pairs, lower/upper exits", ends,
          "distinct lower words", len(words))


def row_test(n, height, reads):
    """No appeal to the return lemma when evaluating the rows."""
    t = len(reads)
    pairs = []
    for i in range(1, t - 2):
        x, y, dx, dy = reads[i]
        if dx == 0:
            h = reads[i+1][2]
            v = reads[i+2][3]
            pairs.append((x, y, dy, h, v))
    if not pairs:
        require(t <= 4)
        return
    edges = [(pairs[0][0], pairs[0][1] - int(pairs[0][2] > 0))]
    for x, y, u, h, v in pairs:
        edges.append((x + h, y - int(v < 0)))
    require(t <= 2 * len(edges) + 2)
    require(all(0 <= x < n and 0 <= y < height - 1 for x, y in edges))

    for a in (1, 2, 5):
        # a=1 uses first moments. For the exponential version all weights
        # have been multiplied by a^((N-1)/2) to keep them integral.
        if a == 1:
            w = [1] * n
            f = [2*x - n + 1 for x in range(n)]
            four_f = [2*(2*x - n + 2) for x in range(n-1)]
            factor = 1
            k_num, den = 2*(n-2), 1
            a_num = n*n//2 + 2*k_num + 2
        else:
            w = [a**x + a**(n-1-x) for x in range(n)]
            f = [a**x - a**(n-1-x) for x in range(n)]
            four_f = [4*a*(a**x - a**(n-2-x)) for x in range(n-1)]
            factor = a-1
            k_num, den = 4*a*(a**(n-2)-1), (a-1)*(a**(n-2)+a)
            a_num = (a+1)*(a**(n-2)+a)*sum(map(abs,f)) + 2*(den+k_num)*w[0]

        # Index -1 is a sentinel zero, as are height-1 and height.
        j = [0] * (height+2)
        for x, y in edges:
            j[y] += w[x]
        field = [0] * height
        diff = [0] * height
        through = [0] * (height+1)
        for x, y, u, h, v in pairs:
            field[y] += u*h*f[x] + h*v*f[x+h]
            diff[y] += -u*w[x] + v*w[x+h]
            if u == v:
                through[y] += u*h * four_f[min(x,x+h)]
        for y in range(height):
            require(abs(field[y]) <= sum(map(abs, f)))
            require(field[y]*(1 if a == 1 else a+1) == factor*diff[y]+through[y])
            require(den*j[y-1] <= den*j[y] + k_num*j[y+1] + a_num)
            if a > 1:
                require(a*through[y] + (a-1)*through[y+1] <= 4*a*(j[y+1]+2*a*w[0]))
                err = (2*a-1)*(2*(a-1)*w[0]+(a+1)*sum(map(abs, f)))+8*a*a*w[0]
                require(a*(a-1)*j[y-1] <= (a-1)*j[y]+(a+1)**2*j[y+1]+err)
        # The reflected row estimate from below follows by reading the
        # physical signs in a vertically reflected coordinate system.
        for y in range(height):
            require(den*j[y] <= den*j[y-1] + k_num*(j[y-2] if y else 0) + a_num)


def full(n, height):
    """All first-read branches, using literal right and left turns."""
    board, reads = {}, []
    best = []
    leaves = 0

    def dfs(x, y, dx, dy):
        nonlocal best, leaves
        if not (0 <= x < n and 0 <= y < height):
            leaves += 1
            if len(reads) > len(best):
                best = list(reads)
            if leaves % 43 == 1:
                row_test(n, height, reads)
            return
        site = x, y
        old = board.get(site)
        reads.append((x, y, dx, dy))
        for white in (True, False):
            if old is not None and white != old:
                continue
            board[site] = not white
            a, b = (dy, -dx) if white else (-dy, dx)
            dfs(x+a, y+b, a, b)
        reads.pop()
        if old is None:
            del board[site]
        else:
            board[site] = old

    for x in range(n):
        for y in range(height):
            for dx, dy in ((0,1), (1,0), (0,-1), (-1,0)):
                dfs(x, y, dx, dy)
    require(len(best) <= bound(n, height))
    for i in range(len(best)+1):
        for j in range(i, len(best)+1):
            row_test(n, height, best[i:j])
    print("Rectangle", n, height, "leaves", leaves, "max", len(best), "bound", bound(n,height))


def main():
    if len(sys.argv) == 3:
        n, h = map(int, sys.argv[1:])
        print(bound(n, h))
        return
    require(len(sys.argv) == 1, "usage: python check.py [N H]")
    for d in range(50):
        for j, p in enumerate(polys(42, d)):
            require(p == sum(comb(j-i,i+1)*d**i for i in range((j+1)//2)))
    band(151)
    for n in range(2,5):
        for h in range(2,5):
            full(n, h)
    print("PASS")


if __name__ == "__main__":
    main()
