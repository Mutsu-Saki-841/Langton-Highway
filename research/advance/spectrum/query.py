"""Earliest permanent entry prescribed as an arbitrary nonnegative integer.

Returns the least initial mass, one exact optimal seed and optionally the
number of distinct infinite readings at that mass and among up to two cells.
"""
from pathlib import Path
from functools import cache
from math import gcd
import argparse,json,sys

DIR=Path(__file__).resolve().parent
PAIR=DIR.parent/'pair'

@cache
def index():
    fixed={}
    large={}
    for s in (DIR/'witnesses.txt').read_text().splitlines():
        m,d,r,e,x,y,u,v,f,b,c=map(int,s.split())
        record=([(x,y),(u,v)][:m],e,f,b,c)
        if d:
            large[m,d,r]=record
        else:
            fixed[m,e]=record
    other={}
    for m in range(3,14):
        for s in (DIR/f'a{m}.txt').read_text().splitlines():
            if s.startswith('#'):continue
            e,_,n,*a=map(int,s.split())
            if n:other[e]=(list(zip(a[::2],a[1::2])),n)
    return fixed,large,other

def best(e):
    if type(e)!=int or e<0:raise ValueError('need an integer e >= 0')
    if e==9977:return dict(entry=e,minimum=0,sites=[])
    small,rays,finite=index()
    for m in (1,2):
        if (m,e) in small:
            return dict(entry=e,minimum=m,sites=small[m,e][0])
        for d in (1,2):
            obj=rays.get((m,d,e%(104*d)))
            if not obj or obj[1]>e:continue
            base,start,f,b,c=obj
            step=(2 if f>0 else -2)
            vec=(step,step if abs(f)==1 else -step)
            n=(e-start)//(104*d)
            sites=[(x+vec[0]*n,y+vec[1]*n) if b>>i&1 else (x,y)
                   for i,(x,y) in enumerate(base)]
            return dict(entry=e,minimum=m,sites=sites,base=base,base_entry=start,
                        cut=c,axis=f,mask=b,periods_per_increment=d,increments=n)
    seed,n=finite[e]
    return dict(entry=e,minimum=len(seed),sites=seed)

def rows():
    with (PAIR/'census.txt').open(encoding='ascii') as f:
        for line in f:
            if line.startswith('G '):yield tuple(map(int,line.split()[1:]))

def ways(t,a,b):
    if t<0:return 0
    if not a:return int(t==0)
    if t%104:return 0
    t//=104
    if not b:return int(t%a==0)
    g=gcd(a,b)
    if t%g:return 0
    t,a,b=t//g,a//g,b//g
    # Solve a*x+b*y=t using the smallest possible residue for x.
    x=0 if b==1 else (pow(a,-1,b)*t)%b
    return max(0,1+(t-a*x)//(a*b))

@cache
def grouped():
    g={}
    for m,e,a,b,n in rows():g.setdefault(e%104,[]).append((m,e,a,b,n))
    return g

def counts(e):
    """Numbers of readings with exactly 0,1,2 initially black sites read."""
    if e<0:raise ValueError('entry cannot be negative')
    by=[int(e==9977),0,0]
    for m,t,a,b,n in grouped()[e%104]:
        by[m]+=n*ways(e-t,a,b)
    return by

def query(e):
    out=best(e)
    by=counts(e)
    out['readings_upto_two']=sum(by)
    out['readings_by_essential_mass_0_1_2']=by
    m=out['minimum']
    out['minimum_seed_count']=by[m] if m<=2 else index()[2][e][1]
    return out

def main():
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('e',nargs='+',type=int)
    cli.add_argument('--quick',action='store_true',help='omit counts, skip the census')
    args=cli.parse_args()
    if min(args.e)<0:cli.error('entry times must be nonnegative')
    run=best if args.quick else query
    for e in args.e:print(json.dumps(run(e),indent=2))

if __name__=='__main__':main()
