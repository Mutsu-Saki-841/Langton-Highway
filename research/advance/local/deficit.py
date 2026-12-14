"""Sharp fixed-intercept mass-deficit bounds for Langton's ant.

Run python -B deficit.py with locality.py and the two deficit tables nearby.
For the nine-letter proof alone, run python -B deficit.py --nine-only;
then only deficit-certificate.txt is needed. No 150-word graph is used.
"""
from collections import Counter, deque
from pathlib import Path
import sys
from locality import W, factors, on, replay, require, simulate


# rate, number of physical histories and arcs, number of good factors,
# state and edge counts, minimum integer potential.
PARAMS = {
    9: (114, 154, 262, 79, 9186, 14382, -158),
    10: (57, 262, 448, 84, 11820, 18159, -194),
    11: (38, 448, 764, 89, 11958, 18401, -213),
    12: (29, 764, 1300, 95, 12223, 18858, -195),
}
GOOD = factors(W, 9)
A = 114
B = 322
W0 = ('111101000010110011110011000011001011011010110000110100001011'
      '001111001100001100101101101011')
W1 = ('11110100001011001111001100001'
      '10010110110101100001101000010'
      '11001111001100001100101100111'
      '10011000011001011011010110000'
      '11010000101111000010010000111'
      '10100001011110000100100001111'
      '01000010110011110011000011001'
      '01101101011000011010000101111')


def bad_starts(word, k=9):
    legal = factors(W, k)
    return [i for i in range(len(word)-k+1) if word[i:i+k] not in legal]


def deficit(word):
    return 29*word.count('1')-23*word.count('0')


def check_witnesses(k=9):
    rate = PARAMS[k][0]
    other = ((W1, 232, list(range(84-k, 76)), 60, 70) if k < 12
             else (W0+'1', 91, [79], 28, 25))
    for w, n, starts, n_in, n_out in ((W0, 90, [], 28, 26), other):
        pose, first, last, visits = replay(w)
        require(len(w) == n and bad_starts(w, k) == starts)
        require(len(on(first)) == n_in and len(on(last)) == n_out)
        require(simulate(on(first), n) == w)
        require(deficit(w) == 3*n-26*(n_out-n_in) == B+rate*len(starts))
        print('witness: length=%d N%d=%d D=%d initial=%d final=%d' %
              (n, k, len(starts), deficit(w), n_in, n_out))


def read_table(name, count, size, lo, hi):
    path = Path(__file__).with_name(name)
    words = path.read_text(encoding='ascii').splitlines()
    require(len(words) == len(set(words)) == count and sum(map(len, words)) == size)
    require(min(map(len, words)) == lo and max(map(len, words)) == hi)
    for f in words:
        require(set(f) <= set('01'))
        require(replay(f) is None and replay(f[1:]) and replay(f[:-1]))
    return words


def physical(n):
    return {w for i in range(2**n) if replay(w := format(i, '0%db' % n))}


def graph(k=9):
    rate, n0, n1, ng, nv, ne, lo = PARAMS[k]
    words = read_table('deficit-certificate.txt', 114, 12882, 13, 265)
    hist = Counter(len(bad_starts(w)) for w in words)
    require(hist == {0: 59, 1: 40, 2: 15})
    if k > 9:
        words += read_table('deficit-extra.txt', 43, 4147, 13, 201)
        require(len(set(words)) == 157)
    print('obstructions: count=%d total bits=%d lengths=13..265' %
          (len(words), sum(map(len, words))))
    seeds, allowed, legal = physical(k-1), physical(k), factors(W, k)
    require((len(seeds), len(allowed), len(legal)) == (n0, n1, ng))
    require(legal <= allowed)
    states = seeds | {z[:m] for z in words for m in range(k, len(z))}
    banned = tuple(words)
    out = {}
    for x in sorted(states):
        out[x] = []
        for b in '01':
            y = x+b
            if y[-k:] not in allowed or y.endswith(banned):
                continue
            # Keep the longest suffix belonging to the memory states.
            z = next(y[i:] for i in range(len(y)-k+2) if y[i:] in states)
            out[x].append((z, deficit(b)-rate*(y[-k:] not in legal)))
    require(len(out) == nv and sum(map(len, out.values())) == ne)
    print('physical histories=%d k-words=%d legal=%d' % (n0, n1, ng))
    print('automaton: states=%d edges=%d' % (nv, ne))
    return seeds, out


def verify_potential(seeds, out, k=9):
    p = {x: deficit(x) for x in sorted(seeds)}
    queue, queued = deque(p), set(p)
    while queue:
        x = queue.popleft()
        queued.remove(x)
        for y, gain in out[x]:
            trial = p[x]+gain
            require(trial <= B)
            if y not in p or p[y] < trial:
                p[y] = trial
                if y not in queued:
                    queue.append(y)
                    queued.add(y)
    # Static integer checks, independent of the update order.
    require(p.keys() == out.keys())
    require(all(p[x] >= deficit(x) for x in seeds))
    require(all(p[y] >= p[x]+g for x in out for y, g in out[x]))
    require(min(p.values()) == PARAMS[k][-1] and max(p.values()) == B)
    require(29*(k-2) <= B)
    print('potential: min=%d max=322; all initial and edge inequalities checked' %
          min(p.values()))
    return p


if __name__ == '__main__':
    for k in ([9] if '--nine-only' in sys.argv[1:] else PARAMS):
        check_witnesses(k)
        verify_potential(*graph(k), k)
        print('PASS: D <= %d*N%d + 322; sharp at fixed intercept' % (PARAMS[k][0], k))
