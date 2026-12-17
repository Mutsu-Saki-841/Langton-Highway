"""Import requirements, usable black sites and three-reversal estimates.

Run only after replay.py for the same tables. For a nonstandard directory pass
the path explicitly, e.g. python -B arms.py ../verify/q22 22. The test uses the
saved terminal words; no search over unsuccessful branches is repeated.
"""
from collections import Counter,defaultdict
from bisect import bisect_left,bisect_right
from functools import lru_cache
import gzip
from pathlib import Path
import sys

from replay import runup,check,step,W


def arms(path,cap):
    heads=runup()
    limits=defaultdict(lambda: [99,99,0,Counter()])
    hist=defaultdict(Counter)
    over=defaultdict(int)
    count=Counter()
    wider=[]
    for shard in range(3):
        with gzip.open(path/f'leaves-{shard}.txt.gz','rt') as file:
            for row in file:
                p,h,q,t,s=row.split()
                if h!='2':
                    continue
                q=int(q)
                check(int(t)==len(s) and s.endswith(7*W) and 15<=q<=cap,'leaf')
                x,y,h,prior=heads[int(p)]
                board={}
                imported=[]
                for c in s[:-728]:
                    z=x,y
                    b=int(c)
                    old=board.get(z,prior.get(z))
                    check(old is None or old==b,'body')
                    if b and old is None:
                        imported.append(x+y+2)
                    board[z]=1-b
                    x,y,h=step(x,y,h,b)
                shift=x+y+4
                check(h==2 and 12<=abs(shift)<=36 and shift%2==0,'shift range')
                # The first part of the certified W^7 may still contain
                # imports. Include its arrivals until there are none left.
                if len(imported)<q:
                    for c in s[-728:]:
                        z=x,y
                        b=int(c)
                        old=board.get(z,prior.get(z))
                        check(old is None or old==b,'closure')
                        if b and old is None:
                            imported.append(x+y+2)
                        board[z]=1-b
                        x,y,h=step(x,y,h,b)
                        if len(imported)==q:
                            break
                check(len(imported)==q,'import count')
                low=min(0,shift)
                high=max(0,shift)
                key=q,shift
                hist[key][tuple(sorted(imported))]+=1
                rows={a+b+2 for a,b in board}
                excess=max(0,low-5-min(rows),max(rows)-high-5)
                over[key]=max(over[key],excess)
                demand_0=sum(abs(d)<=5 for d in imported)
                demand_1=sum(abs(d-shift)<=5 for d in imported)
                # A different strip has integer centre >=12 apart from
                # either strip and in the same parity class. The greedy
                # count is the maximum number of disjoint such strips.
                black={a+b+2 for (a,b),b0 in board.items() if b0}
                targets=sorted({d+i for d in black for i in range(-5,6)
                                 if (d+i)%2==0 and min(abs(d+i),abs(d+i-shift))>=12})
                chosen=[]
                for d in targets:
                    if not chosen or chosen[-1]+12<=d:
                        chosen.append(d)
                u,v,w,dist=limits[key]
                limits[key]=[min(u,demand_0),min(v,demand_1),max(w,len(chosen)),dist]
                dist[len(chosen)]+=1
                count[q]+=1
                if len(chosen)>1 or not demand_0 or not demand_1:
                    wider.append((key,p,demand_0,demand_1,chosen,s[:-728]))
    print("Totals",sorted(count.items()))
    print("cost, shift, overhang, min incoming/outgoing imports, max supplied, supply distribution")
    for key in sorted(limits):
        u,v,w,dist=limits[key]
        print(*key,over[key],u,v,w,sorted(dist.items()))
    print("Exceptional leaves",len(wider),wider[:3])
    check(set(count)==set(range(15,cap+1)),'budgets')
    check(sum(count[q] for q in range(15,21))==13115,'q<=20 reversals')
    return hist, over, wider


def triples(hist,over,cap):
    # Start at A, whose centre is row 0; J1 is centre s, J2 is
    # centre h and J3 is centre h+t. The middle turn has shift s-h.
    # B must be a large reversal if its shift is outside the known table.
    mincost={s:min(q for q,d in hist if d==s) for _,s in hist}
    above=cap+1

    @lru_cache(None)
    def untouched(key,left,right):
        a,s=key
        if right<min(0,s)-5-over[key] or left>max(0,s)+5+over[key]:
            return a
        return a-max(bisect_right(values,right)-bisect_left(values,left) for values in hist[key])

    for big in [False,True]:
        best=None
        outer=None
        for a,s in sorted(hist):
            low=min(0,s)-5-over[a,s]
            high=max(0,s)+5+over[a,s]
            for d,t in sorted(hist):
                for h in range(-120,121,2):
                    if abs(h-s)<12 or abs(h+t-s)<12:
                        continue
                    b=above if big else mincost.get(s-h,above)
                    # If D is distant from A, only J1 can touch its imports.
                    c=untouched((d,t),s-5-h,s+5-h)
                    row=(a+b+c,a,s,b,d,t,h,c)
                    if outer is None or row<outer:
                        outer=row
                    if min(abs(h),abs(h+t))<12:
                        continue
                    c=untouched((d,t),low-h,high-h)
                    row=(a+b+c,a,s,b,d,t,h,c)
                    if best is None or row<best:
                        best=row
        # Outside this h range the envelopes are entirely separate.
        check(all(abs(s)+5+over[q,s]<=55 for q,s in hist),'separation')
        print("B large required" if big else "B unrestricted",
              "near A",best,"far from A, J1 contact",outer,flush=True)
        print("D distant, no contact lower bound",30+(above if big else 15))


if __name__=='__main__':
    path=Path(sys.argv[1]) if len(sys.argv)>1 else Path("q21")
    cap=int(sys.argv[2]) if len(sys.argv)>2 else 21
    hist,over,wider=arms(path,cap)
    triples(hist,over,cap)
    check(not wider,'a three-strip exception must be treated separately')
