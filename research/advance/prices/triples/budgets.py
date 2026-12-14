"""Extrema per spatial shift (360,360), *within the passage model*.

Tests all window lengths r >= 5. A query n r uses exactly n standard
passages. Set r=0 for time, with all standard traversals included.
"""
import argparse
from collections import Counter
from functools import cache
from inventory import W, MOD, SUPPLY, check, tree
from passages import catalogue, reference
from waves import cyclic


@cache
def rates():
    b = {**catalogue()[0],**{v.p:v for v in reference()}}
    check(set(b)==set(SUPPLY))
    result = {p:cyclic(v.word) for p,v in b.items() if p!=W}
    check(max(map(len,result.values()))==266)
    return result


def weight(v,r):
    """Weight of a single letter, omitting the fixed standard contribution."""
    if v == W:
        return 0
    t = rates()[v]
    return (v if r==0 else t[min(r,len(t)-1)])*(360//MOD[v])


@cache
def values(r):
    return {p:sum(weight(v,r) for v in tree(p)) for p in SUPPLY}


def winning(r):
    check(r==0 or r>=5)
    return 116,5212,(5664 if 5<=r<=181 else 1624)


def optimize(n,r,alternate):
    check(n>=0)
    A,B,C = winning(r)
    if n==0:
        tally = {}
    elif n==1:
        tally = {A:1}
    elif n==2 and alternate:
        tally = {2324:1}
    elif 5<=r<=32:
        b = (-n)%3
        tally = {B:b,C:(n-2*b)//3}
    else:
        tally = {B:(n-3*(n%2))//2,C:n%2}
    roots = {v:t for v,t in tally.items() if t}
    check(sum(tree(v).count(W)*t for v,t in roots.items()) == n)
    val = sum(values(r)[v]*t for v,t in roots.items()) + (18720*n if not r else 0)
    return roots,val


def verify():
    check(Counter(tree(p).count(W) for p in SUPPLY)=={1:2,2:3,3:18})
    check(Counter(len(tree(p)) for p in SUPPLY)=={1:1,2:1,3:1,4:2,5:10,6:6,7:2})
    check(all(2*len(tree(p)) <= 5*tree(p).count(W) for p in SUPPLY))
    print("r A B C D 3B-2C")
    margins = []
    for r in [*range(5,266),0]:
        w = values(r)
        for i,q in enumerate(winning(r),start=1):
            f = [p for p in SUPPLY if tree(p).count(W)==i]
            winners = sorted(p for p in f if w[p]==max(w[j] for j in f))
            check(winners==([1624,5664] if i==3 and r==181 else [q]),"max",r,winners)
        a,b,c = [w[x] for x in winning(r)]
        d = w[2324]
        check(d>2*a and d>w[1780])
        margins.append((d-2*a,b-2*a,c-a-b,2*b-a-c,abs(3*b-2*c)))
        check((3*b<2*c) == (5<=r<=32))
        if r in (5,32,33,180,181,182,265,0):
            print(r,a,b,c,d,3*b-2*c)
        # Independent recurrence as a small check of the closed form.
        br = [max(w[p] for p in SUPPLY if tree(p).count(W)==i) for i in range(1,4)]
        ref = [0]
        for n in range(1,55):
            ref.append(max(br[i-1]+ref[n-i] for i in range(1,min(n,3)+1)))
            for alt in (False,True):
                expected = d if n==2 and alt else ref[-1]
                check(optimize(n,r,alt)[1]==expected+(18720*n if not r else 0))
    minima = tuple(map(min,zip(*margins)))
    check(min(minima)>0)
    print("Minimum margins",*minima)
    print("PASS")


if __name__=="__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("query",type=int,nargs="*")
    ap.add_argument("--alternate",action="store_true")
    a = ap.parse_args()
    if not a.query:
        verify()
    elif len(a.query)!=2 or a.query[0]<0 or a.query[1] not in (0,) and a.query[1]<5:
        ap.error("provide n>=0 and either r>=5 or r=0 for total time")
    else:
        n,r = a.query
        roots,v = optimize(n,r,a.alternate)
        print("maximum",v,"roots",roots)
        if r==181 and 5664 in roots:
            print("A 5664-root may be replaced with a 1624-root.")
