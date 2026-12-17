"""First passages in a 104-step wake. No simulation cutoffs are accepted."""
from opposite import V, H
from ribbon import require


def test_pair(r, zin, restart, far=False):
    # l=0 is even and fresh. l=1 is the adjacent fresh layer.
    # Values in changed refer only to V(0), V(r), H(front of 0), H(front of r).
    cases = [(0, zin, r, 0, frozenset(), frozenset(), ())]
    while cases:
        l, z, q, cost, old, rear, log = cases.pop()
        require(len(log) <= 48)
        if l == 2:
            require(cost == 1 and not far)
            yield z, old, log
            continue
        if l == -1:
            require(cost == 1)
            for u in restart:
                cases.append((0, u, r, 1, old, frozenset(), log+(("restart",u),)))
            continue
        require(l == 0 or l == 1)
        if far:
            require(abs(z-zin) <= 24 and abs(z) >= 15)
        elif l == 0 and cost == 0:
            require(abs(z) <= max(abs(zin)+4, 15))
        d = l*r
        t = -q if V(d,z) ^ ((d,z) in old) else q
        new = old ^ {(d,z)}
        u = z-t
        step = 1 if t == r else -1
        j = l+step
        if j == -1:
            # A fresh unspecified rear cell can cause the single reverse jump.
            if cost == 0 and u not in rear:
                cases.append((-1, z, t, 1, new, None, log+(("jump",l,t,z),)))
            black = u in rear
            rear = rear ^ {u}
        else:
            edge = d-int(t < 0),u
            black = H(*edge) ^ (edge in new)
            new = new ^ {edge}
        if black:
            extra = int(step < 0)
            if cost+extra <= 1:
                cases.append((j,z,t,cost+extra,new,rear,log+(("jump",l,t,z),)))
        else:
            cases.append((l,z-2*t,-t,cost,new,rear,log+(("stall",l,t,z),)))


def join_forward(changes):
    # The first two stalls of the next 7 -> 7 attempt toggle H(1,8)
    # twice by the time it jumps back, and do not affect V(1,*).
    q, z = -1, 7
    rear = set()
    log = []
    for i in range(8):
        t = -q if V(1,z) ^ ((1,z) in changes) else q
        changes = changes ^ {(1,z)}
        u = z-t
        if t == -1:
            black = u in rear
            rear ^= {u}
        else:
            black = H(1,u) ^ ((1,u) in changes)
            changes = changes ^ {(1,u)}
        log.append((z,t,u,int(black)))
        if black:
            require(t == -1)
            return log
        q,z = -t,z-2*t
    raise AssertionError("Unresolved return from d=2 to d=1")


def main():
    for r in (-1,1):
        results = {}
        for z in range(-41,42,2):
            seq = list(test_pair(r,z,range(-55,56,2)))
            if seq:
                require(len(seq) == 1)
                target, changed, log = seq[0]
                results[z] = target
                print("direction",r,"entry",z,"exit",target,"trace",log)
                if r == 1:
                    if z == 7:
                        require(log[:4] == (("stall",0,-1,7),("stall",0,1,9),
                                             ("jump",0,-1,7),("restart",11)))
                    print("forward join",join_forward(changed))
        near = {-3:1,-1:1,5:1,7:1,9:1} if r == -1 else {5:7,7:7,9:7}
        require(results == near)
        for z in (-43,43):
            require(not list(test_pair(r,z,range(z-10,z+11,2),True)))
    print("Four pristine layers need at least three reverse jumps.")


if __name__ == "__main__":
    main()
