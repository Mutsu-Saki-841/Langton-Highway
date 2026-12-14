"""Transfer the budget surface and sharp comparison constants to the union."""
from __future__ import annotations
from menu import *
from collections import defaultdict,Counter
from itertools import groupby
from bisect import bisect_right
import shutil
sys.path.insert(0,str(HERE.parent/'global'))
import build,thresholds,support
from query import Table,A,COEF
from envelope import Profile,union,value
from costs import saving,savecsv

def collect(out):
    old=Table()
    bins=defaultdict(list)
    for c in old.items:bins[c.f].append(c)
    obs=defaultdict(list)
    for r in old.short:
        for f,t,k in old.short[r]:obs[f,r].append((t,k))
    ex=[]
    pmin=defaultdict(list)
    for k,v in rows(DATA/'extra_ceiling.csv.gz'):
        if k=='S':
            f,r,t,m,x,y=v
            if r>5:obs[f,r].append((t,(m,x,y,0)))
        else:
            f,m,x,y,a,p,*ms=v
            c=Profile(f,(m,x,y,-int(p>0)),a,p,tuple(ms[p:]))
            bins[f].append(c);ex.append(c)
            pmin[p].append((f,max(abs(x),abs(y)),a+sum(ms[:p]),a,m,x,y))
    reduced=[];best=Counter()
    for (f,r),pool in sorted(obs.items()):
        t,k=max(pool)
        if t>best[r]:
            reduced.append((f,r,t,*k));best[r]=t
    out.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(HERE.parent/'global/data/low.csv',out/'low.csv')
    build.save(out/'short.csv',[('f','r','value','mask','x','y','n'),*reduced])
    stats=dict(short_records=len(reduced),extra_curves=len(ex))
    build.reduce(bins,stats,out)
    print('PASS reduced',stats,flush=True)
    t=Table(out)
    d=[];long=[];diff={}
    for crit in ('unique','value'):
        d.extend(thresholds.short(t,crit,r) for r in range(6,104))
        long.extend(thresholds.compute(t,crit))
    for crit in ('unique','value'):
        oldlines=list(thresholds.compute(old,crit))
        newlines=[z for z in long if z[0]==crit]
        delta=[]
        for lines in (oldlines,newlines):
            delta.append([1+(k*r+d)//m for _,lo,hi,k,d,m,*_ in lines if hi
                          for r in range(lo,hi+1)])
        assert len(delta[0])==len(delta[1])==55981-104
        change=[(r,v-u) for r,(u,v) in enumerate(zip(*delta),104) if v>u]
        p=[(r,next(z[2] for z in d if z[0]==crit and z[1]==r)-old.threshold(r,crit=='unique'))
           for r in range(6,104)]
        assert all(a>=0 for r,a in p)
        diff[crit]=[(r,a) for r,a in p if a]+change
        print(crit,'changes',len(diff[crit]),diff[crit][:5],diff[crit][-4:],flush=True)
    build.save(out/'early.csv',[('criterion','r','from_budget','X_previous','obstruction','f','mask','x','y','n'),*d])
    build.save(out/'long.csv',[('criterion','r_lo','r_hi','slope','constant','denominator','profile_id','f','mask','x','y','n'),*long])
    phases=thresholds.phases(t)
    build.save(out/'eventual.csv',[('B_from','valid_at','profile_id','p','a','f','mask','x','y','n'),*phases])
    stats['first_cost']=[min(f[0] for f in phases if f[3]==p) for p in range(1,7)]
    stats['ceiling_changes']={k:len(v) for k,v in diff.items()}
    stats['long_ranges']=dict(Counter(z[0] for z in long))
    print('first',stats['first_cost'],'last ranges',stats['long_ranges'])
    return old,t,stats
def supports(old,t,stats):
    # Transfer all support-plane claims using the old proof and exact union menu.
    slopes=[max((c.a-116*c.f,c.f) for c in t.items if c.p==p) for p in range(7)]
    print('intercepts',slopes)
    changes={}
    missed=[]
    for r in range(6,105):
        b=support.rate(r)
        w=max((x-b*f,f,k) for f,x,k in support.residual(t,r))
        if w[0]!=support.closed(old,r)[0]:
            changes[r]=w
        if r<=99:
            m=max(x-116*f for f,x,k in support.residual(t,r))
            base=max(old.query(f,r)['value']-116*f for f in range(4))
            if m>base:missed.append((r,m,base))
    low=[(r,b,t.query(b,r)['value']) for r in range(6,101) for b in range(4)
         if t.query(b,r)['value']>old.query(b,r)['value']]
    print('fixed-slope changes',len(changes),list(changes.items())[:8])
    print('support',missed[:5],'toward low',low[:5],flush=True)
    verts=support.vertices(1)
    for (r,b,v) in low:assert not support.strict_winner((b,r,v),verts)
    assert not missed
    for f in range(3):
        assert t.query(f,100)['value']==t.query(f,10**7)['value']
    stats['low_improvements']=len(low);stats['lines']=slopes
    stats['intercept_changes']=dict(changes)
def lift(t,B):
    # All integer lengths >=104, with the growing champion inserted.
    col=t.ids[bisect_right(t.levels,B)-1]
    seq=[]
    for i,(r,uid) in enumerate(col):
        s=col[i+1][0] if i+1<len(col) else None
        pieces=t.items[uid].lines(uid)
        j=bisect_right(pieces,(r+1,))-1
        seq.append((r,*pieces[j][1:]))
        for line in pieces[j+1:]:
            if s is not None and line[0]>=s:break
            seq.append(line)
    if B>=225:seq=union(seq,[(20,116*B-14489,1,-1),(104*B-23164,220*B-37653,0,-1)])
    return seq
def change(old,t,stats,out):
    # Compute exactly which (budget,length) pairs increase.
    rows=[];hist=Counter();inf=[];tall=[];late=[]
    for B in range(3823):
        pieces=[]
        def put(l,h,v,d):
            if pieces and pieces[-1][1] is not None and pieces[-1][1]+1==l and pieces[-1][2:]==(v,d):
                pieces[-1]=(pieces[-1][0],h,v,d)
            else:pieces.append((l,h,v,d))
        for r in range(6,104):
            a=t.query(B,r)['value']-old.query(B,r)['value']
            assert a>=0
            if a:put(r,r,a,0)
        X=lift(old,B);Y=lift(t,B)
        rr=sorted({104}|{z[0] for env in (X,Y) for z in env if z[0]>104})
        for l,h in zip(rr,rr[1:]+[None]):
            def diff(r):return value(Y,r)[0]-value(X,r)[0]
            v=diff(l)
            assert v>=0
            d=diff(l+1)-v if h is None or h>l+1 else 0
            a=v-d*l
            if h is None:assert d>=0
            else:assert a+d*(h-1)==diff(h-1)>=0
            if not v and not d:continue
            left=l+int(v==0)
            right=h-1-int(a+d*(h-1)==0) if h is not None else None
            if right is None or left<=right:put(left,right,a,d)
        if not pieces:continue
        hist[B]=len(pieces)
        for l,h,a,d in pieces:
            rows.append((B,l,'' if h is None else h,a,d))
            if h is None:
                (inf if d else late).append((B,a,d,l))
            if not d or h is not None:
                r=l if d<=0 else h
                tall.append((a+d*r,B,r))
    print('difference',len(hist),min(hist),max(hist),len(rows),'infinite gains',inf[:5],len(inf))
    print('constant increased',len(late),late[:4],late[-2:],'largest bounded',max(tall))
    print('last',rows[-3:],flush=True)
    build.save(out/'difference.csv',[('B','r_min','r_max','a','d'),*rows])
    stats['difference']=dict(budgets=len(hist),last=max(hist),intervals=len(rows),divergent=inf,
                            positive_constant=len(late),largest_bounded_piece=max(tall))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    out=Path(sys.argv[1]) if len(sys.argv)>1 else DATA/'surface'
    a,b,c=collect(out)
    change(a,b,c,out)
    supports(a,b,c)
    (out/'stats.json').write_text(json.dumps(c,indent=2)+'\n',encoding='utf-8')
    print('PASS')
