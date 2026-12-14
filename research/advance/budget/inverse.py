"""High-cost inverse problem for translated Langton-ant square patches.

Run from the langton-three root. The default command checks the finite
arithmetic certificates. --replay reconstructs their 32 window profiles
from scratch. All decoding uses arbitrary-size integers and no search
over the coordinate plane.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import gzip
from itertools import combinations
import json
from math import gcd
from pathlib import Path
import sys
from onsets import csvtext, emit

HERE = Path(__file__).resolve().parent
STRIPS = HERE.parent/'strips'
CUTOFF = 8012
E_CUTOFF = 6623
RESIDUES = (0, 12, 16, 23, 26, 33, 36, 37, 38, 54)
ORDER = (0x453A,0x1437,0x1CE8,0x1CFB,0xF273,0x9606,0x96CE,0x9602,0x9603,
         0x738C,0x639C,0xA3C8,0x1176,0xEFFC,0xE8C1,0x7DEF,0x6E3E)
BOUNDARY_MATCHES=(6390,5671,6231)


def check(test, detail):
    if not test:
        raise ValueError(detail)


def rows(path):
    op = gzip.open if path.suffix == '.gz' else open
    with op(path, 'rt', encoding='ascii', newline='') as f:
        yield from csv.DictReader(f)


@dataclass(frozen=True, order=True)
class Base:
    m: int
    x: int
    y: int
    e: int
    b: int
    k: int
    delay: int
    cost_step: int
    small: tuple

    @property
    def key(self):
        return self.m, self.x, self.y

    @property
    def label(self):
        if not self.k: return 'P'
        if not self.cost_step: return 'O'
        return 'V' if self.k==1 else 'G'

    def level(self, b):
        if not self.cost_step:
            return 0 if self.b==b and self.k==0 else None
        t, r = divmod(b-self.b, self.cost_step)
        return t if t>=0 and not r else None

    def identity(self, t):
        return self.m, self.x-2*self.k*t, self.y-2*self.k*t

    def onset(self, t):
        return self.e+t*self.delay


@dataclass(frozen=True)
class Profile:
    values: tuple       # lengths 6..104 at the base
    growing: tuple      # list of lengths at the base
    fixed: tuple

    def at(self, z, t, r, gains):
        if r<104:
            gain = 0 if not z.k else gains[r][int(z.k==10)]
            return self.values[r-6]+gain*t
        m = z.onset(t)
        return m - sum(max(0,a+104*z.k*t-r+1) for a in self.growing) \
                 - sum(max(0,a-r+1) for a in self.fixed)


def read_data(data):
    counts = {int(r['N5']): tuple(int(r[s]) for s in ('singletons','ordinary','positive'))
              for r in rows(data/'counts.csv.gz')}
    check(tuple(map(sum,zip(*counts.values()))) == (210203700,1832942,27), 'sample size')
    single,ordinary,positive = defaultdict(list), defaultdict(list), []
    for row in rows(data/'representatives.csv.gz'):
        z = Base(*(int(row[s]) for s in ('mask','x','y','E','N5','k','delay','d5')),
                 tuple(int(row[f'N{i}']) for i in range(6,11)))
        if z.cost_step:
            check((z.k,z.delay,z.cost_step) in ((1,220,1),(10,6912,63)), 'positive type')
            positive.append(z)
        elif z.b>=E_CUTOFF-1:
            (ordinary if z.k else single)[z.b].append(z)
    check(len(positive)==27 and len({z.key for z in positive})==27, 'positive identities')
    check(Counter(z.b for z in positive)==Counter({b:h[2] for b,h in counts.items() if h[2]}),
          'positive costs')
    for b in range(E_CUTOFF-1,max(counts)+1):
        h = counts.get(b,(0,0,0))
        check((len(single.get(b,())),len(ordinary.get(b,())))==h[:2], ('high-cost coverage',b))
    gains = {int(r['r']): (int(r['dV']),int(r['dG']))
             for r in rows(STRIPS/'budget-coefficients.csv')}
    check(set(gains)==set(range(6,105)), 'growth coefficients')
    return counts,single,ordinary,positive,gains


class CounterObserver:
    """Reverse scan of each read word, using the 104 distinct 20-bit phases.

    At time t, 'span' is the longest legal prefix of word[t:].  A valid
    20-bit prefix forces one phase. To extend beyond 20, the next valid
    phase must advance by one. Values below 5 may all be stored as zero.
    """
    def __init__(self,w):
        check(len(w)==104,'period')
        self.w=w
        self.phase={}
        self.short=bytearray(1<<19)
        for i in range(104):
            word=(w+w)[i:i+20]
            code=0
            for bit in word:code=2*code+bit
            self.phase[code]=i
        check(len(self.phase)==104,'phase uniqueness')
        # Longer prefixes overwrite shorter ones, in increasing length.
        for r in range(5,20):
            size=1<<(19-r)
            for code in self.phase:
                base=(code>>(20-r))*size
                self.short[base:base+size]=bytes([r])*size

    def measure(self,bits,e):
        check(len(bits)>=e+104 and bits[e:e+104] in self.w+self.w, 'permanent word')
        code=0
        for bit in bits[e:e+20]:code=2*code+bit
        tail=self.phase[code]
        following=None
        span=0
        hist=[0]*105
        long=[]
        for t in range(e-1,-1,-1):
            code=(code>>1)|(bits[t]<<19)
            ph=self.phase.get(code)
            if t==e-1:check(ph is None or (ph+1)%104!=tail,'earlier phase')
            if ph is not None and (ph+1)%104==following:
                span+=1
            else:
                if span>=104:long.append(span)
                span=20 if ph is not None else self.short[code>>1]
            following=ph
            hist[min(span,104)]+=1
        if span>=104:long.append(span)
        return tuple(sum(hist[:r]) for r in range(5,105)),tuple(sorted(long))


def replay(selected):
    # One independent Python path with a set of cells, arbitrary integers,
    # no projection or first-contact cache, and a full future-cone test.
    sys.path.insert(0,str(Path('tools').resolve()))
    sys.path.insert(0,str(STRIPS))
    from placement import trace
    import check_strips as cs
    cs.reference()
    w=bytes(map(int,cs.W))
    observer=CounterObserver(w)
    result={}
    for z in selected:
        seed={(z.x+i%4,z.y+i//4) for i in range(16) if (z.m>>i)&1}
        s,e,dx,dy,bits,_=trace(seed)
        check(e==z.e and bytes(bits[s:s+104])==w, ('onset replay',z.key))
        cost,matches=observer.measure(bytes(bits),e)
        # A separate forward count checks all lengths and all maximal runs.
        alt,intervals=cs.measure(''.join(map(str,bits[:e+104])))
        check(cost==tuple(alt[j] for j in range(5,105)) and
              matches==tuple(sorted(v-u for u,v in intervals)), ('two observers',z.key))
        check(cost[:6]==(z.b,*z.small),'short costs')
        if z.label=='P':
            growing,fixed=(),matches
        elif z.label=='G':
            growing=tuple(u for u in matches if u!=241)
            fixed=tuple(u for u in matches if u==241)
        else:
            growing,fixed=matches,()
        result[z.key]=Profile(cost[1:],growing,fixed)
    # Sharpness for every fixed finite collection of lengths. Three W-only
    # cycles and the strip excursion formula imply eventual constancy.
    signature=None
    for n in range(7):
        rec=cs.run(0x8FB5,-143-2*n,-120-2*n,303350+312*n,22,1,n+1,312,81,False)
        costs,intervals=cs.measure(rec.word)
        check((costs[5],costs[10],costs[104])==(8011,157967,285136),
              'ordinary boundary counts')
        check([j-i for i,j in intervals]==[*(L+104*n for L in BOUNDARY_MATCHES),334],
              'ordinary match lengths')
        if n==0:
            root=rec
            rings=cs.cycles(root,1,ordinary=True)
            check([(c.first,c.shift,c.span()) for c in rings]==[(1,1,2),(32,-1,2),(51,1,2)],
                  'ordinary boundary witness')
        if n>=2:
            gaps=cs.locate(rec,root,rings,intervals[:3])
            if signature is not None:check(signature==gaps,'three-cycle gaps')
            signature=gaps
            if n==5:check(min(n+1-c.span() for c in rings)>=4,'long enough cores')
    print('PASS. Two window observers agree on all 32 profiles. The cost-8011 root has three W cycles.')
    return result


def profiles(data,selected,gains,do_replay,write):
    target='inverse-bases.csv'
    if write or do_replay:
        result=replay(selected)
        records=[('mask','x','y','E','N5','k',*(f'N{i}' for i in range(6,105)),
                  'moving_lengths','fixed_lengths')]
        for z in selected:
            w=result[z.key]
            records.append((*z.key,z.e,z.b,z.k,*w.values,' '.join(map(str,w.growing)),
                            ' '.join(map(str,w.fixed))))
        emit(data,target,csvtext(records),write)
    else:
        result={}
        by_key={z.key:z for z in selected}
        for row in rows(data/target):
            key=tuple(int(row[s]) for s in ('mask','x','y'))
            z=by_key.pop(key)
            check((z.e,z.b,z.k)==tuple(int(row[s]) for s in ('E','N5','k')), 'profile key')
            result[key]=Profile(tuple(int(row[f'N{i}']) for i in range(6,105)),
                         tuple(map(int,row['moving_lengths'].split())),
                         tuple(map(int,row['fixed_lengths'].split())))
        check(not by_key,'missing profile')
    short={int(q['mask'],16):q for q in rows(STRIPS/'short-roots.csv')}
    for z in selected:
        u=result[z.key]
        check(u.values[:5]==z.small and list(u.values)==sorted(u.values) and
              u.values[-1]==u.at(z,0,104,gains), 'profile consistency')
        if z.k==0:
            check(not u.growing, 'fixed profile')
        elif z.k==1:
            record=short.pop(z.m)
            check((z.e,z.b,*u.growing)==tuple(int(record[s]) for s in ('E','N5','L'))
                 and not u.fixed,'short root')
        else:
            j=(-146-z.x)//2
            check(z.m==0x4238 and (z.x,z.y)==(-146-2*j,-117-2*j)
                  and j in (0,1,2,3,4,5,6,17,8,9),'long root convention')
            check(u.growing==tuple(a+104*j for a in (5229,5989,6005,6565)) and
                  u.fixed==((241,) if j==2 else ()), 'long matches')
    check(not short,'incomplete short roots')
    return result


def all_points(b,single,positive):
    yield from ((z,0) for z in single.get(b,()))
    for z in positive:
        t=z.level(b)
        if t is not None:yield z,t


def counts_table(data,counts,positive,write):
    tiny=[z for z in positive if z.k==1]
    wave=[z for z in positive if z.k==10]
    check(len({z.m for z in tiny})==17 and len(tiny)==17 and
          sorted(z.b%63 for z in wave)==list(RESIDUES), 'period residues')
    check(gcd(63,len(RESIDUES))==1 and max(counts)==8630 and counts[8630]==(1,0,0),
          'minimal count period and cutoff')
    infinite={b for b,q in counts.items() if q[1]}
    check(len(infinite)==3158 and min(infinite)==199 and max(infinite)==8011, 'infinite fibres')
    table=[('N5','singletons','ordinary_rays','positive_short','positive_long',
            'inactive','exact_count','at_most_count')]
    total=0
    for b in range(8632):
        p,o,_=counts.get(b,(0,0,0))
        v=sum(b>=z.b for z in tiny)
        g=sum(z.level(b) is not None for z in wave)
        f=p+v+g
        check(f>0 or o, 'empty fibre')
        if b<199:total+=f
        table.append((b,p,o,v,g,int(b==199),'inf' if o or b==199 else f,
                      total if b<199 else 'inf'))
    check(table[-2][-2]==18 and table[-1][-2]==18, 'last exceptional point')
    emit(data,'fibres.csv.gz',csvtext(table),write)
    return dict(exact_unbounded_count=len(infinite),first_unbounded=min(infinite),
                last_unbounded=max(infinite),period=63,periodic_from=8631,
                base_count=17,extra_residues=RESIDUES,at_most_198=total)


def onset_threshold(single,ordinary,positive):
    check(max(single)==8630 and sorted(ordinary)==[6622,7172,8011], 'upper onset classes')
    collisions=[]
    for b in range(E_CUTOFF-1,8631):
        point={}
        for z,t in all_points(b,single,positive):
            e=z.onset(t)
            check(e not in point, ('point/point onset collision',b,e))
            point[e]=z.identity(t)
        branches=ordinary.get(b,())
        check(len(branches)<=1,'multiple high-cost ordinary rays')
        for z in branches:
            for e,key in point.items():
                q,r=divmod(e-z.e,z.delay)
                if not r and q>=0:
                    collisions.append((b,e,key,z.identity(q)))
    check(collisions==[(6622,1361055,(0xE8C1,-12190,-12167),(0x9387,-21668,-21642))],
          'boundary onset collision')
    # For b>8630 the short intercepts are pairwise distinct and the
    # singleton and ordinary groups have vanished. The long-ray upper
    # bound below lies strictly below the lowest short onset.
    U=[z.e-220*z.b for z in positive if z.k==1]
    K=max(63*z.e-6912*z.b for z in positive if z.k==10)
    check(len(set(U))==17 and 6912<63*220 and
          6912*8631+K<63*(220*8631+min(U)), 'onset tail')
    return dict(injective_from=E_CUTOFF,last_collision=collisions[0])


def window_threshold(single,positive,profiles,gains):
    tiny=[z for z in positive if z.k==1]
    wave=[z for z in positive if z.k==10]
    special=[z for b in single if b>=CUTOFF for z in single[b]]
    check(sorted(z.b for z in special)==[8110,8147,8315,8605,8630], 'five isolated points')
    ties=[]
    margins=[];isolated=[];gaps=[];swaps=[]
    for r,(v,g) in gains.items():
        check(0<g<63*v, 'short/long slope')
        by_intercept=defaultdict(list)
        for z in tiny:by_intercept[profiles[z.key].values[r-6]-v*z.b].append(z.m)
        for c,group in by_intercept.items():
            if len(group)>1:ties.append((r,c,sorted(group)))
        order=list(ORDER)
        if r<=10:order[2:4]=reversed(order[2:4])
        if 9<=r<=14:order[5:7]=reversed(order[5:7])
        keys=sorted(by_intercept,reverse=True)
        observed=[m for key in keys for m in sorted(by_intercept[key])]
        check(order==observed,('short ranking',r))
        gaps.append((keys[0]-keys[1],r))
        long_bound=max(profiles[z.key].values[r-6]-v*z.b for z in wave)
        margins.append((min(by_intercept)-long_bound,r))
        for p in special:
            x=profiles[p.key].values[r-6]
            isolated.append((min(keys)+v*p.b-x,r,p.b))
            for z,t in all_points(p.b,{},positive):
                y=profiles[z.key].at(z,t,r,gains)
                check(y!=x, ('isolated collision',r,p.b))
                if z.k==10 and y<x:swaps.append((p.b,r,x-y))
    check(ties==[(11,-7596,[0x1CE8,0x1CFB])] and gains[11][0]==58, 'low-length exceptions')
    check(min(margins)[0]>0,'long below every short')
    check(min(gaps)==(3,6) and min(isolated)==(21436,6,8110)
          and swaps==[(8605,6,353)],'lower rankings')
    # At and above length 104, write a short output as
    # min(220*b+u, 116*b+r+c). Compare the two intercept orders.
    lines={z.m:(z.e-220*z.b,z.e-profiles[z.key].growing[0]-1-116*z.b) for z in tiny}
    rev=[]
    for i,j in combinations(sorted(lines),2):
        u,c=lines[i]
        v,d=lines[j]
        check(u!=v and c!=d,'coincident intercepts')
        if (u-v)*(c-d)<0:rev.append((i,j))
    check(rev==[(0x1176,0xEFFC)] and lines[0x1176]==(-79645,-32353) and
          lines[0xEFFC]==(-78541,-32531),'single reversal')
    saturated=list(ORDER)
    saturated[12:14]=reversed(saturated[12:14])
    check(sorted(lines,key=lambda m:-lines[m][0])==saturated and
          sorted(lines,key=lambda m:-lines[m][1])==list(ORDER),'two limiting orders')
    check(tuple(i-j for i,j in zip(lines[ORDER[0]],lines[ORDER[1]]))==(1096,502),
          'uniform upper gap')
    # With x=r-104*b the curves have values 220*b+min(u,x+c).
    # The only meeting is at x=-47114, strictly between the two kinks.
    u,c=lines[0x1176]
    v,d=lines[0xEFFC]
    shift=u-d
    check(u-c<shift<v-d and shift==-47114 and correct_boundary(shift),'diagonal collision')
    K=max(63*z.e-6912*z.b for z in wave)
    U=min(u for u,c in lines.values())
    C=min(c for u,c in lines.values())
    check((K,U,C)==(-9606024,-164921,-69823) and 6912<63*116 and
          all(6912*CUTOFF+K<63*(a*CUTOFF+j) for a,j in ((220,U),(116,104+C))),
          'long versus short, all lengths')
    check(min(220*CUTOFF+U,116*CUTOFF+104+C)>max(z.e for z in special),
          'short versus isolated')
    one=[]
    for p in special:
        for z in wave:
            t=z.level(p.b)
            if t is None:continue
            v=profiles[z.key].at(z,t,104,gains)
            check(v>p.e,'long versus isolated')
            one.append((p.b,v,p.e))
    check(one==[(8605,363088,320197)],'isolated/long co-occurrence')
    return dict(injective_from_except_listed=CUTOFF,low_exceptions=ties,
                order_at_15=[f'{m:04X}' for m in ORDER],low_long_isolated_swaps=swaps,
                min_top_two_gap_and_length=min(gaps),
                min_short_over_isolated_gap_length_cost=min(isolated),
                minimum_short_over_long_margin_r6_104_and_length=min(margins),
                reversed_pairs=rev,diagonal_shift=shift,first_diagonal_r=104*CUTOFF+shift,
                lowest_short_E_intercept=U,lowest_short_unsaturated_intercept=C,
                long_scaled_intercept=K,long_and_isolated=one)


def correct_boundary(shift):
    return (104*CUTOFF+shift,shift%104)==(786134,102)


def sharp(r):
    check(r>=6,'length at least six')
    if r==11:return None
    b,rem=divmod(r+47114,104)
    return b+1 if not rem and b>=CUTOFF else CUTOFF


def last_fibre(single,ordinary,positive,prof,gains):
    b=CUTOFF-1
    o,=ordinary[b]
    check(o.key==(0x8FB5,-143,-120) and (o.e,o.delay)==(303350,312),'last ordinary ray')
    check(len(single[b])==8 and max(z.e for z in single[b])==303038,'last isolated points')
    win,=[z for z in positive if z.m==0x453A]
    t=win.level(b)
    check(sum(z.level(b) is not None for z in positive)==17,'boundary positive points')
    A=prof[win.key]
    for r in range(6,11):
        check(A.at(win,t,r,gains)>max(z.small[r-6] for z in [o,*single[b]]),'short boundary')
    check(A.at(win,t,11,gains)==457440>303038>285136, 'medium boundary')
    line=116*b-14489
    flat=win.onset(t)
    plateau=o.e-sum(BOUNDARY_MATCHES)-3
    cross,rem=divmod(line-plateau,2)
    check((line,flat,plateau,cross,rem)==(914787,1724767,285055,314866,0)
          and 335<cross<flat-line and 104*b-47114>104, 'last cost switch')
    first=max(0,(cross-1-min(BOUNDARY_MATCHES)+103)//104)
    check(first==2974 and line+cross==1229653,'switch level')
    return dict(cost=b,ordinary_intercept=plateau,short_intercept=line,
                saturation=flat-line,switch_length=cross,common_value=line+cross,
                first_ordinary_level=first)


def show(points):
    points=sorted(points)
    print(len(points),'matching placement(s)')
    for m,x,y,e in points:
        print(f'0x{m:04X} ({x},{y}) E={e}')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--replay',action='store_true')
    p.add_argument('--write',action='store_true')
    p.add_argument('--decode',nargs=3,type=int,metavar=('B','R','N'))
    p.add_argument('--also',nargs=2,type=int,action='append',metavar=('R','N'),default=[])
    p.add_argument('--decode-e',nargs=2,type=int,metavar=('B','E'))
    p.add_argument('--threshold',type=int,metavar='R')
    a=p.parse_args()
    counts,single,ordinary,positive,gains=read_data(a.data)
    selected=sorted(positive+[z for b,g in single.items() if b>=CUTOFF for z in g])
    check(len(selected)==32,'needed root profiles')
    prof=profiles(a.data,selected,gains,a.replay,a.write)
    summary=dict(fibres=counts_table(a.data,counts,positive,a.write),
                 onset=onset_threshold(single,ordinary,positive),
                 last_infinite_fibre=last_fibre(single,ordinary,positive,prof,gains),
                 windows=window_threshold(single,positive,prof,gains))
    emit(a.data,'inverse-summary.json',json.dumps(summary,sort_keys=True,indent=2)+'\n',a.write)
    print('PASS. Exact fibres, onset inversion and the two window-collision families.')
    if a.threshold is not None:
        t=sharp(a.threshold)
        print('sharp inversion threshold:',t if t is not None else 'none')
    if a.decode:
        b,r,n=a.decode
        tests=[(r,n),*a.also]
        check(b>=CUTOFF and min(j for j,k in tests)>=6, 'need b>=8012 and each r>=6')
        show([(*z.identity(t),z.onset(t)) for z,t in all_points(b,single,positive)
              if all(prof[z.key].at(z,t,j,gains)==k for j,k in tests)])
    elif a.also:
        p.error('--also needs --decode')
    if a.decode_e:
        b,e=a.decode_e
        check(b>=E_CUTOFF-1, 'need b>=6622')
        answer=[(*z.identity(t),e) for z,t in all_points(b,single,positive) if z.onset(t)==e]
        for z in ordinary.get(b,()):
            t,j=divmod(e-z.e,z.delay)
            if t>=0 and not j:answer.append((*z.identity(t),e))
        show(answer)


if __name__=='__main__':
    main()
