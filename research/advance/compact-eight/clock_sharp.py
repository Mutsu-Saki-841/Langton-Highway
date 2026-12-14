"""Short checks for CLOCK-SHARP.md. No third-party libraries."""
from collections import Counter
from itertools import accumulate
from random import Random

RUNS=("33","222","1221","11211","4213","23212","421124","1132111",
      "313214","2132132","42113214")


def check(ok):
    if not ok:
        raise ArithmeticError("peak-valley check failed")


def forbidden():
    words=set()
    for r in RUNS:
        for digits in (r,r[::-1]):
            for flip in (0,1):
                bits="".join("+-"[(i+flip)%2]*int(n) for i,n in enumerate(digits))
                words.add(bits)
                a=[1 if b=="+" else -1 for b in bits]
                for axis in (0,1):
                    p=[0,0]
                    seen=[]
                    for i,v in enumerate(a):
                        p[(axis+i)%2]+=v
                        seen.append(tuple(p))
                    check(seen[0]==seen[-2] and seen[0] not in seen[1:-2])
                    check(a[0]*a[1]==a[-2]*a[-1])
    return tuple(sorted(words))


def verify(bits):
    # Test the conclusion directly, without assigning any interblock payments.
    h=list(accumulate(1 if a=="+" else -1 for a in bits))
    turns=[i for i in range(len(bits)-1) if bits[i]!=bits[i+1]]
    groups=[]
    for j in turns:
        if not groups or j-groups[-1][-1]>=3:
            groups.append([])
        groups[-1].append(j)
    slack=Counter()
    exempt=0
    cases=Counter()
    for i,block in enumerate(groups):
        slopes="".join(str(v-u) for u,v in zip(block,block[1:]))
        boundary=i<2 or len(groups)-i<=2
        pp=bits[block[0]]==bits[block[-1]]=="+"
        omit=slopes in ("","2") or (boundary and pp and slopes in ("21","12","2112"))
        if pp and not omit and slopes in ("21","12","2112"):
            cases[slopes]+=1
        for j in block:
            if bits[j]=="-":
                slack[h[j]]+=2
            elif omit:
                exempt+=1
            else:
                slack[h[j]-1]-=1
    check(exempt<=12)
    if slack:
        # W_h/(9/5)^h is nonincreasing. Check all initial sums after
        # geometric rescaling, which suffices by summation by parts.
        amount=0
        power=1
        for j in range(min(slack),max(slack)+1):
            amount=5*amount+power*slack[j]
            power*=9
            check(amount>=0)
    return cases


def short(words,depth):
    def dfs(prefix):
        if len(prefix)==depth:
            verify(prefix)
            return 1
        return sum(dfs(prefix+b) for b in "+-" if not (prefix+b).endswith(words))
    return dfs("")


def long(words,count,depth):
    rng=Random(371805)
    totals=Counter()
    for _ in range(count):
        bits=""
        while len(bits)<depth:
            allowed=[b for b in "+-" if not (bits+b).endswith(words)]
            if not allowed:
                bits=bits[:-18]
            else:
                bits+=rng.choice(allowed)
        totals.update(verify(bits))
    check(all(totals[s] for s in ("12","21","2112")))
    return dict(sorted(totals.items()))


if __name__=="__main__":
    words=forbidden()
    print("Run strings",len(RUNS),"signed factors",len(words))
    print("Surviving strings of 18 signs",short(words,18))
    print("Internal deficit blocks in 2048 samples of 160 signs",long(words,2048,160))
    # Exact root and coefficient bounds using rational endpoint estimates.
    from fractions import Fraction as Q
    lo=Q(178077,100000)
    hi=Q(178078,100000)
    p=lambda x: 2*x*x-3*x-1
    check(p(lo)<0<p(hi))
    check((hi-Q(1,50))/(1-Q(1,50))<Q(9,5))
    check(25*(2*(2*hi**2+hi)*hi/(lo-1)**2+4*(2*hi+1)+96*(hi+1)/lo)<5400)
    print("Root bracket and 5400 coefficient verified")

