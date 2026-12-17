"""Local checks for cylinder.md. No search for nonstandard periods.

The paired standard strips are synthetic, each replayed on its own.
There is no proposed connector between their ends.
"""

from collections import defaultdict
from replay import W

N = len(W)


def check(ok, key):
    if not ok:
        raise ArithmeticError(key)


def template():
    # Start east. +U is northeast and V=x-y.
    x = y = 0
    dx, dy = 1, 0
    out = []
    for c in W:
        out.append((x + y, x - y, int(c)))
        dx, dy = ((dy, -dx) if c == '0' else (-dy, dx))
        x += dx
        y += dy
    check((x, y, dx, dy, N) == (2, 2, 1, 0, 104), "period")
    return out


T = template()


def w(t):
    n, j = divmod(t, N)
    u, v, b = T[j]
    return u + 4*n, v, b


def facts():
    check(len({(W+W)[i:i+20] for i in range(N)}) == N, "phase")
    check(W.count('0')-W.count('1') == 12, "net gain")
    check({u for u,v,b in T} == set(range(11)), "extent")
    for i in range(N):
        points = [w(i+j) for j in range(105)]
        for axis, bound in enumerate((14, 10)):
            a = [z[axis] for z in points]
            check(max(a)-min(a) <= bound, "one lap")
    classes = defaultdict(list)
    for i, (u, v, b) in enumerate(T):
        classes[u%4, v].append((i-(u//4)*N, b))
    planes = {v for u,v in classes}
    check(len(classes) == 22 and len(planes) == 11, "strip")
    check(max(planes)-min(planes) == 10, "rows")
    for (_, v), visits in classes.items():
        bits = [b for i,b in sorted(visits)]
        check(bits == [i % 2 for i in range(len(bits))], "first white")
        if v in (min(planes), max(planes)):
            check(bits[-1] == 0, "black boundary")
    return min(planes)+5


def events(sign, center, y, shift, first, n):
    return [(sign*u + shift, y + sign*(v-center), b)
            for u,v,b in (w(i) for i in range(first, first+n))]


def by_site(path):
    out = defaultdict(list)
    for i, (u, v, b) in enumerate(path):
        out[u,v].append((i,b))
    return out


def activity(path, cut):
    # Count finite-interval first-black cells at every suffix.
    avail = {}
    total = [0,0,0]
    out = [(0,0,0)]*len(path)
    for j in reversed(range(len(path))):
        u,v,b = path[j]
        prev = avail.get((u,v),None)
        check(prev != b,"alternation")
        total[cut(u,v)] += b - (prev or 0)
        avail[u,v] = b
        out[j] = tuple(total)
    return out


def crossing(center, a, b, c, y, sign, first, tail):
    D = max(abs(a), b)
    def t(u,v):
        return b*u - a*v - c
    def part(u,v):
        return (t(u,v)>=0) + (t(u,v)>=4*b)
    laps = ((D+550)*D+abs(c)+abs(a)*(abs(y)+10))//(4*b)+9
    first -= laps*N
    n = 2*laps*N + tail
    r = D*(D+442)
    old = events(sign,center,y,0,first,n)
    check(sign*t(*old[0][:2]) < -r and sign*t(*old[-1][:2]) > r,"gap")
    old_sites = by_site(old)
    old_mu = activity(old, part)
    for d in (-1,1):
        new = events(sign,center,y,0 if sign > 0 else 4*d,first,n+d*N)
        new_sites = by_site(new)
        images = defaultdict(int)
        for (u,v), visits in new_sites.items():
            high = t(u,v) >= (4*b if d == 1 else 0)
            dest = (u - (4*d if high else 0),v)
            times = [(j - (N*d if high == (sign>0) else 0), value)
                     for j,value in visits]
            check(dest in old_sites and old_sites[dest] == times,"ordered cell reads")
            images[dest] += 1
        check(all(images[z] == 1+d*(part(*z)==1) for z in old_sites),"multiplicity")
        mu = [sum(z) for z in activity(new,part)]
        check(set(mu)=={sum(z) for z in old_mu},"pressure set")
        if d == -1:
            for j,m in enumerate(mu):
                l = j+(N if sign < 0 else 0)
                h = j+(N if sign > 0 else 0)
                check(m == old_mu[l][0] + old_mu[h][2],"split formula")
                val = t(*old[l][:2])
                if val <= 50*D:
                    check(m == sum(old_mu[l]),"low correspondence")
                if val >= -50*D:
                    check(m == sum(old_mu[h]),"high correspondence")
    return n


def main():
    center = facts()
    print("W: 22 classes, 104 phases, 12 net, 105-point span <= (14,10).")
    pairs = [
        (0,24,0), (24,24,1), (-16,24,-20), (64,24,96),
        (-48,32,48), (4,48,-212), (48,64,7), (-72,24,-996),
    ]
    total = 0
    for i,(a,b,c) in enumerate(pairs):
        check(b%4==0 and b//2>=12,"paired centers")
        for j,sign in enumerate((1,-1)):
            total += crossing(center,a,b,c,j*(b//2),sign,
                              (19*i+75*j)%N,(9*i+15*j)%N)
    print("Synthetic strip pairs:",len(pairs),"; original reads:",total)
    print("Both polarities, +/-104, ordered reads, site multiplicities and activity: OK.")
    print("No nonstandard connector or periodic trajectory is asserted.")


if __name__ == "__main__":
    main()
