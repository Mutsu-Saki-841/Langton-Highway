"""Check the per-unit exact cost histograms, the N6..19 maxima against
surface.cpp, the global histograms against budget.cpp, and pack the
two-constraint menu produced by joint.cpp reduce.
"""
from __future__ import annotations
import argparse,csv,gzip,json,sys
from collections import Counter,defaultdict
from pathlib import Path
from solve import rows,Curve,HERE
ROOT=HERE.parents[1]
UNITS=['rays',*map(str,range(16))]

def surface(file):
    out={}
    with file.open('r',encoding='ascii') as s:
        for line in s:
            if line[0]=='F':
                f,count,*t=map(int,line.strip().split(',')[1:])
                assert len(t)==75 and f not in out
                out[f]=(count,t[5::5])
            elif line[0]=='T':totals=tuple(map(int,line.strip().split(',')[1:]))
    return out,totals

def unit(name,source,other):
    old,t=surface(other/(name+'.csv'))
    count=Counter()
    best=defaultdict(lambda:[-1]*14)
    hist={}
    blocks=Counter()
    done=False
    with (source/(name+'.csv')).open('r',encoding='ascii') as h:
        for line in h:
            assert not done
            typ=line[0]
            blocks[typ]+=1
            if typ=='C':continue
            v=tuple(map(int,line.strip().split(',')[1:]))
            if typ=='H':
                f,s,o,p=v
                assert f not in hist
                hist[f]=(s,o,p)
                if s+o:count[f]=s+o
            elif typ=='S':
                f,r,y,m,x0,y0=v
                assert r in range(5,20) and f<=y
                if r==5:assert f==y
                else:best[f][r-6]=max(best[f][r-6],y)
            elif typ=='K':
                assert name=='rays' and v[1]==0
            else:
                assert typ=='T'
                done=True
                totals=v
    assert done and set(best)==set(count)==set(old)
    for f,(n,v) in old.items():
        assert (count[f],best[f])==(n,v),(f,name,count[f],n,best[f],v)
    m,n,s,o,p,a,z,b,rho=totals
    assert (m,n+s,o)==t[:3] and a>=t[3] and b==0
    if name!='rays':assert a==t[3] and not z and not p
    else:assert a-t[3]==1939183 and z==223087692085 and p==27
    assert (n+s,o,p)==tuple(sum(values) for values in zip(*hist.values()))
    print('PASS',name,len(hist),'costs',blocks['S'],'short',blocks['C'],'long',flush=True)
    return hist,totals,blocks

def checkunits(raw,other):
    hist=defaultdict(Counter)
    totals=[0]*9
    counts=Counter()
    stats={}
    for name in UNITS:
        data,t,b=unit(name,raw,other)
        counts.update(b)
        for f,v in data.items():hist[f].update(dict(enumerate(v)))
        for j in range(8):totals[j]+=t[j]
        totals[8]=max(totals[8],t[8])
        stats[name]=t
    totals[7]=1
    with gzip.open(HERE.parent/'budget/data/counts.csv.gz','rt',encoding='ascii',newline='') as h:
        r=csv.reader(h)
        next(r)
        gold={int(f):tuple(map(int,v)) for f,*v in r if any(map(int,v))}
    assert gold=={f:tuple(d[i] for i in range(3)) for f,d in hist.items()}
    return gold,tuple(totals),counts,stats

def pack(raw,other,dest):
    if not __debug__:raise RuntimeError("assertions must be enabled")
    gold,target,counts,units=checkunits(raw,other)
    assert target[:8]==(115712,210200761,2939,1832942,27,3404660693189,223087692085,1)
    dest.mkdir(parents=True,exist_ok=True)
    done=False
    last=-1
    small=Counter();curves=Counter();extension=Counter()
    ub=Counter()
    sharp=[]
    with (dest/'menu.csv.gz').open('wb') as out:
        with gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0,compresslevel=9) as z:
            for typ,v in rows(raw/'reduced.csv'):
                assert not done
                if typ=='H':
                    assert gold.pop(v[0])==v[1:]
                elif typ=='K':
                    p,first,n=v
                    assert first==0 and p in range(1,7) and p not in extension
                    extension[p]=n
                elif typ=='T':
                    assert target==v
                    done=True
                else:
                    assert last<=v[0]
                    last=v[0]
                    if typ=='S':
                        f,r,y,m,x0,y0=v
                        assert r in range(5,20) and (r>5 or y==f)
                        small[r]+=1
                    else:
                        assert typ=='C'
                        c=Curve.parse(v)
                        assert c.p in range(7) and c.mobile==tuple(sorted(c.mobile))
                        assert len(c.terms)%2==0 and all(l>=20 and n>0 for l,n in zip(c.terms[::2],c.terms[1::2]))
                        # Stored thresholds equal finite match length L plus one.
                        # The first *increasing* window has length L+2.
                        assert min(c.mobile,default=672)>=672
                        if 672 in c.mobile:sharp.append((c.f,c.m,c.x,c.y,c.mobile))
                        assert c.f<=c.score(20,0)<=c.score(None,0)
                        curves[c.p]+=1
                        ub[c.p]=max(ub[c.p],c.score(None,0))
                    z.write((typ+','+','.join(map(str,v))+'\n').encode('ascii'))
    assert done and not gold and extension.total()==1832942 and len(extension)==6
    assert sharp==[(3836,0xef75,-141,-123,(672,6416))],sharp
    assert small.keys()==set(range(5,20)) and curves.keys()==set(range(7))
    stats=dict(unit_fields='masks direct isolated ordinary positive work extension inactive max_radius',
               units=units,totals=target,ordinary_rays_by_p=extension,raw_row_type_counts=counts,
               retained_curves_by_p=curves,retained_root_max_E_by_p=ub,retained_small_by_r=small)
    (dest/'stats.json').write_text(json.dumps(stats,indent=2,sort_keys=True)+'\n',encoding='ascii',newline='\n')
    print('PASS',small.total(),'short,',curves.total(),'long',dict(curves))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=ROOT/'tmp/advance-joint')
    p.add_argument('--surface',type=Path,default=ROOT/'tmp/advance-root')
    p.add_argument('--dest',type=Path,default=HERE/'data')
    p.add_argument('--check-unit',choices=UNITS)
    a=p.parse_args()
    if a.check_unit:unit(a.check_unit,a.raw,a.surface)
    else:pack(a.raw,a.surface,a.dest)
