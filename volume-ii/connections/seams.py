"""Exact test for preserving transverse crossing lists under arbitrary insertions.

Positions are pairs of diagonal coordinates, starting at (0,0). The list of
positions includes the terminal position of a supplied finite witness. For
infinite applications the caller must prove that no omitted steps cross any
selected boundary. The code does not infer that from a finite cutoff.
"""
from bisect import bisect_left
from dataclasses import dataclass


def need(ok, *detail):
    if not ok:
        raise ValueError(detail)


@dataclass(frozen=True)
class Edge:
    """A step at time t with position before movement and outgoing vector."""
    t: int
    x: int
    y: int
    u: int
    v: int


class Lists:
    def __init__(self, positions, strips, transverse):
        self.strips = tuple(strips)
        self.transverse = tuple(transverse)
        self.events = {}
        self.times = {}
        for axis, group in enumerate((self.strips, self.transverse)):
            for i, (a,b) in enumerate(group):
                need(a < b and (a > 0 or b <= 0) and (a-b)%2 == 0, "strip", a, b)
                need(not i or group[i-1][1] <= a, "ordered disjoint strips", group)
                for c in (a,b):
                    self.events[axis,c] = []
        it = iter(positions)
        x, y = next(it)
        need((x,y) == (0,0), "origin")
        for t, (r,s) in enumerate(it):
            need(abs(r-x) == abs(s-y) == 1, "step", t)
            for key in ((0,max(x,r)), (1,max(y,s))):
                if key in self.events:
                    self.events[key].append(Edge(t,x,y,r-x,s-y))
            x,y = r,s
        for key, items in self.events.items():
            self.times[key] = [e.t for e in items]

    def list_at(self, axis, a):
        return [(e.y if axis==0 else e.x,e.u,e.v) for e in self.events[axis,a]]

    def matching(self, axis, pair):
        a,b = pair
        return self.list_at(axis,a) == self.list_at(axis,b)

    def rank(self, a, t):
        return int(a <= 0) + bisect_left(self.times[0,a], t)

    def advance(self, i, j, rank):
        """Map an even rank at seam i to the next seam j."""
        a = self.strips[i][0]
        b = self.strips[j][1]
        need(i <= j and a < b and not rank%2, i,j,a,b,rank)
        if rank == 0:
            need(a > 0, "left of origin", a)
            return 0
        t = self.times[0,a][rank-int(a<=0)-1]
        s = self.rank(b,t)
        need(not s%2, "bad rank", i,j,rank,s)
        return s

    def compatible(self, out=print):
        """Return whether *every* x insertion preserves *all* y signatures.

        x and y pairs must have matching original lists. The latter is checked
        explicitly because it is the zero-insertion case.
        """
        for pair in self.strips:
            need(self.matching(0,pair), "inconsistent first-axis lists", pair)
        for p,q in self.transverse:
            if not self.matching(1,(p,q)):
                out("unmatched original transverse lists", p,q)
                return False
            todo = []
            seen = set()
            starts = {}
            for i, (a,b) in enumerate(self.strips):
                for c in (p,q):
                    starts[i,c] = [self.rank(a,e.t) for e in self.events[1,c] if e.x >= a]
                for e,ee in zip(self.events[1,p], self.events[1,q]):
                    if e.x < b:
                        todo.append((i,self.rank(b,e.t),self.rank(b,ee.t)))
            while todo:
                i,r,s = todo.pop()
                if (i,r,s) in seen:
                    continue
                seen.add((i,r,s))
                x = bisect_left(starts[i,p], r)
                y = bisect_left(starts[i,q], s)
                if x != y:
                    out("transverse order conflict", (p,q), "state", (i,r,s),
                        "prefix lengths", (x,y))
                    return False
                for j in range(i,len(self.strips)):
                    todo.append((j,self.advance(i,j,r),self.advance(i,j,s)))
            out("compatible", (p,q), "events", len(self.events[1,p]), "states", len(seen))
        return True


def splice(positions, a, b):
    """Direct finite seam, used only for independent checks.

    The old terminal position must be outside the repeated strip.  The two
    trajectories are interleaved by following the current physical side.
    """
    need(a < b and (a > 0 or b <= 0), a,b)
    need(positions[0] == (0,0) and not a<=positions[-1][0]<b, "endpoints")
    d = b-a
    off = -d if b <= 0 else 0
    low = iter((x+off,y,r-x,s-y) for (x,y),(r,s) in zip(positions,positions[1:]) if x<b)
    high = iter((x+d+off,y,r-x,s-y) for (x,y),(r,s) in zip(positions,positions[1:]) if x>=a)
    p = [(0,0)]
    while True:
        x,y = p[-1]
        e = next(low if x < b+off else high, None)
        if e is None:
            break
        need((x,y) == e[:2], "seam", len(p), (x,y), e)
        p.append((x+e[2], y+e[3]))
    need(next(low,None) is None and next(high,None) is None, "unfinished")
    return p


def extend(positions, strips, counts):
    """Direct repetition of insertions, one cut at a time."""
    need(len(strips) == len(counts), "dimensions")
    p = positions
    shift = 0
    for (a,b),n in zip(strips,counts):
        need(n >= 0, "copies", n)
        if a>0:
            a += shift
            b += shift
        for _ in range(n):
            p = splice(p,a,b)
        if a>0:
            shift += n*(b-a)
    return p
