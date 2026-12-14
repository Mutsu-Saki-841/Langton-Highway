"""Exhaustive, independent lower bounds for the cost of a remote first change.

No C++ compiler, candidate seeds, files or external libraries are used.
For each length the first-black budget and the remembered window are
updated together. A guard violation aborts the check rather than pruning it.
"""
from functools import cache
import sys

W = "10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110"
assert len(W) == 104
LEFT = W * 32


@cache
def legal_bits(k):
    return {int((W+W)[i:i+k], 2) for i in range(104)}


def delayed_choices():
    """Yield each possible first changed site in one complete period."""
    z, h = 64-64j, 1j
    table = {}
    for j, bit in enumerate(LEFT+W):
        read = int(bit)
        if j >= len(LEFT) and z not in table:
            assert read == 0
            yield j-len(LEFT), z, h, table.copy()
        assert table.get(z, read) == read
        table[z] = 1-read
        h *= 1j if read else -1j
        z += h
        if j+1 == len(LEFT):
            assert z == 0 and h == 1j


def single():
    """One fresh black forces all later fresh sites to be white."""
    targets = {7:4, 8:8, **{k:3*k-16 for k in range(9,13)},
               **{k:2*k-4 for k in range(13,40)}}
    low = depth = count = 0
    for p,z,h,table in delayed_choices():
        count += 1
        stream = int(W + W[:p], 2)
        hits = dict.fromkeys(targets, 0)
        t = 0
        while any(hits[k] < targets[k] for k in hits):
            assert t < 2500 and z.imag-z.real >= -116
            low = min(low,int(z.imag-z.real))
            read = table.get(z,int(t == 0))
            table[z] = 1-read
            stream = 2*stream+read
            for k in hits:
                hits[k] += (stream % (1 << k)) not in legal_bits(k)
            h *= 1j if read else -1j
            z += h
            t += 1
        depth = max(depth,t)
    assert count == 22
    print("single: all k=7..39, first sites", count, "reads", depth, "min f", low)


def prove(k, required):
    """For t>=2 use the threshold for max(2, mass already used).

    A terminal node has reached a cost that excludes all larger mass
    budgets as well. The zero sentinel at the end represents overflow.
    """
    assert required[0] == required[1] == required[2]
    assert all(x >= y > 0 for x,y in zip(required, required[1:]))
    required = tuple(required)+(0,)
    moves = [((2*i+b) % (1<<k), int((2*i+b) % (1<<k) not in legal_bits(k)))
             for i in range(1<<k) for b in (0,1)]
    count = leaves = depth = 0
    low = 0

    def visit(z, h, n, kword, mass, cost):
        nonlocal count, leaves, depth, low
        count += 1
        if cost >= required[mass]:
            leaves += 1
            return
        assert n < 2500
        height = z.imag-z.real
        assert height >= -116
        if height < low:
            low = int(height)
        if n > depth:
            depth = n
        old = tape.get(z)
        if old is None:
            # Either initial colour is available, but black costs one site.
            x,d = moves[2*kword]
            tape[z] = 1
            g = h*(-1j)
            visit(z+g,g,n+1,x,mass,cost+d)
            x,d = moves[2*kword+1]
            tape[z] = 0
            g = h*1j
            visit(z+g,g,n+1,x,mass+1,cost+d)
            del tape[z]
        else:
            x,d = moves[2*kword+old]
            tape[z] = 1-old
            g = h*(1j if old else -1j)
            visit(z+g,g,n+1,x,mass,cost+d)
            tape[z] = old

    roots = 0
    for p,z,h,tape in delayed_choices():
        roots += 1
        original = tape.copy()
        # The first change is forced to be 1 instead of a virgin 0.
        tape[z] = 0
        g = h*1j
        x = int((W+W[:p]+"1")[-k:],2)
        visit(z+g,g,1,x,1,int(x not in legal_bits(k)))
        del tape[z]
        assert tape == original
    assert roots == 22
    print("k", k, "targets(t>=2)", required[2:-1],
          "nodes", count, "leaves", leaves, "depth", depth, "min f", low, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    sys.setrecursionlimit(3100)
    single()
    prove(7, [2]*8 + [1])
    prove(8, [4]*8 + [2,2,1])
    prove(9, [6]*9 + [5,2])
    prove(10,[7]*10)
    prove(13,[11]*10)
    prove(14,[13]*10)
    print("PASS. See README.md for extension to all k and large masses.")
