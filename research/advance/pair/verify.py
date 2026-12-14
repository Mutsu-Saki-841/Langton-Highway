"""Validate the proposed envelope, the breakpoints and the inverse API."""
from pathlib import Path
from itertools import pairwise
import json
from extrema import sharp,minimum,optimizers,synthesize,profile,P,DIR

def limit(key,r):
    return profile(key,r,(r+103)//104 if P[key]['grow'] else 0)

def main():
    assert __debug__
    keys={(len(d['seed']),tuple(map(tuple,d['seed']))):k for k,d in P.items() if k!='three'}
    retained=[]
    for line in (DIR/'census.txt').read_text().splitlines():
        if line.startswith('S '):
            m,r,y,*_=map(int,line.split()[1:])
            assert sharp(m,r)==y
        if not line.startswith('C '):continue
        vals=list(map(int,line.split()[1:]))
        m,x,y,u,v=vals[:5]
        key=keys.get((m,((x,y),(u,v))[:m]))
        sl,it,n=vals[13:16]
        w=list(zip(vals[16::3],vals[17::3],vals[18::3]))
        assert len(w)==n and w[0][0]==20 and w[-1][2]==sl
        assert w[-1][1]==sl*w[-1][0]+it and sl<=(2 if m==1 else 5)
        for (r,h,d),(s,l,f) in pairwise(w):
            assert r<s and h+(s-r)*d==l and d>f
        if not key:
            assert m==2 and (x,y,u,v)==(-109,-90,-85,93) and sl==4
        else:
            retained.append(key)
            assert sl==len(P[key]['grow']) and it==P[key]['E']-sum(a+1 for a in P[key]['grow'])
        # Values and one-step slopes on both sides of every possible breakpoint.
        points={a[0] for a in w}|{5739,5740,18624,18625,94046,94047,10**30}
        for k in P.keys()-{'three'}:
            points.update(l+1 for l,_ in P[k]['hist'])
        for r in sorted({z+j for z in points for j in (-1,0,1) if z+j>=20}):
            s,l,d=max(a for a in w if a[0]<=r)
            h=l+(r-s)*d
            if key:assert limit(key,r)==h
            assert h<=sharp(m,r)
            assert (h==sharp(m,r))==(key in [v['family'] for v in optimizers(m,r)])
    assert sorted(retained)==sorted(set(P)-{'blank','three'})
    assert [(sharp(m,5),sharp(m,9),sharp(m,10)) for m in range(3)]==[
        (199,3794,4542),(2850,46989,56163),(7501,122604,146154)]
    assert synthesize(10,146155)['parameter']==68
    points=[*range(1,1001),5739,5740,18623,18624,18625,94046,94047,10**20]
    for r in points:
        if r>=5:assert sharp(0,r)<sharp(1,r)<sharp(2,r) and sharp(3,r) is None
        else:assert sharp(3,r)==0 and minimum(r,1) is None
        for n in {0,1,*[sharp(m,r)+j for m in range(3) for j in (0,1)]}:
            v=synthesize(r,n)
            m=v['minimum']
            if m is None:
                assert r<5 and n>0
                continue
            assert (not m or sharp(m-1,r)<n) and v['defects']>=n
            assert v['prefix_length']==v['entry']+r-1
    print('PASS profiles, retained curves, complete switching list and inverse')
    for r in [5,6,7,8,9,10,14,20,21,25,72,99,104,975,5739,5740,18624,18625,94046,94047,10**9]:
        print(r,*(sharp(m,r) for m in range(3)))

if __name__=='__main__':main()
