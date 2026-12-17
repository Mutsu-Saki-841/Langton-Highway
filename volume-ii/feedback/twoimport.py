"""Check all short incoming pairs against the preceding 16 periods.

Each test starts at the phase-64 cut *after* those periods. Violation costs
use only suffixes of the future word. No input file or external module.
"""
from collections import Counter
from near import MARKS,BASE,play
from pristine import W, add, check, rot,V,S
from verify import DF,history
from geometry import old_rays,prior

R=4096


def inwards(q):
    return q[0]-q[1]


def candidates():
    reps=old_rays()
    for j,q in MARKS:
        seed=BASE|{q}
        kind,e,white,state=play(seed,25,R,True)
        if kind=="terminal":
            w,prev,p,h=history(seed,R)
            white=[(t,z) for t,z in enumerate(p[:-1]) if w[t]=='0' and prev[t]<0]
        for t,z in white:
            if t<=j:continue
            check(not prior(q,reps) and not prior(z,reps))
            check(inwards(z)-inwards(q)>=-9)
            yield j,t,q,z


def old():
    t=104*16
    w,last,p,h=history(BASE,t)
    check(w==(W[64:]+W[:64])*16 and h[-1]==0 and p[-1]==(32,-32))
    b=BASE.copy()
    for z in p[:-1]:b.symmetric_difference_update([z])
    converted={add(z,p[-1],-1) for z in b}
    check(BASE<=converted)
    # Every earlier, omitted period stays well behind the local test region.
    prior_positions={add(z,p[104],-1) for z in p[:104]}
    check(max(map(inwards,prior_positions))-64<-48)
    return converted


def main():
    before=old()
    stats=Counter()
    last=0
    low=0
    count=0
    for j,t,q,z in candidates():
        seed=before|{q,z}
        status,end,_,data=play(seed,26,8192,True)
        w,prev,p,h=history(seed,end)
        low=min(low,min(map(inwards,p)))
        if status=="terminal":
            exit=data[1]
            check(exit in (1,2))
            low=min(low,min(inwards(add(p[-1],rot(v,exit))) for v in S))
            stats[exit]+=1
        else:
            stats["excess"]+=1
        last=max(last,end)
        count+=end
    check(low>=-48 and sum(stats.values())==1741)
    print("two imports into old ray",dict(stats))
    print("latest, minimum projection, total finite steps",last,low,count)


if __name__=="__main__":
    main()
