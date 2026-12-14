"""Recompute every witness retained in the two v2 optimization tables.

Build replay.cpp and pass its executable as the only positional argument.
The replay program receives only unique triples mask,x,y. It emits the first
standard tail and every finite maximal match length >=20 from a direct run.
No radius or budget limit is sent to the child. All checks use integers.
"""
from __future__ import annotations
import argparse,csv,sys,subprocess,tempfile
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/name) for name in ('joint','global')]
from query import Table,A,X
from solve import Joint,growing

def anchor(m,x,y,j=0,k=1):
    return m,x-2*k*j,y-2*k*j

def sample(keys,binary):
    totals=0
    seen=set()
    with tempfile.TemporaryFile(mode='w+t',encoding='ascii') as f:
        f.writelines('%d %d %d\n'%key for key in sorted(keys))
        f.seek(0)
        with subprocess.Popen([str(binary.resolve())],stdin=f,stdout=subprocess.PIPE,text=True,encoding='ascii') as child:
            for row in csv.reader(child.stdout):
                m,x,y,s,e,*values=map(int,row)
                key=m,x,y
                lo=tuple(values[:16])
                h=Counter(dict(zip(values[16::2],values[17::2])))
                assert key in keys and key not in seen and 0<=e<=s<600000
                seen.add(key)
                totals+=s+104
                assert len(values)==16+2*len(h)
                assert e-sum((l-19)*n for l,n in h.items())==lo[-1]
                yield key,(lo,e,h)
            assert child.wait()==0
    assert len(seen)==len(keys)
    print('steps',totals,flush=True)

def count(obs,r):
    d,e,h=obs
    if r<=20:return d[r-5]
    return e-sum(max(0,l-r+1)*n for l,n in h.items())

def run(binary,t,j,gs):
    shorts={}
    def addshort(f,r,v,k):
        assert f<=v and 5<=r<=19
        q=shorts.setdefault(k,{})
        assert q.get(5,f)==f and q.get(r,v)==v
        q[5]=f;q[r]=v
    long=[]
    if t:
        for f,k in t.low.items():addshort(f,5,f,anchor(*k))
        for r,a in t.short.items():
            for f,v,k in a:addshort(f,r,v,anchor(*k))
        for c in t.items:
            m,x,y,n=c.key
            z=anchor(m,x,y,max(n,0))
            assert (n<0)==(c.p>0)
            hist=Counter(dict(zip(c.knots[::2],c.knots[1::2])))
            long.append((z,c.f,c.a,c.p,hist,None))
    if j:
        for r,a in j.short.items():
            for f,rad,v,m,x,y in a:addshort(f,r,v,(m,x,y))
        for c in j.long:
            h=Counter(dict(zip(c.terms[::2],c.terms[1::2])))
            long.append(((c.m,c.x,c.y),c.f,c.base,c.p,h,Counter(n-1 for n in c.mobile)))
    early={X(b)[:3]:b for b in range(225,285)}
    keys=set(shorts)
    keys.update(early)
    for k,f,a,p,h,mobile in long:
        keys.add(k)
        if p:keys.update(anchor(*k,s) for s in (1,5))
    for g in gs:
        keys.update(anchor(g.m,g.x,g.y,s,g.k) for s in (0,1,4,5))
    print('placements',len(keys),'short',len(shorts),'long',len(long),'positive',len(gs),flush=True)
    # Only keep the long-run records in memory.
    keep=set(early)
    for k,_,_,p,_,_ in long:
        keep.add(k)
        if p:keep.update(anchor(*k,s) for s in (1,5))
    for g in gs:keep.update(anchor(g.m,g.x,g.y,s,g.k) for s in (0,1,4,5))
    obs={}
    for k,z in sample(keys,binary):
        for r,v in shorts.get(k,{}).items():assert count(z,r)==v,(k,r,v,count(z,r))
        if k in keep:obs[k]=z
    for k,f,a,p,h,mobile in long:
        lo,e,t0=obs[k]
        assert h<=t0 and lo[0]==f
        gs0=t0-h
        assert gs0.total()==p and e-sum((l+1)*n for l,n in gs0.items())==a,(k,f,a,p)
        if mobile is not None:assert gs0==mobile
        if not p:continue
        for s in (1,5):
            dec,et,tt=obs[anchor(*k,s)]
            assert dec==lo and et==e+104*s*p
            assert tt==h+Counter({l+104*s:n for l,n in gs0.items()})
    for k,b in early.items():
        z=obs[k]
        assert z[1]==220*b-37653
        assert all(count(z,r)==A(b,r) for r in range(5,105))
        assert Counter({l:n for l,n in z[2].items() if l>=104})==Counter({104*b-23165:1})
    for g in gs:
        for s in (0,1,4,5):
            z=obs[anchor(g.m,g.x,g.y,s,g.k)]
            assert z[1]==g.score(None,s)
            assert all(count(z,r)==g.score(r,s) for r in range(5,105))
            actual=Counter({l:n for l,n in z[2].items() if l>=104})
            assert actual==Counter(g.fixed)+Counter(l+104*g.k*s for l in g.mobile)
    print('PASS direct replay of all supplied witnesses')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions must be enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('executable',type=Path)
    p.add_argument('--scope',choices=('all','global','joint','positive'),default='all')
    a=p.parse_args()
    t=Table() if a.scope in ('global','all') else None
    j=Joint() if a.scope in ('joint','all') else None
    run(a.executable,t,j,list(growing(HERE.parent/'joint/data/positive.csv')))

