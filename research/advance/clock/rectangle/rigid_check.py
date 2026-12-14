"""Exact finite prefix tests for RIGID.md. Python standard library."""

from fractions import Fraction as Q
from itertools import product
from math import prod

from row_check import require, shapes


def prefix(word, pattern, law):
    # Probability of this word when the signed prefix is prepended.
    fixed = [z*(1 if sign=='+' else -1)
             for z,sign in zip(word,pattern) if sign!='*']
    if len(set(fixed))>1:
        return Q(0)
    stars = pattern[:len(word)].count('*')
    return law[word[len(pattern):]]/2**(bool(fixed)+stars)


def distribution(s,m):
    C = s/(1-s*s)
    lam = (s*s+3*s-2)/(1-s)
    U = {():Q(1)}
    F = {():Q(1)}
    for k in range(1,m+1):
        total = 0
        for w in product((-1,1),repeat=k):
            U[w] = Q(1,2**k)
            N = s**2*prefix(w,'--',F)+s**3*prefix(w,'+--',F)
            M = ((1+s)*U[w]+s**3*prefix(w,'*++',U)+s**4*prefix(w,'+*++',U))
            F[w] = (N+C*M-lam*U[w])/2
            require(F[w]>0)
            total += F[w]
        require(total==1)
        for w in product((-1,1),repeat=k-1):
            require(F[w]==F[w+(-1,)]+F[w+(1,)])
    ans = {w:p for w,p in F.items() if len(w)==m}
    require(all(ans[w]==ans[tuple(-v for v in w)] for w in ans))
    return ans


def direct_response(pattern,S,s,F):
    # Anchor at each touched site. A free site before the first touch is iid.
    total = 0
    for j,g in enumerate(pattern):
        if g is None:
            continue
        hits = [pattern[i+j] for i in S if i+j<len(pattern)]
        if None in hits or len(hits)%2==0:
            continue
        tail = [i+j-len(pattern) for i in S if i+j>=len(pattern)]
        if F is None:
            moment = int(not tail)
        else:
            moment = sum(p*prod(w[i] for i in tail) for w,p in F.items())
        total += s**(len(pattern)-1-j)*prod(hits)*moment
    return total


def check(s,m):
    F = distribution(s,m)
    C = s/(1-s*s)
    lam = (s*s+3*s-2)/(1-s)
    all_shapes = [(0,)]+list(shapes(m))
    for S in all_shapes:
        p = direct_response((1,-1),S,s,F)
        q = direct_response((1,1,-1,-1),S,s,F)
        r = direct_response((1,1,None,1,1),S,s,None)
        require(p+q+C*r==(lam if len(S)==1 else 0),S,p,q,r)
    print("Reciprocal",s,"span",m,"positive words",len(F),
          "odd moments",len(all_shapes),"mass",lam)


if __name__=="__main__":
    for s in (Q(1,2),Q(9,16),Q(2,3),Q(8,11)):
        check(s,7)
    print("PASS")
