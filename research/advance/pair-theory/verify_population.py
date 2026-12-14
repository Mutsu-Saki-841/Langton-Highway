"""Independent finite checks of the one-contact multiplicities."""
from fractions import Fraction
from itertools import combinations
from collections import Counter

from build import norm
from density import unconditional, profiles
from law import saturation
from population import bands, families, summarize, weighted
from verify_law import finite_matches, starts


def small():
    allsites = [(x,y) for x in range(-2,3) for y in range(-2,3)]
    output = summarize(10,2)
    ten = starts(10)
    for m in (1,2):
        e = d = eq = count = 0
        for seed in combinations(allsites,m):
            entry, _, w = finite_matches(seed)
            bad = sum(w[t:t+10] not in ten for t in range(entry))
            e += entry
            d += bad
            eq += int(entry == bad)
            count += 1
        row = output[m-1]
        assert (count,e,d,eq)==(row["count"],row["sum_E"],row["sum_N"],row["count_N_equals_E"])
        print("unrestricted R=2 mass",m,"count, sum E, sum N10, saturated",count,e,d,eq)


def direct(R, r, single):
    ids, weights = families()
    order = []
    for t,p,far in ids:
        n = (R - norm(p))//2 if far else 0
        if norm(p)<=R:
            order.extend((t+104*i, p, t, i) for i in range(n+1))
    intervals = dict(bands(R))
    assert len(order)==unconditional(1,R)
    M = (2*R+1)**2
    essential, sum_1 = 0, [0]*4
    for rank, (_,p,t,i) in enumerate(sorted(order)):
        children = 0
        for (code,D),count in weights[t].items():
            if code in (b"L",b"R"):
                num=int(D+(2*i if code==b"R" else 0)<=R)
            elif code==b"M":
                num=sum(D+2*j<=R for j in range(i+1))
            else:
                base=D+(2*i if code==b"r" else 0)
                num=len(range(base,R+1,2))
            children += count*num
        essential += children
        observed = [a+b*i for lo,hi,a,b in intervals[p] if lo<=i<=hi]
        n = M-1-rank-children
        assert observed==[n]
        z = single[p]
        e, v = z.e + 104*z.slope*i, z.value(r,i)
        for j,h in enumerate((1,e,v,int(e==v))):
            sum_1[j] += n*h
    assert essential==unconditional(2,R)
    expected = [0]*4
    for p,parts in intervals.items():
        for j,h in enumerate(weighted(single[p],r,parts)):
            expected[j] += h
    assert sum_1==expected
    print("R",R,"r",r,"ranked",len(order),"one",sum_1[0],"both",essential)


def main():
    small()
    singles={z.z[:2]:z for z in profiles() if z.m==1}
    assert len(singles)==2058
    for R,r in ((0,72),(1,103),(23,99),(79,100),(105,3018),(268,5000),(419,12347)):
        direct(R,r,singles)
    assert unconditional(2,1)==36
    for R in range(2,300):
        assert saturation(2,R)>saturation(1,R)>=saturation(0,R)
    giant = summarize(10**60,10**20)
    for m,row in enumerate(giant,1):
        assert row["sum_E"]==row["sum_N"] and row["count_N_equals_E"]==row["count"]
        val=Fraction(row["mean_E"])
        trend=9977+Fraction(299*m,4)
        assert abs(val-trend)<Fraction(1,10**10)
        print("large-box mass",m,"mean E within 1e-10 of",trend)
    print("PASS")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("assertions disabled")
    main()
