"""Independent order reconstruction for seam_words.md, on the seam sample.

This checks fixed parameters by sorting copies with the stated rank rule.
It is not a quantifier-elimination implementation.
"""
from bisect import bisect_left
from functools import cmp_to_key
from itertools import product

from seams import Lists, need
from seams_check import expand_seed, trace, W


def quiet(*_):
    pass


class Stage:
    """Finite instance of the order formula. t refers to this stage's input."""
    def __init__(self, path, strips, counts):
        self.lines = strips
        self.counts = counts
        tables = self.tab = Lists(path,strips,[])
        need(tables.compatible(quiet), "parallel lists")
        self.bound = [len(tables.events[0,a])//2 for a,_ in strips]

    def before(self, e, f):
        t,left,*_ = e
        u,right,*_ = f
        if left == right:
            return t < u
        if left > right:
            return not self.before(f,e)
        # The differences count separating seams of each type.
        last = None
        for i, ((a,b),n,m) in enumerate(zip(self.lines,left,right)):
            if n==m:
                continue
            need(n < m,"seam order",i,n,m)
            if last is None:
                r = self.tab.rank(b,t)
            else:
                r = self.tab.advance(last,i,r)
            for _ in range(min(m-n-1,self.bound[i])):
                r = self.tab.advance(i,i,r)
            last = i
        return r < self.tab.rank(self.lines[last][0],u)

    def order(self, path, old):
        def copies(t, pos):
            x,y = pos
            ranges = [range(j+1) if a<=x<b else (j if x>=b else 0,)
                      for (a,b),j in zip(self.lines,self.counts)]
            for ranks in product(*ranges):
                z = sum((b-a)*(k-j*int(b<=0))
                        for (a,b),j,k in zip(self.lines,self.counts,ranks))
                yield (t,ranks,(x+z,y),old[t])

        def cmp(e,f):
            return 0 if e==f else -1 if self.before(e,f) else 1

        items = [item for t,q in enumerate(path) for item in copies(t,q)]
        items.sort(key=cmp_to_key(cmp))
        # Explicit one-variable counts for a few selected witness times.
        for i in (0,len(items)//2,len(items)-1):
            need(sum(self.before(x,items[i]) for x in items)==i, "time rank",i)
        return [k[2] for k in items],[k[3] for k in items]


def stats(path):
    words = []
    # This sample uses X=x-y, Y=x+y.
    h = 0
    dirs = {(-1,1):0,(1,1):1,(1,-1):2,(-1,-1):3}
    for (x,y),(u,v) in zip(path,path[1:]):
        k = dirs[u-x,v-y]
        need((k-h)%2 == 1,"turn")
        words.append("0" if k==(h+1)%4 else "1")
        h = k
    n = len(words)
    word = "".join(words)+W
    # Initialize infinite agreement only after a full matching tail cycle.
    best = [0]*(n+1)
    inf = 10**12
    for offset in range(104):
        run = 0
        for i in range(n+103,-1,-1):
            run = run+1 if word[i] == W[(i+offset)%104] else 0
            if i == n and run == 104:
                run = inf
            if i<=n and run>best[i]:
                best[i] = run
    entry = next(i for i,v in enumerate(best) if v>=inf)
    return entry, [sum(v<r for v in best) for r in (5,9,21,62,10**9)]


def check():
    seed = [(a-b,a+b) for a,b in [(-590,-567),(-25,-1129),(1082,-14)]]
    x = [(546,550)]
    y = [(-578,-574),(532,536)]
    p,tail,_ = trace([(b,a) for a,b in seed],128775)
    path = [(b,a) for a,b in p]
    need(min(b for a,b in tail)>550 and min(a for a,b in tail)>536,"complete")
    l = Lists(path,x,y)
    need(l.compatible(quiet),"matching lists")
    need(not any(546<=a<550 and any(c<=b<d for c,d in y) for a,b in path),
         "strip intersection")
    for c,d in y:
        for e,f in zip(l.events[1,c],l.events[1,d]):
            for a in x[0]:
                t,u = sorted((e.t,f.t))
                need(bisect_left(l.times[0,a],t)==bisect_left(l.times[0,a],u+1),
                     "simultaneous boundary",t,u)
    lengths = [sum(c<=p[axis]<d for p in path[:-1])
               for axis,strips in enumerate((x,y)) for c,d in strips]
    print("copies per strip",lengths)
    print("parameters prefix E N5 N9 N21 N62 N1000000000")
    for params in ((0,0,0),(4,2,3),(17,34,11)):
        a = params[:1]
        b = params[1:]
        r,labels = Stage(path,x,a).order(path,list(range(len(path))))
        r = [(v,u) for u,v in r]
        r,labels = Stage(r,y,b).order(r,labels)
        n = len(path)-1+sum(c*j for c,j in zip(lengths,params))
        need(len(r)==n+1 and labels[-1]==len(path)-1,"length")
        z = expand_seed(expand_seed(seed,x,a,0),y,b,1)
        direct,_,_ = trace([(v,u) for u,v in z],n)
        need(direct==r,"direct agreement")
        e,counts = stats([(v,u) for u,v in r])
        print(params,n,e,*counts)


if __name__ == "__main__":
    check()
