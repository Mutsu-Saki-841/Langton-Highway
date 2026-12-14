"""Integrity checks independent of the affine maximum routines.

All integer lengths in every retained budget interval are checked on the
stored tables. The full census checks and the second evaluation via an
independently pruned menu are described in NOTES.md.
"""
from __future__ import annotations
import csv,json,sys
from collections import defaultdict
from pathlib import Path
from query import HERE,Table,X,A,COEF,point
from support import prove
sys.path.insert(0,str(HERE.parents[1]/'tools'))

def testpoints(t,deck):
    out=set()
    for j,(r,i) in enumerate(deck):
        end=deck[j+1][0] if j+1<len(deck) else None
        out.add(r)
        out.update(l+1 for l in t.items[i].knots[::2] if r<=l and (end is None or l+1<end))
    return out

def endpoints(k):
    # Integer affine functions are determined at both ends, plus the
    # slope after the last knot. The last two starts suffice there.
    return sorted(k|{r-1 for r in k if r>20}|{max(k)+1})

def profiles(t):
    by_f=defaultdict(list)
    for c in t.items:by_f[c.f].append(c)
    assert t.levels[0]==0 and t.levels==sorted(set(t.levels))==sorted(by_f)
    last=None
    seen=set()
    count=0
    for B,deck in zip(t.levels,t.ids):
        assert deck[0][0]==20 and [r for r,i in deck]==sorted({r for r,i in deck})
        for r,i in deck:
            assert t.items[i].f<=B and i>=0
            seen.add(i)
        k=testpoints(t,deck)
        if last is not None:k|=testpoints(t,last)
        for c in by_f[B]:k.update(x+1 for x in c.knots[::2])
        nxt=endpoints(k)
        for r in nxt:
            v=t.residual(B,r)[0]
            h=max(c.eval(r) for c in by_f[B])
            if B:h=max(h,t.residual(B-1,r)[0])
            assert h==v,(B,r,h,v)
        count+=len(nxt)
        last=deck
    assert seen==set(range(len(t.items)))
    print('Stored profile envelope, induction at',count,'integer endpoints')

def verify_long(t):
    # At r>=55981 the unique six-cycle branch gives the infinite final
    # interval of thresholds. At every smaller r verify the last competitor
    # from the stored record and a universal upper bound over all profiles.
    with (HERE/'data/long.csv').open(encoding='ascii') as h:rows=list(csv.DictReader(h))
    tests=0
    for want in ('value','unique'):
        eps=int(want=='value')
        start=104
        for row in rows:
            if row['criterion']!=want:continue
            l=int(row['r_lo']);assert l==start
            k,d,m=map(int,(row['slope'],row['constant'],row['denominator']))
            if not row['r_hi']:
                assert l==55981 and (k,d,m)==(5,163567-eps,116)
                start=None
                continue
            h=int(row['r_hi']);start=h+1
            c=t.items[int(row['profile_id'])]
            # Check a lower witness at every integer, with no assumptions
            # on when it becomes available.
            for r in range(l,h+1):
                x=(k*r+d)//m
                assert x>=max(225,c.f) and c.eval(r)>=A(x,r)+eps
                tests+=1
            # A bigger obstruction h' would require v >= A(h',r)+eps,
            # where h' >= f and h'>floor((k*r+d)/m). On each interval
            # both pieces of A are tested. Most comparisons follow from
            # two endpoint inequalities on the unrounded quotients.
            for z in t.items:
                ks=sorted({l,h+1}|{w+1 for w in z.knots[::2] if l<=w<h})
                for a,b in zip(ks,ks[1:]):
                    u=z.eval(a)-eps;v=z.eval(b-1)-eps
                    for vl,vr,div in [(u+37653,v+37653,220),
                                      (u-a+14489,v-b+1+14489,116)]:
                        if max(vl,vr)<div*max(225,z.f):continue
                        if vl*m<=(k*a+d)*div and vr*m<=(k*(b-1)+d)*div:continue
                        # Parallelism and floor ties can be checked directly.
                        step=0 if a+1==b else (vr-vl)//(b-1-a)
                        for r in range(a,b):
                            comp=(vl+step*(r-a))//div
                            assert comp<max(225,z.f) or comp<=(k*r+d)//m
        assert start is None
    print('Long-threshold lower witnesses',tests,'and all affine exclusions')

def thresholds(t):
    with (HERE/'data/early.csv').open(encoding='ascii') as h:
        rows=list(csv.DictReader(h))
    for row in rows:
        r=int(row['r']);q=int(row['from_budget'])
        eps=int(row['criterion']=='value')
        assert q==t.threshold(r,not eps)
        assert t.residual(q-1,r)[0]>=A(q-1,r)+eps
        assert t.residual(q,r)[0]<A(q,r)+eps
    verify_long(t)
    assert t.threshold(55980)==2984 and t.threshold(55981)==3824
    assert all(t.query(B,55981)['case']=='unique X' for B in range(2984,3823))
    assert t.residual(2983,55981)[0]>A(2983,55981)
    assert t.query(3823,55981)['value']==484964 and A(3823,55981)==484960
    assert t.query(3824,55981)['case']=='unique X'
    print('Short thresholds',len(rows),'and the isolated reversal at B=3823')

def longformula(t):
    intervals=0
    # On every budget interval the residual champion profiles are fixed.
    # If they lose to max(X,Y) at its left budget they still lose to that
    # maximum throughout. Y itself is attainable when needed.
    for B in sorted({3823}|{f for f in t.levels if f>=3823}):
        deck=t.ids[sum(f<=B for f in t.levels)-1]
        knots=testpoints(t,deck)|{104,105,(116*B-163567)//5,(116*B-163567)//5+1,104*B-23164}
        for r in endpoints(knots):
            if r<104:continue
            h=t.residual(B,r)[0]
            x=A(B,r)
            y=6*r+149078
            assert max(x,h)==max(116*B+r-14489,y)
            assert t.query(B,r,False)['value']==t.query(B,r)['value']
            if 5*r<116*B-163567:assert x>h
            elif 5*r==116*B-163567:assert x==h
            else:assert x<h
            intervals+=1
    print('Long formula endpoint tests',intervals)

def sample(t):
    from placement import query as replay
    examples=[(0,4),(0,5),(2,6),(14,120),(197,104),(199,10**19),
              (224,5),(225,1000),(280,10),(281,10),(298,8),(300,8),
              (3814,10),(3822,55981),(3823,55981),(3824,55981),
              (10**20,100),(10**20,10**21),(10**20,10**25)]
    B=3827
    r=(116*B-163567)//5
    assert 5*r==116*B-163567
    examples.extend([(B,r-1),(B,r),(B,r+1)])
    n=0
    for B,r in examples:
        u=t.query(B,r)
        for v in [u]+[u[z] for z in ('example_tie','also_X') if z in u]:
            z=replay(int(v['mask'],16),v['x'],v['y'],lengths=[r])
            assert (v['value'],v['N5'])==(z['N'+str(r)],z['N5']) and v['N5']<=B
            n+=1
    print('Direct witnesses including very large queries',n)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable Python assertions')
    t=Table()
    profiles(t)
    thresholds(t)
    longformula(t)
    prove(t)
    sample(t)
    print('PASS all compact budget checks')

