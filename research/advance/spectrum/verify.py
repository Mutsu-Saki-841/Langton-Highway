"""Independent integer arithmetic, all public optima, and optional rebuild.

Run without -O. To independently regenerate the variable-lookahead search,
give --replay /path/to/spectrum --jobs 8. To replay every fixed-time witness
at the originally recorded enumeration bases, add --full.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
import sys,subprocess,tempfile
from query import rows,best,query,DIR,index,counts,ways

def arithmetic():
    top=267794
    period=6240
    limit=top+3*period
    table=defaultdict(lambda:[0]*limit)
    terms=Counter()
    lines=0
    for m,e,a,b,n in rows():
        assert n>0 and m in (1,2) and 0<=e<top and 5>=a>=b>=0
        terms[m,a,b]+=n
        table[m,a,b][e]+=n
        lines+=1
    assert lines==144757
    assert terms=={(1,0,0):2036,(1,1,0):21,(1,2,0):1,
          (2,0,0):2274567,(2,1,0):76535,(2,2,0):5482,
          (2,3,0):636,(2,4,0):21,(2,5,0):1,(2,1,1):448,
          (2,2,1):43,(2,2,2):14,(2,3,2):1}
    assert sum(Fraction(n,2*104*104*a*b) for (_,a,b),n in terms.items() if b)==Fraction(2839,129792)
    data=[[0]*limit for _ in range(3)]
    data[0][9977]=1
    for (m,a,b),row in table.items():
        for v in [a,b]:
            if not v:continue
            inc=104*v
            for i in range(inc,limit):row[i]+=row[i-inc]
        for i,x in enumerate(row):data[m][i]+=x
    total=[sum(z) for z in zip(*data)]
    for name,row,expected in [('one',data[1],(208,106259)),('two',data[2],(6240,top)),('all',total,(6240,top))]:
        for d in range(1,period+1):
            if period%d==0 and all(row[i+2*d]+row[i]==2*row[i+d] for i in range(top,top+period)):
                break
        onset=1+max(i for i in range(top) if row[i+2*d]+row[i]!=2*row[i+d])
        assert (d,onset)==expected
        print(name,'least eventual quasi-period and first valid index',d,onset)
        if name=='two':
            slope=[row[i+period]-row[i] for i in range(top,top+period)]
            assert all(x==slope[i%208] for i,x in enumerate(slope))
            assert all(any(x!=slope[(i+j)%period] for i,x in enumerate(slope)) for j in range(1,208))
            assert {i%104 for i in range(top,top+period) if row[i+period]==row[i]}=={49}
            assert {row[i] for i in range(top,top+period) if i%104==49}=={385,386,387,395,396,397}
    missing=[i for i,n in enumerate(total) if not n]
    assert len(missing)==359 and missing[-1]==954
    assert total[955]==6
    assert all(total[top+j+period]>=total[top+j] for j in range(period))
    assert {e%104 for e in range(106259,106259+208) if data[1][e]}=={
        2,3,13,14,19,26,27,31,36,42,43,62,66,68,71,88,89,91,92,95,103}
    assert data[1][106258]==1 and data[1][106362]==0
    for e in range(top+period):
        r=best(e)
        if total[e]:
            assert r['minimum']==next(k for k in range(3) if data[k][e])
        else:assert r['minimum']>=3
    for e in [0,162,954,955,9977,106258,106259,267793,267794,*range(19,top,1013)]:
        assert counts(e)==[v[e] for v in data]
    assert all(ways(i*104,a,b)==sum((i-a*x)%b==0 for x in range(i//a+1))
               for i in range(141) for a in range(1,6) for b in range(1,a+1))
    return missing

def small(missing,exe,jobs):
    assert list(map(int,(DIR/'targets.txt').read_text().split()))==missing
    selected={};saved=[]
    remain=missing
    with tempfile.TemporaryDirectory() as tmp:
        inputs,results=[Path(tmp)/k for k in ('targets','results')]
        for m in range(3,14):
            words=(DIR/f'a{m}.txt').read_text().splitlines()
            _,cap,look,n,cand,tries,hit,last=words[-1].split()
            assert int(cap)==m
            if exe:
                inputs.write_text(' '.join(map(str,remain)))
                subprocess.run([str(exe),cap,look,str(jobs),str(inputs),str(results)],check=True)
                assert words==results.read_text().splitlines()
            dropped=[];next_set=[]
            assert len(words)==len(remain)+1
            for e,line in zip(remain,words):
                t,k,h,*a=map(int,line.split())
                assert e==t and m==k
                if h:
                    assert len(a)==2*m
                    selected[e]=m
                    dropped.append(e)
                else:
                    assert not a
                    next_set.append(e)
            remain=next_set
            saved.append((len(dropped),max(remain,default=-1)))
            assert saved[-1]==(int(hit),int(last))
        assert not remain
    assert saved==[(193,210),(62,136),(42,61),(6,57),(10,46),(6,39),
        (7,35),(11,31),(11,13),(6,6),(5,-1)]
    assert {e for e,m in selected.items() if m==13}=={1,2,4,5,6}
    assert all(query(e)['minimum']==m for e,m in selected.items())
    assert [tuple(map(int,s.split())) for s in (DIR/'table.txt').read_text().splitlines()]==[
        (e,o['minimum'],o['minimum_seed_count']) for e in range(955) for o in [query(e)]]
    print('PASS all 955 exact-time optima, 359 beyond mass two, last obstruction 954')

def direct(full):
    sys.path.insert(0,str(DIR.parent/'normal'))
    from gaps import trace,Gap,lift
    fixed,rays,extra=index()
    assert len(fixed)==1782+2492 and len(rays)==126
    for e,(seed,n) in extra.items():
        assert len(trace(seed,limit=3000)[0])==e
    total=0
    for (m,d,res),(seed,e,f,b,c) in rays.items():
        a=1 if abs(f)==1 else -1
        sign=1 if f>0 else -1
        z=[(x+a*y)*sign for x,y in seed]
        lo=max([0]+[v for i,v in enumerate(z) if not b>>i&1])
        hi=min(v for i,v in enumerate(z) if b>>i&1)
        g=Gap(a,sign,lo,hi,1)
        p=trace(seed,limit=150000)
        out=lift(seed,[g],*p)
        assert (e,m,d,res)==(out.e,len(seed),len(out.shifts),e%(104*d))
        assert out.cuts[0]['cut']==c
        total+=e
    assert max(v[1] for k,v in rays.items() if k[0]==2)==2852
    for (m,e),(seed,_,*_) in fixed.items():
        if full or e in (162,310,954,955,2852,106258):
            assert len(trace(seed,limit=150000)[0])==e
            total+=e
    print('PASS base and gap checks. Entries replayed sum to',total)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--replay',type=Path)
    cli.add_argument('--jobs',type=int,default=4)
    cli.add_argument('--full',action='store_true')
    a=cli.parse_args()
    small(arithmetic(),a.replay.resolve() if a.replay else None,a.jobs)
    direct(a.full)
    print('PASS')
