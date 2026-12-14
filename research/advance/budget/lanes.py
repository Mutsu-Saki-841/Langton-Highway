"""Certify mask and anchor recovery up to an exact one-sided ray.

Rebuild the compact decoder from the two high_profiles.cpp outputs. Without
--raw, verify the finite comparisons and the tail inequalities directly
from the distributed table. The ordinary excursion theorem gives the
zero increment from insertion 9 for every length <=19.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from decode import Base,Decoder,HEADER
from inverse import HERE,read_data,rows,check
from onsets import csvtext,emit


def measurements(raw):
    observed={}
    for file in raw:
        for row in rows(file):
            key=tuple(int(row[k]) for k in ('mask','x','y'))
            check(key not in observed,'repeated profile')
            observed[key]=tuple(int(row[k]) for k in ('E','N5',*(f'N{r}' for r in range(6,20))))
    check(len(observed)==6415+1390,'direct profile count')
    return observed


def inputs(data,raw,write):
    counts,s,o,growth,gains=read_data(data)
    target='decoder.csv.gz'
    if raw:
        rawvals=measurements(raw)
    else:
        local=Decoder(data/target)
        rawvals={z.placed(t)[:3]:(z.e+t*z.delay,z.b,*z.scores)
                 for g in local.fixed.values() for z in g for t in range(10 if z.ordinary else 1)}
    bases=[]
    for w in rows(data/'high.csv'):
        m,x,y,e,b,*z=map(int,w.values())
        delay=z[-1]
        first=rawvals[m,x,y]
        check(first[:7]==(e,b,*z[:5]),'cost and onset match')
        for t in range(10 if delay else 1):
            q=rawvals.pop((m,x-2*t,y-2*t))
            check(q==(e+t*delay,*first[1:]),'short counts on the first ten levels')
        bases.append(Base(m,x,y,e,b,int(delay!=0),delay,0,first[2:],(0,)*14))
    check(not rawvals,'unclaimed high profile')
    short={a.kxy:a.scores for a in bases}
    for w in rows(data/'finite-profiles.csv.gz'):
        key=tuple(int(w[k]) for k in ('mask','x','y'))
        check(short[key]==tuple(int(w[f'N{r}']) for r in range(6,20)),'finite profiles')
    prof={tuple(int(z[k]) for k in ('mask','x','y')):z
          for z in rows(data/'inverse-bases.csv') if int(z['k'])}
    for z in growth:
        q=prof.pop(z.key)
        scores=tuple(int(q[f'N{r}']) for r in range(6,20))
        inc=tuple(gains[r][int(z.k==10)] for r in range(6,20))
        bases.append(Base(*z.key,z.e,z.b,z.k,z.delay,z.cost_step,scores,inc))
    check(not prof,'positive rows')
    emit(data,target,csvtext([HEADER,*(z.row() for z in sorted(bases))]),write)
    return Decoder(data/target)


def stationary(decoder):
    # Above 8630 only positive levels occur. All short intercepts must
    # differ, except the given pair at 11. Long levels fall below all short.
    for r in range(6,20):
        slope={z.gains[r-6] for z in decoder.growing if z.k==1}
        check(len(slope)==1,'common gain')
        v,=slope
        ranked=defaultdict(list)
        for z in decoder.growing:
            if z.k==1:ranked[z.score(r,0)-v*z.b].append(z.mask)
        ties=[sorted(g) for g in ranked.values() if len(g)>1]
        check(ties==([[0x1CE8,0x1CFB]] if r==11 else []),'tail ties')
        for z in decoder.growing:
            if z.k!=10:continue
            check(z.gains[r-6]<v*z.step and z.score(r,0)-v*z.b<min(ranked),
                  'long level below every short one')


def classify(data,decoder,write):
    last={}
    collisions={}
    summary=[('r','mask_and_lane_from','counterexample_N5','value','mask_a','x_a','y_a',
              'mask_b','x_b','y_b')]
    rays=[('N5','N18','mask','x0','y0','isolated_prefix','root_x','root_y','root_E','delay')]
    seen=set()
    for b in range(3795,8631):
        pool=list(decoder.eligible(b))
        for r in range(6,20):
            bins=defaultdict(list)
            for z,n in pool:
                bins[z.score(r,n)].append((*z.placed(n),z.ordinary,z.delay))
            for score,group in bins.items():
                if len(group)==1 and not group[0][4]:continue
                group.sort()
                m,x,y,e,ray,d=group[0]
                # An entire group is one ordinary tail with an exactly
                # contiguous prefix of earlier representatives.
                good=(ray and sum(q[4] for q in group)==1 and
                      all(q[:3]==(m,x+2*i,y+2*i) for i,q in enumerate(group)))
                if not good:
                    last[r]=b
                    options=[(*u[:3],*v[:3]) for u,v in combinations(group,2) if u[0]!=v[0]]
                    if options:collisions[r]=(b,score,*min(options))
                elif r==18:
                    start=group[-1]
                    check(group[0][:3] not in seen,'two bins for a ray')
                    seen.add(group[0][:3])
                    claim=decoder.solve(b,n18=score)
                    check(claim==[('RAY',*start[:3])],'decoder ray')
                    rays.append((b,score,m,start[1],start[2],len(group)-1,x,y,e,d))
    for r in range(6,20):
        check(last[r]==collisions[r][0],('last exception needs a different mask',r))
        first='none' if r==11 else last[r]+1
        summary.append((r,first,*collisions[r]))
    check(min(r for r in last if last[r]==3795)==18,'least additional length')
    check(len(seen)==139 and (min(z[5] for z in rays[1:]),max(z[5] for z in rays[1:]),
          sum(z[5] for z in rays[1:]))==(3,40,3063),'ordinary coverage')
    emit(data,'lane-laws.csv',csvtext(summary),write)
    emit(data,'lanes.csv',csvtext([rays[0],*sorted(rays[1:])]),write)
    print('PASS. Additional lengths 6..19, sharp thresholds:',[z[1] for z in summary[1:]])
    print('The 139 N18 rays absorb exactly 3,063 earlier points. The first suitable length is 18.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--raw',nargs=2,type=Path,metavar=('ISOLATED','ORDINARY'))
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    if a.write and not a.raw:p.error('regeneration needs both raw tables')
    decoder=inputs(a.data,a.raw,a.write)
    stationary(decoder)
    classify(a.data,decoder,a.write)
