"""Separate low-cost audit starting from all onset maximizers.

The main computation intersects complete short-window winner sets first.
This checker instead starts with the exact onset maxima and performs a
pointwise comparison at every length up to joint saturation. It uses the
direct path simulator and reverse phase observer of the inverse checks.
"""
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
import argparse
import direct
from inverse import HERE,rows,check,CounterObserver


def key(z):
    return tuple(int(z[i]) for i in ('mask','x','y'))


def from_end(v):
    return {(i+6) for i,k in enumerate(v) if k}


def compare(data):
    candidates=defaultdict(set)
    for z in rows(data/'onset-bins.csv.gz'):
        b=int(z['N5'])
        if b<=198:candidates[b].add((key(z),int(z['E'])))
    check(sum(map(len,candidates.values()))==207,'low onset candidate population')
    short={}
    for z in rows(data/'small-bounds.csv.gz'):
        short[int(z['N5']),int(z['r'])]=int(z['value'])
    curves=defaultdict(list)
    bound=104
    for z in rows(data/'small-profiles.csv.gz'):
        q=list(map(int,z['length_multiplicity_pairs'].split()))
        L=tuple(a for a,n in zip(q[::2],q[1::2],strict=True) for _ in range(n))
        curves[int(z['N5'])].append((int(z['E']),L))
        bound=max(bound,max(L,default=0)+1)
    W=direct.simulate(0,0,0,9977)[1]
    observer=CounterObserver(W)
    actual={}
    for b,group in candidates.items():
        for identity,e in group:
            prefix,tile=direct.simulate(*identity,e)
            ns,L=observer.measure(prefix+tile,e)
            check(ns[0]==b,'direct onset cost')
            actual[identity]=(ns[1:],L,e)
            bound=max(bound,max(L,default=0)+1)
    for identity,(ns,L,e) in actual.items():
        tail=tuple(e-sum(max(0,m-r+1) for m in L) for r in range(105,bound+1))
        actual[identity]=ns+tail
        check(actual[identity][-1]==e,'observed saturation')
    declared=defaultdict(set)
    for z in rows(data/'all-winners.csv'):
        declared[z['constraint'],int(z['budget'])].add(key(z))
    carry=()
    at=set()
    high=-1
    losses=[]
    successful=defaultdict(list)
    for b in range(199):
        exact=list(short[b,r] for r in range(6,20))
        exact.extend(max(e-sum(max(0,a-r+1) for a in L) for e,L in curves[b])
                     for r in range(20,bound+1))
        carry=tuple(map(max,zip(carry or exact,exact,strict=True)))
        for identity,e in candidates[b]:
            if e>high:high,at=e,set()
            if e==high:at.add(identity)
        check(carry[-1]==high,'prefix endpoint')
        for name,group,target in [('exact',{k for k,v in candidates[b]},exact),('at_most',at,carry)]:
            remaining=set()
            rejections=[]
            for ident in sorted(group):
                diff=[m-n for n,m in zip(actual[ident],target,strict=True)]
                check(min(diff)>=0 and diff[-1]==0,'low envelope')
                if any(diff):rejections.append((b,ident,frozenset(from_end(diff))))
                else:remaining.add(ident)
            check(remaining==declared[name,b],('common maximizers',name,b))
            if remaining:successful[name].append(b)
            if name=='exact':losses.extend((*row,bool(remaining)) for row in rejections)
    # Inclusion minima computed by an all-pairs comparison, independently
    # of the order used by the hitting-set solver.
    for criterion in ('full_set','existence'):
        relevant={(b,k):s for b,k,s,ok in losses if criterion=='full_set' or not ok}
        antichain={s for s in relevant.values() if not any(t<s for t in relevant.values())}
        cert=[]
        for z in rows(data/'test-basis.csv'):
            if z['criterion']!=criterion:continue
            s=set()
            for v in z['loss_intervals'].split():
                a,*rest=map(int,v.split('-'))
                s.update(range(a,(rest[0] if rest else a)+1))
            check(s==relevant[int(z['N5']),key(z)],'minimal witness')
            cert.append(frozenset(s))
        check(set(cert)==antichain and len(set(cert))==len(cert),'minimal loss family')
    print('PASS. Independent onset-first audit of',len(actual),'trajectories through length',bound)
    for name,values in successful.items():print(name,values)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    compare(p.parse_args().data)
