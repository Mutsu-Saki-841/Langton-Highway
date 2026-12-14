"""All scalar failures of recovery up to a singleton or one complete half-ray.
At b>=5110 in the union there is at most one ordinary root per cost.
Keep the two positive pair ties symbolic and list the remaining progressions.
"""
from arbitrary import *
from collections import defaultdict
from dataclasses import replace
from math import gcd
from itertools import accumulate
from costs import savecsv
INF=10**14

def fold(b):
    group=list(eligible(b,False))
    rays=[q for q in group if q[0].ordinary]
    still=[q for q in group if not q[0].ordinary]
    if not rays:return still,None
    (z,i,c),=rays
    assert i==0
    fixed=Counter(dict(zip(c.terms[::2],c.terms[1::2])))
    while True:
        prev=[q for q in still if q[0].placed(q[1])[:3]==(c.m,c.x+2,c.y+2)]
        if not prev:break
        (w,j,a),=prev
        assert not w.step
        ideal=fixed+Counter(t-105 for t in c.mobile)
        observed=Counter(dict(zip(a.terms[::2],a.terms[1::2])))
        if not (a.base==c.score(None,-1) and ideal==observed):break
        still.remove(prev[0])
        c=replace(c,x=c.x+2,y=c.y+2,rho=c.rho-2,mobile=tuple(t-104 for t in c.mobile))
        assert min(c.mobile)>=21
    # At most one further predecessor can be attached to a plateau.
    for z,j,_ in still:
        m,x,y,e=z.placed(j)
        assert not (m==c.m and x>=c.x+4 and x-c.x==y-c.y and (x-c.x)%2==0)
    return still,c

def profile(q):
    z,n,c=q
    if isinstance(c,Growth):
        a=c.e+n*c.delay
        t=[x+1+104*c.k*n for x in c.mobile]
        t.extend(x+1 for x in c.fixed)
        return a,Counter(t)
    assert not c.p
    return c.base,Counter(dict(zip((v+1 for v in c.terms[::2]),c.terms[1::2])))

def lines(a,terms,p=0):
    # Each row gives (start, intercept, slope) for N_r at every r>=104.
    t=sorted((u,n) for u,n in terms.items() if u>104)
    s=p+sum(n for u,n in t)
    k=a-sum(n*u for u,n in t)
    yield 104,k,s
    for u,n in t:
        k+=n*u;s-=n
        yield u,k,s
    assert k==a and s==p

def delta(A,B):
    i=j=0
    while True:
        l=max(A[i][0],B[j][0])
        a=A[i+1][0] if i+1<len(A) else INF
        b=B[j+1][0] if j+1<len(B) else INF
        r=min(a,b)
        yield l,r-1,A[i][1]-B[j][1],A[i][2]-B[j][2]
        if r==INF:break
        if r==a:i+=1
        if r==b:j+=1

def fixed_zeros(l,h,a,s):
    if not s:
        if not a and l<=h:yield l,h,1
    else:
        v,m=divmod(-a,s)
        if not m and l<=v<=h:yield v,v,1

def restrict(l,h,a,s):
    # Impose a+s*r >= 0.
    if not s:return (l,h) if a>=0 else (1,0)
    if s>0:return max(l,-(a//s)),h
    return l,min(h,a//(-s))

def overlap(c,L,predecessor):
    base=list(lines(c.base,Counter(dict(zip((v+1 for v in c.terms[::2]),c.terms[1::2]))),c.p))
    v=c.mobile
    for l,h,a,s in delta(base,L):
        # Q minus the stationary score is a+s*r. First test its zeros.
        if predecessor:
            yield from fixed_zeros(max(l,v[0]+1),h,a,s)
        else:yield from fixed_zeros(l,h,a,s)
        # A positive deficit uses j unsaturated terms with
        # sum j*(r-104*n)-P. Thus a+s*r+P=j*(r-104*n).
        for j,P in enumerate(accumulate(v),1):
            u,w=restrict(l,h,a+P-j*(v[j-1]+1),s)
            if j<c.p:u,w=restrict(u,w,j*v[j]-a-P,-s)
            u,w=restrict(u,w,-a-P,j-s)
            if w<u:continue
            d=gcd(j-s,104*j)
            if (a+P)%d:continue
            step=104*j//d
            off=((a+P)//d)*pow((j-s)//d,-1,step)%step
            start=u+(off-u)%step
            end=w-(w-off)%step
            if start<=end:yield start,end,step

def positive_ties():
    short=[g for g in positive() if g.k==1]
    long=[g for g in positive() if g.k==10]
    # At length 104 each short score already exceeds every long onset.
    assert min(g.score(104,5110-g.raw[0]) for g in short)*63>max(
          g.e*63+(5110-g.raw[0])*g.delay for g in long)
    assert min(63*g.inc[99] for g in short)>max(g.delay for g in long)
    # With u=r-104b the short profiles share two slopes.
    tails=[]
    for g in short:
        x=g.raw[0];a=g.e-220*x
        assert len(g.mobile)==1 and not g.fixed
        j=g.mobile[0]+1-104*x
        assert 104*5110+j>104
        tails.append((j,a-j,a,g.m))
    ties=[]
    for (j,k,a,m),(u,v,e,z) in combinations(sorted(tails),2):
        assert k!=v and a!=e
        if j<=a-v<=u:ties.append((a-v,{m,z}))
    assert ties==[(-47114,{0x1176,0xeffc})]
    for r in range(6,104):
        intercepts=[c.score(r,5110-c.raw[0]) for c in short]
        assert len(set(intercepts))==17-(r==11)
        for g in long:
            n=(5110-g.raw[0]+62)//63
            b=g.raw[0]+63*n
            assert min(c.score(r,b-c.raw[0]) for c in short)>g.score(r,n)
            assert min(c.inc[r-5]*63 for c in short)>g.inc[r-5]

def shorter(group,c,r):
    # For r>=20 every ordinary point is at its plateau in this test.
    if c:assert c.mobile[0]>=104
    seen=set()
    for z,n,g in group:
        t=g.score(r,n)
        if t in seen:return True
        seen.add(t)
        if c and c.score(r,0)==t:
            if z.placed(n)[:3]!=(c.m,c.x+2,c.y+2):return True
    return False


def events(b):
    group,c=fold(b)
    seq=[(q,list(lines(*profile(q)))) for q in group]
    for r in range(20,104):
        if shorter(group,c,r):yield r,r,1,0
    for (q,A),(w,B) in combinations(seq,2):
        if q[0].step and w[0].step:continue
        for l,h,a,s in delta(A,B):
            for L,H,d in fixed_zeros(l,h,a,s):yield L,H,d,1
    if c:
        for (w,n,g),A in seq:
            pred=w.placed(n)[:3]==(c.m,c.x+2,c.y+2)
            for L,H,d in overlap(c,A,pred):yield L,H,d,2

def fail_at(b,r):
    # Independent inversion for all relevant scalar scores at one length.
    pool=[count(z,g,n,r) for z,n,g in eligible(b,False) if not z.ordinary]
    if len(set(pool))==len(pool) and not any(z.ordinary for z,n,g in eligible(b,False)):return False
    return any(len(solve(b,r,k))>1 for k in set(pool))

def certify(write):
    if not __debug__:raise RuntimeError('enable assertions')
    positive_ties()
    ev=[]
    scores=Counter();maxes=Counter()
    for b in sorted(directory()[0].fixed):
        if b<5110:continue
        vals=sorted(set(events(b)))
        for x,y,d,k in vals:
            if y>=INF-1000000:
                assert b in (5297,6622) and d==1 and y==INF-1,(b,x,y,d,k)
                y=0
            scores[k]+=1
            maxes[k]=max(y,maxes[k])
            ev.append((b,x,y,d,k))
    print('other',len(ev),scores,maxes,'from',min(x for b,x,y,d,k in ev),flush=True)
    savecsv('failures.csv',['b','r_min','r_max','step','kind'],ev,write)
    bad=set(range(104*5110-47114,937172,104))|{11}
    for b,l,h,d,k in ev:
        end=min(h,937171) if h else 937171
        bad.update(range(l,end+1,d))
    good=set(range(6,937172))-bad
    assert len(good)==779548 and max(good)==937171
    print('PASS analytic reduction. First misses',sorted(bad)[:18],'good',len(good))
    return ev
def last(r,ev=None):
    if r<6:raise ValueError('require r>=6')
    if r==11:return None
    if ev is None:
        with (DATA/'failures.csv').open('r',newline='') as h:
            rd=csv.reader(h);next(rd);ev=[tuple(map(int,z)) for z in rd]
    b,m=divmod(r+47114,104)
    worst=max(5109,b if m==0 else 0)
    for q,l,h,d,k in ev:
        if r>=l and (not h or r<=h) and (r-l)%d==0:worst=max(worst,q)
    return worst+1

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1].isdecimal():
        print(json.dumps({int(r):last(int(r)) for r in sys.argv[1:]}))
    else:certify('--write' in sys.argv)
