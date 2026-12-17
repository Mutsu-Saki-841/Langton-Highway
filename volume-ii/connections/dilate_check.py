"""Finite independent checks for dilate.md, not an ant existence test.

The synthetic path is a pair of coincident bow ties, with a short net
displacement. It has crossing and coincident lines, a seam on each side
of the crossing, eight temporal passes and local reversals in height.
The last test doubles visits into complete white/black groups and adds
one auxiliary pair on a separate level to test a multi-period lag.
"""
from collections import defaultdict
from itertools import product


def require(ok, why):
    if not ok:
        raise ArithmeticError(why)


def path(n, variant):
    x,y=-n,0
    data=[]
    for lane in range(8):
        dy=1 if lane%2==0 else -1
        dx=(2,0,-2,0)[lane%4]
        steps=[(0,dy),(0,dy),(0,-dy)]
        steps.extend([(1 if dx>=0 else -1,0),(1 if dx>0 else -1,0)])
        offset=(lane+variant)%len(steps)
        steps=steps[offset:]+steps[:offset]
        for _ in range(n):
            for phase,(i,j) in enumerate(steps):
                data.append((x,y,lane,phase))
                x+=i
                y+=j
    require((x,y)==(-n,0),"bow ties close")
    for phase in range(4):
        data.append((x,y,8,phase))
        x+=1
    require((x,y)==(-n+4,0),"main displacement")
    return data


def histories(data):
    """Complete history at each representative site, independently sorted."""
    p=len(data)
    table=defaultdict(list)
    for t,(x,y,lane,phase) in enumerate(data):
        q,i=divmod(x,4)
        table[i,y].append((t-q*p,lane,phase))
    return {cell:[(i,j) for _,i,j in sorted(values)]
            for cell,values in table.items()}


def reference_level(y,n,k):
    lo,hi=n//4,3*n//4
    add=4*k
    if y<lo:
        return y
    if y<lo+add:
        return lo+(y-lo)%4
    if y<hi+add:
        return y-add
    if y<hi+2*add:
        return hi+(y-hi-add)%4
    return y-2*add


def deletions(data,n,k):
    """Use height alone; no lane identifiers are inspected."""
    y=[b for a,b,c,d in data]
    cuts=[]
    for low in (n//4,3*n//4+4*k):
        high=low+4*k
        side=-1
        last=0
        for t,v in enumerate(y):
            if low-5<v<high+5:
                continue
            now=1 if v>=high+5 else -1
            if now>side:
                i=next(i for i in range(last,t+1) if y[i]>=low)
                j=next(j for j in range(i,t+1) if y[j]>=high)
                cuts.append((i,j))
            if now<side:
                i=next(i for i in range(last,t+1) if y[i]<=high)
                j=next(j for j in range(i,t+1) if y[j]<=low)
                cuts.append((i,j))
            side,last=now,t
    require(len(cuts)==16,"each passage crosses two seams")
    require(all(j-i==20*k for i,j in cuts),"period length at seam")
    return sorted(cuts)


def test_paths():
    histories_checked=insertions=0
    for n,variant in product((48,64),range(5)):
        old=path(n,variant)
        by_old=histories(old)
        for k in (1,2,3,7,13):
            new=path(n+8*k,variant)
            by_new=histories(new)
            for (x,y),visits in by_new.items():
                require(visits==by_old[x,reference_level(y,n,k)],
                        "ordered history across shifted periods")
                histories_checked+=1
            cuts=deletions(new,n,k)
            drop={t for i,j in cuts for t in range(i,j)}
            require([q[2:] for t,q in enumerate(new) if t not in drop]
                    ==[q[2:] for q in old],"inverse by height")
            insertions+=len(cuts)
    print("Synthetic bow ties: histories",histories_checked,
          "insertions reversed",insertions)


def charges(p,x,y,t):
    """Contribution at a cut of all periodic copies of (x,y]."""
    mu=b=0
    for q in range(-y//p-2,2):
        if x+q*p<t<=y+q*p:
            mu+=1
            b+=int(y+q*p<t+p)
    return b,mu


def test_pairs():
    count=0
    for p in range(2,9):
        for x,y,seam in product(range(p),repeat=3):
            if x==y:
                continue
            for lag in range(5):
                if y+lag*p<=x:
                    continue
                previous=[charges(p,x,y+lag*p,t) for t in range(p)]
                for cost,k in product(range(3 if lag>=2 else 1),(1,3)):
                    # For positive cost the old lag is strictly over one turn.
                    n=2*k
                    p2=p+n
                    a=x+n*(x>=seam)
                    e=y+n*(y>=seam)+(lag+cost*k)*p2
                    for t in range(p2):
                        old=t if t<seam else max(seam,t-n)
                        b0,m0=previous[old]
                        require(charges(p2,a,e,t)==(b0,m0+cost*k),
                                "lag transfer at retained or inserted cut")
                        count+=1
    print("Exhaustive single-pair phase transfers:",count)


def colours(n,k):
    """Separate replay of complete groups plus a remote crossing pair."""
    data=path(n+8*k,3)
    m=n+8*k
    events=[]
    for i,(x,y,lane,phase) in enumerate(data):
        if i==0:
            events.append((-m,-3,1))
        if i==10*m:
            events.append((m,-3,0))
        events.extend(((x,y,0),(x,y,1)))
    p=len(events)
    by_cell=defaultdict(list)
    for t,(x,y,bit) in enumerate(events):
        q,r=divmod(x,4)
        by_cell[r,y].append((t-q*p,bit))
    # Count projected interval contributions by ordinary integer endpoints.
    b=[0]*(p+1)
    mu=[0]*(p+1)
    for history in by_cell.values():
        history.sort()
        require([bit for t,bit in history]==[0,1]*(len(history)//2),
                "abstract history is alternating")
        for (w,_),(z,_) in zip(history[::2],history[1::2]):
            for q in range((-z)//p-1,(-w)//p+2):
                lo=max(w+q*p+1,0)
                hi=min(z+q*p,p-1)
                if lo<=hi:
                    mu[lo]+=1
                    mu[hi+1]-=1
                lo=max(lo,z+q*p-p+1)
                if lo<=hi:
                    b[lo]+=1
                    b[hi+1]-=1
    for i in range(1,p):
        b[i]+=b[i-1]
        mu[i]+=mu[i-1]
    return list(zip(b[:p],mu[:p])),data


def test_costs():
    checked=0
    for n in (48,64):
        old,_=colours(n,0)
        for k in (1,3,7):
            new,data=colours(n,k)
            cuts=deletions(data,n,k)
            drop={}
            for i,j in cuts:
                shift=1+int(i>=10*(n+8*k))
                for t in range(2*i+shift,2*j+shift):
                    drop[t]=(t-2*i-shift)%10
            cursor=0
            for t,(b,m) in enumerate(new):
                reference=cursor+drop.get(t,0)
                b0,m0=old[reference]
                require((b,m)==(b0,m0+4*k),"full costs with nonzero shift")
                cursor+=int(t not in drop)
                checked+=1
            require(cursor==len(old),"unaltered part has the old length")
    print("Abstract full-history phase transfers with Lambda=4:",checked)


if __name__=="__main__":
    test_paths()
    test_pairs()
    test_costs()
    print("OK. Synthetic identities only, not an ant period search.")
