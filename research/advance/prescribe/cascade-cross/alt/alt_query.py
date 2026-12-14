"""Alternative periodic passages for three black sites, for all r >= 46.

Python 3.10+, standard library only. The only file needed by witness() is
bank.txt.gz. Row indices start at zero. None means absence from this bank.
"""
from bisect import bisect_left
from fractions import Fraction
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple
import gzip

HERE = Path(__file__).resolve().parent
BANK = HERE / 'bank.txt.gz'
RESIDUAL = HERE / 'residual.txt'
AXES = ((-1,-1), (-1,1), (1,1), (1,-1))


def check(condition,*why):
    if not condition:
        raise ValueError(why or 'verification failed')


def expand(row,q):
    """Full proof row after q copies. The computation uses arbitrary integers."""
    check(type(q) is int and q>=0,'expansion parameter')
    z = list(row)
    a,b = AXES[row[7]]
    shift = q*(row[9]//2)
    for j in (0,2):
        z[j] += a*shift
        z[j+1] += b*shift
    offset = 0
    for j in range(12,len(z),4):
        z[j] += offset
        offset += z[j+2]*q
        z[j+1] += offset
    z[6] += offset
    return tuple(z)


class Root(NamedTuple):
    row: tuple[int,...]
    full: int                        # total length inserted in non-W passages
    lengths: tuple[int,...]          # all finite maximal W matches of length >=46
    extra: tuple[tuple[int,int],...] # cyclic standard-prefix lengths >=46, with counts
    X: tuple[int,...]                # marked standard lengths plus one, decreasing
    fixed: tuple[int,...]            # unmarked lengths
    prefix: tuple[int,...]           # partial sums of fixed, with initial 0

    @property
    def cycle(self):
        return 26*self.row[9]

    @property
    def delay(self):
        return self.full+len(self.X)*self.cycle

    @property
    def proof(self):
        return self.row

    def step(self,r):
        """Slope once the marked standard passages are longer than r-1."""
        check(type(r) is int and r>=46,'window length')
        if r>=265:
            return self.full
        return self.full-sum(m for l,m in self.extra if l>=r)

    def loss(self,r):
        i = bisect_left(self.fixed,r)
        return self.prefix[-1]-self.prefix[i]-(r-1)*(len(self.fixed)-i)

    def cost(self,r,q=0):
        check(type(q) is int and q>=0,'expansion parameter')
        b = self.step(r)
        return (self.row[6]-self.loss(r)+(b+len(self.X)*self.cycle)*q
                -sum(max(0,x+self.cycle*q-r) for x in self.X))

    def invert(self,r,n):
        if not self.X or r<=self.X[-1]:
            q,d = divmod(n-self.cost(r),self.step(r))
            return q if q>=0 and d==0 else None
        # Here r > 1412, so every non-W passage contributes its full length.
        a = self.row[6]-self.loss(r)
        b = self.delay
        for i in range(len(self.X)+1):
            q,d = divmod(n-a,b)
            if (q>=0 and d==0 and (i==0 or r<=self.X[i-1]+self.cycle*q)
                    and (i==len(self.X) or r>=self.X[i]+self.cycle*q)):
                return q
            if i<len(self.X):
                a += r-self.X[i]
                b -= self.cycle
        return None


def decode(z):
    end = 12+4*z[11]
    row = z[:end]
    full,m = z[end:end+2]
    L = z[end+2:end+2+m]
    j = end+2+m
    extra = tuple(zip(z[j+1::2],z[j+2::2],strict=True))
    check(len(extra)==z[j] and tuple(sorted(set(l for l,k in extra)))==
          tuple(l for l,k in extra) and all(46<=l<=264 and k>0 for l,k in extra),
          'cyclic histogram')
    check(tuple(sorted(L))==L and all(l>=46 for l in L),'maximal lengths')
    std = []
    fixed = list(L)
    summed = 0
    for a,b,P,l in zip(row[12::4],row[13::4],row[14::4],row[15::4],strict=True):
        if l==104:
            check(P==26*row[9] and b-a+1>=1412,'standard block')
            fixed.remove(b-a)
            std.append(b-a+1)
        else:
            summed += P
    check(summed==full and full>sum(k for l,k in extra),'nonstandard total')
    return Root(row,full,L,extra,tuple(sorted(std,reverse=True)),tuple(fixed),
                tuple(accumulate(fixed,initial=0)))


@lru_cache(maxsize=1)
def bank():
    with gzip.open(BANK,'rb') as f:
        roots = tuple(decode(tuple(map(int,line.split()))) for line in f)
    check(roots and all(x.row<y.row for x,y in zip(roots,roots[1:])),'bank order')
    return roots


@lru_cache(maxsize=12)
def classes(r):
    """The cheapest base point of each (step, residue), 46 <= r <= 1412."""
    check(46<=r<=1412,'outside the uniform affine range')
    index = {}
    for i,root in enumerate(bank()):
        b = root.step(r)
        a = root.cost(r)
        table = index.setdefault(b,{})
        t = a%b
        if t not in table or a<table[t][0]:
            table[t] = (a,i)
    return index


def locate(r,n):
    check(type(r) is int and r>0 and type(n) is int and n>=0,'expected positive r, nonnegative n')
    if r<46:
        return None
    if r<=1412:
        for b,table in classes(r).items():
            item = table.get(n%b)
            if item is not None and n>=item[0]:
                return item[1], (n-item[0])//b
    else:
        for i,root in enumerate(bank()):
            q = root.invert(r,n)
            if q is not None:
                return i,q
    return None


def witness(r,n):
    """One certified seed, or None for r<46 or if this bank does not hit n."""
    hit = locate(r,n)
    if hit is None:
        return None
    i,q = hit
    v = bank()[i]
    check(v.cost(r,q)==n,'inversion')
    row = expand(v.row,q)
    return dict(r=r,n=n,sites=list(zip(row[:6:2],row[1:6:2],strict=True)),
                entry=row[6],phase=row[10],mass=3,radius=max(map(abs,row[:6])),
                root=i,q=q,proof=v.row,certificate=row)


@lru_cache(maxsize=1)
def remaining():
    """Exact unfilled fraction in each original (r,a,p), on the k coordinate."""
    return {(r,a,p):Fraction(num,den) for r,a,p,count,num,den in
            (map(int,line.split()) for line in RESIDUAL.read_bytes().splitlines())}


if __name__=='__main__':
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('r',type=int)
    parser.add_argument('n',type=int)
    args = parser.parse_args()
    print(json.dumps(witness(args.r,args.n),separators=(',',':')))
