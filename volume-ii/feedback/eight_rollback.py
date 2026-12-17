"""Integer certificates for the 119/2 estimate. Python 3.10+, no dependencies.

Run from this directory. Coordinates are ordered (u,v), initial heading is
one of N,E,S,W. Only the eight-letter language and local motion are used.
"""
from hashlib import sha256

from isolation import D, W, add, check, trace, words

WIDTH = 20
GAP = 8
OFFSETS = ((0, 0), (1, 0), (0, -1))
WEIGHTS = ((-7,-8), (7,8), (0,7), (3,8), (1,0), (0,1), (0,0))
BAND_WEIGHTS = ((-7,-8), (1,0), (0,0))


def rollback(visits, t):
    """Before the first visit of the latest cluster, capped at width 20."""
    s = t
    for j in reversed(visits):
        if j >= t:
            continue
        if j < t-WIDTH or j < s-GAP:
            break
        s = j
    return s


def increment(path, known, first, h):
    # For clarity examine all affected centers, not only those at the cutoff.
    visits = {}
    centers = set()
    for t, (u, v) in enumerate(path[:-1]):
        visits.setdefault((u, v), []).append(t)
        for x,y in OFFSETS:
            if (u-x+v-y-h) % 2:
                centers.add((u-x,v-y))
    result = 0
    for z in centers:
        sites = [add(z, v) for v in OFFSETS]
        times = sorted(t for p in sites for t in visits.get(p, ()))
        a, b = (rollback(times,t) for t in (WIDTH,WIDTH+1))
        check(a <= b)
        if a == b:
            continue
        # Unvisited colors are unchanged. A loss is certain only if all
        # three sites were read. A gain needs a violation before but not after.
        ok = [True,True]
        for i,p in enumerate(sites):
            if p not in known:
                continue
            for j,t in enumerate((a,b)):
                color = ((p in first) + sum(k<t for k in visits[p])) % 2
                if color != int(i == 0):
                    ok[j] = False
        if not ok[0] and ok[1]:
            result += 1
        if ok[0] and not ok[1] and all(p in known for p in sites):
            result -= 1
    return result


def plain_edges():
    edges = []
    for w in words(WIDTH+1, WIDTH+1):
        for h in range(4):
            path, heads, known, (first, _) = trace(w,h)
            a = (w[:-1],heads[WIDTH])
            b = (w[1:],heads[WIDTH+1])
            du,dv = D[b[1]]
            black = 1-2*int(w[-1]) if a[1]%2 else 0
            iso = increment(path, known, first, h)
            edges.append((a,b,du,dv,black,iso))
    return edges


def seed():
    # Standard W rotated clockwise by one quarter-turn. Its phase heading
    # is east and its displacement is (+2,+2). Check all infinite copies.
    path, heads, known, (first,last) = trace(W,1)
    check(path[-1] == (2,2) and heads[-1] == 1)
    classes = {}
    for t,(u,v) in enumerate(path[:-1]):
        p = u%2
        # The read of (u,v) in copy (p-u)/2 is at (p,p+v-u).
        classes.setdefault((p,v-u),[]).append((t+104*((p-u)//2),int(W[t])))
    black=set()
    for key,events in classes.items():
        events.sort()
        check(events[0][1]==0)
        check(all(a[1]!=b[1] for a,b in zip(events,events[1:])))
        if events[-1][1]==0:
            black.add(key)
    marked = {(p,z) for p,z in black if z%2==0}
    check(marked == {(0,0),(0,2),(1,-2),(1,6)})
    check(len(black)==12)
    for p,z in marked:
        check((1-p,z-1) in black or (p,z-1) in black)
    print("W first phase east, black by (u mod 2,v-u):",sorted(black))
    print("omitted linear terms:",sorted(marked))
    return marked


def lift(edges,marked):
    def attach(a,z,p):
        check((a[1]+z)%2==1)
        return a,max(-4,min(5,z//2)),p%2

    # Every z below -10 or above 13 has the same clipped one-step data
    # as one of these outer representatives, including its parity.
    out = []
    for a,b,x,y,black,iso in edges:
        for z in range(-10,14):
            if (a[1]+z)%2==0:
                continue
            for p in (0,1):
                beta = 0 if (p,z) in marked else black
                out.append((attach(a,z,p),attach(b,z+y-x,p+x),x,y,beta,iso))
    return out


def verify(edges,tests,growth=False):
    vertices = sorted({v for a,b,*_ in edges for v in (a,b)})
    print("vertices",len(vertices),"edges",len(edges))
    num = {v:i for i,v in enumerate(vertices)}
    for ax,ay in tests:
        def weight(x,y,black,iso):
            if growth:
                return 3*(black+iso)-1
            return ax*x+ay*y+black+2*iso-2
        arc = [(num[a],num[b],weight(*entry)) for a,b,*entry in edges]
        height=[0]*len(vertices)
        for r in range(1,301):
            new=height.copy()
            for i,j,w in arc:
                if height[i]+w>new[j]:
                    new[j]=height[i]+w
            if new==height:
                break
            height=new
        else:
            raise ValueError("no potential found")
        check(all(height[i]+w<=height[j] for i,j,w in arc))
        check(min(height)==0 and max(height)<=(17 if growth else 54))
        raw = "".join(str(q)+"\n" for q in height).encode("ascii")
        print("growth" if growth else (ax,ay), "rounds",r,
              "max",max(height),"SHA256",sha256(raw).hexdigest())


if __name__=="__main__":
    marked=seed()
    original=plain_edges()
    check(len(original)==2808)
    verify(original,WEIGHTS)
    verify(original,[(0,0)],growth=True)
    lifted=lift(original,marked)
    check(len(lifted)==67392)
    verify(lifted,BAND_WEIGHTS)
    check(20*(8-2)+10+2*30+2*12+54==268)
    check(3*(10+30)-20+3*12+17==153)
    check(56*15*4+153<=900*4)
