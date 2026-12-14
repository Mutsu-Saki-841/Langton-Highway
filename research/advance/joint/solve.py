"""Exact two-constraint maximum and one witness, all nonnegative integer B,R.

  python -B advance/joint/solve.py 630000 1000000 10926771
  python -B advance/joint/solve.py 0 0 10
  python -B advance/joint/solve.py 305 1000000000 --onset --replay

The third number is the length r. Use --onset instead to maximize E.
Except for the optional replay, only the files under data/ are needed.
"""
from __future__ import annotations
import argparse,csv,gzip,json,sys
from dataclasses import dataclass
from pathlib import Path
HERE=Path(__file__).resolve().parent

@dataclass(frozen=True,slots=True)
class Growth:
    m:int
    x:int
    y:int
    k:int
    e:int
    delay:int
    mobile:tuple[int,...]
    fixed:tuple[int,...]
    raw:tuple[int,...]
    inc:tuple[int,...]
    def end(self,B,R):
        n=(B-self.raw[0])//self.inc[0]
        if R is not None:n=min(n,(R-max(-self.x,-self.y))//(2*self.k))
        return n
    def score(self,r,n):
        if r is None:return self.e+self.delay*n
        if r<=4:return 0
        if r<104:return self.raw[r-5]+self.inc[r-5]*n
        return (self.e+self.delay*n-sum(max(0,t+1-r) for t in self.fixed)
                -sum(max(0,t+104*self.k*n+1-r) for t in self.mobile))

def growing(file):
    with file.open('r',encoding='ascii',newline='') as h:
        rows=(tuple(map(int,row)) for row in csv.reader(h))
        increments={}
        for _ in range(2):
            k,*inc=next(rows);increments[k]=tuple(inc)
        for m,x,y,k,e,t,p,*a in rows:
            j=p+1+a[p]
            yield Growth(m,x,y,k,e,t,tuple(a[:p]),tuple(a[p+1:j]),tuple(a[j:]),increments[k])

@dataclass(frozen=True,slots=True)
class Curve:
    f:int
    m:int
    x:int
    y:int
    rho:int
    base:int
    p:int
    mobile:tuple[int,...]
    terms:tuple[int,...] # (L,c), decreasing L
    @classmethod
    def parse(cls,fields):
        f,m,x,y,a,p,*v=fields
        t=tuple(z for i in range(len(v)-2,p-1,-2) for z in v[i:i+2])
        return cls(f,m,x,y,max(abs(x),abs(y)),a,p,tuple(v[:p]),t)
    def end(self,R,r):
        if self.p==0:return 0
        if R is None:
            if r is None:raise ValueError('unbounded onset')
            return max(0,(r-self.mobile[0]+103)//104)
        return (R-self.rho)//2
    def score(self,r,n):
        if r is None:return self.base+sum(self.mobile)+104*n*self.p
        z=self.base+self.p*r
        for i in range(0,len(self.terms),2):
            L=self.terms[i]
            if L<r:break
            z-=self.terms[i+1]*(L-r+1)
        for a in self.mobile:
            if a+104*n>=r:break
            z-=r-a-104*n
        return z

def rows(file):
    op=gzip.open if file.suffix=='.gz' else open
    with op(file,'rt',encoding='ascii',newline='') as h:
        for line in h:
            vals=line.strip().split(',')
            yield vals[0],tuple(map(int,vals[1:]))

class Joint:
    def __init__(self,source=HERE/'data',raw=None):
        self.growth=list(growing(source/'positive.csv'))
        self.long=[]
        self.short={r:[] for r in range(5,20)}
        for typ,v in rows(raw or source/'menu.csv.gz'):
            if typ=='S':
                f,r,y,m,x0,y0=v
                self.short[r].append((f,max(abs(x0),abs(y0)),y,m,x0,y0))
            elif typ=='C':self.long.append(Curve.parse(v))
        if not self.long or len(self.growth)!=27:raise ValueError('incomplete data')
    def possible(self,B,R,r,positive=True):
        # Rows are sorted by cost. A missing radius is allowed at finite lengths.
        if r is not None and r<20:
            for f,rad,y,m,x0,y0 in self.short[max(5,r)]:
                if f>B:break
                if R is not None and rad>R:continue
                yield (y if r>=5 else 0,f,m,x0,y0,'small window')
        else:
            for c in self.long:
                if c.f>B:break
                if R is not None and c.rho>R:continue
                n=c.end(R,r)
                yield (c.score(r,n),c.f,c.m,c.x-2*n,c.y-2*n,
                       'ordinary' if c.p else 'isolated or inactive')
        if positive:
            for g in self.growth:
                j=g.end(B,R)
                if j>=0:
                    yield (g.score(r,j),g.raw[0]+j*g.inc[0],g.m,g.x-2*g.k*j,g.y-2*g.k*j,
                           'short ray' if g.k==1 else 'long ray')
    def query(self,B,R,r,positive=True):
        if B<0 or R is not None and R<0 or r is not None and r<=0:
            raise ValueError('budgets and radii must be nonnegative, lengths positive')
        out={'budget':B,'radius':R,'objective':'E' if r is None else 'N'+str(r)}
        if R is None and r is None and B>=199:
            return {**out,'feasible':True,'value':'unbounded'}
        winner=max(self.possible(B,R,r,positive),key=lambda z:z[0],default=None)
        if winner is None:return {**out,'feasible':False}
        val,f,m,x,y,case=winner
        return dict(**out,feasible=True,value=val,N5=f,mask=f'0x{m:04X}',x=x,y=y,case=case)

def verify(solution):
    if not solution['feasible'] or solution['value']=='unbounded':
        raise ValueError('no single witness for this result')
    sys.path.insert(0,str(HERE.parents[1]/'tools'))
    from placement import query
    x=solution['x'];y=solution['y'];R=solution['radius'];w=solution['objective']
    vals=query(int(solution['mask'],16),x,y,lengths=[] if w=='E' else [int(w[1:])])
    if not ((R is None or max(abs(x),abs(y))<=R) and vals['N5']==solution['N5']<=solution['budget']
            and vals[w]==solution['value']):
        raise ArithmeticError('replay mismatch')
    return True

def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('B',type=int);p.add_argument('R',type=int)
    p.add_argument('r',type=int,nargs='?')
    p.add_argument('--onset',action='store_true')
    p.add_argument('--replay',action='store_true')
    args=p.parse_args()
    if args.onset!=(args.r is None):p.error('supply a length or --onset')
    out=Joint().query(args.B,args.R,args.r)
    if args.replay and out['feasible']:out['verified']=verify(out)
    print(json.dumps(out,indent=2))

if __name__=='__main__':
    # Trusted offline CLI. Do not change the conversion policy on import.
    import sys
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    cli()
