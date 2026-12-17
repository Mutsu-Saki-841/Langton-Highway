"""Exact top-dimensional weights of four contacts. No floating point.
Every line is a Cartesian placement ordered by contact, with four
outward moves, one per independent gap. The leading box conditions
admit a unimodular triangulation by permutations of the four gaps.
"""
from functools import lru_cache
from itertools import permutations
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import prod,factorial
from pathlib import Path
import hashlib,argparse
import run,patch
from run import ROOT,need,B
@lru_cache(None)
def cells(am):
    # z_i >=0. For parallel bands a larger mask is closer to the origin.
    # h_i in [0,1] is the cumulative gap at cut i for axis 1, one minus
    # the cumulative gap for axis 2. Ties of equal masks can be broken
    # in either order. Each step z>=0 becomes a comparison of h's.
    n=len(am)
    chain={};parent=[-1]*n
    for i,(a,m) in enumerate(am):
        need(abs(a) in (1,2) and 0<m<1<<n)
        chain.setdefault(a,[]).append(i)
    for a,ids in chain.items():
        ids.sort(key=lambda i:-am[i][1])
        for i,j in zip(ids,ids[1:]):
            need(am[i][1]&am[j][1]==am[j][1])
            parent[j]=i
        if -a in chain:need(not(am[ids[0]][1]&am[chain[-a][0]][1]))
    def vertex(bits):
        v=[]
        for i,(a,m) in enumerate(am):
            s=(bits>>i)&1
            u=(bits>>parent[i])&1 if parent[i]>=0 else int(abs(a)==2)
            v.append((s-u)*(1 if abs(a)==1 else -1))
        if min(v)<0:return None
        if any(sum(v[i] for i,(a,m) in enumerate(am) if m>>j&1)>1 for j in range(n)):return None
        return tuple(v)
    vs={b:vertex(b) for b in range(1<<n)}
    pieces=[]
    for order in permutations(range(n)):
        b=0;corners=[vs[0]]
        for i in order:
            b|=1<<i;corners.append(vs[b])
        if None not in corners:pieces.append(tuple(corners))
    used={v for w in pieces for v in w}
    need(pieces and used==set(vs.values())-{None})
    # All feasible 0/1 z-vertices must occur.
    good={tuple((b>>i)&1 for i in range(n)) for b in range(1<<n)
          if all(sum((b>>i)&(m>>j)&1 for i,(a,m) in enumerate(am))<=1 for j in range(n))}
    need(used==good)
    return tuple(pieces)
def shape(z):
    return tuple((a,m) for a,m,q,*_ in z.cuts)
def vertices(c,coef):
    return tuple(sorted(sum((w*b for w,b in zip(coef,v) if b),F()) for v in c))
def aggregate(d,key,t):
    d[key]+=t
    if not d[key]:del d[key]
def polynomial(knots):
    """P(S>=x) on x>0 as sum c_i,d * (i-x)_+^d (normalized).
    S is the linear functional at a uniform point of a 4-simplex."""
    deg=4
    def part(y):
        a,b=y[0],y[-1]
        if a==b:
            import math
            return {(a,deg-len(y)+1):F(math.comb(deg,len(y)-1))} if a else {}
        d=defaultdict(F)
        for r,j in [(y[1:],1),(y[:-1],-1)]:
            for k,w in part(r).items():aggregate(d,k,j*w/(b-a))
        return d
    return part(knots)
def sets(dir,limit):
    # Inclusion of incomplete roots is intentionally prohibited.
    for i in range(limit):
        for s in run.read(dir/f'{i:03d}.txt.gz')[:-1]:
            if s.startswith(b'C '):
                yield run.parse(s)
def report(a):
    base=Counter()
    for z in sets(a.dir,a.stop):
        base[shape(z),tuple(u[2] for u in z.cuts),z.slot,bool(z.rc)]+=1
    tot=F();no=F();vol=Counter();per=Counter();classes=Counter()
    for (am,qs,slot,exception),mult in base.items():
        order_count=len(cells(am))
        weight=F(mult*order_count,384*prod(qs))
        vol[slot]+=weight
        tot+=weight
        if exception:no+=weight
        per[order_count]+=mult
        classes[tuple(qs)]+=mult
    print('layout',sum(per.values()),'orders',sorted(per.items()))
    print('weights',*sorted(vol.items()),'total',tot,'exceptions',no)
    print('strides',sorted(classes.items()))
    if a.base:return
    errors={(z.group,z.item):z for z in sets(a.dir,a.stop) if z.rc}
    def leaves():
        for z in sets(a.dir,a.stop):
            if not z.rc:yield z,patch.options(z)
        for z,_,axes,_ in patch.verify(errors,a.patch.read_bytes().splitlines()):yield z,axes
    distribution=Counter();w=F();survival=Counter();replaced=defaultdict(F)
    mixed=Counter();faces=Counter()
    for z,axes in leaves():
        s=tuple(j[2] for j in axes)
        am=shape(z)
        elements=cells(am)
        wt=F(len(elements),384*prod(s))
        if z.slot<0:replaced[z.group,z.item]+=wt
        w+=wt
        hits=tuple(v for count,other,v,h in z.stats)
        lo=tuple(p for a,m,p,*rest in z.cuts)
        if any(hits):
            rates=tuple(F(t,2*u) for t,u in zip(hits,lo))
            mixed[sum(bool(x) for x in hits)]+=1
            faces[tuple(t for t in rates if t)]+=wt
            for c in elements:distribution[vertices(c,rates)]+=wt/len(elements)
        else:need(not any(g for _,g,v,h in z.stats))
    for key,z in errors.items():
        need(replaced[key]==F(len(cells(shape(z))),384*prod(u[2] for u in z.cuts)))
    need(w==tot)
    print('matched',len(errors),'mixed',sorted(mixed.items()))
    ms=sum(distribution.values(),F())
    print('weight unbounded N9',ms,'of',tot,'probability',ms/tot,'nodes',len(distribution))
    print('mean',sum(sum(u)*q for u,q in distribution.items())/(5*tot))
    print('upper endpoint',max((v[-1] for v in distribution),default=0))
    print('nonzero rate vectors',*sorted(faces.items()))
    for t,b in distribution.items():
        for key,u in polynomial(t).items():aggregate(survival,key,b*u/tot)
    need(sum(a**d*v for (a,d),v in survival.items())==ms/tot)
    need(sum(a**(d+1)*v/(d+1) for (a,d),v in survival.items())==sum(sum(u)*q for u,q in distribution.items())/(5*tot))
    print('tail law for x>0, sum of c*(a-x)_+^j')
    print('a j c')
    for (a0,d),v in sorted(survival.items()):print(a0,d,v)
    if a.table:
        raw=''.join(' '.join(map(str,(*t,b)))+'\n' for t,b in sorted(distribution.items()))
        a.table.write_bytes(raw.encode())
        print('raw positive simplex table sha256',hashlib.sha256(raw.encode()).hexdigest())
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',type=Path,default=ROOT/'records')
    p.add_argument('--stop',type=int,default=B)
    p.add_argument('--base',action='store_true')
    p.add_argument('--patch',type=Path,default=ROOT/'residues.txt')
    p.add_argument('--table',type=Path)
    a=p.parse_args()
    if a.stop!=B:print('PARTIAL.')
    report(a)
if __name__=='__main__':main()
