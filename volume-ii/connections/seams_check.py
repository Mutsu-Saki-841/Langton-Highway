"""Replays for seams.md. Python 3.10+, standard library only."""
from collections import Counter
from itertools import product

from seams import Lists, extend, need
from replay import W


def synthetic(word, mirror=1):
    """A turning lattice path only. It need not satisfy any colour rule."""
    p = [(0,0)]
    for k in word:
        sign = 1 if k in "RU" else -1
        for j in range(4):
            x,y = p[-1]
            a,b = sign, (1-2*(j%2))*sign
            if k in "UD":
                a,b = b,a
            p.append((x+a*mirror,y+b))
    return p


def paths(length, nx):
    """Walk on nx+1 by 3 vertices. All parallel x cuts have equal records."""
    events = [[] for _ in range(nx+2)]
    letters = []

    def step(x, y, left):
        if (events[0] and events[nx] and
            all(e == events[0] for e in events[:nx]) and events[nx] == events[-1]):
            yield "".join(letters)
        if not left:
            return
        for k,(a,b) in zip("RLUD",((1,0),(-1,0),(0,1),(0,-1))):
            if not 0<=x+a<=nx or not 0<=y+b<=2:
                continue
            idx, coord, group = ((min(x,x+a),y,events[:nx]) if a else
                                 (nx+min(y,y+b),x,events[nx:]))
            n = len(events[idx])
            if any(len(e)>n and e[n] != coord for e in group):
                continue
            events[idx].append(coord)
            letters.append(k)
            yield from step(x+a,y+b,left-1)
            letters.pop()
            events[idx].pop()

    yield from step(0,0,length)


def quiet(*_):
    pass


def example():
    word = "RUUDUDDRLUDL"
    p = synthetic(word)
    a = [(3,7)]
    old = Lists(p,a,a)
    need(old.matching(0,a[0]) and old.matching(1,a[0]), "starting lists")
    need(not old.compatible(), "unexpected compatibility")
    q = extend(p,a,[1])
    new = Lists(q,[],a)
    print("order example", word)
    for c in (3,7):
        print("after", c, [e.x for e in new.events[1,c]])
    need(not new.matching(1,a[0]), "order should change")


def stress(length, nx):
    count = Counter()
    for w in paths(length,nx):
        for sign in (1,-1):
            p = synthetic(w,sign)
            xcuts = [3+4*i for i in range(nx)]
            if sign<0:
                xcuts = [1-c for c in reversed(xcuts)]
            x = list(zip(xcuts,xcuts[1:]))
            y = [(3,7)]
            orig = Lists(p,x,y)
            need(orig.matching(1,y[0]), "unexpected y",w)
            test = orig.compatible(quiet)
            # Direct, independent finite copies through the saturation bound.
            bounds = [len(orig.events[0,a])//2+1 for a,b in x]
            found = True
            for z in product(*(range(b+1) for b in bounds)):
                q = extend(p,x,z)
                direct = Lists(q,[],y).matching(1,y[0])
                count["direct"] += 1
                found &= direct
            need(test==found, "rank-test disagreement", w,sign,test,found)
            count["yes" if test else "no"] += 1
    print("kinematic", nx,length,"compatible",count["yes"],
          "incompatible",count["no"],"direct checks",count["direct"])
    need(count["direct"],"empty test")


DIR = ((1,-1),(1,1),(-1,1),(-1,-1))


def trace(seed, n):
    """Simulate from a diagonal-coordinate seed. Verify the permanent tail."""
    board = set(seed)
    p = [(0,0)]
    h = 0

    def read():
        nonlocal h
        q = p[-1]
        b = int(q in board)
        if b:
            board.remove(q)
        else:
            board.add(q)
        h = (h+1-2*b)%4
        x,y = q
        u,v = DIR[h]
        p.append((x+u,y+v))
        return str(b)

    for _ in range(n):
        read()
    bound = max(x for x,_ in board)
    original_h = h
    need("".join(read() for _ in W)==W, "first cycle")
    sx,sy = p[n]
    need(p[-1]==(sx+4,sy) and h==original_h, "tail drift",p[-1],p[n])
    hi = max(bound,max(x for x,_ in p[n:-1]))
    lo = min(x for x,_ in p[n:-1])
    k = (hi-lo)//4+1
    for _ in range(k):
        need("".join(read() for _ in W)==W,"tail read")
    return p[:n+1],p[n:n+104],k


def expand_seed(seed, strips, counts, axis):
    out = []
    for pair in seed:
        val = list(pair)
        for (a,b),n in zip(strips,counts):
            x = pair[axis]
            need(not a<=x<b, "initial colour inside a strip")
            val[axis] += (int(x>=b)-int(b<=0))*(b-a)*n
        out.append(tuple(val))
    return out


def actual():
    # Sample C 207 41 in ../triples/table.txt. No imports from its simulator.
    seed = [(x+y,x-y) for x,y in [(-590,-567),(-25,-1129),(1082,-14)]]
    x = [(-578,-574),(532,536)]
    y = [(546,550)]
    p,tail,k = trace(seed,128775)
    need(min(a for a,b in tail)>536 and min(b for a,b in tail)>550,"omitted crossing")
    old = Lists(p,x,y)
    print("physical seed",seed,"prefix",len(p)-1,"tail checks",k+1)
    for i,a in enumerate((x,y)):
        for pair in a:
            need(old.matching(i,pair), "original lists",i,pair)
            print("pair",i,pair,"events",len(old.events[i,pair[0]]))
    need(old.compatible(), "physical seam")
    z,w = [2,3],[4]
    q = extend(p,x,z)
    need(Lists(q,[],y).matching(1,y[0]), "after two x strips")
    q = [(b,a) for a,b in extend([(b,a) for a,b in q],y,w)]
    seed2 = expand_seed(expand_seed(seed,x,z,0),y,w,1)
    direct,tail,k = trace(seed2,len(q)-1)
    need(direct==q,"direct trajectory after insertions")
    print("expanded",seed2,"prefix",len(q)-1,"tail checks",k+1)


if __name__ == "__main__":
    example()
    stress(14,2)
    stress(15,3)
    actual()
