"""Joint scaling law of entry time and length-nine defects, conditional
on four actual contacts. Two triangulations, exact rational arithmetic.
"""
from fractions import Fraction as Q
from itertools import product
from math import prod
from collections import Counter,defaultdict
from pathlib import Path
import hashlib,argparse
import replay,area,volume,run,patch
from run import ROOT,need,B

def inventory(a):
    compact=Counter();total=0;extra=0
    # Each item weighs 1/(product of forward residue strides). The
    # change per added *actual* layer uses its own seam width.
    probes=patch.verify(patch.roots(a.dir),a.patch.read_bytes().splitlines())
    for i in range(B+1):
        original=replay.inputfile(i,a.dir,a.patch)
        for z,p in replay.projected(a.curves/f'{i:03d}.txt.gz',original):
            if i==B:
                v,t,w,k=next(probes)
                need(z==v);stride=tuple(x[2] for x in w);extra+=1
            else:stride=tuple(x[2] for x in z.cuts)
            compact[area.shape(z),stride,tuple(x[2] for x in z.cuts),
                    p.coeff,tuple(s[2] for s in z.stats)]+=1
            total+=1
    need(next(probes,None) is None)
    print('certified cones',total,'including',extra,'revised, distinct tuples',len(compact))
    return compact
def dots(elt,E,N):
    return tuple(sorted((volume.dot(v,E),volume.dot(v,N)) for v in elt))
def poly(dist,a,b):
    out=Counter()
    for u,t in dist.items():
        knots=tuple(sorted(a*e+b*n for e,n in u))
        for k,y in area.polynomial(knots).items():area.aggregate(out,k,t*y)
    return out
def rawmoment(dist):
    res=[Q() for _ in range(5)]
    for u,p in dist.items():
        E,N=tuple(zip(*u))
        res[0]+=p*sum(E)/5;res[1]+=p*sum(N)/5
        res[2]+=p*(sum(E)**2+volume.dot(E,E))/30
        res[3]+=p*(sum(N)**2+volume.dot(N,N))/30
        res[4]+=p*(sum(E)*sum(N)+volume.dot(E,N))/30
    return res
def tail(tab,x):
    return sum((c*(a-x)**j for (a,j),c in tab.items() if a>x),Q())
def partition(counts,secondary=None):
    law=Counter();other=Counter();total=Q()
    for (am,stride,actual,de,d9),n in counts.items():
        t=Q(n,384*prod(stride))
        E=tuple(Q(d,2*j) for d,j in zip(de,actual))
        N=tuple(Q(d,2*j) for d,j in zip(d9,actual))
        geom=area.cells(am)
        mask=tuple(m for a,m in am)
        second=volume.masks(mask)
        need(len(geom)==sum(u for s,u in second))
        for c in geom:law[dots(c,E,N)]+=t
        for c,u in second:other[dots(c,E,N)]+=t*u
        total+=len(geom)*t
    print('volume',total,'atoms of simplex mixture',len(law),len(other))
    for tbl in (law,other):
        need(sum(tbl.values())==total)
        for k in tbl:tbl[k]/=total
    m=rawmoment(law)
    need(m==rawmoment(other))
    print('means E, N9',*m[:2])
    print('second moments E^2, N9^2, E*N9',*m[2:])
    print('covariance',m[4]-m[0]*m[1])
    print('endpoints',*(max(u[j] for z in law for u in z) for j in (0,1)))
    print('mass on N9/R=0',sum(t for u,t in law.items() if all(n==0 for e,n in u)))
    for a,b in [(1,0),(0,1),(1,1),(97,271)]:
        t=poly(law,a,b)
        need(t==poly(other,a,b))
        for j in range(3):
            test=sum((v*w**(d+j)*[Q(1),Q(1,d+1),Q(2,(d+1)*(d+2))][j] for (w,d),v in t.items()),Q())
            ans=[sum(h for u,h in law.items() if any(a*e+b*n for e,n in u)),
                 a*m[0]+b*m[1],a*a*m[2]+b*b*m[3]+2*a*b*m[4]][j]
            need(test==ans)
        if (a,b) in ((1,0),(0,1)):
            print('marginal tail',a,b,'for x>0, (endpoint,power,coefficient)')
            for (w,d),v in sorted(t.items()):print(w,d,v)
    E=poly(law,1,0);N=poly(law,0,1)
    for x,y in [(52,0),(104,0),(200,0),(0,Q(1,2)),(0,25),(96,1),(113,12),(208,50)]:
        u=volume.query(law.items(),x,y)
        need(u==volume.query(other.items(),x,y))
        if y==0:need(u==tail(E,x))
        if x==0:need(u==tail(N,y))
        print('joint check',x,y,u,float(u))
    if secondary:save(secondary,other)
    return law
def save(out,law):
    raw=''.join(' '.join(map(str,(*(v for p in u for v in p),t)))+'\n'
                for u,t in sorted(law.items())).encode('ascii')
    if out:out.write_bytes(raw)
    else:need((ROOT/'joint.txt').read_bytes().replace(b'\r\n',b'\n')==raw)
    print('sha256 LF',hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',type=Path,default=ROOT/'records')
    p.add_argument('--curves',type=Path,default=ROOT/'curves')
    p.add_argument('--patch',type=Path,default=ROOT/'residues.txt')
    p.add_argument('--out',type=Path)
    p.add_argument('--pulling',type=Path,help='also export the independent triangulation')
    a=p.parse_args()
    law=partition(inventory(a),a.pulling)
    save(a.out,law)
if __name__=='__main__':main()
