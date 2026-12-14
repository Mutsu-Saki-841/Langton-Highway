"""Common maximizers of N_r for *all* r>=6, at exact or at-most cost.

This supplement combines the full budget census and the separate surface
calculation. Only the low-cost exact groups of the latter are needed.
Run from the project root. The --raw switch independently reduces all
16 surface units instead of reading the two compact low-cost tables.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
import csv
from dataclasses import dataclass
from functools import cache
import gzip
import json
from pathlib import Path
import sys
import direct
from onsets import csvtext,emit

HERE=Path(__file__).resolve().parent
STRIPS=HERE.parent/'strips'


def check(test,detail):
    if not test:raise ValueError(detail)


def read_csv(path):
    op=gzip.open if path.suffix=='.gz' else open
    with op(path,'rt',encoding='ascii',newline='') as f:
        yield from csv.DictReader(f)


def better(a,b):
    if a is None:return b
    if b is None:return a
    return min(a,b,key=lambda z:(-z[0],*z[1:]))


@dataclass(frozen=True,order=True)
class Curve:
    b:int
    key:tuple
    e:int
    lengths:tuple

    def value(self,r):
        return self.e-sum((z-r+1)*n for z,n in self.lengths if z>=r)

    def dominates(self,other):
        # self is concave and nondecreasing. It suffices to test the
        # endpoints of the affine pieces of the *other* curve.
        return (self.e>=other.e and self.value(20)>=other.value(20) and
                all(self.value(z+1)>=other.value(z+1) for z,n in other.lengths))

    def first_loss(self,other):
        if other.value(20)>self.value(20):return 20
        p=20
        for z,_ in other.lengths:
            q=z+1
            if self.value(q)<other.value(q):
                # The nonnegative set of self-other is an interval on
                # [p,q] and contains p. Find its last integer.
                while q-p>1:
                    mid=(p+q)//2
                    if self.value(mid)>=other.value(mid):p=mid
                    else:q=mid
                return q
            p=q
        return None


def compact(raw,units=range(16)):
    maxima={}
    block=defaultdict(list)
    hist=Counter()
    for j in units:
        seen=set()
        end=False
        with (raw/f'{j}.csv').open('r',encoding='ascii',newline='') as f:
            for k,*v in csv.reader(f):
                check(not end,'surface footer')
                if k=='T':end=True
                if k not in ('F','C') or int(v[0])>=199:continue
                if k=='F':
                    b,q,e,m,x,y,t,*values=map(int,v)
                    check(b not in seen and q>0 and t==0 and len(values)==70,'cost summary')
                    seen.add(b)
                    hist[b]+=q
                    for r in range(6,20):
                        a=5*(r-6)
                        value,m,x,y,t=values[a:a+5]
                        check(t==0 and m//4096==j and value>=0,'short maximum')
                        maxima[b,r]=better(maxima.get((b,r)),(value,m,x,y))
                else:
                    b,m,x,y,t,e,p,*values=map(int,v)
                    check(m//4096==j and t==p==0 and len(values)%2==0,'profile')
                    pairs=tuple(zip(values[::2],values[1::2]))
                    check(all(z>=20 and n>0 for z,n in pairs) and
                          [z for z,n in pairs]==sorted({z for z,n in pairs}),'profile knots')
                    block[b].append(Curve(b,(m,x,y),e,pairs))
        check(end,'incomplete surface unit')
    check(len(maxima)==199*14 and set(block)==set(range(199)),'low-cost coverage')
    skyline={}
    for b,ls in sorted(block.items()):
        keep=[]
        for c in sorted(ls):
            if any(w.dominates(c) for w in keep):continue
            keep=[w for w in keep if not c.dominates(w)]
            keep.append(c)
        # Test the end product directly against all incoming curves.
        check(all(any(k.dominates(c) for k in keep) for c in ls),'lost maximum')
        skyline[b]=keep
    return maxima,skyline,hist


def get_data(data,raw,write):
    expected={int(row['N5']):int(row['singletons']) for row in read_csv(data/'counts.csv.gz')
              if int(row['N5'])<199}
    summaries='small-bounds.csv.gz'
    profiles='small-profiles.csv.gz'
    if raw:
        best,curves,hist=compact(raw)
        check(dict(hist)==expected and sum(hist.values())==48515337,'surface frequencies')
        rows=[('N5','r','value','mask','x','y')]
        rows.extend((b,r,*z) for (b,r),z in sorted(best.items()))
        emit(data,summaries,csvtext(rows),write)
        rows=[('N5','mask','x','y','E','length_multiplicity_pairs')]
        for b,group in sorted(curves.items()):
            for c in group:
                rows.append((b,*c.key,c.e,' '.join(f'{z} {n}' for z,n in c.lengths)))
        emit(data,profiles,csvtext(rows),write)
    else:
        best={}
        for r in read_csv(data/summaries):
            key=int(r['N5']),int(r['r'])
            check(key not in best,'duplicate short maximum')
            best[key]=tuple(int(r[k]) for k in ('value','mask','x','y'))
        curves=defaultdict(list)
        for row in read_csv(data/profiles):
            b=int(row['N5'])
            key=tuple(int(row[k]) for k in ('mask','x','y'))
            ls=list(map(int,row['length_multiplicity_pairs'].split()))
            curves[b].append(Curve(b,key,int(row['E']),tuple(zip(ls[::2],ls[1::2],strict=True))))
    check(set(best)=={(b,r) for b in range(199) for r in range(6,20)}
          and set(curves)==set(range(199)), 'small-table support')
    for group in curves.values():
        check(len({c.key for c in group})==len(group),'duplicate low-profile placement')
        for c in group:
            check(all(L>=20 and k>0 for L,k in c.lengths) and
                  [L for L,k in c.lengths]==sorted({L for L,k in c.lengths}),
                  'invalid low-profile knots')
            check(not any(q.dominates(c) for q in group if q!=c),'redundant low-cost curve')
    cap={}
    for row in read_csv(data/'onset-bins.csv.gz'):
        b=int(row['N5'])
        if b<199:
            check(row['group']=='E','unexpected low-cost base')
            cap[b]=int(row['E'])
    check({b:max(z.e for z in g) for b,g in curves.items()}==cap,'independent onset bins')
    return best,curves


@cache
def reference():
    word=direct.simulate(0,0,0,9977)[1]
    powers=word+word
    prefix=bytearray(1<<19)
    phase={powers[i:i+20]:i for i in range(104)}
    check(len(phase)==104,'unique phase')
    for r in range(5,20):
        width=1<<(19-r)
        for i in range(104):
            code=0
            for bit in powers[i:i+r]:code=2*code+bit
            prefix[code*width:(code+1)*width]=bytes([r])*width
    return word,prefix,phase


@cache
def replay(key):
    # Full direct path. No finite-profile information is supplied.
    from placement import trace
    W,table,phase=reference()
    m,x,y=key
    seed={(x+j%4,y+j//4) for j in range(16) if m&(1<<j)}
    s,e,dx,dy,bits,_=trace(seed)
    check(bytes(bits[s:s+104])==W,'period')
    word=bytes(bits[:e+104])
    code=0
    for bit in word[:18]:code=2*code+bit
    hist=[0]*20
    lengths=Counter()
    prev=None
    span=0
    for t in range(e):
        code=(code*2+word[t+18])&524287
        hist[table[code]]+=1
        p=phase.get(word[t:t+20])
        if span and p!=(prev+1)%104:
            lengths[span+19]+=1
            span=0
        span+=p is not None
        prev=p
    if span:lengths[span+19]+=1
    counts={r:sum(hist[:r]) for r in range(5,20)}
    return counts,Curve(counts[5],key,e,tuple(sorted(lengths.items())))


def check_all(best,curves):
    for (b,r),(v,*key) in best.items():
        s,c=replay(tuple(key))
        check(c.b==b and s[r]==v,('short replay',b,r))
    for group in curves.values():
        for c in group:check(replay(c.key)[1]==c,('curve replay',c.key))
    print('PASS. Direct low-cost witness trajectories:',replay.cache_info().currsize)


def early(data,best,curves):
    # The small-window co-winner lists are independently complete. A
    # simultaneous winner must survive each of their intersections.
    candidates=[]
    removed=[]
    chances=[]
    summary={}
    def make_key(row):
        return int(row['mask'],16),int(row['x']),int(row['y'])
    for mode in ('at_most','exact'):
        exact=mode=='exact'
        tab='exact-winners.csv' if exact else 'winners.csv'
        ties=defaultdict(set)
        for row in read_csv(data/tab):
            b=int(row['b' if exact else 'B'])
            if b>=199:continue
            i=int(row['r'])
            key=make_key(row)
            ties[b,i].add(key)
            if exact:
                check(int(row['M_exact'])==best[b,i][0], 'early exact maximum')
        passed=[]
        for b in range(199):
            short=ties[b,6].copy()
            check(short,'empty low-cost bin')
            stop=0
            for length in range(7,11):
                short.intersection_update(ties[b,length])
                if not short:
                    stop=length
                    break
            budgets=(b,) if exact else range(b+1)
            survived=0
            for key in sorted(short):
                n,c=replay(key)
                check(c.b in budgets,'ineligible candidate')
                check(any(d.dominates(c) for d in curves[c.b]),'profile upper bound')
                for r in range(6,11):
                    check(n[r]==max(best[h,r][0] for h in budgets),'short candidate mismatch')
                loss=None
                for r in range(11,20):
                    other=None
                    for h in budgets:other=better(other,best[h,r])
                    check(n[r]<=other[0],('missing upper witness',b,key,r))
                    if n[r]<other[0]:
                        loss=(r,n[r],other[0],*other[1:])
                        break
                if loss is None:
                    for h in budgets:
                        for d in curves[h]:
                            r=c.first_loss(d)
                            if r is not None:
                                q=(r,c.value(r),d.value(r),*d.key)
                                if loss is None or q<loss:loss=q
                            else:
                                check(c.dominates(d),'inconsistent dominance')
                if loss is not None:
                    stop=max(stop,loss[0])
                    removed.append((mode,b,*key,*loss))
                else:
                    candidates.append((mode,b,*key,c.e,*[n[r] for r in range(5,11)]))
                    survived+=1
            if survived:
                stop=0
                passed.append(b)
            check(stop or survived, 'empty classification')
            chances.append((mode,b,survived,stop or 'never'))
        summary[mode]=passed
    return candidates,removed,chances,summary


def high(data):
    # Finite exact fibres above 198. This calculation only uses the
    # two independent budget scans and the short-ray count at length 12.
    counts={int(r['N5']):int(r['ordinary']) for r in read_csv(data/'counts.csv.gz')}
    infinite={b for b,n in counts.items() if n}
    check(len(infinite)==3158 and max(infinite)==8011 and
          min(b for b in range(199,8012) if b not in infinite)==2309,'ordinary support')
    low={}
    for r in read_csv(data/'representatives.csv.gz'):
        b=int(r['N5'])
        if b<199 or b in infinite or int(r['k']):continue
        for length in range(6,11):
            low[b,length]=max(low.get((b,length),0),int(r[f'N{length}']))
    late={}
    for r in read_csv(data/'onset-bins.csv.gz'):
        b=int(r['N5'])
        if b>=199 and b not in infinite and r['group']=='E':
            late[b]=int(r['E'])
    check(set(late)=={b for b,i in low},'high singleton bins')
    V=[r for r in read_csv(data/'inverse-bases.csv') if r['k']=='1']
    check(len(V)==17 and max(int(z['N5']) for z in V)<2309,'short starts')
    v={int(z['r']):int(z['dV']) for z in read_csv(STRIPS/'budget-coefficients.csv')}
    # Every illegal 11-word contains an illegal prefix or suffix of length
    # 10. Hence one illegal 10-window can account for at most two 11-windows.
    W=reference()[0]
    ten={(W+W)[i:i+10] for i in range(104)}
    eleven={(W+W)[i:i+11] for i in range(104)}
    check({a+bytes([i]) for a in ten for i in range(2) if a[1:]+bytes([i]) in ten}==eleven,
          'eleven dictionary')
    bounds={}
    for r in range(6,13):
        c=min(int(z[f'N{r}'])-v[r]*int(z['N5']) for z in V)
        def upper(b):
            if r<=10:return low[b,r]
            if r==11:return 2*low[b,10]
            return late[b]
        gap,b=min((v[r]*b+c-upper(b),b) for b in late)
        check(gap>0,('short margin',r,gap,b))
        bounds[r]=dict(slope=v[r],lowest_intercept=c,minimum_margin=gap,at_cost=b)
    # At finite costs in this range all 17 V placements are present.
    # For r>=104 compare the weakest V bound to the strongest G bound.
    # Both lower-bound slopes are strictly larger than the upper one.
    first=2309
    check(63*min(220*first-164921,116*first+104-69823)>6912*first-9606024 and
          63*116>6912,'long-branch comparison')
    return bounds


def publish(data,computed,bounds,write):
    winners,defeats,changes,summary=computed
    def csvout(name,head,body):
        emit(data,name,csvtext([head.split(),*body]),write)
    csvout('all-winners.csv','constraint budget mask x y E N5 N6 N7 N8 N9 N10',winners)
    csvout('all-defeats.csv','constraint budget mask x y first_loss value higher_value other_mask other_x other_y',defeats)
    csvout('all-early.csv','constraint budget simultaneous_winners first_empty_intersection',changes)
    facts=dict(low_costs_with_common_optimizer=summary,high_cost_margins=bounds,
               first_finite_cost_above_198=2309,last_infinite_cost=8011)
    emit(data,'all-summary.json',json.dumps(facts,indent=2,sort_keys=True)+'\n',write)
    print('PASS. Common champions through arbitrary window length.')
    for k,ls in summary.items():print(k,len(ls),'successful low budgets',ls)
    print('High-cost margins:',[z['minimum_margin'] for z in bounds.values()])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--raw',type=Path,help='e.g. tmp/advance-root with all 16 surface units')
    p.add_argument('--replay',action='store_true')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    if args.write and args.raw is None:p.error('regeneration needs --raw')
    sys.path.insert(0,str(Path('tools').resolve()))
    best,curves=get_data(args.data,args.raw,args.write)
    if args.replay:check_all(best,curves)
    publish(args.data,early(args.data,best,curves),high(args.data),args.write)
