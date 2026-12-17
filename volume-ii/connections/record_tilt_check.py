"""Independent replay for record_tilt.md.

Use explicit standard bits, build the two halves separately, join them on
the 7-bit interface, then test every physical site in chronological order.
For the inequality enumerate predecessor chains, retaining the parity of
each horizontal offset. This script uses only the Python standard library.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from math import inf

W = ('1011000011011000011000011010000101111000010010000111101000010000'
     '1111010000101100111100110000110010110110')
ANTI = ''.join(str(1-int(c)) for c in W[::-1])
OK = {(2*ANTI)[i:i+8] for i in range(len(ANTI))}
if len(W) != 104 or len(OK) != 73:
    raise ArithmeticError('standard bits')


def extend():
    words = list(OK)
    links = defaultdict(list)
    for w in words:
        links[w[:7]].append(w[7])
    for length in range(9, 43):
        words = [s + c for s in words for c in links[s[-7:]]]
        # Same-cell alternation of a word is independent of the start pose,
        # and holds for its prefixes even when the half is later put in the past.
        if length in (16, 20, 24, 28, 32, 35, 38, 40, 42):
            words = [w for w in words if physics(path(w, False))]
        if length in (24, 28, 42):
            yield words


def path(s, backwards):
    x, y, dx, dy = 0, 0, 0, 1
    result = []
    for a in s[::-1] if backwards else s:
        b = int(a)
        if backwards:
            x -= dx
            y -= dy
        result.append((x, y, b))
        dx, dy = (-dy, dx) if b != backwards else (dy, -dx)
        if not backwards:
            x += dx
            y += dy
    return result[::-1] if backwards else result


def physics(steps):
    last = {}
    for x, y, b in steps:
        if last.get((x, y)) == b:
            return False
        last[x, y] = b
    return True


def supported(steps, axis):
    seen = set()
    dark = []
    for x, y, b in steps:
        if b and (x, y) not in seen and x+y >= 0:
            dark.append((x, y))
        seen.add((x, y))
    sign = 1 if axis == 0 else -1
    return all((x-sign*2*j, y+sign*2*j) not in seen
               for x, y in dark for j in range(1, len(steps)))


def replay(past, future, axis):
    tails = defaultdict(list)
    for w in past:
        a = path(w, True)
        if all(x+y < 0 for x, y, b in a) and physics(a):
            tails[w[-7:]].append((w, a))
    joins = {f: [g for g in tails
                 if all((g+f)[i:i+8] in OK for i in range(7))]
             for f in {w[:7] for w in future}}
    codes = []
    rows = set()
    for w in future:
        a = path(w, False)
        if not physics(a) or not supported(a, axis):
            continue
        first = {}
        delta = None
        for x, y, b in a:
            first.setdefault(((x,y)[axis], x+y), b)
            if x+y == 2 and delta is None:
                delta = (x,y)[axis]
        dark = tuple(sorted(p for p in first if first[p] and p[1] in (0, 1)))
        if axis == 0:
            good = (0, 0) in dark and (1, 1) in dark
        else:
            good = dark in (((0, 1),), ((0, 1), (1, 1)), ((0, 0), (0, 1), (1, 1)))
        t = dark, delta, int(delta == 1 and good)
        for g in joins[w[:7]]:
            for v, steps in tails[g]:
                all_steps = steps + a
                if not physics(all_steps):
                    continue
                codes.append(v + w)
                visits = frozenset(((x,y)[axis], x+y) for x, y, b in all_steps
                                   if -6 <= x+y < 0)
                rows.add((visits, t))
    print('axis', 'XY'[axis], 'separate physical halves', len(past), len(future))
    print('joined physical words', len(codes))
    payload = ''.join(w + '\n' for w in sorted(codes))
    print('sorted words, LF, SHA256', sha256(payload.encode('ascii')).hexdigest())
    return rows


def audit(rows, axis):
    coeff = 3 + axis
    types = {t for v, t in rows}
    nodes = Counter()
    for visits, current in rows:
        def backward(k, bound):
            if k > 3:
                raise ArithmeticError((current, visits))
            nodes[k] += 1
            for dark, dx, bonus in types:
                # U_i - U_{i-k} has integral upper bound cap. Check
                # both parities and pass down a lower bound only.
                cap = (k - 1 + bonus - current[2]) // coeff
                for parity in range(2):
                    least = -inf if dx is None else bound + dx
                    for x, s in dark:
                        for r, t in visits:
                            if t == s-2*k and (x-r) % 2 == parity:
                                least = max(least, x-r)
                    if least != -inf and least % 2 != parity:
                        least += 1
                    if least <= cap:
                        backward(k+1, least)
        backward(1, 0)
    print('uncompressed rows', len(rows), 'types', len(types))
    print('chain prefixes', sorted(nodes.items()), 'length-three survivors 0')


if __name__ == '__main__':
    left, x_words, y_words = extend()
    audit(replay(left, x_words, 0), 0)
    audit(replay(left, y_words, 1), 1)
