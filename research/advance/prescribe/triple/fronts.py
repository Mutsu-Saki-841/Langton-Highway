"""Recreate and use the affine residue tables of the single wave.

The reference roots are those of ../wave-cross after strict contraction.
All parameters q are nonnegative integers. The public queries need only
the compressed data and the standard library.
"""
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
import argparse,gzip,struct,sys
HERE=Path(__file__).resolve().parent
WAVES=HERE.parent/'wave-cross'
sys.path.insert(0,str(WAVES))
import wave_api as api
import wave_query as bank

INDEX=HERE/'fronts.bin.gz'
SINGLE=HERE/'supplement.txt'
EXTRA=HERE/'supplement.idx'
PAIR=struct.Struct('<II')
INF=2**32-1
CHECKSUM='d74e1fb9478490c7b6f7b3240fd155444134eabba4ecbef800aaf1f764c7933d'


def check(v,*message):
    if not v:raise ValueError(message or 'certificate mismatch')


def step(r):return api.rates()[min(r,45)]


def lower(r):
    return 18000 if r<=15 else 22000 if r<=25 else 29000 if r<=45 else 32000 if r<=200 else 50000


def rows(f):
    return tuple(tuple(map(int,z.split()))for z in Path(f).read_bytes().splitlines())


@lru_cache(maxsize=1)
def slab():
    data=gzip.decompress(INDEX.read_bytes())
    out={};p=0
    for r in range(11,201):
        end=p+PAIR.size*step(r)
        out[r]=memoryview(data)[p:end]
        p=end
    check(p==len(data),'length of progression index')
    return out


@lru_cache(maxsize=1)
def extras():
    seeds=rows(SINGLE)
    d={(r,a):(n,i,h)for r,a,n,i,h in rows(EXTRA)}
    return seeds,d


def basepoint(r,n):
    """Root and multiplier from the 11..200 table, if present."""
    if not 11<=r<=200:return None
    d=step(r)
    a,i=PAIR.unpack_from(slab()[r],PAIR.size*(n%d))
    if a==INF or n<a:return None
    return i,(n-a)//d


def build(row,p,r,n,t,label,i):
    e=bank.expand(row,t)
    sites=list(zip(e[0:6:2],e[1:6:2]))
    return dict(r=r,n=n,sites=sites,entry=e[6],phase=p,mass=3,method=label,row=i,copies=t)


def witness(r,n):
    z=basepoint(r,n)
    if z is not None:
        i,t=z
        s=bank.bank()[i]
        return build(s.row,s.phase,r,n,t,'single',i)
    if 201<=r:
        z=bank.locate(r,n)
        if z is not None:
            i,t=z
            s=bank.bank()[i]
            return build(s.row,s.phase,r,n,t,'single',i)
    if 46<=r<=1412:
        seeds,extra=extras()
        z=extra.get((r,n%1780))
        if z is not None:
            a,i,h=z
            if n>=a:return build(seeds[i],h,r,n,(n-a)//1780,'additional',i)
    return None


def profiles(executable,jobs,cache):
    roots=tuple(x.row for x in bank.bank())
    check(len(roots)==42376)
    if cache:
        b=Path(cache).read_bytes().replace(b'\r\n',b'\n')
    else:
        b=api.run_raw(executable,roots,jobs)
    check(sha256(b).hexdigest()==CHECKSUM,'recalc physical profiles using wavecheck')
    out=api.decode(roots,b)
    check(all(p.phase==q.phase for p,q in zip(out,bank.bank(),strict=True)))
    check(min(l for p in bank.bank()for l in p.X)==2838,'marked spans')
    return out


def verify(executable,jobs=2,write=False,cache=None):
    tables=profiles(executable,jobs,cache)
    data=bytearray()
    miss=[]
    money=0
    # Below length 201 every marked standard interval is active.
    base=[p.prices[40]for p in tables]
    change=[p.root[9]-1+len(p.lengths) for p in tables]
    finish=[[]for _ in range(201)]
    for i,p in enumerate(tables):
        for k in p.lengths:
            if k<=200:finish[k].append(i)
    for r in range(11,201):
        d=step(r)
        costs=[p.prices[r-5]for p in tables]if r<45 else base
        best=[INF]*d;idx=[0]*d
        for i,a in enumerate(costs):
            j=a%d
            if a<best[j]:best[j]=a;idx[j]=i
        for j,(a,i)in enumerate(zip(best,idx)):
            data.extend(PAIR.pack(a,i))
            if a==INF:miss.append((r,j))
            else:money=max(money,a)
        if r>=45:
            for i,c in enumerate(change):base[i]+=c
            for i in finish[r]:change[i]-=1
    print('11..200 absent residue classes',miss,'highest finite base',money)
    check(money==178337 and len(miss)==9)
    for r in range(201,1413):miss.extend((r,x)for x in bank.conditions(r)[1])
    check(len(miss)==313)
    extra=api.verify(executable,SINGLE,jobs)
    check(all(t-s+1>=1412 for z in extra for s,t,k in z.spans if k==624))
    print('additional certified roots',len(extra),'entry sum',sum(z.E for z in extra))
    keep=[]
    for r,j in miss:
        ok=[(p.N(r),k,p.phase)for k,p in enumerate(extra)if p.N(r)%1780==j]
        if ok:keep.append((r,j,*min(ok)))
    text=''.join(' '.join(map(str,w))+'\n'for w in keep).encode('ascii')
    print('recovered classes',len(keep),'highest base',max(w[2]for w in keep))
    check(len(keep)==88)
    if write:
        INDEX.write_bytes(gzip.compress(bytes(data),mtime=0))
        EXTRA.write_bytes(text)
    check(EXTRA.read_bytes().replace(b'\r\n',b'\n')==text,'supplement')
    check(gzip.decompress(INDEX.read_bytes())==data,'index')
    print('PASS')


if __name__=='__main__':
    opt=argparse.ArgumentParser(description=__doc__)
    opt.add_argument('wavecheck',type=Path)
    opt.add_argument('--jobs',type=int,default=2)
    opt.add_argument('--write',action='store_true')
    opt.add_argument('--verified-profiles',help='reuse previously checked wavecheck plaintext with recorded digest')
    a=opt.parse_args()
    verify(a.wavecheck,a.jobs,a.write,a.verified_profiles)
