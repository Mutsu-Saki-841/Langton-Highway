"""Minimum prefix lengths and growth of alternating right quotients.

Unit costs count letters, including 104. Quotients of valid prefixes are
indexed by the signed inventory, normalized so that the next sign is +.
This script uses elementary integer-polynomial arithmetic. No CAS needed.
"""
from collections import Counter
from fractions import Fraction
from math import prod

from inventory import (ACTIVE, W, POSITIVE, SUPPLY, alternating, check, need,
                       probe, stocks, tree)

KEYS = ACTIVE+tuple(-p for p in ACTIVE)
ODD = tuple(len(tree(p)) for p in ACTIVE if len(tree(p))%2)
EVEN = tuple(len(tree(p)) for p in ACTIVE if len(tree(p))%2==0)


def imbalance(p):
    return 1+sum(s*imbalance(q) for q,s,a,c in SUPPLY[p])


def difference(row):
    return sum(n*(1 if x>0 else -1) for x,n in zip(KEYS,row) if len(tree(abs(x)))%2)


def price(row):
    total = sum(n*len(tree(abs(x))) for x,n in zip(KEYS,row))
    d = difference(row)
    only = total and all(not n or x in (2324,3032) for x,n in zip(KEYS,row))
    return total+5*max(d,-d-1)+2*bool(only)


def shortest(row):
    """Return a shortest alternating word from sign + for a normalized state."""
    check(len(row)==12 and min(row)>=0)
    odd = {1:[],-1:[]}
    even = {1:[],-1:[]}
    for p,n in zip(KEYS,row):
        sign = 1 if p>0 else -1
        u = tuple(sign*j for j in POSITIVE[abs(p)])
        if len(u)%2:
            odd[sign].extend([u]*n)
        else:
            even[-sign].extend(u*n)
    d = difference(row)
    first = 1 if d>=0 else -1
    odd[-first].extend([tuple(-first*q for q in POSITIVE[532])]*max(d,-d-1))
    if odd[1] or odd[-1]:
        out = even[first][:]
        j = 0
        for i in range(len(odd[1])+len(odd[-1])):
            s = first*(-1)**i
            out.extend(odd[s][i//2])
            if not j:
                out.extend(even[-first])
                j = 1
    elif even[1]:
        out = even[1][:1]+even[-1]+even[1][1:]
    elif even[-1]:
        out = [W]+even[-1]+[-116]
    else:
        out = []
    out = tuple(first*p for p in out)
    check(len(out)==price(row) and alternating(out))
    check(stocks(out,True)==Counter({first*x:n for x,n in zip(KEYS,row) if n}))
    return out


def bfs(t):
    """Independent prefix-graph distances to depth t."""
    edges = [tuple(int(p==x)-need(p,True).count(x) for x in KEYS) for p in SUPPLY]
    old = set()
    new = {(0,)*12}
    histogram = []
    for j in range(t+1):
        histogram.append(len(new))
        old |= new
        nxt = set()
        for row in new:
            check(price(row)==j)
            shortest(row)
            for v in edges:
                y = tuple(u+x for u,x in zip(row,v))
                if min(y)>=0:
                    nxt.add(y[6:]+y[:6])
        new = nxt-old
    return histogram


# A rational-series evaluation by triangular back substitution, truncated
# strictly beyond the proven numerator degree for a common denominator.
EXP = tuple(a+b for a in ODD for b in ODD)+tuple(a+5 for a in ODD)+EVEN*2
DEG = sum(EXP)
N = DEG+12


def shift(v,n):
    return ([0]*n+v)[:N+1]


def add(v,w,sign=1):
    z = [0]*max(len(v),len(w))
    for i,t in enumerate(v):
        z[i] = t
    for i,t in enumerate(w):
        z[i] += sign*t
    return z


def divide(v,n):
    """Power series division by 1-z^n."""
    z = v+[0]*(N+1-len(v))
    for j in range(n,N+1):
        z[j] += z[j-n]
    return z


def coefficients():
    # C_ij = [j>=i] z^(odd weight j).
    # u = (I+C) (I-z^5 C)^(-1) 1.
    g,u = {},{}
    for i in reversed(range(4)):
        h = [1]
        for j in range(i+1,4):
            h = add(h,shift(g[j],5+ODD[j]))
        g[i] = divide(h,5+ODD[i])
        u[i] = g[i]
        for j in range(i,4):
            u[i] = add(u[i],shift(g[j],ODD[j]))
    # f = (I-C tensor C)^(-1) (1 tensor u).
    f = {}
    for i in reversed(range(4)):
        for j in reversed(range(4)):
            h = u[j]
            for k in range(i,4):
                for t in range(j,4):
                    if (k,t)!=(i,j):
                        h = add(h,shift(f[k,t],ODD[k]+ODD[t]))
            f[i,j] = divide(h,ODD[i]+ODD[j])
    h = f[0,0]
    for k in EVEN*2:
        h = divide(h,k)
    # Correction for nonempty configurations of positive even roots only.
    v = divide(divide([1],4),6)
    v[0] = 0
    return add(h,add(shift(v,2),v,-1))


def trim(u):
    while u and not u[-1]:
        u.pop()
    return u


def exact_division(u,v):
    """Try division in Z[z] by a polynomial with constant term 1."""
    check(v[0]==1)
    z = u[:]
    for i in range(len(z)):
        for j in range(1,min(len(v),i+1)):
            z[i] -= z[i-j]*v[j]
    if len(trim(z))+len(v)<=len(u)+1:
        return z
    return None


def cyclotomic(k):
    p = [1]+[0]*(k-1)+[-1]
    for j in range(1,k):
        if not k%j:
            p = exact_division(p,cyclotomic(j))
            check(p is not None)
    return p


def rational(h):
    # deg(det(I-C tensor C)) = 16*7 = 112. The 4x4 determinant has
    # degree 34, the even denominator 20. The correction has degree
    # at most 2 after the common denominator is removed at infinity.
    check(DEG==166)
    den = Counter()
    for k in EXP:
        h = trim(add(h,shift(h,k),-1))
        for d in range(1,k+1):
            if not k%d:
                den[d] += 1
    check(len(h)<=DEG+3)
    for d in den:
        c = cyclotomic(d)
        while den[d]:
            q = exact_division(h,c)
            if q is None:
                break
            den[d] -= 1
            h = q
    print("Denominator multiplicities",sorted(den.items()))
    print("Reduced numerator degree",len(h)-1,"value at one",sum(h))
    check(den=={1:12,2:11,3:5,4:6,5:4,6:5,8:3,10:3})
    check(len(h)==98 and sum(h)==6307)
    leading = Fraction(sum(h),prod(sum(cyclotomic(d))**n for d,n in den.items() if d>1))
    ratio = leading*prod(ODD+EVEN)**2
    check(ratio==Fraction(6307,49152))
    print("Alternating/signed leading ratio",ratio)


def main():
    check(ODD==(1,3,5,5) and EVEN==(4,6))
    for p in ACTIVE:
        check(imbalance(p)==len(tree(p))%2)
    for p in set(SUPPLY)-set(ACTIVE):
        check(abs(imbalance(p))<=1)
        check(not imbalance(p) or len(tree(p))>=5)
    check(imbalance(532)==1 and len(tree(532))==5)
    h = coefficients()
    prefix = bfs(24)
    check(h[:len(prefix)]==prefix)
    print("Alternating first arrivals",*prefix)
    for i,x in enumerate(KEYS):
        u = shortest(tuple(1+(i*j+3)%5 for j in range(12)))
        for j in (1,2,3,4,5,6):
            t = probe(x,j)
            if len(u)%2:
                t = tuple(-q for q in t)
            check(alternating(u+t))
            check((stocks(u+t,True) is not None)==(1+(i*i+3)%5>=j))
    rational(h)
    print("PASS")


if __name__=="__main__":
    main()
