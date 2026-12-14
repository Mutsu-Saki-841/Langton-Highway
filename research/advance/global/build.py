"""Aggregate surface.cpp results; see NOTES.md for the proof.

    python -B advance/global/build.py --raw tmp/advance-root

All products use a portable text encoding. Internal checks are mandatory.
"""
from __future__ import annotations
import argparse, csv, gzip, json, sys, time
from collections import Counter,defaultdict
from pathlib import Path
from envelope import Profile,union,owners,value
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BUDGET=HERE.parent/'budget'/'data'
sys.path.insert(0,str(ROOT/'tools'))
from witness import W,V,trace

def gzrows(file):
    with gzip.open(file,'rt',encoding='ascii',newline='') as h:
        yield from csv.reader(h)

def rows(file):
    with file.open('r',encoding='ascii',newline='') as h:
        yield from csv.reader(h)

def save(file,lines):
    with file.open('w',encoding='ascii',newline='') as out:
        csv.writer(out,lineterminator='\n').writerows(lines)

def maxima(old,cur):
    return max(old,cur,key=lambda p:(p[0],tuple(-x for x in p[1:])))

def spans():
    result=Counter()
    for i in range(104):
        for d in range(4):
            h=0
            vals=[]
            for b in (W+W)[i:i+104]:
                vals.append(h)
                d=(d+1+2*b)%4
                h-=sum(V[d])
            if abs(h)==4:
                result[max(vals)-min(vals)]+=1
    assert sum(result.values())==208 and max(result)==13
    return dict(sorted(result.items()))

def blank():
    """Inactive examples. Pick a nonempty mask in the untouched northeast."""
    e=9977
    w,pos,_=trace(1,100,100,e+104)
    assert w[e:]==W and (100,100) not in {z[:2] for z in pos}
    assert all(x<100 and y<100 for x,y,d in pos[e:])
    assert tuple(b-a for a,b in zip(pos[e],pos[-1]))==(-2,-2,0)
    small=[]
    for r in range(5,20):
        good={(W+W)[i:i+r] for i in range(104)}
        small.append(sum(w[t:t+r] not in good for t in range(e)))
    assert small[0]==199 and small[-10]==4542
    idx={(W+W)[i:i+20]:i for i in range(104)}
    lens=[]
    last=None
    for i in range(e+1):
        phase=idx.get(w[i:i+20]) if i<e else None
        if last is not None and phase!=(last+1)%104:
            lens.append(i+19-begin)
            last=None
        if last is None and phase is not None:begin=i
        last=phase
    key=(1,100,100,0)
    c=Profile(199,key,e,0,tuple(z for rec in sorted(Counter(lens).items()) for z in rec))
    return c,small

def split5(arr):
    assert len(arr)==70
    return [tuple(arr[k:k+5]) for k in range(0,70,5)]

def check_archived(masks,raydata):
    """Add back the 27 positive bases for the per-mask archival comparisons."""
    for tag,row in enumerate(rows(ROOT/'audit/window-growth.csv')):
        if not tag:continue
        m,x,y,k,c,e,delay,f,*tail=map(int,row)
        u=raydata[m]
        u[1]+=1
        u[3:6]=maxima(tuple(u[3:6]),(e,x,y))
        u[6:9]=maxima(tuple(u[6:9]),(tail[4],x,y))
    missing=set()
    i=iter(gzrows(ROOT/'data/shapes.csv.gz'))
    fields=next(i)
    for r in i:
        if r[0]!='4x4':continue
        s=dict(zip(fields,r))
        m=int(s['mask'],16)
        z=raydata.pop(m)
        a=masks.pop(m)
        assert a[1]==0
        assert (a[0],z[0],z[1])==tuple(int(s[k]) for k in ('direct','extra','branches'))
        delta=int(s['steps'])-a[2]-z[2]
        if delta:missing.add((m,delta))
        for off,keys in [(3,('max_base_E','Ex','Ey')),(6,('max_base_D','Dx','Dy'))]:
            assert max(tuple(a[off:off+3]),tuple(z[off:off+3]))==tuple(int(s[k]) for k in keys),(m,off)
    assert not masks and not raydata
    cost=defaultdict(int)
    i=iter(gzrows(ROOT/'data/branches.csv.gz'))
    next(i)
    for r in i:
        if r[0]=='4x4' and int(r[11]):
            cost[int(r[1])]+=int(r[5])+104
    assert set(cost.items())==missing,(cost,sorted(missing))
    return sum(cost.values())

def report_stat(raw_dic,hist):
    counts=iter(gzrows(BUDGET/'counts.csv.gz'))
    next(counts)
    expected={}
    for f,s,o,a in counts:
        if int(s)+int(o):expected[int(f)]=int(s)+int(o)
    assert expected==hist,"N5 exact frequencies"
    rf=iter(gzrows(BUDGET/'representatives.csv.gz'))
    next(rf)
    best=defaultdict(lambda:[-1]*5)
    for row in rf:
        z=list(map(int,row))
        f=z[4]
        if z[12]:continue
        for j,v in enumerate(z[5:10]):best[f][j]=max(best[f][j],v)
    assert set(best)==set(raw_dic)
    for f,rec in raw_dic.items():
        assert best[f]==[v[0] for v in rec[:5]],(f,best[f],rec[:5])

def collect(source,mini=False):
    mask=[{},{}]
    hist=Counter()
    full={}
    winners={}
    bins=defaultdict(list)
    skipped=Counter()
    gain=Counter()
    totals=[]
    units=['mini-rays','mini'] if mini else ['rays',*map(str,range(16))]
    for job in units:
        rays=int(job.endswith('rays'))
        print('read',job,flush=True)
        here=0;nm=0;end=False
        for typ,*rec in rows(source/(job+'.csv')):
            assert not end
            t=list(map(int,rec))
            if typ=='M':
                m,*parts=t
                assert m not in mask[rays] and len(parts)==9
                mask[rays][m]=parts
                nm+=1
            elif typ=='F':
                f,ct,e,m,x,y,n,*rest=t
                hist[f]+=ct
                here+=ct
                new=split5(rest)
                if f in full:new=[maxima(a,b) for a,b in zip(full[f],new)]
                full[f]=new
            elif typ=='S':
                f,*rest=t
                new=split5(rest)
                if f in winners:new=[maxima(a,b) for a,b in zip(winners[f],new)]
                winners[f]=new
            elif typ=='C':
                c=Profile.parse(t)
                bins[c.f].append(c)
            elif typ=='G':
                p,j,z=t
                gain[p,j]+=z
            elif typ=='T':
                assert t[0]==nm and t[1]+t[2]==here and 5*t[2]==t[5]
                end=True
                skipped[rays]+=t[4]
                totals.append(t)
            else:
                raise ValueError(typ)
        assert end
    assert set(bins)==set(winners)
    if not mini:
        assert len(mask[0])==len(mask[1])==57856
        assert hist.total()==212036669-27 and skipped=={0:60,1:27}
        assert gain.total()==1832942
        assert sum(g[1] for g in totals)==210203700
        omit=check_archived(*mask)
        assert sum(g[3] for g in totals)+omit==3404660693189
        report_stat(full,hist)
    c,sm=blank()
    bins[199].append(c)
    def missing():return [(-1,0,0,0,0)]*14
    winners[199]=[maxima(a,(v,*c.key)) for a,v in zip(winners.get(199,missing()),sm[1:])]
    full[199]=[maxima(a,(v,*c.key)) for a,v in zip(full.get(199,missing()),sm[1:])]
    low=[]
    for f in sorted(full):
        if f<225:low.append((f,*full[f][0][1:]))
    if not mini:assert [a[0] for a in low]==list(range(225))
    short=[]
    best=missing()
    for f,z in sorted(winners.items()):
        for j,w in enumerate(z):
            if w[0]>best[j][0]:
                short.append((f,j+6,*w))
                best[j]=w
    meta={'height_spans':spans(),'units':dict(zip(units,totals)),
          'unit_columns':'masks singletons ordinary certificate_work omitted extras simulated_moves',
          'ordinary_core_counts':[[p,j,v] for (p,j),v in sorted(gain.items())],
          'active_frequency_sum_except_27':hist.total(),'N5_bins_except_27':len(hist),
          'local_curves_and_blank':sum(map(len,bins.values()))}
    return bins,low,short,meta

def reduce(bins,meta,dst):
    """Keep each strict prefix improvement. Rows not reaching the frontier at
    their own budget cannot be necessary at any higher budget."""
    env=[]
    keymap={}
    snapshots=[]
    initial=0
    raw=0
    for f,block in sorted(bins.items()):
        for c in sorted(block,key=lambda p:p.key):
            assert c.f==f
            initial+=1
            keymap[initial]=c
            # Below the old minimum globally, including at r=20.
            if not c.p and env and c.a<env[0][1]+env[0][2]*20:
                del keymap[initial]
                continue
            env=union(env,c.lines(initial))
            raw+=1
        win=owners(env)
        if any(keymap[i].f==f for _,i in win):
            snapshots.append((f,win))
    use=sorted(set(i for f,q in snapshots for t,i in q))
    lookup={i:k for k,i in enumerate(use)}
    save(dst/'profiles.csv',[(lookup[i],*keymap[i].as_row()) for i in use])
    save(dst/'index.csv',[(f,*(v for r,i in q for v in (r,lookup[i]))) for f,q in snapshots])
    meta.update(profiles=len(use),profile_comparisons=raw,updated_budgets=len(snapshots),
                longest_index_row=max(len(q) for f,q in snapshots),
                prefix_pieces=sum(len(q) for f,q in snapshots),
                largest_fixed_length=max((max(keymap[i].knots[::2],default=0) for i in use),default=0))
    return snapshots,keymap

def build(source,dest,mini=False):
    if not __debug__:raise RuntimeError("assertions must be enabled")
    start=time.monotonic()
    dest.mkdir(parents=True,exist_ok=True)
    bins,low,short,meta=collect(source,mini)
    print('local curves',meta['local_curves_and_blank'],flush=True)
    save(dest/'low.csv',[('f','mask','x','y','n'),*low])
    save(dest/'short.csv',[('f','r','value','mask','x','y','n'),*short])
    reduce(bins,meta,dest)
    meta.update(short_records=len(short),mini=mini)
    (dest/'stats.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n',encoding='ascii',newline='\n')
    print('PASS',meta['profiles'],'profiles,',meta['updated_budgets'],'changes in',round(time.monotonic()-start,3),'s')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,default=ROOT/'tmp'/'advance-root')
    parser.add_argument('--out',type=Path,default=HERE/'data')
    parser.add_argument('--mini',action='store_true')
    a=parser.parse_args()
    if a.mini and a.out.resolve()==HERE/'data':parser.error('use --out to isolate smoke data')
    build(a.raw,a.out,a.mini)

