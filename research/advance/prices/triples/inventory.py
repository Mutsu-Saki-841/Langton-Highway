"""Finite words of full periodic passages, with optional signs.

Use --signed for given directions, --alternate for +,-,+,-,... and
the default for arbitrary directions. Negative signed labels may require
the '--' end-of-options marker. The output poses map world coordinates
(l=x-y,x) to the corresponding canonical source coordinates.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache

# Each (u,s,a,c) supplies one u-component to the target v at the
# canonical relative placement l -> s*l+a, x -> s*x+c mod m_u.
# The entries are conjectured recipes until verified in forest.py.
W, U = 104, 1780
SUPPLY = {
    W: (),
    116: ((W,-1,5,1),),
    2752: ((W,-1,-19,0),(W,-1,-3,0),(W,1,-11,1)),
    U: ((W,-1,-20,0),(W,1,10,0)),
    532: ((U,-1,-49,8),(W,1,9,0)),
    1204: ((U,-1,-35,1),(W,1,-3,0)),
    2324: ((U,-1,-25,9),),
    2508: ((U,-1,-25,9),(W,1,-19,1)),
    2524: ((U,-1,-25,9),(W,1,-19,0)),
    3276: ((U,-1,-14,2),(W,1,-28,1)),
    3596: ((U,-1,-35,11),(W,1,-17,0)),
    4144: ((U,-1,-46,0),(W,1,6,1)),
    5060: ((U,-1,-6,6),(W,1,-48,0)),
    21456: ((U,-1,-47,4),(W,-1,-3,0)),
    1624: ((5060,-1,-14,3),),
    3032: ((1204,-1,0,12),),
    5212: ((2324,1,10,25),),
    5428: ((2324,1,10,25),(W,-1,-53,0)),
    5432: ((2324,1,10,25),(W,-1,-51,1)),
    5492: ((2324,1,10,25),(W,-1,-53,1)),
    13692: ((2324,-1,-22,8),(W,-1,-49,1)),
    1516: ((3032,-1,9,17),),
    5664: ((3032,-1,12,13),),
}
ACTIVE = (W,U,1204,2324,3032,5060)
PROBES = (116,2324,3032,5212,1516,1624)
MOD = {104:2,116:2,2752:20,1780:12,532:12,3596:24,5060:24,1624:24,21456:120,
       **{p:36 for p in (1204,2324,2508,2524,3276,4144,3032,1516,5664)},
       **{p:72 for p in (5212,5428,5432,5492,13692)}}
HORIZONTAL = {116,2752,532,1204,2324,2508,2524,3596,21456,3032,
              5212,5428,5432,5492,13692,5664}


def check(b,*message):
    if not b:
        raise ArithmeticError(message)


@cache
def tree(p):
    """Ordered list of all node labels in a tree, leaves before roots."""
    return sum((tree(u) for u,s,a,c in SUPPLY[p]),())+(p,)


def need(p,signed):
    sign = -1 if p < 0 else 1
    return tuple(u*s*sign if signed else u for u,s,_,_ in SUPPLY[abs(p)])


def stocks(word,signed=False):
    """Inventory after a word, or None as soon as a test fails."""
    q = Counter()
    for p in word:
        if abs(p) not in SUPPLY or (not signed and p < 0):
            raise ValueError("unknown label or missing --signed")
        for v in need(p,signed):
            if not q[v]:
                return None
            q[v] -= 1
        if abs(p) in ACTIVE:
            q[p] += 1
    return +q


def place(word,signed=False):
    """Greedy matching, then offline placement. Linear time in word length.

    The separation 10000 exceeds twice the verified maximum footprint
    coordinate across the 23 templates. Parity is optional in the model
    but agrees with the vertical-at-even convention of the ant.
    """
    q = defaultdict(list)
    pred = []
    roots = {}
    for i,p in enumerate(word):
        if abs(p) not in SUPPLY or (not signed and p < 0):
            raise ValueError("unknown label or missing --signed")
        children = []
        for v in need(p,signed):
            if not q[v]:
                return None
            j = q[v].pop()
            children.append(j)
            del roots[j]
        roots[i] = p
        pred.append(children)
        if abs(p) in ACTIVE:
            q[p].append(i)
    result = [None]*len(word)
    def assign(i,s,a,c):
        u = abs(word[i])
        check(result[i] is None and (not signed or s*u == word[i]))
        result[i] = (u,s,a,c%MOD[u])
        for j,(v,e,b,d) in zip(pred[i],SUPPLY[u]):
            check(abs(word[j]) == v)
            assign(j,s*e,e*a+b,e*c+d)
    for j,(i,p) in enumerate(roots.items()):
        assign(i,-1 if p < 0 else 1,10000*j+int(abs(p) in HORIZONTAL),0)
    return result


# Even alternating blocks which add one prescribed sign of W from zero.
BASE = {W:(W,-W,W,-W,U,-532), -W:(W,-W,W,-U,532,-W)}
POSITIVE = {
    W:(W,), U:(W,-W,U),
    1204:(W,-W,W,-U,1204), 5060:(W,-W,W,-U,5060),
    2324:(-W,W,-U,2324), 3032:(-W,W,-W,U,-1204,3032),
    532:(W,-W,W,-U,532),
}


def probe(label,j):
    """Even alternating test suffix accepted iff the label stock >= j."""
    if abs(label) == W:
        return BASE[-label]*j+(116,-116)*j
    q = PROBES[ACTIVE.index(abs(label))]
    if need(q,True) == (label,):
        return (q,-W)*j
    check(need(-q,True) == (label,))
    return (W,-q)*j


def alternating(w):
    return all((p>0) == (i%2==0) for i,p in enumerate(w))


def test():
    check(len(SUPPLY) == 23 and set(SUPPLY) == set(MOD))
    check({u for v in SUPPLY.values() for u,_,_,_ in v} == set(ACTIVE))
    check(tuple(len(tree(p)) for p in ACTIVE) == (1,3,5,4,6,5))
    check(max(len(tree(p)) for p in SUPPLY) == 7)
    for x,u in BASE.items():
        check(len(u)%2 == 0 and alternating(u) and stocks(u,True) == Counter([x]))
    for p in SUPPLY:
        for u,s,a,c in SUPPLY[p]:
            check(MOD[p]%MOD[u] == 0 and 0 <= c < MOD[u] and s in (-1,1))
            check((a%2 == 1) == ((p in HORIZONTAL) != (u in HORIZONTAL)))
        w = tree(p)
        check(place(w) is not None)
        check(stocks(w) == Counter([p] if p in ACTIVE else []))
    for p,q in zip(ACTIVE,PROBES):
        single = SUPPLY[q]
        check(len(single) == 1 and single[0][0] == p and q != p)
        check(need(q,False) == (p,))
        check(stocks(tree(p)+(q,)) is not None and stocks(tree(p)+(q,q)) is None)
        for x in (p,-p):
            # A short even prefix for a single signed resource. The
            # balancing 532 contributes no live resource.
            sign = 1 if x>0 else -1
            t = tuple(sign*y for y in POSITIVE[p])
            u = t if t[0] > 0 else (W,)+t+(-116,)
            if len(t)%2:
                u = t+tuple(-y for y in POSITIVE[532]) if x>0 else POSITIVE[532]+t
            check(len(u)%2 == 0 and alternating(u) and stocks(u,True) == Counter([x]))
            check(place(u,True) is not None)
            print("probe",x,"unit",len(u),"test",*probe(x,1))
            for j in range(1,5):
                t = probe(x,j)
                check(len(t)%2 == 0 and alternating(t))
                check(stocks(u*j+t,True) is not None and stocks(u*(j-1)+t,True) is None)
    for w in ((W,-W,U),(W,-W,W,-2752)):
        check(place(w,True) is not None)
    print("PASS")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--signed",action="store_true")
    mode.add_argument("--alternate",action="store_true")
    ap.add_argument("word",nargs="*",type=int)
    a = ap.parse_args()
    if not a.word:
        test()
    else:
        signed = a.signed or a.alternate
        word = a.word
        if a.alternate:
            if any(p < 0 for p in word):
                ap.error("use positive labels with --alternate")
            word = [p*(-1)**(i%2) for i,p in enumerate(word)]
        try:
            poses = place(word,signed)
        except ValueError as e:
            ap.error(str(e))
        if poses is None:
            print("REJECT")
        else:
            print("ACCEPT",dict(stocks(word,signed)))
            print("p s a c")
            for pose in poses:
                print(*pose)
