"""One-sided intermediate-switch certificate for WEIGHTED.md.

When given --verify, read the original crossing --tables on stdin and
revalidate those tables before deriving the strengthened five passes.
Otherwise regenerate the original result independently in Python.
"""
from hashlib import sha256
from itertools import product
import sys

from audit import (ALL, H, base_exclusions, domain, eliminate, encode, intersects,
                   menus, patches, read, regenerate, same_run, verify)
from spiral import check
from grammar import bad, physical, trace
from spiral import A, B, C, M


def extra_token():
    x = "111100001001000010"
    alphabet = (B, C, x)
    check(len(x) == len(B) and bad(x) == [9])
    check(all(a == b or not a.startswith(b) for a, b in product((A, *alphabet), repeat=2)))
    poses = list(trace(x))
    check(poses[-1][1:4] == (-1, 3, 0))
    check((min(z[2] for z in poses[:-1]), max(z[2] for z in poses[:-1])) == (-1, 2))
    for a, b in product(alphabet, repeat=2):
        check([i for i in range(len(a)) if (a+b).startswith(M, i)] == [len(a)-8])
    for pieces in product(alphabet, repeat=3):
        w = "".join(pieces)
        defects = [sum(map(len, pieces[:i]))+9 for i in range(3) if pieces[i] == x]
        check(physical(w) and bad(w) == defects)
    print("Independent unit costs in all 27 B,C,X triples")


def strengthen(internal, target, universe):
    same = same_run(internal)
    old = menus(same, range(5), True, True)
    new = menus(same, range(5), False, True)
    old_target = menus(target, range(5), True, False)
    new_target = menus(target, range(5), False, False)
    total = len(universe)
    crossing = {w for w in universe if intersects(*w)}
    check(len(crossing) == 796)
    previous = set()
    tables = []
    for j, sizes in enumerate(((29419, 31), (25550, 3), (24813, 0),
                               (24784, 0), (24781, 0)), 1):
        old_any = menus(previous, range(5), True, False)
        new_any = menus(previous, range(5), False, False)
        witnesses = [(old, new_any), (old_any, new),
                     (old_target, new_any), (old_any, new_target)]
        current = previous | eliminate(target - previous, witnesses)
        actual = total-len(current), len(crossing - current)
        print("One-sided pass", j, "survivors / crossings", *actual, flush=True)
        check(actual == sizes)
        tables.append(current)
        previous = current
    check(previous == target and crossing <= previous)
    return tables


def main():
    check(sys.argv[1:] in ([], ["--verify"]))
    extra_token()
    patches()
    orders = [domain(H)] + [domain(ALL)]*4
    base = base_exclusions(orders[0])
    universe = set(orders[1])
    tables = read(orders) if sys.argv[1:] else regenerate(base, universe)
    verify(tables, base, universe)
    stages = strengthen(tables[0], tables[-1], universe)
    data = encode([tables[0]]+stages, orders+[orders[-1]])
    print("Six weighted tables SHA-256", sha256(b"".join(data)).hexdigest())
    print("PASS")


if __name__ == "__main__":
    main()

