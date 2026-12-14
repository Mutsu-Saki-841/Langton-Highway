"""Recover nonstandard multiplicities from 22 short-window increments.

Increment units correspond to one spatial shift (360,360). The default
observations are r=5..26. Pass --late to use r=24..47 except 34 and 45.
Without observations run the exact rank, kernel and 31-row tests.
"""
from collections import Counter
from fractions import Fraction
from functools import cache
from math import gcd
import argparse

from inventory import W, SUPPLY, tree, stocks, check, MOD
from schedules import BLOCKED, decompose
from budgets import weight
from waves import data

LABELS = tuple(sorted(p for p in SUPPLY if p!=W))
EARLY = tuple(range(5,27))
LATE = tuple(j for j in range(24,48) if j not in (34,45))
H = {116:-11,2508:522,2524:-522,5432:-1044,5492:1044}


@cache
def operator(rows):
    """Exact determinant and inverse over Q, rows in the specified order."""
    n = len(LABELS)
    check(len(rows)==n)
    a = [[Fraction(weight(p,r)) for p in LABELS]+[Fraction(j==k) for k in range(n)]
         for j,r in enumerate(rows)]
    det = 1
    for k in range(n):
        if not a[k][k]:
            i = next(j for j in range(k+1,n) if a[j][k])
            a[k],a[i] = a[i],a[k]
            det = -det
        t = a[k][k]
        det *= t
        a[k] = [z/t for z in a[k]]
        for j in range(n):
            if j!=k and a[j][k]:
                a[j] = [x-a[j][k]*y for x,y in zip(a[j],a[k])]
    check(det and det.denominator==1)
    return int(det),[z[n:] for z in a]


def decode(observations,rows=EARLY):
    """Recover letter multiplicities. No compatibility with other rules assumed."""
    if len(observations)!=len(rows):
        raise ValueError("expected 22 observations")
    inv = operator(rows)[1]
    numbers = [sum(a*b for a,b in zip(line,observations)) for line in inv]
    if any(z<0 or z.denominator!=1 for z in numbers):
        return None
    return {p:int(n) for p,n in zip(LABELS,numbers) if n}


def support(counts,alternate=False):
    """Minimum standard multiplicity and nonstandard tree roots, or None."""
    base = sum(sum(u==W for u,s,a,c in SUPPLY[v])*n for v,n in counts.items())
    roots = decompose({W:base,**counts})
    if roots is None:
        return None
    if alternate and sum(roots.values())==1 and next(iter(roots)) in BLOCKED:
        base += 1
    return base,dict(roots)


def observations(counts,rows):
    return [sum(weight(p,r)*n for p,n in counts.items()) for r in rows]


def verify():
    for rows,expected in ((EARLY,847765498),(LATE,210626002),(EARLY[:-1]+(0,),575240084)):
        det = operator(rows)[0]
        check(det%1000000007==expected)
        print("rows",rows,"det",det,"mod",expected)
    check(gcd(*H.values())==1)
    for r in [0,*range(5,266)]:
        score = sum(n*weight(v,r) for v,n in H.items())
        if r==0 or r>=24:
            check(score==(1980 if r==24 else 0),"relation",r,score)
    plus = +Counter(H)
    minus = -Counter(H)
    for z,k in [(plus,4698),(minus,4709)]:
        counts = Counter()
        for p,n in z.items():
            for q in tree(p):
                counts[q] += n
        check(counts.pop(W)==k)
        check(support(counts,True)==(k,z))
        check(decode(observations(counts,EARLY))==counts)
    effect = Counter()
    for p,n in H.items():
        for q in tree(p):
            if q!=W:
                effect[q] += n
    check(effect==Counter(H))
    rows = 0
    for row in data():
        letters = row[15::4]
        steps = row[14::4]
        d = row[9]//2
        check(2*d==row[9] and 360%d==0)
        counts = Counter(letters)
        n = counts.pop(W)
        check(stocks(tuple((-1)**i*p for i,p in enumerate(letters)),True) is not None)
        for basis in (EARLY,LATE):
            obs = []
            for r in basis:
                x = 0
                for v,P in zip(letters,steps):
                    check(P*MOD[v]==d*v)
                    if v!=W:
                        x += P//v*(weight(v,r)//(360//MOD[v]))
                obs.append(x*(360//d))
            check(decode(obs,basis)==counts)
        check(support(counts,True)[0]<=n)
        check(observations(counts,(0,))[0]+18720*n==sum(steps)*(360//d))
        rows += 1
    check(rows==31)
    print("Nonstandard kernel",H,"first ambiguity at",4709)
    print("Recovered",rows,"rows at two sets of lengths")
    print("PASS")


if __name__=="__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--late",action="store_true")
    ap.add_argument("--time",type=int,help="total time increment in the same units")
    ap.add_argument("rates",nargs="*",type=int)
    a = ap.parse_args()
    if not a.rates and not a.late and a.time is None:
        verify()
    elif len(a.rates)!=22:
        ap.error("expected 22 observations")
    else:
        c = decode(a.rates,LATE if a.late else EARLY)
        if c is None:
            print("No nonnegative integral letter counts")
        else:
            print("nonstandard",c)
            t = observations(c,(0,))[0]
            if a.time is not None:
                n,z = divmod(a.time-t,18720)
                if z or n<0:
                    print("Inconsistent total time")
                    raise SystemExit
                print("standard",n)
            for alt in (False,True):
                ans = support(c,alt)
                name = "alternating" if alt else "unsigned"
                if ans is None or a.time is not None and n<ans[0]:
                    print(name,"REJECT")
                else:
                    print(name,"ACCEPT minimum W",ans[0],"nonstandard roots",ans[1])
