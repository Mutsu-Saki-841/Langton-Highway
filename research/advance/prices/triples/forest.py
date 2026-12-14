"""Certify a complete disjoint-cover rule on the 360-column cylinder.

The proposed recipes are in inventory.py. Every nonempty source pattern,
including terminal patterns and copies of the target, is tested. No answer
from the separate shortest-history computation is assumed.
"""
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from inventory import SUPPLY, MOD, HORIZONTAL, W, check, tree
from passages import catalogue, reference

M = 360
ALL = (1 << M) - 1


def lift(sites,m):
    """Encode rows of the cylinder as 360-bit nonnegative integers."""
    q = ALL//((1<<m)-1)
    rows = defaultdict(int)
    for l,x in sites:
        rows[l] |= q << x
    return dict(rows)


def rotate(z,r):
    r %= M
    return (z>>r) | ((z&((1<<r)-1)) << (M-r))


@cache
def backwards(z):
    return sum(((z>>x)&1)<<(-x%M) for x in range(M))


def view(F,s,a,c):
    return {s*(l-a):rotate(z if s==1 else backwards(z),s*c) for l,z in F.items()}


def join(A,B):
    q = A.copy()
    for l,z in B.items():
        check(not (q.get(l,0)&z),"overlapping providers")
        q[l] = q.get(l,0)|z
    return q


def act(F,D,A,T):
    for l,z in D.items():
        check(F.get(l,0)&z == A.get(l,0),"invalid input",l)
    Q = F.copy()
    for l,z in T.items():
        u = Q.get(l,0)^z
        if u:
            Q[l] = u
        elif l in Q:
            del Q[l]
    return Q


def width(v):
    z,d = 0j,1j
    for b in v.word:
        d *= (1j if b == "1" else -1j)
        z += d
    check(v.m == MOD[v.p] and M%v.m == 0)
    check((z.real != z.imag) == (v.p in HORIZONTAL),"axis",v.p)
    D = lift(v.initial,v.m)
    A = lift((q for q,t in v.initial.items() if t),v.m)
    T = lift(v.toggle,v.m)
    return D,A,T


@dataclass
class Component:
    # Black set, signed axial variants at a=0, then all placed nodes
    # with a bit mask for direct dependencies of each node.
    black: dict
    variants: list
    nodes: list
    radius: int
    orders: int


def components(domain):
    out = {}
    for p,recipe in SUPPLY.items():
        before = {}
        nodes = []
        children = 0
        for u,s,a,c in recipe:
            check(u in out and MOD[p]%MOD[u] == 0)
            before = join(before,view(out[u].black,s,a,c))
            i = len(nodes)
            for (v,t,b,d),bits in out[u].nodes:
                nodes.append(((v,s*t,t*a+b,(t*c+d)%MOD[v]),bits<<i))
            children |= 1<<(len(nodes)-1)
        nodes.append(((p,1,0,0),children))
        check(tuple(q[0] for q,mask in nodes) == tree(p))
        after = act(before,*domain[p])
        check(after and all(rotate(z,MOD[p]) == z for z in after.values()))
        variants = [(s,c,view(after,s,0,c)) for s in (-1,1) for c in range(MOD[p])]
        rules = [tuple(view(fields,s,a,c) for fields in domain[u])
                 for (u,s,a,c),bits in nodes]
        radius = max(abs(l) for D,A,T in rules for l in D)
        check(radius < 5000)
        def try_all(bits,F):
            if bits+1 == 1<<len(nodes):
                check(F == after,"different final black set",p)
                return 1
            n = 0
            for j,(pose,pred) in enumerate(nodes):
                if not bits&(1<<j) and not pred&~bits:
                    n += try_all(bits|(1<<j),act(F,*rules[j]))
            check(n > 0,"cycle",p)
            return n
        out[p] = Component(after,variants,nodes,radius,try_all(0,{}))
    return out


def cover(p,domain,comp):
    D,A,_ = domain[p]
    lo,hi = min(D),max(D)
    full = sum(z<<((l-lo)*M) for l,z in A.items())
    check(bool(full) == (p!=W))
    stages = sorted([(l,z,A.get(l,0)) for l,z in D.items()],
                    key=lambda t:-(t[1]^t[2]).bit_count())
    candidates = []
    tested = 0
    for u,source in comp.items():
        for s,c,F in source.variants:
            for gap in range(lo-max(F),hi-min(F)+1):
                tested += 1
                hit = 0
                for l,d,b in stages:
                    seen = F.get(l-gap,0)&d
                    if seen:
                        if seen&~b:
                            break
                        hit |= seen<<((l-lo)*M)
                else:
                    if hit:
                        candidates.append(((u,s,-s*gap,c),hit,F,gap))
    answers = []
    seen = repeat = 0
    for _,hit,_,_ in candidates:
        repeat |= seen&hit
        seen |= hit
    only = seen^repeat
    anchors = []
    for pose,hit,_,_ in candidates:
        h = hit&only
        if h:
            k = (h&-h).bit_length()-1
            anchors.append((pose,(lo+k//M,k%M),h.bit_count()))
    # The first lexicographic cylinder site with a unique supplier is a
    # local witness for its placement. No branching is needed in the proof.
    check(sorted(t[0] for t in anchors)==sorted(SUPPLY[p]),"anchors",p)
    check(all(count>=60 for pose,point,count in anchors))
    print("Unique",p,*anchors)
    calls = 0
    def dfs(remaining,occupied,poses):
        nonlocal calls
        calls += 1
        if not remaining:
            answers.append(tuple(sorted(poses)))
            return
        pivot = remaining&-remaining
        for source,hit,F,gap in candidates:
            if hit&pivot and not hit&~remaining:
                if any(occupied.get(l+gap,0)&z for l,z in F.items()):
                    continue
                more = occupied.copy()
                for l,z in F.items():
                    more[l+gap] = occupied.get(l+gap,0)|z
                dfs(remaining^hit,more,poses+[source])
    dfs(full,{},[])
    check(answers == [tuple(sorted(SUPPLY[p]))],"cover",p,answers)
    return tested,len(candidates),calls


def main():
    partial,hist = catalogue()
    bank = {**partial,**{v.p:v for v in reference()}}
    check(set(bank) == set(SUPPLY) == set(MOD))
    for p,order in hist.items():
        check(tuple(t for t in SUPPLY[p] if t[0]!=W) == order[-1:])
    domain = {p:width(v) for p,v in bank.items()}
    D,A,T = domain[W]
    check(D == {l:ALL for l in range(-4,7)} and not A)
    for p,expected in [(1780,[-26,-14]),(2752,[-25,-9,7])]:
        check(sorted(min(view(D,s,a,c)) for u,s,a,c in SUPPLY[p]) == expected)
    comp = components(domain)
    print("p tested candidates dfsCalls orders radius blackPerPeriod")
    total = [0]*4
    for p in sorted(bank):
        b = comp[p]
        t = (*cover(p,domain,comp),b.orders)
        size = sum(z.bit_count() for z in b.black.values())*MOD[p]//M
        print(p,*t,b.radius,size)
        for i,x in enumerate(t):
            total[i] += x
    print("Totals",*total,"maximum radius",max(c.radius for c in comp.values()))
    print("PASS")


if __name__ == "__main__":
    main()
