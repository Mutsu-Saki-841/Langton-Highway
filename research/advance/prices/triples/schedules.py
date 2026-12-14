"""Alternating orders for exactly 70 indecomposable multiplicity vectors.

Each argument is a tree root. A successful word starts with a positive
direction. Reversing every sign gives the other starting direction.
"""
from collections import Counter
from itertools import combinations_with_replacement, product
from functools import cache
import argparse
from inventory import SUPPLY, tree, check, alternating, stocks, place

BLOCKED = (5212,21456)
NORMAL = tuple(p for p in SUPPLY if p not in BLOCKED)


def content(roots):
    return Counter(p for v in roots for p in tree(v))


def decompose(counts):
    """Passage counts -> tree-root counts, or None for an impossible vector."""
    if any(p not in SUPPLY or n<0 for p,n in counts.items()):
        return None
    roots = Counter(counts)
    for v,n in counts.items():
        for u,s,a,c in SUPPLY[v]:
            roots[u] -= n
    if any(n<0 for n in roots.values()):
        return None
    return +roots


@cache
def search(roots):
    # Enumerate distinct positive-label orders. Signs are forced.
    w = content(roots)
    def visit(prefix):
        if not any(w.values()):
            return prefix
        for p in sorted(w):
            if w[p] == 0:
                continue
            t = prefix+((-1 if len(prefix)%2 else 1)*p,)
            if stocks(t,True) is None:
                continue
            w[p] -= 1
            value = visit(t)
            w[p] += 1
            if value is not None:
                return value
        return None
    return visit(())


def cases():
    yield from ((p,) for p in NORMAL)
    yield from product(BLOCKED,NORMAL)
    for k in (2,3):
        yield from combinations_with_replacement(BLOCKED,k)


def schedule(roots):
    normal = [p for p in roots if p in NORMAL]
    special = sorted(p for p in roots if p in BLOCKED)
    if len(normal)+len(special) != len(roots):
        raise ValueError("unknown tree root")
    if len(special)==1 and not normal:
        return None
    groups = []
    if len(special)%2:
        if normal:
            groups.append((special.pop(),normal.pop()))
        else:
            groups.append(tuple(special[-3:]))
            del special[-3:]
    groups += list(zip(special[::2],special[1::2]))
    groups += [(p,) for p in normal]
    word = []
    for group in groups:
        s = -1 if len(word)%2 else 1
        word.extend(s*p for p in search(group))
    check(Counter(map(abs,word))==content(roots))
    check(alternating(word) and stocks(word,True) is not None)
    return tuple(word)


def verify():
    for p in BLOCKED:
        check(search((p,)) is None)
    groups = list(cases())
    check(Counter(map(len,groups))=={1:21,2:45,3:4})
    for g in groups:
        w = search(g)
        check(w is not None and alternating(w) and place(w,True) is not None)
        check(decompose(Counter(map(abs,w)))==Counter(g))
        print(*g,"->",*w)
    check(schedule(tuple(SUPPLY)) is not None)
    print("PASS")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots",nargs="*",type=int)
    a = parser.parse_args()
    if a.roots:
        try:
            w = schedule(a.roots)
        except ValueError as e:
            parser.error(str(e))
        if w is None:
            print("REJECT")
        else:
            print("ACCEPT",*w)
    else:
        verify()
