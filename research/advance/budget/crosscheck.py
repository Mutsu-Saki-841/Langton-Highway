"""Optional comparison against the separate all-window surface calculation.

The default reads advance/global/data and advance/budget/data. Pass
--raw tmp/advance-root to check available large replay units instead.
No file is written and no solver implementation is imported.
"""
from __future__ import annotations
from collections import defaultdict
from bisect import bisect_right
from pathlib import Path
import argparse
import csv
import gzip

HERE=Path(__file__).resolve().parent


def require(test,label):
    if not test:raise ValueError(label)


def lines(p):
    op=gzip.open if p.suffix=='.gz' else open
    with op(p,'rt',encoding='ascii',newline='') as f:
        yield from csv.reader(f)


def records(p):
    it=lines(p)
    keys=next(it)
    for row in it:
        yield dict(zip(keys,row,strict=True))


def prefer(old,entry):
    if old is None:return entry
    return min(old,entry,key=lambda t:(-t[0],*t[1:]))


def low_profiles(surface,budget):
    # This check covers all r>=6 at every budget B<199. The same raw
    # finite profiles were used on both sides, with separate reductions.
    # Short values and terminal onsets have additional independent replays.
    def parse(e,k):
        pairs=tuple(zip(k[::2],k[1::2],strict=True))
        require(all(L>=20 and m>0 for L,m in pairs),'low profile knots')
        return e,pairs
    def value(c,r):
        return c[0]-sum((L-r+1)*m for L,m in c[1] if L>=r)
    short={(int(z['N5']),int(z['r'])):int(z['value'])
           for z in records(budget/'small-bounds.csv.gz')}
    compact=defaultdict(list)
    horizon=20
    for z in records(budget/'small-profiles.csv.gz'):
        b=int(z['N5'])
        c=parse(int(z['E']),list(map(int,z['length_multiplicity_pairs'].split())))
        compact[b].append(c)
        horizon=max(horizon,max((L+1 for L,m in c[1]),default=20))
    witnessed={}
    for z in records(surface/'short.csv'):
        b,r=int(z['f']),int(z['r'])
        if b<199:witnessed[b,r]=int(z['value'])
    bank={}
    for row in lines(surface/'profiles.csv'):
        uid,b,m,x,y,n,e,p,*knots=map(int,row)
        if b>=199:continue
        require(n==p==0,'unexpected long-profile slope')
        c=parse(e,knots)
        horizon=max(horizon,max((L+1 for L,u in c[1]),default=20))
        bank[uid]=(b,c)
    updates={}
    for row in lines(surface/'index.csv'):
        b,*v=map(int,row)
        if b>=199:continue
        starts,ids=v[::2],v[1::2]
        require(len(starts)==len(ids) and starts[0]==20 and starts==sorted(set(starts))
                and all(bank[u][0]<=b for u in ids),'low profile index')
        horizon=max(horizon,starts[-1])
        updates[b]=starts,ids
    prefix=[-1]*(horizon+1)
    best={}
    for b in range(199):
        if b in updates:starts,ids=updates[b]
        for r in range(6,20):
            if (b,r) in witnessed:best[r]=witnessed[b,r]
            prefix[r]=max(prefix[r],short[b,r])
            require(best[r]==prefix[r],('low short value',r,b))
        for r in range(20,horizon+1):
            prefix[r]=max(prefix[r],max(value(c,r) for c in compact[b]))
            who=ids[bisect_right(starts,r)-1]
            require(prefix[r]==value(bank[who][1],r),('low complete value',r,b))
    print('PASS. All 199 low budgets, lengths 6 through',horizon,
          'and all constant tails agree.')


def published(surface,budget):
    # The terminal owner at lengths tending to infinity has slope zero
    # below cost 199 and its intercept equals the onset. Ties can be
    # resolved in any order so we test membership in the entire tie set.
    expected=defaultdict(set)
    for row in records(budget/'onset-frontier.csv'):
        expected[int(row['B'])].add(tuple(int(row[k]) for k in ('H','N5','mask','x','y')))
    versions={}
    for row in lines(surface/'index.csv'):
        b,*breaks=map(int,row)
        require(len(breaks)%2==0 and b not in versions,'profile index')
        versions[b]=breaks[-1]
    profiles={}
    for row in lines(surface/'profiles.csv'):
        idx,b,m,x,y,t,a,p=map(int,row[:8])
        profiles[idx]=(a,b,m,x,y,t,p)
    owner=None
    for b in range(199):
        owner=versions.get(b,owner)
        e,n,m,x,y,t,p=profiles[owner]
        require(t==p==0 and (e,n,m,x,y) in expected[b],('onset optimum',b))
    require(len(expected)==199,'onset coverage')
    print('PASS. All 199 finite onset maxima and selected witnesses match.')
    # The independent surface removes all positive growth and the 60
    # early X_B points. Put back the best positive family explicitly.
    expected=defaultdict(set)
    for row in records(budget/'winners.csv'):
        expected[int(row['r']),int(row['B'])].add((int(row['maximum']),int(row['mask'],16),
                                                   int(row['x']),int(row['y'])))
    records_by_r=defaultdict(dict)
    for z in records(surface/'short.csv'):
        b,r,v,m,x,y,t=map(int,(z[k] for k in ('f','r','value','mask','x','y','n')))
        if 6<=r<=10:
            require(b not in records_by_r[r],'duplicate short improvement')
            records_by_r[r][b]=(v,m,x,y,t)
    n=0
    for law in records(budget/'laws.csv'):
        r,v,C,T=map(int,(law[k] for k in ('r','slope','intercept','unique_from')))
        sub=records_by_r[r]
        best=None
        for b in range(T+1):
            best=sub.get(b,best)
            require(best is not None,'empty surface')
            contenders=[best]
            if b>=225:contenders.append((v*b+C,0x453A,425-2*b,454-2*b,0))
            score=max(w[0] for w in contenders)
            options=expected.pop((r,b))
            for z in contenders:
                if z[0]==score:
                    require(z[-1]==0 and z[:-1] in options,('budget witness',r,b,z))
            n+=1
        require(all(z[0]<v*b+C for b,z in sub.items() if b>=T),('tail',r))
    require(n==1437 and not expected,'short coverage')
    print('PASS. Every one of the 1,437 finite budget rows agrees, including selected identities.')
    low_profiles(surface,budget)


def raw_units(surface,budget,scratch):
    peaks={}
    n=checks=early=alternate=0
    # The 2,939 unpumped far prefixes reside in another unit in the
    # first replay. None can occur in the b<285 alternate tables.
    prefix=[]
    with (scratch/'r4x4.csv').open('rb') as f:
        for s in f:
            if s.startswith(b'H,'):prefix.append(tuple(map(int,s[2:].split(b','))))
    require(min(b for b,q in prefix)==1074 and sum(q for b,q in prefix)==2939,'prefix support')
    for j in range(16):
        src=surface/f'{j}.csv'
        obs=scratch/'review'/f'n{j:02}.csv'
        if not src.exists() or not obs.exists():continue
        e=defaultdict(set)
        alt={}
        for k,*v in lines(obs):
            if k=='E' and int(v[0])<199:e[int(v[0])].add(tuple(map(int,v[1:])))
            if k=='Y':
                b,r,w,q,m,x,y=map(int,v)
                require(q>0 and (b,r) not in alt,'unique alternative')
                alt[b,r]=(w,m,x,y,0)
        h={}
        cap=defaultdict(lambda:[None]*5)
        for k,*v in lines(scratch/f'n{j:02}.csv'):
            if k=='H':
                b,q=map(int,v)
                h[b]=q
            elif k=='F':
                m,x,y,on,b,*scores=map(int,v)
                for i,a in enumerate(scores):
                    cap[b][i]=prefer(cap[b][i],(a,m,x,y,0))
        require(set(h)==set(cap),'primary support')
        curve={}
        for k,*v in lines(src):
            if k=='C' and int(v[0])<199:
                b,m,x,y,t,a,p=map(int,v[:7])
                require(t==p==0,'early nonpoint profile')
                curve[b]=max(a,curve.get(b,-1))
            if k=='S' and int(v[0])<285:
                b,*scores=map(int,v)
                for i in range(5):
                    require(alt.pop((b,i+6))==tuple(scores[5*i:5*i+5]), ('alternate',j,b,i+6))
                    alternate+=1
            if k!='F':continue
            b,q,on,m,x,y,t,*z=map(int,v)
            require(q==h.pop(b) and t==0, ('frequency',j,b))
            require([tuple(z[i:i+5]) for i in range(0,25,5)]==cap[b], ('maxima',j,b))
            peaks[b]=prefer(peaks.get(b),(on,m,x,y))
            if b<199:
                require((on,m,x,y) in e[b],('unit onset',j,b))
                early+=1
            checks+=1
        require(not h and not alt and set(curve)==set(e) and
                all(curve[b]==next(iter(points))[0] for b,points in e.items()),('curves',j))
        n+=1
    require(n>0,'no mutually available units')
    print('PASS.',n,'near units,',checks,'exact-cost bins,',early,
          'low-cost onset checks and',alternate,'alternate caps.')
    if n!=16 or not (budget/'onset-exact.csv.gz').exists():
        print('Partial input. The all-unit onset comparison is pending.')
        return
    # The archived ray unit omits 27 positive roots, restored here.
    for k,*v in lines(surface/'rays.csv'):
        if k!='F':continue
        b,q,on,m,x,y,t=map(int,v[:7])
        require(t==0,'ray base')
        peaks[b]=prefer(peaks.get(b),(on,m,x,y))
    for row in records(budget/'representatives.csv.gz'):
        if int(row['d5']):
            b=int(row['N5'])
            z=tuple(int(row[k]) for k in ('E','mask','x','y'))
            peaks[b]=prefer(peaks.get(b),z)
    for row in records(budget/'onset-exact.csv.gz'):
        if not row['base_E']:continue
        b=int(row['N5'])
        z=tuple(int(row[k]) for k in ('base_E','base_mask','base_x','base_y'))
        require(z==peaks.pop(b),('all-unit onset',b))
    require(not peaks,'onset support')
    print('PASS. All finite-representative onset maxima and canonical identities agree.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--budget',type=Path,default=HERE/'data')
    p.add_argument('--surface',type=Path,default=HERE.parent/'global'/'data')
    p.add_argument('--raw',type=Path)
    p.add_argument('--scratch',type=Path,default=Path('tmp/advance-budget'))
    a=p.parse_args()
    if a.raw is not None:raw_units(a.raw,a.budget,a.scratch)
    else:published(a.surface,a.budget)
