"""Minimum fixed lists of window lengths for every exact N5 fibre.

Two tasks are separated: recovering the common maximizing set, and
deciding whether that set is nonempty. The input profiles are checked by
all_lengths.py. The sharp long-length requirement is checked by cutoff.py.
"""
from __future__ import annotations
from collections import defaultdict
from functools import cache
from itertools import combinations
from math import prod
from pathlib import Path
import argparse
import json
import sys
from all_lengths import HERE,read_csv,replay,get_data,check
from cutoff import R
from onsets import csvtext,emit


def indices(bits):
    while bits:
        t=bits&-bits
        yield t.bit_length()-1
        bits-=t


def intervals(bits):
    points=list(indices(bits))
    out=[]
    for r in points:
        if out and out[-1][1]==r-1:
            out[-1][1]=r
        else:
            out.append([r,r])
    return out


def vector(c,last):
    # Exact forward differences of the finite maximal-match formula.
    hist=dict(c.lengths)
    delta=sum(hist.values())
    score=c.value(20)
    vals=[]
    for r in range(20,last+1):
        vals.append(score)
        score+=delta
        delta-=hist.get(r,0)
    check(vals[-1]==c.e and delta==0,'saturation')
    return vals


def failures(data,best,curves,at):
    winners=defaultdict(set)
    for z in read_csv(data/'all-winners.csv'):
        if z['constraint']=='exact':
            winners[int(z['budget'])].add(tuple(int(z[k]) for k in ('mask','x','y')))
    rejected=[]
    good=[]
    for b in range(199):
        keys=at[b]
        check(keys,'onset optimizer')
        upper=curves[b]
        observed=[replay(key) for key in sorted(keys)]
        last=max([20]+[L+1 for c in [*upper,*(z[1] for z in observed)] for L,n in c.lengths])
        check(last<R,'low-cost finite support')
        tail=list(map(max,zip(*(vector(c,last) for c in upper),strict=True)))
        target=[best[b,r][0] for r in range(6,20)]+tail
        for n,c in observed:
            check(c.b==b and c.e==tail[-1],('cost and onset',b))
            actual=[n[r] for r in range(6,20)]+vector(c,last)
            check(all(q<=v for q,v in zip(actual,target,strict=True)),'profile above envelope')
            bits=sum(1<<r for r,(q,v) in enumerate(zip(actual,target),6) if q<v)
            check((bits==0)==(c.key in winners[b]), ('full optimizer mismatch',b,c.key))
            if bits:
                rejected.append((bits,b,c.key,bool(winners[b])))
            else:
                good.append((b,c.key))
    check(len(good)==sum(map(len,winners.values())),'missing simultaneous optimizer')
    return rejected,good


def compress(rejected,decision_only):
    # Every inclusion-minimal loss set is a constraint. Hitting it also
    # hits every superset, so all other rows can be dropped.
    store=[]
    for bits,b,key,true_b in sorted(rejected,key=lambda w:(w[0].bit_count(),w[1],w[2])):
        if decision_only and true_b:continue
        if any(q[0]&bits==q[0] for q in store):continue
        store.append((bits,b,key))
    for bits,b,key,true_b in rejected:
        if decision_only and true_b:continue
        check(any(q[0]&bits==q[0] for q in store),'loss reduction')
    return store


def shortest(store):
    sets=[z[0] for z in store]
    union=0
    for g in sets:union|=g
    by_r={r:sum(1<<i for i,g in enumerate(sets) if g&(1<<r)) for r in indices(union)}
    # Branch on one uncovered row. Every cover must take at least one
    # column incident to that row. Memoization is by exact uncovered set.
    @cache
    def optimum(uncovered):
        if not uncovered:return ()
        i=min(indices(uncovered),key=lambda j:sets[j].bit_count())
        choices={}
        for r in indices(sets[i]):
            left=uncovered&~by_r[r]
            choices.setdefault(left,r)
        return min((tuple(sorted((r,*optimum(left)))) for left,r in choices.items()),
                   key=lambda v:(len(v),v))
    best=optimum((1<<len(sets))-1)
    mask=sum(1<<r for r in best)
    check(all(g&mask for g in sets),'invalid cover')
    check(any(g&~sum(1<<j for j in range(6,11))==0 for g in sets),
          'need one of the small windows')
    # Seek a small explicit lower certificate: pairwise disjoint loss sets.
    def pack(start,left,taken):
        if left==0:return ()
        for i in range(start,len(sets)-left+1):
            if taken&sets[i]:continue
            q=pack(i+1,left-1,taken|sets[i])
            if q is not None:return (i,*q)
        return None
    disjoint=pack(0,len(best),0)
    if disjoint is not None:
        check(all(not sets[i]&sets[j] for i,j in combinations(disjoint,2)),'disjoint proof')
    # A second enumeration groups lengths by *which* minimal rows they hit.
    # No minimum cover uses two lengths from one group. Its short part is
    # therefore a choice of one length per selected group.
    groups=defaultdict(int)
    for r,rows in by_r.items():
        groups[rows]|=1<<r
    answers=[]
    total=0
    for size in range(1,len(best)+1):
        for classes in combinations(groups,size):
            union_rows=0
            for rows in classes:union_rows|=rows
            if union_rows!=(1<<len(sets))-1:continue
            check(size==len(best),'smaller cover in independent enumeration')
            total+=prod(groups[rows].bit_count() for rows in classes)
            answers.append([intervals(groups[rows]) for rows in classes])
    check(total and best==min(tuple(p[0][0] for p in choice) for choice in answers),
          'minimum-cover enumeration mismatch')
    return dict(test_lengths=(*best,R), size=len(best)+1,
                forced_finite_lengths=sorted(g.bit_length()-1 for g in sets if g.bit_count()==1),
                minimal_constraints=len(store), disjoint_rows=disjoint,
                short_minimum_lists=total, short_choice_patterns=answers,
                search_states=optimum.cache_info().currsize)


def run(data,write):
    best,curves=get_data(data,None,False)
    at=defaultdict(set)
    for z in read_csv(data/'onset-bins.csv.gz'):
        b=int(z['N5'])
        if b<199:
            check(z['group']=='E','nonpoint')
            at[b].add(tuple(int(z[k]) for k in ('mask','x','y')))
    rejected,good=failures(data,best,curves,at)
    summary=dict(low_onset_maximizers=len(rejected)+len(good),
                 low_common_maximizers=len(good),rejected=len(rejected))
    table=[('criterion','row','N5','mask','x','y','loss_intervals')]
    for name,decision in [('full_set',False),('existence',True)]:
        store=compress(rejected,decision)
        info=shortest(store)
        print(name,info)
        for i,(bits,b,key) in enumerate(store):
            desc=' '.join(str(a) if a==h else f'{a}-{h}' for a,h in intervals(bits))
            table.append((name,i,b,*key,desc))
        summary[name]=info
    emit(data,'test-basis.csv',csvtext(table),write)
    emit(data,'test-basis.json',json.dumps(summary,sort_keys=True,indent=2)+'\n',write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    sys.path.insert(0,str(Path('tools').resolve()))
    run(a.data,a.write)
