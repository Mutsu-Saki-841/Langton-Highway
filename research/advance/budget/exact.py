"""Exact-cost optima M_r^{=}(b) and the penalty for enforcing N5=b."""
from __future__ import annotations
import argparse
import csv
from collections import defaultdict
import json
from pathlib import Path
from frontier import HERE,read,expected,only_target,require
from onsets import emit,csvtext


def decode(row):
    return (int(row['mask'],16), int(row['x']), int(row['y']))


def solve(data):
    rows=read(data)
    fixed=defaultdict(list)
    growth=[]
    for z in rows:
        if z.kind() in 'OPI':
            fixed[z.b].append(z)
        else:
            growth.append(z)
    target,=[z for z in growth if z.mask==0x453A]
    end=max(fixed)+1
    require(end==8631,'last finite cost')
    by_budget=defaultdict(list)
    with (data/'winners.csv').open(encoding='ascii',newline='') as f:
        for row in csv.DictReader(f):
            by_budget[int(row['r']),int(row['B'])].append(decode(row))
    laws=json.loads((data/'thresholds.json').read_text(encoding='ascii'))
    exact=[('r','b','M_exact','type','mask','x','y','E','N5','N6','N7','N8','N9','N10','delay')]
    comparisons=[('r','B','M_exact','M','penalty','min_cost_at_M','max_cost_at_M',
                  'exact_winners','at_most_winners')]
    results={}
    common={}
    for r in range(6,11):
        law=laws[str(r)]
        T=law['first_permanent_unique']
        v=law['slope']
        C=law['constant']
        require(target.score(r)-target.b*v==C and target.inc[0]==1 and target.inc[r-5]==v,
                'winning ray')
        # Beyond the last fixed cost every other feasible level loses
        # even at exact cost. This criterion also handles a sparse long ray.
        for z in growth:
            if z!=target:
                require(z.score(r)-v*z.b<C and z.inc[r-5]<=v*z.inc[0],
                        'positive dominance')
        best=-1
        co=[]
        pen=[]
        last_value=last_winner=-1
        exact_w=[]
        for b in range(end+1):
            q=list(fixed.get(b,()))
            for z in growth:
                t,rem=divmod(b-z.b,z.inc[0])
                if not rem and t>=0:q.append(z.shifted(t))
            require(q,'empty exact cost')
            top=max(z.score(r) for z in q)
            win=sorted(z for z in q if z.score(r)==top)
            require(all(z.kind() not in 'IO' for z in win),'infinite exact optimum')
            if top!=v*b+C:last_value=b
            if not only_target(b,win):last_winner=b
            if top>best:
                best=top
                co=win.copy()
            elif top==best:
                co+=win
            for name,cut,group in (('exact',299,win),('at_most',300,co)):
                if b<=cut:
                    ids=set(group)
                    common[name,b]=common.get((name,b),ids)&ids
            if b<=T:
                require([z[:3] for z in sorted(co)]==by_budget.pop((r,b)), 'at-most winners')
                pen.append((r,b,top,best,best-top,min(z.b for z in co),
                            max(z.b for z in co),len(win),len(co)))
                exact_w.append(win)
            if b>=T:
                require(only_target(b,co) and best==v*b+C, 'later at-most budget')
        t=1+last_value
        require(last_winner==last_value and 1<=t<=T and pen[t-1][2]>v*(t-1)+C,
                'sharp exact tail')
        for b in range(t+1):
            for z in exact_w[b]:
                exact.append((r,b,z.score(r),z.kind(),f'0x{z.mask:04X}',z.x,z.y,
                              z.e,*z.base,z.delay))
        comparisons.extend(pen)
        gap=max(q[4] for q in pen)
        unused=max(q[1]-q[5] for q in pen)
        results[r]=dict(exact_from=t,at_most_from=T,
            previous_cost=t-1,previous_exact=pen[t-1][2],previous_line=v*(t-1)+C,
            previous_winners=[z.description() for z in exact_w[t-1]],
            positive_penalty_costs=sum(q[4]>0 for q in pen),largest_penalty=gap,
            largest_penalty_at=[q[1] for q in pen if q[4]==gap],
            most_unused_budget=unused,most_unused_budget_at=[q[1] for q in pen if q[1]-q[5]==unused])
        print('PASS. r',r,'exact/at-most thresholds',t,T,'largest penalty',gap,'unused budget',unused)
    require(not by_budget,'unconsumed at-most winners')
    joint=max(z['exact_from'] for z in results.values())
    require(joint==299,'joint exact-cost threshold')
    sets=[]
    for r,z in results.items():
        if z['exact_from']==joint:
            sets.append({(int(a['mask'],16),*a['anchor']) for a in z['previous_winners']})
        else:
            sets.append({expected(joint-1)})
    require(not set.intersection(*sets),'joint sharpness')
    shared=[('constraint','budget','type','mask','x','y','E','N5','N6','N7','N8','N9','N10')]
    for name,cut,count,ties in [('at_most',300,44,[103]),('exact',299,54,[26,103])]:
        occupied=[b for b in range(cut) if common[name,b]]
        require(len(occupied)==count and [b for b in occupied if len(common[name,b])>1]==ties,
                'common winner list')
        require(only_target(cut,list(common[name,cut])),'common winner endpoint')
        for b in [*occupied,cut]:
            for z in sorted(common[name,b]):
                shared.append((name,b,z.kind(),f'0x{z.mask:04X}',z.x,z.y,z.e,*z.base))
    return exact,comparisons,results,shared


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    exact,comparisons,results,shared=solve(a.data)
    emit(a.data,'exact-winners.csv',csvtext(exact),a.write)
    emit(a.data,'exact-comparison.csv',csvtext(comparisons),a.write)
    emit(a.data,'common-winners.csv',csvtext(shared),a.write)
    emit(a.data,'exact-laws.json',json.dumps(results,sort_keys=True,indent=2)+'\n',a.write)
