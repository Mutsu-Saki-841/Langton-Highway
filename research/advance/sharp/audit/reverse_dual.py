"""Independent N14 audit using an integer pattern automaton and reverse costs.

No imports from the original verifiers. Only the forbidden literals and a
few word constants are read as data. Python 3.10+, standard library.
"""
from __future__ import annotations
import argparse
import ast
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent
L = 180
SLOPE = ((20, 2, 1), (22, 1, 1), (39, 1, 2), (59, 1, 4), (74, 2, 11), (79, 1, 6))


def check(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def literals():
    src = ast.parse((REFERENCE / 'optimal.py').read_text(encoding='utf-8-sig'))
    data = {x.targets[0].id: x.value for x in src.body if isinstance(x, ast.Assign)
            and isinstance(x.targets[0], ast.Name)}
    result = {k: ast.literal_eval(data[k]) for k in ('A', 'B', 'C', 'D', 'H', 'ENDS')}
    # Read only the central literal of Q and verify the specified outer slices.
    q = data['Q']
    check(isinstance(q, ast.BinOp) and isinstance(q.left, ast.BinOp) and
          isinstance(q.op, ast.Add) and isinstance(q.left.op, ast.Add) and
          ast.unparse(q.left.left) == 'Y[:70]' and ast.unparse(q.right) == 'Y[-79:]',
          "Q framing")
    result['middle'] = ast.literal_eval(q.left.right)
    return result


def blank(n):
    ink = set()
    p, h = 0j, 1j
    bits = []
    for _ in range(n):
        bit = p in ink
        bits.append('1' if bit else '0')
        ink.symmetric_difference_update((p,))
        h *= 1j if bit else -1j
        p += h
    return ''.join(bits)


SOURCE = literals()
A, B, C, D = (SOURCE[c] for c in 'ABCD')
FORBIDDEN = tuple((REFERENCE / 'forbidden.txt').read_text(encoding='ascii').split())
W = blank(9977 + 104)[9977:]
U = '0010111100001001000011110100'


def phase(i):
    return W[i:] + W[:i]


def factors(w, k):
    stretch = w * (1 + (k + len(w) - 1) // len(w))
    return {stretch[i:i + k] for i in range(len(w))}


def rawcode(w):
    return int(w[::-1], 2)


LEGAL14 = {rawcode(s) for s in factors(W, 14)}
P20 = {rawcode(s[:20]): rawcode(s) for s in ((phase(i)*2)[:L] for i in range(104))}
check(len(P20) == 104, "W phases")


class Reject:
    """A bit position means an expected symbol of a reversed word.

    Consecutive characters of each piece occupy consecutive integers.
    At a piece end the next expected positions implement the regular
    expression. A fresh match may start at every bit.
    """
    def __init__(self):
        alphabet = [0, 0]
        ends = 0
        at = 0

        def piece(w):
            nonlocal at, ends
            start = 1 << at
            for a in reversed(w):
                alphabet[int(a)] |= 1 << at
                at += 1
            last = 1 << (at-1)
            ends |= last
            return start, last

        self.initial = self.bad = self.right = 0
        for w in FORBIDDEN:
            first, last = piece(w)
            self.initial |= first
            self.bad |= last
        for d in D:
            first, last = piece(d)
            self.initial |= first
            self.right |= last
        ir, er = piece(A)
        ib, eb = piece(B)
        il, el = piece(A)
        ic, ec = piece(C)
        self.bad |= ec
        self.right |= er
        self.left = eb | el
        self.right_starts, self.left_starts = ir | ib, il | ic
        self.alphabet = alphabet
        self.cont = ~ends

    @cache
    def take(self, state, b):
        matched = self.alphabet[b] & state
        if matched & self.bad:
            return None
        pending = self.initial | ((matched & self.cont) << 1)
        if matched & self.right:
            pending |= self.right_starts
        if matched & self.left:
            pending |= self.left_starts
        return pending

    def parse(self, w):
        v = self.initial
        for a in reversed(w):
            v = self.take(v, int(a))
            if v is None:
                return None
        return v


def bit_options(code, width):
    """Check the entire untrimmed extension by direct physical replay."""
    for b in (0, 1):
        value = 2*code + b
        pos, heading, board = 0j, 1j, {}
        for _ in range(width+1):
            read = value & 1
            if board.get(pos, -1) == read:
                break
            board[pos] = read
            heading *= 1j if read else -1j
            pos += heading
            value >>= 1
        else:
            yield b


@cache
def moves(code, width, old):
    # Track the actual bad starts and update them incrementally, using
    # little-endian packing, with the newest bit at position zero.
    later = tuple(i + 1 for i in old if i < L-14)
    out = []
    for b in bit_options(code, width):
        new = 2*code + b
        bad = (() if new & 16383 in LEGAL14 else (0,)) + later
        length = min(L, width+1)
        if len(bad) >= 3:
            length = bad[2]+14
            bad = bad[:3]
        new &= (1 << length)-1
        out.append((b, (new, length, bad)))
    return out


def matched(code, width, bad):
    """Return the longest initial agreement above 19 bits, or 0/14 below 20."""
    if bad and bad[0] == 0:
        return 0
    if width < 20:
        return 14
    target = P20.get(code & 1048575)
    if target is None:
        return 14
    diff = (target ^ code) & ((1 << width)-1)
    value = width if not diff else (diff & -diff).bit_length()-1
    check(value < width or width == L, "a truncated prefix cannot match its full width")
    return value


def build(empty):
    reject = Reject()
    check(len(FORBIDDEN) == len(set(FORBIDDEN)) == 28, "literal count")
    check(all(reject.parse(w) is None for w in FORBIDDEN), "literal automaton")
    check(all(reject.parse(C + A*n + B + A*p + d) is None
              for n in range(5) for p in range(5) for d in D), "regular automaton")
    # No partial recognition inside the standard word can pass two
    # consecutive complete A's.  A conservative fixed warm-up suffices.
    bound = max(max(map(len, FORBIDDEN)), max(map(len, D)) + 4*len(A)+len(B)+len(C))
    check(A+A not in factors(W, len(A)*2) and bound < 312, "parser warm-up")
    data = []
    lookup = {}

    def index(key):
        j = lookup.get(key)
        if j is None:
            j = len(data)
            lookup[key] = j
            data.append(key)
        return j

    for i in range(104):
        y = phase(i)*3
        state = reject.initial if empty else reject.parse(y)
        check(state is not None, "standard phase rejected")
        check(index(((rawcode(y[:L]), L, ()), state)) == i, "distinct phases")
    # Edge order is opposite to the original verification: successor points
    # to all possible preceding states of the reverse scan.
    pred, agree = [], []
    for j, (hist, state) in enumerate(data):
        while len(pred) <= j:
            pred.append([])
        agree.append(matched(*hist))
        for b, new_hist in moves(*hist):
            more = reject.take(state, b)
            if more is None:
                continue
            u = index((new_hist, more))
            while len(pred) <= u:
                pred.append([])
            pred[u].append(j)
    check(len(pred) == len(data), "state coverage")
    if not empty:
        check(all((i+1) % 104 in pred[i] for i in range(104)), "standard cycle")
    return pred, agree, [str(item[0][0]&1) for item in data]


def remaining(pred, fee, control=None):
    """Maximum gain still attainable if allowed to stop at any vertex."""
    n = len(pred)
    gain = [0]*n
    choices = [None]*n if control else None
    frontier = [i for i, c in enumerate(fee) if c > 0]
    rounds = 0
    while frontier:
        later = set()
        for v in frontier:
            trial = gain[v] + fee[v]
            if trial <= 0:
                continue
            for u in pred[v]:
                if trial <= gain[u]:
                    continue
                if control:
                    choices[u] = (v, choices[v])
                if u < 104:
                    if control:
                        seq = []
                        here = choices[u]
                        while here:
                            v, here = here
                            seq.append(control[v])
                        return u, ''.join(reversed(seq))
                    raise ValueError(("positive total from a terminal phase", u, trial))
                gain[u] = trial
                later.add(u)
        frontier = later
        rounds += 1
        check(rounds <= n, "positive-weight cycle")
    check(min(gain) == max(gain[:104]) == 0, "terminal labels")
    check(all(gain[u] >= gain[v] + fee[v] for v in range(n) for u in pred[v]),
          "dual inequality")
    return max(gain), sum(g > 0 for g in gain)


def tests():
    yield 'N174', lambda s: (s < 174) - 28*(s == 0)
    for r in range(175,180):
        yield f'N{r}', lambda s, r=r: 10*(s < r) - (r+106)*(s == 0)
    for r, num, den in SLOPE:
        yield f'I{r}', lambda s, r=r, num=num, den=den: den*(s == r) - num*(s == 0)


def control_path(start, s):
    future = s + phase(start)*4
    def count(r):
        good = factors(W,r)
        return sum(future[i:i+r] not in good for i in range(len(s)))
    k = count(14)
    n = count(174)
    check(n>28*k, "no charged path in empty-initialization control")
    print('Control with incomplete initialization. This word is NOT a physical trajectory.')
    print('standard phase', start, 'length', len(s), 'N14', k, 'N174', n, 'prefix', s)
    grid = {}
    p,h = 0j,1j
    for i,b in enumerate(future):
        if p in grid and grid[p][1] == b:
            print('equal consecutive reads at', p, 'times', grid[p][0], i)
            break
        grid[p] = i,b
        h *= 1j if b == '1' else -1j
        p += h
    else:
        raise ValueError("no collision found")
    loc = [(j,i) for j,w in enumerate(FORBIDDEN,1)
           for i in range(max(0,len(s)-len(w)+1),len(s)) if future.startswith(w,i)]
    print('forbidden literal number and zero-based starting position across boundary', loc)
    check(Reject().parse(future) is None, "periodic initialization missed bad word")


def run(empty=False):
    pred, prefixes, b = build(empty)
    print('initial', 'empty' if empty else 'periodic', 'vertices', len(pred),
          'edges', sum(map(len,pred)), flush=True)
    for name, fee in tests():
        if empty:
            control_path(*remaining(pred, list(map(fee,prefixes)), b))
            return
        max_gain, positive = remaining(pred, list(map(fee,prefixes)))
        print(f'{name:>4}     max future gain {max_gain:4d}     positive labels {positive:6d}',
              flush=True)
    print('PASS all terminal phases and edge inequalities')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--empty', action='store_true', help='omit all terminal pattern memory')
    run(p.parse_args().empty)
