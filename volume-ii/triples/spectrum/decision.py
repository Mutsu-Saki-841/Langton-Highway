"""Count admissible residues by branching on whole prime powers.

An event is one forbidden residue class.  At any node of the recursion
only the list of events not contradicted so far is needed.  Prime powers
are variables.  Integer masks index the events and the free variables.
No product table on a composite period is built.
"""
from collections import Counter
from functools import lru_cache
from math import lcm,prod
from fractions import Fraction

def branch(items,cap=250000):
    from density import parts
    if not items:return Fraction(1)
    powers={}
    grouped=[]
    for d,a in sorted(items):
        if d==1:return Fraction()
        if d<=0:raise ValueError(d)
        group=parts(d)
        for p,q in group:powers[p]=max(q,powers.get(p,1))
        grouped.append((a,group))
    key={p:1<<i for i,p in enumerate(powers)}
    domain={key[p]:q for p,q in powers.items()}
    if max(domain.values())>cap:raise OverflowError('large single power')
    positions={m:[0]*q for m,q in domain.items()}
    for j,(a,g) in enumerate(grouped):
        for p,q in g:
            m=key[p]
            for r in range(a%q,domain[m],q):
                positions[m][r]|=1<<j
    incident={}
    patterns={}
    for m,t in positions.items():
        u=0
        for x in t:u|=x
        incident[m]=u
        patterns[m]=list(Counter(t).items())
    def bits(mask):
        while mask:
            b=mask&-mask
            yield b
            mask^=b
    @lru_cache(50000)
    def cardinality(v):
        return prod(domain[i] for i in bits(v))
    @lru_cache(50000)
    def rec(v,e):
        if not e:return cardinality(v)
        # Find the connected components of the projected bipartite graph.
        # If an uncontradicted event has lost all its variables, it is true.
        left=e
        avail=v
        comps=[]
        while left:
            h=left&-left
            group=0
            while True:
                before=group
                for m in bits(avail):
                    if incident[m]&h:
                        group|=m
                        h|=incident[m]&e
                        avail^=m
                if before==group:break
            if not group:return 0
            comps.append((group,h))
            left^=h
        if avail or len(comps)>1:
            z=cardinality(avail)
            for a,b in comps:
                z*=rec(a,b)
                if not z:break
            return z
        if not v&(v-1):
            return sum(num for valid,num in patterns[v] if not valid&e)
        # Branch on a highly incident variable with a small alphabet.
        pivot=max(bits(v),key=lambda m:((incident[m]&e).bit_count()/len(patterns[m]),-domain[m]))
        common=e&~incident[pivot]
        cases=Counter()
        for h,w in patterns[pivot]:
            cases[common|e&h]+=w
        return sum(w*rec(v^pivot,h) for h,w in cases.items())
    allvars=sum(domain)
    total=cardinality(allvars)
    if total!=lcm(*(d for d,h in items)):raise ArithmeticError('wrong domain')
    z=rec(allvars,(1<<len(grouped))-1)
    rec.cache_clear()
    cardinality.cache_clear()
    return Fraction(z,total)
