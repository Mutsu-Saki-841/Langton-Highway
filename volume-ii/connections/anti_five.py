"""Reverse entry into five consecutive diagonal levels.

Positions use north = (0,1). Every test is finite. The word W is the
104-bit standard word, with all cyclic 8-factors allowed.
"""
from collections import Counter

from replay import W, STEPS, step, check


def count():
    rev = W[::-1].translate(str.maketrans('01', '10'))
    legal = {(2 * rev)[i:i+8] for i in range(len(rev))}
    prefixes = {w[:i] for w in legal for i in range(1, 9)}
    nodes = Counter()
    solutions = []
    first = {}
    now = {}

    def before(x, y, heading, word, remaining):
        nodes['past'] += 1
        if remaining == 0:
            solutions.append(word)
            return
        dx, dy = STEPS[heading]
        z = x - dx, y - dy
        if 0 <= sum(z) <= 4:
            return
        old = first.get(z)
        for b in (0, 1) if old is None else (1 - old,):
            seq = str(b) + word
            if seq[:8] not in legal:
                continue
            first[z] = b
            before(*z, (heading - 1 + 2 * b) % 4, seq, remaining - 1)
            if old is None:
                del first[z]
            else:
                first[z] = old

    def after(x, y, heading, word):
        nodes['future'] += 1
        if len(word) == 26:
            nodes['heads'] += 1
            before(0, 0, 0, word, 12)
            return
        z = x, y
        old = now.get(z)
        if old is not None:
            choices = (old,)
        elif x + y in (0, 2, 4):
            choices = (0,)
        else:
            choices = (0, 1)
        for b in choices:
            seq = word + str(b)
            if seq[-8:] not in prefixes:
                continue
            if old is None:
                first[z] = b
            now[z] = 1 - b
            after(*step(x, y, heading, b), seq)
            if old is None:
                del first[z]
                del now[z]
            else:
                now[z] = old

    after(0, 0, 0, '')
    print('inverse windows', len(legal), 'nodes', dict(nodes))
    print('past + future words', len(solutions))
    for seq in sorted(solutions):
        print(seq[:12], seq[12:])
    heads = {seq[12:] for seq in solutions}
    check(heads == {'00001111010000111101000011'}, 'unexpected head')
    x = y = h = 0
    seen = set()
    black = []
    for t, b in enumerate(next(iter(heads))):
        if (x, y) not in seen and 0 <= x + y <= 4 and b == '1':
            black.append((t, x, y))
        seen.add((x, y))
        x, y, h = step(x, y, h, int(b))
    print('first black in strip (time,x,y)', black)
    check(black == [(15, 0, 1), (25, 1, 2)], 'wrong initial black')


if __name__ == '__main__':
    count()
