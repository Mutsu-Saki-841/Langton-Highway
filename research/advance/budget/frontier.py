"""Exact M_r(B), r=6..10, for the square domain of the paper.

No full trajectory replay is required by this module. It consumes the
per-budget co-winners in representatives.csv.gz. Use the two C++ programs
to create and independently audit those co-winners.
"""
from __future__ import annotations
import argparse
import csv
import gzip
import io
import json
from pathlib import Path
from typing import NamedTuple

HERE=Path(__file__).resolve().parent
TARGET=0x453A


def require(test,msg):
    if not test:
        raise ValueError(msg)


class Item(NamedTuple):
    mask:int
    x:int
    y:int
    e:int
    base:tuple[int,...]
    k:int
    delay:int
    inc:tuple[int,...]

    def kind(self):
        if self.mask==0: return 'I'
        if self.k==0: return 'P'
        if self.inc[0]==0:return 'O'
        return 'V' if self.k==1 else 'G'

    @property
    def b(self):
        return self.base[0]

    def score(self,r):
        return self.base[r-5]

    def shifted(self,t):
        z=2*self.k*t
        return Item(self.mask,self.x-z,self.y-z,self.e+t*self.delay,
                    tuple(u+t*a for u,a in zip(self.base,self.inc)),self.k,self.delay,self.inc)

    def description(self):
        return dict(kind=self.kind(),mask=f'0x{self.mask:04X}',anchor=[self.x,self.y],
                    E=self.e,N5_through_N10=self.base,delay=self.delay)


def blank_item():
    word=''.join(Path('counts/blank.txt').read_text(encoding='ascii').split())
    require(len(word)==10081,'blank bits')
    w=word[-104:]
    ans=[]
    for r in range(5,11):
        factors={(w+w)[j:j+r] for j in range(104)}
        ans.append(sum(word[t:t+r] not in factors for t in range(9977)))
    require(ans[0]==199 and ans[-1]==4542,'inactive')
    return Item(0,0,0,9977,tuple(ans),0,0,(0,)*6)


def read(folder):
    with gzip.open(folder/'representatives.csv.gz','rt',encoding='ascii',newline='') as f:
        table=csv.reader(f)
        require(','.join(next(table))=='mask,x,y,E,N5,N6,N7,N8,N9,N10,k,delay,d5,d6,d7,d8,d9,d10','headers')
        rows=[]
        for row in table:
            m,x,y,e,*z=map(int,row)
            require(m>0 and len(z)==14 and z[:6]==sorted(z[:6]) and 0<=z[0]<=z[5]<=e,'row')
            w=Item(m,x,y,e,tuple(z[:6]),z[6],z[7],tuple(z[8:]))
            require(w.k in (0,1,10) and (w.delay==0)==(w.k==0),'branch type')
            if w.kind() in 'OP':require(not any(w.inc),'nonzero increment')
            rows.append(w)
    require(len({(z.mask,z.x,z.y) for z in rows})==len(rows),'duplicate representative')
    with gzip.open(folder/'counts.csv.gz','rt',encoding='ascii',newline='') as f:
        freqs={int(z['N5']):tuple(int(z[k]) for k in ('singletons','ordinary','positive'))
               for z in csv.DictReader(f)}
    require(tuple(map(sum,zip(*freqs.values())))==(210203700,1832942,27),'coverage')
    for j,types in enumerate(('P','O','VG')):
        require({b for b,u in freqs.items() if u[j]}==
                {w.b for w in rows if w.kind() in types},'N5 support')
    require(0 in freqs and all(0<=b<=8630 for b in freqs),'budget domain')
    with open('data/maxima.csv',encoding='ascii',newline='') as f:
        P={int(row['length']):int(row['N']) for row in csv.DictReader(f) if row['group']=='4x4'}
    require(all(P[r]==max(z.score(r) for z in rows) for r in range(5,11)),'finite maxima')
    return rows+[blank_item()]


def expected(B):
    return TARGET,425-2*B,454-2*B


def only_target(B,winners):
    return len(winners)==1 and tuple(winners[0][:3])==expected(B) and winners[0].b==B \
        and winners[0].kind() not in 'OI'


def encode(writer,rows):
    f=io.StringIO(newline='')
    w=csv.writer(f,lineterminator='\n')
    w.writerow(writer.split(','))
    w.writerows(rows)
    return f.getvalue().encode('ascii')


def solve(rows):
    v=[z for z in rows if z.kind()=='V']
    g=[z for z in rows if z.kind()=='G']
    fixed=[z for z in rows if z.kind() in 'POI']
    require(len(v)==17 and len(g)==10,'bad family count')
    require(all(z.inc==(1,7,16,24,36,47) and z.delay==220 for z in v),'V')
    require(all(z.inc==(63,250,521,817,1096,1324) and z.delay==6912 for z in g),'G')
    target,=[z for z in v if z.mask==TARGET]
    require(target[:3]==expected(285) and target.b==285,'target anchor')
    output={}
    records=[]
    certificate=[]
    winners=[]
    for r in range(6,11):
        slope=target.inc[r-5]
        def intercept(z):return z.score(r)-slope*z.b
        C=intercept(target)
        other=max(intercept(z) for z in v if z!=target)
        wave=max(map(intercept,g))
        require(wave<C and other<C and g[0].inc[r-5]<63*slope,'positive competitors')
        P=max(z.score(r) for z in rows)
        safe=max(target.b,(P-C)//slope+1)
        # CHECK 1: all fixed states and all positive levels through 'safe'.
        buckets=[[] for _ in range(safe+1)]
        for z in fixed:
            if z.b<=safe:
                buckets[z.b].append(z)
        for root in v+g:
            for t in range((safe-root.b)//root.inc[0]+1):
                z=root.shifted(t)
                buckets[z.b].append(z)
        best=-1
        tied=[]
        eq_=uniq_=0
        exact=[]
        for B,bucket in enumerate(buckets):
            previous=best
            for z in bucket:
                if z.score(r)>best:
                    best=z.score(r);tied=[z]
                elif z.score(r)==best:
                    tied.append(z)
            require(best>=0,'infeasible budget')
            exact.append((best,sorted(tied),best>previous))
            if best!=slope*B+C:eq_=B+1
            if not only_target(B,tied):uniq_=B+1
        require(uniq_<=safe and eq_<=uniq_,'threshold proof')
        # CHECK 2: each fixed competitor z can beat (or tie) the target
        # precisely on a budget interval. Treat the target's own earlier
        # near-domain representatives separately, never as a tied rival.
        last_win=last_draw=-1
        valid=set()
        for z in fixed:
            cap=(z.score(r)-C)//slope
            strict=(z.score(r)-C-1)//slope
            if z.b<=strict:last_win=max(last_win,strict)
            if z.b<=cap:
                if (z.mask,z.x,z.y)==expected(z.b) and z.score(r)==slope*z.b+C:
                    require(z.b<285 and z.kind()=='P','duplicate target family')
                    valid.add(z.b)
                else:
                    last_draw=max(last_draw,cap)
        # Exhaustion for each B between last_win+1 and 284 is needed
        # to show the early extension is present, not merely an upper bound.
        require(last_win+1==eq_ and last_draw+1==uniq_,'interval computation')
        require(set(range(uniq_,285))<=valid,'early target')
        maximal=max(map(intercept,rows))
        w0=[z for z in rows if intercept(z)==maximal]
        old,oldw,_=exact[uniq_-1]
        nxt,nxtw,_=exact[uniq_]
        output[r]=dict(slope=slope,constant=C,runner_up_short=other,long_max_initial=wave,
            finite_max=P,elementary_threshold=safe,
            first_permanent_equality=eq_,first_permanent_unique=uniq_,
            last_obstruction=dict(B=uniq_-1,actual=old,affine=slope*(uniq_-1)+C,
                                  witnesses=[z.description() for z in oldw]),
            first_permanent=dict(B=uniq_,actual=nxt,witness=nxtw[0].description()),
            optimal_global_additive_constant=maximal,
            additive_constant_witnesses=[z.description() for z in w0])
        print('r',r,'first permanent equality / uniqueness:',eq_,uniq_,
              'at',uniq_-1,'actual',old,'vs',slope*(uniq_-1)+C,'winners',
              [z.description() for z in oldw[:3]])
        for B,(value,co,pareto) in enumerate(exact[:uniq_+1]):
            infinite=any(z.kind() in 'OI' for z in co)
            count=sum(z.kind() not in 'OI' for z in co)
            records.append((r,B,value,int(pareto),int(B==uniq_),count,
                            sum(z.kind()=='O' for z in co),int(any(z.kind()=='I' for z in co)),
                            f'0x{co[0].mask:04X}',co[0].x,co[0].y))
            for z in co:
                winners.append((r,B,value,z.kind(),f'0x{z.mask:04X}',z.x,z.y,z.e,*z.base,z.delay))
            require(infinite or count>0,'empty maximizing set')
        # For a machine-checkable upper bound on fixed points one needs
        # the whole curve only through max(N5). A second implementation can
        # instead use the per-N5 finalist list and recheck every exact row.
        certificate.append((r,slope,C,eq_,uniq_,maximal))
    return {
        'frontier.csv':encode('r,B,maximum,strict_record,tail_start,finite_winners,ordinary_rays,inactive_class,first_mask,x,y',records),
        'winners.csv':encode('r,B,maximum,type,mask,x,y,E,N5,N6,N7,N8,N9,N10,delay',winners),
        'thresholds.json':(json.dumps(output,indent=2,sort_keys=True)+'\n').encode('ascii'),
        'laws.csv':encode('r,slope,intercept,equality_from,unique_from,global_offset',certificate)
        }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--write',action='store_true')
    p.add_argument('--at',type=int,help='query an arbitrary nonnegative budget')
    a=p.parse_args()
    docs=solve(read(a.data))
    for name,data in docs.items():
        path=a.data/name
        if a.write:path.write_bytes(data)
        else:require(path.read_bytes()==data,name+' differs')
    print('PASS. All five budget laws and complete co-winner tables agree.')
    if a.at is not None:
        B=a.at
        require(B>=0,'nonnegative budgets')
        laws=json.loads(docs['thresholds.json'])
        w=list(csv.DictReader(io.StringIO(docs['winners.csv'].decode('ascii'))))
        for i in range(6,11):
            r=str(i)
            z=laws[r]
            if B>=z['first_permanent_unique']:
                m,x,y=expected(B)
                print(f"B={B} M{i}={z['slope']*B+z['constant']} unique 0x{m:04X} ({x},{y})")
            else:
                group=[u for u in w if int(u['B'])==B and u['r']==r]
                print(f"B={B} M{i}={group[0]['maximum']}:",' '.join(
                    f"{u['type']} {u['mask']} ({u['x']},{u['y']})" for u in group))


if __name__=='__main__':
    main()
