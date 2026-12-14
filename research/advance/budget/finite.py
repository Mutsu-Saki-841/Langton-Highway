"""All additional high-cost collisions restricted to finite fibres.

The positive-ray ranks and their two intrinsic ties are proved in the
inverse and all-length notes. This program compares every remaining pair.
Take b>=3795 with no ordinary ray. Use --decode B R N to recover candidates,
--also R N for additional measurements, or --threshold R [R ...] for the
least b beyond which the chosen measurements are injective on finite fibres.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
import json
from pathlib import Path
import direct
from high import FLOOR,equal_lengths
from inverse import HERE,check,rows,read_data,profiles,CUTOFF,CounterObserver
from onsets import emit,csvtext


@dataclass(frozen=True,order=True)
class Point:
    key:tuple
    e:int
    values:tuple
    lengths:tuple

    def value(self,r):
        return (self.values[r-6] if r<104 else
                self.e-sum(max(0,L-r+1) for L in self.lengths))

    def item(self):
        return self.values,self.lengths


def isolated(data,source,counts,write):
    target='finite-profiles.csv.gz'
    available={}
    for z in rows(data/'high.csv'):
        b=int(z['N5'])
        if int(z['ordinary_delay']) or (not source and counts[b][1]):continue
        key=tuple(int(z[k]) for k in ('mask','x','y'))
        available[key]=tuple(int(z[k]) for k in ('E','N5','N6','N7','N8','N9','N10'))
    table=[('mask','x','y','E',*(f'N{r}' for r in range(5,105)),'matches_104_plus')]
    fixed=defaultdict(list)
    for row in rows(source or data/target):
        key=tuple(int(row[k]) for k in ('mask','x','y'))
        e,b=int(row['E']),int(row['N5'])
        ns=tuple(int(row[f'N{r}']) for r in range(6,105))
        L=tuple(map(int,row['matches_104_plus'].split()))
        check(available.pop(key)==(e,b,*ns[:5]),'point and short values')
        check(tuple(sorted(ns))==ns and all(u>=104 for u in L)
              and ns[-1]==e-sum(j-103 for j in L),'finite profile')
        if counts[b][1]:continue
        fixed[b].append(Point(key,e,ns,L))
        table.append((*key,e,b,*ns,' '.join(map(str,L))))
    check(not available and len(table)==2967,'all high finite isolated profiles')
    check(all(len(fixed.get(b,()))==q[0] for b,q in counts.items() if b>=FLOOR and not q[1]),
          'finite high profile totals')
    emit(data,target,csvtext(table),write)
    return fixed


def positive_point(b,z,t,base,gains):
    p=base[z.key]
    vals=tuple(p.at(z,t,r,gains) for r in range(6,105))
    L=tuple(sorted([*(a+104*z.k*t for a in p.growing),*p.fixed]))
    point=Point(z.identity(t),z.onset(t),vals,L)
    check(point.value(104)==vals[-1],'positive level profile')
    return point


def all_pairs(fixed,positive,base,gains):
    output=[]
    comparisons=0
    repeated=[]
    for b,pp in sorted(fixed.items()):
        pool=list(pp)
        for z in positive:
            if z.k!=10:continue
            t=z.level(b)
            if t is not None:pool.append(positive_point(b,z,t,base,gains))
        check(len(pool)<=len(pp)+1,'two long points')
        if len(pool)>1:repeated.append(b)
        for x,y in combinations(sorted(pool),2):
            comparisons+=1
            ranges=equal_lengths(x.item(),y.item(),y.e-x.e)
            if not ranges:continue
            for a,h in ranges:
                check(x.value(a)==y.value(a) and (a==6 or x.value(a-1)!=y.value(a-1)),
                      'first tie')
                if h is None:check(x.e==y.e,'equal limit')
                else:
                    check(h>=a and x.value(h)==y.value(h) and x.value(h+1)!=y.value(h+1),
                          'last tie')
            output.append((b,x,y,ranges))
    return output,comparisons,repeated


def coverage(intervals):
    if any(q is None for p,q in intervals):return None
    return sum(q-p+1 for p,q in intervals)


def report(data,collisions,comparisons,repeated,counts,write):
    table=[('pair','N5','mask_a','x_a','y_a','E_a','mask_b','x_b','y_b','E_b',
            'first_r','last_r_inclusive','first_shared_Nr')]
    latest={}
    infinite=[]
    for i,(b,x,y,ls) in enumerate(collisions):
        for a,h in ls:
            table.append((i,b,*x.key,x.e,*y.key,y.e,a,h,x.value(a)))
        n=coverage(ls)
        if n is None:infinite.append(b)
        for j in range(1,(n or 0)+1):latest[j]=max(b,latest.get(j,FLOOR))
    check(max(infinite)>=FLOOR,'lower bound from tied streams')
    rules=[(k,max(b,max(infinite))+1) for k,b in sorted(latest.items())]
    rules.append((1+max(latest,default=0),max(infinite)+1))
    steps=[]
    for k,t in rules:
        if not steps or t!=steps[-1][1]:steps.append((k,t))
    small={r:sharp([r],counts,collisions) for r in range(6,20)}
    first=min(r for r,t in small.items() if t==FLOOR+1)
    check(first==14 and steps==[(1,5711),(2,5090),(4,4018),(408,3943),(754,3796)],
          'finite thresholds')
    info=dict(first_cost_tested=FLOOR,isolated_placements=2966,
              multiple_lower_points_at=len(repeated),last_multiple_lower_points=max(repeated),
              compared_pairs=comparisons,colliding_pairs=len(collisions),
              colliding_costs=len({b for b,x,y,q in collisions}),
              pairs_tied_at_infinitely_many_lengths=len(infinite),
              last_infinite_tie_cost=max(infinite),
              first_single_length_for_full_threshold=first,single_window_thresholds=small,
              intrinsic_ties_excluded_from_list_length_comparison=True,
              minimum_number_of_lengths_threshold_changes=steps)
    emit(data,'finite-pairs.csv',csvtext(table),write)
    emit(data,'finite-summary.json',json.dumps(info,sort_keys=True,indent=2)+'\n',write)
    print('PASS.',comparisons,'additional finite-fibre pairs,',len(collisions),'with ties.')
    print('Excluding the two short-ray ties, threshold by minimum list length:',steps)


def direct_checks(collisions):
    # Reconstruct every colliding point with the independent direct set
    # trajectory and a reverse phase scan.
    obs=CounterObserver(direct.simulate(0,0,0,9977)[1])
    cases=set()
    for b,x,y,ls in collisions:
        for z in (x,y):cases.add((b,z))
    for b,z in sorted(cases):
        pre,tile=direct.simulate(*z.key,z.e)
        ns,L=obs.measure(pre+tile,z.e)
        check((ns[0],ns[1:],L)==(b,z.values,z.lengths),('direct finite profile',z.key))
    print('PASS. Reconstructed',len(cases),'colliding points directly.')


def sharp(required,counts,collisions):
    wanted=set(required)
    check(wanted and min(wanted)>=6,'lengths at least 6')
    bound=max(b for b,x,y,ranges in collisions
              if all(any(r>=a and (q is None or r<=q) for a,q in ranges) for r in wanted))
    if len(wanted)==1:
        r,=wanted
        if r==11:return None
        b,rem=divmod(r+47114,104)
        if not rem and b>=FLOOR and not counts.get(b,(0,0,0))[1]:bound=max(b,bound)
    return bound+1


def run(args):
    data=args.data
    counts,single,ordinary,positive,gains=read_data(data)
    selected=sorted(positive+[z for b,g in single.items() if b>=CUTOFF for z in g])
    base=profiles(data,selected,gains,False,False)
    fixed=isolated(data,args.raw,counts,args.write)
    pairs,n,multiple=all_pairs(fixed,positive,base,gains)
    report(data,pairs,n,multiple,counts,args.write)
    if args.replay:direct_checks(pairs)
    if args.threshold:
        print('Chosen-length threshold on finite fibres:',sharp(args.threshold,counts,pairs))
    if args.decode:
        b,r,n=args.decode
        tests=[(r,n),*args.also]
        check(b>=FLOOR and not counts.get(b,(0,0,0))[1],'need finite cost b>=3795')
        check(min(r for r,v in tests)>=6,'window length')
        points=list(fixed.get(b,()))
        for z in positive:
            t=z.level(b)
            if t is not None:points.append(positive_point(b,z,t,base,gains))
        answers=[z for z in points if all(z.value(r)==v for r,v in tests)]
        print(len(answers),'matching placements')
        for z in sorted(answers):
            m,x,y=z.key
            print(f'0x{m:04X} ({x},{y}) E={z.e}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--raw',type=Path,help='raw high_profiles.cpp CSV')
    p.add_argument('--write',action='store_true')
    p.add_argument('--replay',action='store_true')
    p.add_argument('--threshold',type=int,nargs='+',metavar='R')
    p.add_argument('--decode',type=int,nargs=3,metavar=('B','R','N'))
    p.add_argument('--also',type=int,nargs=2,action='append',default=[],metavar=('R','N'))
    a=p.parse_args()
    if a.write and not a.raw:p.error('regeneration needs --raw')
    if a.also and not a.decode:p.error('--also requires --decode')
    run(a)
