"""Twenty periodic words, and five limiting speeds along one sequence.

Python 3.10+. Use no arguments for the certificate, or use K R to query
the sequence S_K, or --row I Q R to query row I of waves.dat.
All coordinates are Cartesian with east and north positive.
"""
from collections import Counter
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from three import W, replay
PERIODS = (532,1204,1516,1624,1780,2324,2508,2524,3032,3276,
           3596,4144,5060,5212,5428,5432,5492,5664,13692,21456)
FACTOR = {r:{(W*5)[i:i+r] for i in range(104)} for r in range(1,266)}
PHASE = {(W+W)[j:j+20]:j for j in range(104)}


def check(ok,*why):
    if not ok:
        raise ArithmeticError(why or ("verification failed",))


def canonical(w):
    u = w+w
    check(u.find(w,1) == len(w),"imprimitive",len(w))
    return min(u[i:i+len(w)] for i in range(len(w)))


@cache
def cyclic(w):
    """Rates through the first length at which every cyclic start is bad."""
    v = w+w
    ans = [0]
    for r in range(1,266):
        good = FACTOR[r]
        ans.append(sum(v[i:i+r] not in good for i in range(len(w))))
        if ans[-1] == len(w):
            return tuple(ans)
    raise ArithmeticError("length cutoff")


def base_profile(text,e):
    """Compute short prices and all maximal phase matches of length >=20."""
    small = [0]*20
    for r in range(5,20):
        good = FACTOR[r]
        small[r] = sum(text[i:i+r] not in good for i in range(e))
    start = old = None
    matches = []
    for i in range(e+1):
        p = PHASE.get(text[i:i+20])
        if start is not None and p != (old+1)%104:
            matches.append((start,i+19))
            start = None
        if p is not None and start is None:
            start = i
        old = p
    check(start == e)
    return tuple(small),matches


@dataclass(frozen=True)
class Proof:
    sites: tuple
    direction: tuple
    entry: int
    phase: int
    standard: tuple
    fixed: tuple
    short: tuple
    words: tuple
    step: int
    cutoff: int
    width: int

    @property
    def order(self):
        return tuple(len(w) for w,m in self.words)

    def change(self,r):
        """Eventual increment at fixed window length r."""
        return sum(m*cyclic(w)[min(r,len(cyclic(w))-1)] for w,m in self.words)

    def price(self,q,r):
        if r < 20:
            return self.short[r]+q*self.change(r)
        fixed = sum(n*max(0,l-r+1) for l,n in self.fixed)
        plain = sum(max(0,l-r+1) for l,p in self.standard)
        if r < self.cutoff:
            return self.entry-fixed-plain+q*self.change(r)
        growing = sum(max(0,l+p*q-r+1) for l,p in self.standard)
        return self.entry+q*self.step-fixed-growing

    def witness(self,q,r):
        if type(q) is not int or q<0 or type(r) is not int or r<1:
            raise ValueError("need integers Q >= 0 and R >= 1")
        x,y = self.direction
        sites = [(a+q*x,b+q*y) for a,b in self.sites[:2]]+[self.sites[2]]
        return dict(q=q,r=r,n=self.price(q,r),entry=self.entry+self.step*q,
                    phase=self.phase,sites=sites)


@cache
def data():
    rows = [tuple(map(int,line.split())) for line in
            (ROOT/"waves.dat").read_text(encoding="ascii").splitlines()]
    check(len(rows) == 31)
    return tuple(rows)


@cache
def verify(i):
    check(type(i) is int and 0 <= i < len(data()))
    row = data()[i]
    sites = tuple(zip(row[:6:2],row[1:6:2]))
    e,angle,cut,width,phase,m = row[6:12]
    check(len(row) == 12+4*m and 0 <= angle < 4 and width in (24,48,72,144,240))
    step = (-2-2j)*(-1j)**angle
    D = step*(width//4)
    def H(z):
        return int((step.real*z.real+step.imag*z.imag)/2)
    check(cut > 0 and H(D) == width)
    check(min(H(complex(*z)) for z in sites[:2]) >= cut+width and H(complex(*sites[2])) < cut)
    text,pos,head,p,drift,seen = replay(sites,e)
    check(p == phase and all(complex(*z) in seen for z in sites))
    small,matches = base_profile(text,e)
    std = []
    words = []
    total = end = 0
    high = False
    def side(points,high):
        if high:
            check(all(H(z) >= cut+width for z in points),"high side",i)
        else:
            check(all(H(z) < cut for z in points),"low side",i)
    for a,b,P,l in zip(row[12::4],row[13::4],row[14::4],row[15::4]):
        check(end <= a and a+2*P <= b <= e and P >= 265 and l > 0 and P%l == 0)
        side(pos[end:a+P],high)
        side(pos[b-P:b],not high)
        check(text[a:b-l] == text[a+l:b],"word",i)
        C = canonical(text[a:a+l])
        s = -D if high else D
        check(all(pos[t+P]-pos[t] == s and head[t+P] == head[t] for t in range(a,b-P)),
              "displacement",i)
        check(all(head[t+l] == head[t] and (pos[t+l]-pos[t])*(P//l) == s
                  for t in range(a,b-l)),"primitive displacement",i)
        if l == 104:
            check(C == canonical(W) and (a,b) in matches and P == 26*width)
            matches.remove((a,b))
            std.append((b-a,P))
        else:
            check(l in PERIODS and cyclic(C)[5] > 0)
            words.append((C,P//l))
        total += P
        end = b
        high = not high
    side(pos[end:],high)
    # Extend the certified tail by the remaining 104-letter periods to
    # test a whole width-matched repeat at the final boundary.
    for j in range(1,width//4):
        side((z+drift*j for z in pos[e:]),high)
    check(H(drift) in (-4,0,4))
    other = tuple(sorted(Counter(b-a for a,b in matches).items()))
    cutoff = max(len(cyclic(w))-1 for w,m in words)
    rec = Proof(sites,(int(D.real),int(D.imag)),e,p,tuple(std),other,small,
                tuple(words),total,cutoff,width)
    if i < 18:
        check(sites == seed(i) and angle == 0 and width == 72)
        check(tuple(row[15::4]) == (104,104,104,*rec.order))
        check(len(std) == 3 and len(words) >= 1 and words[0][1] == 3)
        check(all(k == 1 for w,k in words[1:]) and cutoff == 45)
    return rec


def seed(k):
    return ((-411-2*k,-384-2*k),(-410-2*k,-386-2*k),(-20,-13))


def solve(k,r):
    if type(k) is not int or k<0:
        raise ValueError("need an integer K >= 0")
    q,i = divmod(k,18)
    ans = verify(i).witness(q,r)
    check(tuple(ans["sites"]) == seed(k))
    return dict(k=k,row=i,**ans)


def verify_switch(records):
    rates = [10956,12160,15192,16708,20856]
    expected = (3,1,1,0,1,1,1,1,3,0,1,1,1,2,1,0,2,4)
    checks = {0:(1780,),1:(1780,1204),2:(1780,1204,3032),
              3:(1780,1204,3032,1516),4:(1780,1204,3032,5664)}
    for i,rec in enumerate(records):
        check(rec.order == checks[expected[i]] and rec.step == rates[expected[i]])
        check(rec.direction == (-36,-36))
    samples = [records[expected.index(j)] for j in range(5)]
    for r in range(5,46):
        a = [p.change(r) for p in samples]
        check(all(x<y for x,y in zip(a,a[1:])),r,a)
        if r == 45:
            check(a == [n-5616 for n in rates])
    check(records[17].entry-records[16].entry == 46152)
    check(records[0].entry+records[0].step-records[17].entry == -40578)
    print("Five entry increments",*rates)
    print("5-, 6-, 10-, 45-letter increments by type")
    for p in samples:
        print(p.order,*(p.change(r) for r in (5,6,10,45)))
    check(solve(10**150,10**180)["n"] == solve(10**150,10**180)["entry"])


def crosscheck(records):
    """Recompute the first extension of every root directly."""
    for i,p in enumerate(records):
        ans = p.witness(1,5)
        text,_,_,phase,_,first = replay(ans["sites"],ans["entry"])
        check(phase == p.phase and all(complex(*z) in first for z in ans["sites"]))
        small,matches = base_profile(text,ans["entry"])
        for r in range(1,20):
            check(small[r] == p.price(1,r),i,r)
        hist = Counter(b-a for a,b in matches)
        for r in (*range(20,267),*(l+d for l,n in p.standard for d in (0,1,n,n+1,n+2)),10**8):
            val = ans["entry"]-sum(k*max(0,l-r+1) for l,k in hist.items())
            check(val == p.price(1,r),i,r,val,p.price(1,r))
    print("One additional full translation for all rows passed")


def main(extra=False):
    check(len(PHASE) == 104 and len(FACTOR[4]) == 16)
    records = [verify(i) for i in range(len(data()))]
    check(len({p.order for p in records}) == 18)
    check(sum(p.entry for p in records) == 6839722)
    seen = {}
    for p in records:
        for w,k in p.words:
            row = (w,p.width//k)
            check(seen.setdefault(len(w),row) == row,"different primitive words",len(w))
    check(tuple(sorted(seen)) == PERIODS)
    check(seen[1780][0] == canonical((ROOT/"wave.txt").read_text(encoding="ascii").strip()))
    print("Rows",len(records),"sum(E)",sum(p.entry for p in records))
    print("p H b5 b6 b10 b46 b66 longest_match")
    for l,(w,d) in sorted(seen.items()):
        costs = cyclic(w)
        print(l,d,*(costs[min(r,len(costs)-1)] for r in (5,6,10,46,66)),len(costs)-2)
    verify_switch(records[:18])
    if extra:
        crosscheck(records)
    print("waves.dat sha256",sha256((ROOT/"waves.dat").read_bytes()).hexdigest())
    print("PASS")


if __name__ == "__main__":
    if hasattr(sys,"set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--row",action="store_true")
    parser.add_argument("--replay",action="store_true")
    parser.add_argument("values",nargs="*",type=int)
    a = parser.parse_args()
    if a.row and len(a.values) == 3:
        i,q,r = a.values
        print(json.dumps(verify(i).witness(q,r)))
    elif not a.row and len(a.values) == 2:
        print(json.dumps(solve(*a.values)))
    elif not a.row and not a.values:
        main(a.replay)
    else:
        parser.error("expect K R or --row I Q R")

