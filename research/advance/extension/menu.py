"""Lossless values and one optimizer in every nonnegative cost/radius box.

From the project root (examples):
  python -B advance/extension/menu.py 8 --length 10 --exact --replay
  python -B advance/extension/menu.py 8 --length 10 --square
  python -B advance/extension/menu.py 8011 --exact --onset
  python -B advance/extension/menu.py 0 --radius 0 --length 104
"""
from __future__ import annotations
from pathlib import Path
import argparse,csv,gzip,io,json,sys,zipfile
from functools import lru_cache
HERE=Path(__file__).resolve().parent
DATA=HERE/'data'
BASE=HERE.parent/'joint'
sys.path.insert(0,str(BASE))
from solve import Curve,growing,rows

BOXES=('4x4','1x12','12x1','2x6','6x2','3x5','5x3')
def meta(index):
    g,m=divmod(index,65536)
    return BOXES[g],m

@lru_cache(None)
def positive():
    vals=tuple(growing(BASE/'data'/'positive.csv'))
    assert len(vals)==27
    return vals

@lru_cache(2)
def archive(name):
    return zipfile.ZipFile(DATA/(name+'_exact.zip'))

@lru_cache(48)
def exact_rows(name,f):
    if f>8630:return ()
    z=archive(name)
    key=str(f)+'.csv'
    if key not in z.NameToInfo:return ()
    lines=z.read(key).decode('ascii').splitlines()
    return tuple((row[0],tuple(map(int,row[1:]))) for row in csv.reader(lines))

def iter_rows(b,exact,square):
    for name in (['square'] if square else ['square','extra']):
        if exact:yield from exact_rows(name,b)
        else:
            path=BASE/'data/menu.csv.gz' if name=='square' else DATA/'extra_ceiling.csv.gz'
            for typ,v in rows(path):
                if v[0]>b:break
                yield typ,v

@lru_cache(2)
def ceiling_group(square):
    path=BASE/'data/menu.csv.gz' if square else DATA/'extra_ceiling.csv.gz'
    groups={r:[] for r in range(5,21)}
    for kind,v in rows(path):
        if kind=='C':groups[20].append(Curve.parse(v))
        if kind=='S':groups[v[1]].append(v)
    return groups

def relevant(b,r,exact,square):
    k=20 if r is None else min(20,max(5,r))
    if exact:
        for kind,v in iter_rows(b,True,square):
            if k==20 and kind=='C':yield Curve.parse(v)
            if k<20 and kind=='S' and v[1]==k:yield v
    else:
        for flag in ([True] if square else [True,False]):
            for v in ceiling_group(flag)[k]:
                if (v.f if k==20 else v[0])>b:break
                yield v

def query(b,r=None,R=None,*,exact=False,square=False,replay=False):
    if b<0 or (R is not None and R<0) or (r is not None and r<=0):raise ValueError('constraints')
    objective='E' if r is None else 'N'+str(r)
    result=dict(domain='square' if square else 'union',constraint='exact' if exact else 'ceiling',
                budget=b,radius=R,objective=objective)
    winner=None
    def offer(value,f,m,x,y,kind):
        nonlocal winner
        if R is not None and max(abs(x),abs(y))>R:return
        if winner is None or value>winner[0]:winner=(value,f,m,x,y,kind)
    for v in relevant(b,r,exact,square):
        if r is not None and r<20:
            f,k,value,m,x,y=v
            offer(0 if r<=4 else value,f,m,x,y,'short window')
        else:
            c=v
            if R is not None and c.rho>R:continue
            if c.p and r is None and R is None:
                return dict(**result,feasible=True,value='unbounded',
                            ray=dict(group=meta(c.m)[0],mask=f'0x{meta(c.m)[1]:04X}',x=c.x,y=c.y,
                                     N5=c.f,E=c.score(None,0),step_E=104*c.p))
            n=c.end(R,r)
            offer(c.score(r,n),c.f,c.m,c.x-2*n,c.y-2*n,'ordinary' if c.p else 'isolated or inactive')
    for g in positive():
        n=g.end(b,R)
        if n<0:continue
        f=g.raw[0]+g.inc[0]*n
        if exact and f!=b:continue
        offer(g.score(r,n),f,g.m,g.x-2*g.k*n,g.y-2*g.k*n,'positive')
    if not winner:return dict(**result,feasible=False)
    val,f,idx,x,y,kind=winner
    box,m=meta(idx)
    w=int(box.split('x')[0])
    ans=dict(**result,feasible=True,value=val,N5=f,mask=f'0x{m:04X}',group=box,width=w,x=x,y=y,case=kind)
    if replay:
        sys.path.insert(0,str(HERE.parents[1]/'tools'))
        import placement
        chk=placement.query(m,x,y,width=w,lengths=[r] if r else [])
        if (chk[objective]!=val or chk['N5']!=f or f>b or (exact and f!=b)
            or (R is not None and max(abs(x),abs(y))>R)):
            raise ArithmeticError(('mismatch',ans,chk))
        ans['replayed']=True
    return ans

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('budget',type=int)
    p.add_argument('--radius',type=int)
    p.add_argument('--square',action='store_true')
    p.add_argument('--exact',action='store_true')
    p.add_argument('--replay',action='store_true')
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--length',type=int)
    g.add_argument('--onset',action='store_true')
    a=p.parse_args()
    print(json.dumps(query(a.budget,a.length,a.radius,exact=a.exact,square=a.square,replay=a.replay),indent=2))
