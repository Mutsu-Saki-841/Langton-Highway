"""Exact eventual-value and uniqueness thresholds as a function of the length.

The long table is a list of disjoint integer ranges. Its formula is
one plus floor((slope*r+constant)/divisor). The final range is infinite.
"""
from collections import Counter,defaultdict
import argparse,csv,heapq,itertools,json
from pathlib import Path
from query import Table,COEF,X,A,cap,show,HERE
from envelope import START
from build import save
CUT=55981

def short(t,criterion,r):
    eps=int(criterion=='value')
    records=t.short[r] if r<20 else ((c.f,c.eval(r),c.key) for c in t.items)
    finalists=[]
    for f,v,k in records:
        h=cap(v-eps,r)
        if h>=max(225,f):finalists.append((h,v,-f,k))
    h,v,nf,k=max(finalists)
    assert h+1==t.threshold(r,not eps) and v>=A(h,r)+eps
    m,x,y,n=k
    return criterion,r,h+1,A(h,r),v,-nf,m,x,y,n

def ranges(t,criterion):
    """Intersect each affine obstruction with its own feasible budget interval."""
    eps=int(criterion=='value')
    for uid,c in enumerate(t.items):
        lines=c.lines(uid)
        for j,(u,a,p,_) in enumerate(lines):
            low=max(u,104)
            high=min(CUT-1,lines[j+1][0]-1 if j+1<len(lines) else CUT-1)
            if low>high:continue
            for k,d,m in [(p,a+37653-eps,220),(p-1,a+14489-eps,116)]:
                # Budget h=floor((k*r+d)/m) is a valid obstruction
                # precisely when k*r+d >= m*max(c.f,225).
                need=m*max(225,c.f)-d
                l=low;h=high
                if k>0:l=max(l,-((-need)//k))
                elif k<0:h=min(h,need//k)
                elif need>0:continue
                if l<=h:yield l,h,k,d,m,uid

def compute(t,criterion):
    """On each day of the integer sweep, take just one maximum per slope."""
    events=defaultdict(list)
    for l,h,k,d,m,j in ranges(t,criterion):events[l].append((k,m,-d,j,h))
    heaps=defaultdict(list)
    seq=[]
    for r in range(104,CUT):
        for k,m,a,j,h in events.get(r,()):heapq.heappush(heaps[k,m],(a,j,h))
        scores=[]
        for (k,m),q in heaps.items():
            while q and q[0][-1]<r:heapq.heappop(q)
            if q:
                a,j,h=q[0]
                # 6380 is the least common multiple of 116 and 220.
                scores.append(((k*r-a)*(6380//m),-j,k,-a,m))
        score,negidx,k,d,m=max(scores)
        f=t.items[-negidx].f
        bound=score//6380+1
        assert bound>max(224,f) and bound<=3823
        assert (k*r+d)//m+1==bound
        seq.append(((k,d,m,-negidx),bound))
    # Group only identical formulas with the same explicit obstruction.
    r=104
    for (k,d,m,uid),z in itertools.groupby(seq,lambda a:a[0]):
        block=list(z)
        h=r+len(block)-1
        c=t.items[uid]
        for a in {r,h,(r+h)//2}:
            assert t.threshold(a,criterion=='unique')==1+(k*a+d)//m
            v=c.eval(a)
            b=(k*a+d)//m
            assert b>=c.f and v>=A(b,a)+int(criterion=='value')
        yield criterion,r,h,k,d,m,uid,c.f,*c.key
        r=h+1
    assert r==CUT
    yield criterion,CUT,'',5,163567-int(criterion=='value'),116,'',3823,0x597f,-140,-123,-1

def phases(t):
    """Eventual residual line for every budget, including small ones.

    L is a sufficient starting length. Adjacent records with the same
    last winning curve are compressed. Finite lower-order intersections
    are resolved by index.csv.
    """
    out=[]
    for f,items in zip(t.levels,t.ids):
        r,uid=items[-1]
        c=t.items[uid]
        m=max(r,1+max(c.knots[::2],default=0))
        if out and uid==out[-1][2]:
            out[-1][1]=max(m,out[-1][1]);continue
        out.append([f,m,uid,c.p,c.a,c.f,*c.key])
    return out

def main(src,mini):
    t=Table(src,mini)
    s=[];u=[]
    for z in ('unique','value'):
        s.extend(short(t,z,r) for r in range(6,104))
        u.extend(compute(t,z))
    v=phases(t)
    if not mini:
        assert [q[2] for q in s[:5]]==[285,282,300,284,281]
        assert min(f[0] for f in v if f[3]==6)==3823
        assert [min(f[0] for f in v if f[3]==p) for p in range(1,7)]==[199,227,333,522,1419,3823]
    save(src/'early.csv',[('criterion','r','from_budget','X_previous','obstruction','f','mask','x','y','n'),*s])
    save(src/'long.csv',[('criterion','r_lo','r_hi','slope','constant','denominator','profile_id','f','mask','x','y','n'),*u])
    save(src/'eventual.csv',[('B_from','valid_at','profile_id','p','a','f','mask','x','y','n'),*v])
    print('PASS. Long ranges',dict(Counter(r[0] for r in u)),'last residual lines',len(v))
    print('largest threshold for r=6..103',max(z[2] for z in s),'r=104..55980',max((k*(r if k<0 else h)+d)//m+1 for z,r,h,k,d,m,*_ in u if h))
    for z,r,h,k,d,m,uid,f,mask,x,y,n in u:
        if z=='unique':print(r,h,k,d,m,hex(mask),x,y,n,f)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--mini',action='store_true')
    a=p.parse_args()
    if a.mini and a.data.resolve()==HERE/'data':p.error('use a separate directory')
    main(a.data,a.mini)
