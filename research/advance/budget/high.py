"""Determine what is recovered by the whole read word and by (N5,Nr,E).

The input high.csv is a list of isolated placements and ordinary roots.
Run high.cpp in check mode for the direct trajectory and membership audit.
Equality of its bin counts to the full two-pass histogram is the coverage
argument. Positive levels are supplied separately by the strip formulas.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import gcd
from pathlib import Path
import json
import direct
from inverse import check,rows,read_data,HERE,CounterObserver
from onsets import emit,csvtext

FLOOR=3795
TIED=((0x4504,-63,-37),(0x8A09,-64,-37),(0x8A18,-64,-37),(0x8A19,-64,-37))


@dataclass(frozen=True,order=True)
class Pose:
    key:tuple
    b:int
    e:int
    scores:tuple
    d:int

    def at(self,e):
        if not self.d:return self if e==self.e else None
        n,q=divmod(e-self.e,self.d)
        if n<0 or q:return None
        m,x,y=self.key
        return Pose((m,x-2*n,y-2*n),self.b,e,self.scores,0)


def load(data,source,counts,positive,gains):
    ledger=defaultdict(list)
    raw={}
    last=(0,0,0)
    for row in rows(source):
        z=tuple(map(int,row.values()))
        check(len(z)==11 and z[:3]>last,'high inventory order')
        last=z[:3]
        m,x,y,e,b,*rest=z
        check(0<m<65536 and m&15 and m&0x1111 and b>=FLOOR and
              0<=rest[-1]<=624 and rest[-1]%104==0 and
              list(z[4:10])==sorted(z[4:10]) and z[9]<=e,'high inventory fields')
        pt=Pose(last,b,e,tuple(rest[:5]),rest[-1])
        ledger[b].append(pt)
        raw[last]=pt
    check(set(ledger)=={b for b,h in counts.items() if b>=FLOOR and sum(h[:2])},'high support')
    for b,group in ledger.items():
        o=sum(bool(z.d) for z in group)
        check((len(group)-o,o)==counts[b][:2],('high frequencies',b))
    for row in rows(data/'representatives.csv.gz'):
        b=int(row['N5'])
        if b<FLOOR or int(row['d5']):continue
        key=tuple(int(row[k]) for k in ('mask','x','y'))
        obs=Pose(key,b,int(row['E']),tuple(int(row[f'N{r}']) for r in range(6,11)),
                 int(row['delay']))
        check(raw[key]==obs,'retained high row')
    check(sum(not z.d for z in raw.values())==6415 and sum(bool(z.d) for z in raw.values())==139,
          'high row totals')
    for b in range(FLOOR,8631):
        ledger[b].extend(moving(b,positive,gains))
        check(len({p.key for p in ledger[b]})==len(ledger[b]),'high duplicates')
    return ledger


def moving(b,positive,gains):
    for z in positive:
        t=z.level(b)
        if t is None:continue
        scores=tuple(v+t*gains[r][int(z.k==10)] for r,v in enumerate(z.small,6))
        yield Pose(z.identity(t),b,z.onset(t),scores,0)


def equal_onsets(ledger):
    collisions=[]
    same=Counter()
    by_short={r:[] for r in range(6,11)}
    for b,ls in sorted(ledger.items()):
        for x,y in combinations(sorted(ls),2):
            if x.d and y.d:
                check((x.e-y.e)%gcd(x.d,y.d)!=0,('ordinary intersection',b))
                continue
            e=x.e if not x.d else y.e
            u,v=x.at(e),y.at(e)
            if not u or not v:continue
            check(u.key!=v.key,'coincident placements')
            pair=tuple(sorted((u,v)))
            collisions.append(pair)
            same[b]+=1
            for r in range(6,11):
                if u.scores[r-6]==v.scores[r-6]:by_short[r].append(pair)
    check(max(same)==6622,'largest equal onset')
    check(all(len(by_short[r])>=6 for r in by_short),'short witnesses')
    co={tuple(sorted((x.key,y.key))) for x,y in by_short[6] if x.b==FLOOR}
    check(co==set(combinations(TIED,2)),'four invisible variants')
    return collisions,by_short


def check_tie():
    direct.W=direct.simulate(0,0,0,9977)[1]
    direct.four_tied()


def raw_summary(pairs,by_short):
    out=[('N5','E','mask_a','x_a','y_a','mask_b','x_b','y_b',
          *(f'N{r}_a' for r in range(6,11)),*(f'N{r}_b' for r in range(6,11)))]
    for x,y in pairs:out.append((x.b,x.e,*x.key,*y.key,*x.scores,*y.scores))
    info=dict(range_from=FLOOR,points=6415,ordinary_rays=139,
              equal_onset_pairs=len(pairs),equal_onset_costs=len({a.b for a,b in pairs}),
              triple_threshold={r:max(x.b for x,y in v)+1 for r,v in by_short.items()},
              four_identical_words=TIED,common_onset=139812)
    return out,info


def profiles(data,pairs,replay,write):
    cases=sorted({z for pair in pairs for z in pair})
    filename='equal-profiles.csv.gz'
    table=[('mask','x','y','N5','E',*(f'N{r}' for r in range(6,105)),'matches_104_plus')]
    values={}
    if replay or write:
        observer=CounterObserver(direct.simulate(0,0,0,9977)[1])
        for z in cases:
            prefix,tile=direct.simulate(*z.key,z.e)
            ns,lengths=observer.measure(prefix+tile,z.e)
            check(ns[0]==z.b,('equal-onset replay',z))
            values[z]=ns[1:],lengths
    else:
        known={z.key:z for z in cases}
        for row in rows(data/filename):
            z=known.pop(tuple(int(row[k]) for k in ('mask','x','y')))
            check((z.b,z.e)==(int(row['N5']),int(row['E'])),'equal-onset profile')
            values[z]=(tuple(int(row[f'N{r}']) for r in range(6,105)),
                       tuple(map(int,row['matches_104_plus'].split())))
        check(not known,'missing equal-onset profiles')
    for z in cases:
        ns,lengths=values[z]
        check(ns[:5]==z.scores and ns[-1]==z.e-sum(j-103 for j in lengths)
              and list(ns)==sorted(ns) and all(j>=104 for j in lengths),'profile constraints')
        table.append((*z.key,z.b,z.e,*ns,' '.join(map(str,lengths))))
    emit(data,filename,csvtext(table),write)
    return values


def equal_lengths(a,b,onset_difference=0):
    # The starts before 104 are handled separately. Thereafter the
    # difference of two profiles is affine between consecutive knots.
    ranges=[]
    def put(left,right):
        if ranges and ranges[-1][1]+1==left:
            ranges[-1]=(ranges[-1][0],right)
        else:ranges.append((left,right))
    for r in range(6,104):
        if a[0][r-6]==b[0][r-6]:put(r,r)
    steps=Counter(a[1]);steps.subtract(b[1])
    knots=sorted({104,*(k+1 for k in steps)})
    def delta(r):
        # This difference is N_r(b) - N_r(a), with onset_difference=E_b-E_a.
        return onset_difference+sum(max(0,L-r+1)*n for L,n in steps.items())
    for i,j in zip(knots,knots[1:]):
        d=delta(i)
        slope=delta(i+1)-d
        check(d+(j-i)*slope==delta(j),'piecewise linear difference')
        if slope:
            h,t=divmod(-d,slope)
            if not t and 0<=h<j-i:put(i+h,i+h)
        elif not d:put(i,j-1)
    if not onset_difference:put(knots[-1],None)
    return ranges


def threshold(data,pairs,values,info,write,request):
    intervals=[]
    points=set()
    out=[('pair','N5','E','first_r','last_r_inclusive')]
    for idx,(x,y) in enumerate(pairs):
        ranges=equal_lengths(values[x],values[y])
        intervals.append((x.b,ranges))
        for a,b in ranges:
            out.append((idx,x.b,x.e,a,b))
            points.add(a)
            if b is not None:points.add(b+1)
    def sharp(required):
        return 1+max(cost for cost,group in intervals if
                    all(any(lo<=r and (hi is None or r<=hi) for lo,hi in group)
                        for r in required))
    laws=[('first_r','sharp_triple_threshold')]
    for r in sorted(points):
        t=sharp([r])
        if t!=laws[-1][-1]:laws.append((r,t))
    check(laws[1][0]==6 and laws[-1][1]==6623,'threshold endpoints')
    for r,v in info['triple_threshold'].items():check(sharp([r])==v,'short law agreement')
    emit(data,'equal-lengths.csv',csvtext(out),write)
    emit(data,'triple-laws.csv',csvtext(laws),write)
    info['triple_laws_first_r_threshold']=laws[1:]
    print('Sharp (N5,Nr,E) threshold changes:',laws[1:])
    if request:
        check(min(request)>=6,'extra lengths must be at least 6')
        print('Sharp threshold with all listed lengths and E:',sharp(request))


def solve(data,source,write,args):
    counts,single,ordinary,positive,gains=read_data(data)
    ledger=load(data,source,counts,positive,gains)
    pairs,by_short=equal_onsets(ledger)
    table,info=raw_summary(pairs,by_short)
    print('PASS. Equal-onset pairs and short triple thresholds:',len(pairs),info['triple_threshold'])
    print('Equal-onset costs:',sorted({u.b for u,v in pairs}))
    if args.replay or write:check_tie()
    values=profiles(data,pairs,args.replay,write)
    threshold(data,pairs,values,info,write,args.threshold)
    emit(data,'high.csv',source.read_text(encoding='ascii'),write)
    emit(data,'equal-onsets.csv',csvtext(table),write)
    emit(data,'high-summary.json',json.dumps(info,sort_keys=True,indent=2)+'\n',write)
    if args.decode:
        b,r,n,e=args.decode
        check(b>=FLOOR and 6<=r<=10,'need b>=3795 and 6<=r<=10')
        group=ledger[b] if b<=8630 else moving(b,positive,gains)
        solutions=[z.key for p in group if p.scores[r-6]==n and (z:=p.at(e)) is not None]
        print(len(solutions),'matching placements')
        for m,x,y in sorted(solutions):print(f'0x{m:04X} ({x},{y})')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--raw',type=Path,help='high.cpp scan CSV, e.g. tmp/advance-budget/high.csv')
    p.add_argument('--write',action='store_true')
    p.add_argument('--replay',action='store_true')
    p.add_argument('--decode',type=int,nargs=4,metavar=('B','R','N','E'))
    p.add_argument('--threshold',type=int,nargs='+',metavar='R')
    a=p.parse_args()
    if a.write and not a.raw:p.error('regeneration needs --raw')
    solve(a.data,a.raw or a.data/'high.csv',a.write,a)
