"""Decode all three dimensions of the *two*-site first-contact partition.
The first stage contributes a cover and proposed cutting levels only.
All active cuts are checked again by the new search.
"""
import argparse,csv,gzip,hashlib,itertools,sys,struct,io
from pathlib import Path

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import parents

def checked(p,expected):
    raw=p.read_bytes()
    if p.suffix=='.gz':raw=gzip.decompress(raw)
    raw=raw.replace(b'\r\n',b'\n')
    parents.require(hashlib.sha256(raw).hexdigest()==expected,p)
    return io.StringIO(raw.decode('ascii'))

def push(x,y,a,n):
    r=2*n if a>0 else -2*n
    return (x+r,y+(r if abs(a)==1 else -r))
def shift(p,a,k):
    h,m=a
    return tuple(v for j in range(2)
                 for v in (push(*p[2*j:2*j+2],h,k) if m&(1<<j) else p[2*j:2*j+2]))

def make(base,out):
    pa=list(csv.DictReader(checked(base/'parents.csv',
        '4ee2c0f1ca0a534c6d75e75bdb4562a4addda876a977662b7f00e40d9ce39be0')))
    ch=csv.reader(checked(base/'children.csv.gz',
        'c883c9110e916669dd0fcd0dc3a51029d46b6a161f5384b5a96b6a3056a2f7fe'))
    parents.require(next(ch)==['t1','t2','x2','y2','code'])
    cuts=[z.split()[1:] for z in checked(base.parent/'pair'/'census.txt',
        '56d46c95abf7c753002d676d0f0d79298f66bcf38feed263e6351c95fe6d13dd') if z.startswith('Q ')]
    bins=[bytearray(),bytearray(),bytearray()]
    counts=[0]*3
    def job(p,*dims):
        d=len(dims)
        for h,m,c in dims:
            parents.require(c>0 and abs(h) in (1,2) and m in (1,2,3))
        bins[d].extend(struct.pack('<10h',*p,*itertools.chain.from_iterable(dims),*([0]*(6-3*d))))
    def single(p,a,ints):
        k=next(ints)
        parents.require(k in range(47))
        for i in range(k):job(shift(p,a,i))
        job(shift(p,a,k),(*a,next(ints)))
    for i,(r,g,(t,items)) in enumerate(zip(pa,cuts,itertools.groupby(ch,key=lambda z:z[0]),strict=True)):
        parents.require(t==r['t1'] and int(g[0])==i)
        ints=iter(map(int,g[1:]))
        moving=int(r['c'])>0
        h=(1 if r['dx']==r['dy'] else 2)*(1 if int(r['dx'])>0 else -1)
        for _,_,x,y,z in items:
            p=int(r['x1']),int(r['y1']),int(x),int(y)
            if not moving and z=='L':
                job(p); counts[0]+=1
            elif not moving or z in ('L','R'):
                parents.require(moving or z=='l')
                a=(-1,1 if z=='L' else 3) if moving else (h,2)
                single(p,a,ints); counts[1]+=1
            else:
                parents.require(z in ('M','l','r'))
                a=(-1,3 if z=='r' else 1)
                b=(-1,3) if z=='M' else (h,2)
                k=next(ints)
                parents.require(k in (0,8,16,32))
                q=shift(p,a,k)
                job(shift(q,b,k),(*a,next(ints)),(*b,next(ints)))
                for j in range(k):single(shift(p,a,j),b,ints)
                for j in range(k):single(shift(q,b,j),a,ints)
                counts[2]+=1
        parents.require(next(ints,None) is None)
    parents.require(counts==[1883320,70819,506])
    for d,(v,n) in enumerate(zip(bins,[2274567,82675,506])):
        parents.require(len(v)==20*n)
        print(d,n,hashlib.sha256(v).hexdigest())
        if out:
            out.mkdir(exist_ok=True,parents=True)
            (out/f'd{d}.bin').write_bytes(v)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path)
    p.add_argument('--pair',type=Path,default=parents.BASE)
    args=p.parse_args()
    make(args.pair,args.out)
