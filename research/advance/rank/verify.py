"""Verify the positive certificates, the order computation and the catalogues.
This audit does not replace the C++ searches or the independent seam exclusion.
"""
from collections import Counter
from functools import cache
import argparse
import gzip
from law import HERE,gaps,seams,cost,price,base,order,family,changes,hops,bridge
from gaps import W,phase,starts
M0={5:3,6:5,7:5,8:5}
M1={5:4,6:6,7:14,8:16}
SINGLES={5:36,6:32,7:47098,8:21619}

def catalogue(k):
    if k==8:
        path=HERE.parent/'eight-general'/'catalogue.txt.gz'
    else:
        path=HERE/'data'/f'z{k}.txt.gz'
    with gzip.open(path,'rt',encoding='ascii') as source:
        for line in source:
            if line.startswith('CLOSED'):
                return
            if k==8:
                m,t,e,p,w=line.split()
                if w=='-':w=''
                assert int(e)==len(w)
            else:
                m,t,q=line.split()
                w,p=q.split(':')
            yield w,int(p),int(m),int(t)

def tail(w,p,T):
    e=len(w)
    assert not e or w[-1]!=W[(p-1)%104]
    assert T>=e+728 and (T-e+p)%104==0
    full=w+phase(p,T-e)
    assert full.endswith(W*7)
    a=1j
    u=0j
    first=0
    board={}
    history=[]
    for c in full:
        old=board.get(u)
        if old is None:
            first+=c=='1'
        else:
            assert old!=c
        board[u]=c
        history.append(u)
        a*=1j if c=='1' else -1j
        u+=a
    # In coordinates of the final pose, the earlier path is below -20.
    f=a+1j*a
    assert all((v-u).real*f.real+(v-u).imag*f.imag< -20 for v in history[:-728])
    return first

def count(w,p,k):
    legal=starts(k)
    y=w+phase(p,k)
    return sum(y[i:i+k] not in legal for i in range(len(w)))

def tally_full(k):
    N=0
    rows={}
    with gzip.open(HERE/'data'/f'f{k}.txt.gz','rt',encoding='ascii') as f:
        for line in f:
            if line.startswith('CLOSED'):
                assert N==int(line.split()[-1])
                summary=line.strip()
                break
            a,b,c,e,r=line.split()
            w,p=r.split(':')
            a,b,c,e,p=map(int,(a,b,c,e,p))
            assert (a,b) not in rows and e==len(w)
            assert b<price(k,max(1,a),1)
            assert count(w,p,k)==b
            # A few extra copies give spatial room for noncanonical phases.
            T=e+(-p)%104+728
            while True:
                try:
                    seen=tail(w,p,T)
                    break
                except AssertionError:
                    if T>e+10000:
                        raise
                    T+=104
            assert seen==a
            N+=c
            rows[a,b]=c,e
    print(summary,'maximizing examples',len(rows))
    return rows

def classify(k,deep=False):
    D={(w,p):(m,t) for w,p,m,t in catalogue(k)}
    assert len(D)==sum(1 for _ in catalogue(k))
    R={};catalogue_count=Counter()
    for (w,p),(m,t) in D.items():
        assert M0[k]<=m<=M1[k]
        if deep:
            assert count(w,p,k)==0
            assert tail(w,p,t)==m
        R[m]=max(R.get(m,0),len(w))
        catalogue_count[m]+=1
    raw=catalogue_count.copy()
    desc=[]
    remainders=set()
    n9max=0
    for (w,p),(m,t) in list(D.items()):
        if m>M0[k]:
            continue
        front=w+phase(p,(-p)%104)
        a,s,q,e,extra=bridge(M1[k]-m,k)
        assert len(extra)==M1[k]-m and len(front)+728==t
        rp=(q+e-a-len(s))%104
        new=front+(W[:a]+s+W[q:])[:e]
        e0=len(new)
        assert e0%104 not in remainders
        remainders.add(e0%104)
        value=count(new,rp,9)
        for delay in range(7):
            pattern=front+W*delay+(W[:a]+s+W[q:])[:e]
            assert D.pop((pattern,rp))[0]==M1[k]
            assert count(pattern,rp,9)==value
        assert count(w,p,9)+seams.charge(9,a,s,q)==value
        n9max=max(n9max,value)
        desc.append((len(w),e0,rp,value))
    assert len(D)==SINGLES[k]
    E=max(len(w) for w,p in D)
    n9max=max(n9max,max(count(w,p,9) for w,p in D))
    print('first',k,'singles',len(D),'max E on list',E,'max N9 overall',n9max)
    print('base E, affine intercept, phase, N9',sorted(desc))
    return {m:(raw[m],R[m]) for m in raw}

def bridges():
    keys={}
    for line in (HERE/'depart-check.txt').read_text('ascii').splitlines():
        if line.startswith('live'):
            _,k,m,p,y=line.split()
            k,m,p=map(int,(k,m,p))
            a,s,q,_,_=bridge(m,k)
            assert m==M1[k]-M0[k] and len(y)==624
            assert p==a and y==(s+W[q:]+W*7)[:624]
            keys[k]=1
    assert sorted(keys)==list(range(5,9))
    print('four unique first departures agree with the permanent seams')

def small():
    assert base(0,5)[0]==199 and len(base(11,13)[1])==11
    witnessed=set()
    for m in range(1,11):
        table=changes(m)
        assert table[-1][0]<=104
        last=None
        for i,(k,n,sites) in enumerate(table):
            assert i==0 or k>table[i-1][0]
            assert n==0 or i==0 or n>=table[i-1][1]
            assert len(sites)<=m
            if sites!=last:
                w,p=gaps.trace(sites,limit=20000)
                last=sites
                witnessed.add(sites)
            stop=table[i+1][0] if i+1<len(table) else k+1
            for r in range(k,stop):
                assert count(w,p,r)==n==base(m,r)[0]
        assert len(w)==n
    assert gaps.trace(base(11,21)[1],limit=1000)==('',4)
    print(len(witnessed),'distinct tabulated initial boards, all plateaux attained')
    print('min E',*[changes(m)[-1][1] for m in range(1,11)])
    print('mass 0 through 11')
    for k in range(5,10):
        print('k',k,'minima',*[base(m,k)[0] for m in range(12)])
        print('k',k,'thresholds (m>=1)',*[price(k,m,1) for m in range(1,23)])

def compare():
    n=0
    for k in [1,5,6,7,8,9,10,11,12,13,14,21,38,39,40,100,10**30+7]:
        bound=118
        values=[base(m,k)[0] for m in range(bound+1)]
        for j in range(23):
            for m,y in enumerate(values):
                assert price(k,m,j)==y
                n+=1
            values=[None if m<=j else min(values[m-t]+cost(k,t)
                       for t in range(1,min(11,m-j)+1)) for m in range(bound+1)]
        for m in [0,1,9,19,37,147,10**28+1]:
            for B in [0,4,100,50000,10**56]:
                j=order(k,m,B)
                assert j==-1 or price(k,m,j)<=B
                assert j==m or price(k,m,j+1)>B
    print(n,'order thresholds verified by direct convolution')

def samples():
    count0=0
    for k in [1,5,6,7,8,9,10,12,13,14,21,39,150,999]:
        for m in range(1,23):
            n=(k*m+2)%11
            d=family(k,m,n)
            w,p=gaps.trace(d['seed'],limit=100000)
            assert (len(w),p)==(d['entry'],d['entry_phase'])
            F=gaps.lift(d['seed'],[],w,p)
            assert F.count(k)==price(k,m,1)==d['N_k']
            count0+=1
    f=family(10**80,22,10**120)
    assert f['mass']==22 and f['N_k']==10**80-8
    print(count0,'critical families replayed, plus large integer formula')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    user=argparse.ArgumentParser(description=__doc__)
    user.add_argument('--full',action='store_true',help='also replay every short-window summary')
    args=user.parse_args()
    small()
    bridges()
    compare()
    samples()
    for k in range(5,9):
        R=classify(k,args.full)
        if args.full:
            rows=tally_full(k)
            assert all(rows[m,0]==R[m] for m in R if m<M1[k])
            # The second enumeration also includes the first mass at
            # zero cost, stored separately by the seven-period census.
            rows[M1[k],0]=R[M1[k]]
            extra={}
            audit=(HERE/'data'/f'g{k}.txt').read_text(encoding='ascii').splitlines()
            assert audit[-1].startswith(f'CLOSED k {k} top mass {M1[k]} ')
            for line in audit[:-1]:
                mass,cost,num,onset=map(int,line.split())
                assert (mass,cost) not in extra
                extra[mass,cost]=(num,onset)
            assert extra==rows
            print('recount',k,len(extra),'classes agree, including',M1[k],R[M1[k]])
    print('PASS')
