"""Arrival potentials from the hub and exactly-budgeted DAG comparisons.

Uses the independent automaton of ../audit/reverse_dual.py. No labels or
path lists from affine.py are read. All arithmetic is exact.
"""
from collections import deque
from fractions import Fraction

from geometry import R,G,turn,feed,check
from reverse_dual import build

HUB=16


def arrival(pred,succ,weights):
    """Best initial charge to each vertex with no interior hit of HUB."""
    seen=[None]*len(pred)
    seen[HUB]=0
    batch={HUB}
    while batch:
        next_batch=set()
        for i in batch:
            for j in succ[i]:
                if j==HUB:
                    continue
                new=seen[i]+weights[j]
                if seen[j] is None or new>seen[j]:
                    seen[j]=new
                    next_batch.add(j)
        batch=next_batch
    check(all(a is not None for a in seen),"unreachable vertex")
    for j,ps in enumerate(pred):
        if j!=HUB:
            check(seen[j]==max(seen[i] for i in ps)+weights[j],"arrival label")
    return seen


def enumerate_backwards(pred,letters,fees,bad,upper,terminal,cutoff):
    """Begin at the destination, recover the forward word left to right."""
    stack=[(terminal,letters[terminal],fees[terminal],bad[terminal])]
    while stack:
        j,w,q,k=stack.pop()
        for i in pred[j]:
            if upper[i]+q<=cutoff:
                continue
            if i==HUB:
                yield w,q,k
            else:
                stack.append((i,w+letters[i],q+fees[i],k+bad[i]))


def contract(pred,agree):
    """Collapse the 104-cycle before sorting all edges of cost zero."""
    size=len(pred)-103
    enter=[set() for _ in range(size)]
    edges=[[] for _ in range(size)]
    for j,ps in enumerate(pred):
        t=max(0,j-103)
        for i in ps:
            u=max(0,i-103)
            if u or t:
                enter[t].add(u)
    deficit=[0]*size
    pay=[]
    for t,ps in enumerate(enter):
        if t and agree[t+103]==0:
            pay.append(t)
        else:
            deficit[t]=len(ps)
            for u in ps:
                edges[u].append(t)
    q=deque(i for i,v in enumerate(deficit) if v==0)
    order=[]
    while q:
        x=q.popleft()
        order.append(x)
        for y in edges[x]:
            deficit[y]-=1
            if not deficit[y]:
                q.append(y)
    check(len(order)==size,"nontrivial zero-cost cycle")
    print("contracted vertices, zero arcs, paid destinations",
          size,sum(map(len,edges)),len(pay))
    return edges,enter,order,pay


def low_budget(structure,reward):
    edges,enter,order,pay=structure
    values=[0]+reward[104:]
    score=[-1]*len(edges)
    score[0]=0
    for k in range(20):
        for u in order:
            if score[u]>=0:
                for v in edges[u]:
                    score[v]=max(score[v],score[u]+values[v])
        yield max(score)-28*k
        new=[-1]*len(score)
        for v in pay:
            a=max(score[u] for u in enter[v])
            if a>=0:
                new[v]=a+values[v]
        score=new


def main():
    pred,agree,letters=build(False)
    check((len(pred),sum(map(len,pred)))==(69931,102357),"graph totals")
    check("".join(letters[(HUB+j)%104]for j in range(104))==R,"hub")
    check(all((i+1)%104 in pred[i] and agree[i]==180 for i in range(104)),
          "cycle contraction")
    bad=[int(x==0)for x in agree]
    succ=[[] for _ in pred]
    for j,ps in enumerate(pred):
        for i in ps:
            succ[i].append(j)
    structure=contract(pred,agree)
    for r in range(175,179):
        d=r-174
        a,b,C=(13,d,3*d)if d<4 else (23,8,12)
        reward=[int(t<r)for t in agree]
        fees=[a*x-(28*a+b)*y for x,y in zip(reward,bad)]
        labels=arrival(pred,succ,fees)
        full=list(enumerate_backwards(pred,letters,fees,bad,labels,HUB,-2*C))
        live=[x for x in full if feed({},0j,1j,x[0]) is not None]
        expected=[(R,0,0)]
        if r>=177:
            expected.append((G,a*(r-176)-6*b,6))
        expected+=[(turn(i),C-b*i,10+i) for i in range(9) if C-b*i>-2*C]
        check(sorted(live)==sorted(expected),"return classification")
        tail=[]
        for j,L in enumerate(labels):
            if j!=HUB and L>0:
                tail.extend(enumerate_backwards(pred,letters,fees,bad,labels,j,0))
        expected=[(turn(i)[k:],C-b*i,10+i) for i in range(3)
                  if C-b*i>0 for k in range(1,255-r)]
        check(sorted(tail)==sorted(expected),"positive suffixes")
        print("r raw rejected positive",r,len(full),len(full)-len(live),len(tail))
        xs=list(low_budget(structure,reward))
        print("excess",*xs)
        second=Fraction(d,11) if d<4 else Fraction(3,8)
        other=11 if d<4 else 16
        check(Fraction(20*b+C,20*a)<second,"large budgets")
        levels=[(k,Fraction(v,k)) for k,v in enumerate(xs)if k]
        check([(k,x)for k,x in levels if x>=second]==
              [(10,Fraction(d,10)),(other,second)],"top two levels")
    print("PASS")


if __name__=="__main__":
    main()
