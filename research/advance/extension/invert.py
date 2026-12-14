"""High-cost inversion in the union. --check certifies thresholds by enumeration."""
from __future__ import annotations
import argparse,csv,gzip,itertools,json,math,sys
from collections import defaultdict,Counter
from pathlib import Path
from menu import DATA,HERE,BOXES,meta
sys.path.insert(0,str(HERE.parent/'budget'))
from decode import Decoder,Base

def records():
    d=Decoder()
    with gzip.open(DATA/'extra_high.csv.gz','rt') as h:
        for line in h:
            m,x,y,e,p,b,*scores=map(int,line.split(','))
            if b>=3795:d.fixed[b].append(Base(m,x,y,e,b,int(p>0),104*p,0,tuple(scores),(0,)*14))
    return d

def absorb(group):
    g=sorted(group)
    if len(g)==1 and not g[0][4]:return 'point',g[0][:3]
    m,x,y,e,v=g[0]
    if (v and sum(bool(z[4]) for z in g)==1 and
        all(z[:3]==(m,x+2*i,y+2*i) for i,z in enumerate(g))):
        return 'ray',g[-1][:3]
    return None

def preimage(b,r,k,e=None,d=None):
    if not (b>=3795 and 6<=r<=19):raise ValueError('require b>=3795 and 6<=r<=19')
    if d is None:d=records()
    g=[]
    for z,n in d.eligible(b):
        if z.score(r,n)!=k:continue
        m,x,y,t=z.placed(n)
        step=z.delay if z.ordinary else 0
        if e is not None:
            if step==0:
                if t!=e:continue
            elif e<t or (e-t)%step:continue
            else:m,x,y,t=z.placed((e-t)//step)
            step=0
        g.append((m,x,y,t,step))
    result=[]
    def save(kind,q):
        m,x,y=q
        box,k=meta(m)
        result.append(dict(kind=kind,group=box,mask=f'0x{k:04X}',x=x,y=y))
    a=absorb(g) if g else None
    if a:save(*a)
    else:
        for z in sorted(g):save('ray' if z[4] else 'point',z[:3])
    return result

def first_meeting(e,s,f,t):
    if not s and not t:return e if e==f else None
    if not t:return f if f>=e and (f-e)%s==0 else None
    if not s:return e if e>=f and (e-f)%t==0 else None
    g=math.gcd(s,t)
    if (e-f)%g:return
    n=((f-e)//g*pow(s//g,-1,t//g))%(t//g)
    a=e+n*s
    return a+max(0,-((a-f)//math.lcm(s,t)))*math.lcm(s,t)

def verify_invisible():
    sys.path.insert(0,str(HERE.parents[1]/'tools'))
    from placement import query,trace
    same=[]
    for m in (0xa31,0xab1):
        seed={(-72+i,-34) for i in range(12) if m>>i&1}
        s,e,dx,dy,bits,poses=trace(seed)
        assert (s,e,dx,dy)==(187093,187089,-2,-2)
        x,y=-65,-34
        assert not any((u,v)==(x,y) for u,v,h in poses[:s])
        assert all(u-x!=v-y or u<x or (u-x)%2 for u,v,h in poses[s:s+104])
        same.append(bits)
        vals=query(m,-72,-34,width=12,lengths=[6,18])
        assert [vals[k] for k in ('E','N5','N6','N10','N18')]==[187089,5109,20145,100385,163283]
    assert same[0]==same[1]

def verify(write):
    assert __debug__
    d=records()
    from lanes import stationary
    stationary(d)
    verify_invisible()
    last=Counter();different=Counter()
    high=Counter()
    meetings=[]
    sets={}
    bad=Counter();best=Counter()
    det=Counter()
    for b in range(3795,8631):
        pool=list(d.eligible(b))
        for z,n in pool:
            if not z.step:high['rays' if z.ordinary else 'singletons']+=1
        for i,((a,m),(c,n)) in enumerate(itertools.combinations(pool,2)):
            u,v=a.placed(m),c.placed(n)
            first=first_meeting(u[3],a.delay if a.ordinary else 0,v[3],c.delay if c.ordinary else 0)
            if first is None:continue
            same=tuple(r for r in range(6,20) if a.score(r,m)==c.score(r,n))
            meetings.append([b,first,*u[:3],*v[:3],*same])
            for r in same:bad[r]=b
        for r in range(6,20):
            obs=defaultdict(list)
            for z,n in pool:obs[z.score(r,n)].append((*z.placed(n),z.delay if z.ordinary else 0))
            for v,g in obs.items():
                if len(g)==1 and not g[0][-1]:continue
                verdict=absorb(g)
                if verdict is None:
                    last[r]=b
                    if len({z[0] for z in g})>=2:different[r]=b
                    sets[r]=[b,v,*map(list,sorted(g)[:2])]
                elif b>=5110:
                    det[r]+=1
                    best[r]+=len(g)-1
    assert len(d.growing)==27
    out=dict(costs_checked=[3795,8630],inventory=high,intersecting_onsets=len(meetings),
             E_injective_from=1+max(z[0] for z in meetings),
             after_adding_E={r:bad[r]+1 for r in range(6,20)},
             mask_and_lane_from={r:(None if r==11 else last[r]+1) for r in range(6,20)},
             mask_from={r:(None if r==11 else different[r]+1) for r in range(6,20)},
             rays_from_5110=det,prefix_points=best,final_obstructions=sets,meetings=meetings)
    pretty=json.dumps(out,indent=2,sort_keys=True)+'\n'
    target=DATA/'inversion.json'
    if write:target.write_text(pretty,encoding='ascii')
    else:assert target.read_text(encoding='ascii')==pretty
    for k,v in out.items():
        if k not in ('meetings','final_obstructions'):print(k,v)
    print('PASS all progression intersections and bins')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('values',type=int,nargs='*',metavar='INT',help='b r N_r [onset]')
    p.add_argument('--check',action='store_true')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    if a.check or a.write:verify(a.write)
    else:
        if len(a.values) not in (3,4):p.error('supply b r N_r [onset]')
        print(json.dumps(preimage(*a.values),indent=2))
