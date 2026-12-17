"""From archived exceptional inputs to clipped affine profiles.
All indices are structural. No orbit data are read from auxiliary caches.
"""
import sys,math,os,argparse,subprocess,gzip,hashlib,itertools,time
from fractions import Fraction
from pathlib import Path
from collections import Counter, namedtuple
from concurrent.futures import ThreadPoolExecutor
import archive
import complete
from complete import need,families,flags,flat,grow,line
Label=namedtuple('Label','sites axes')
Profile=namedtuple('Profile','leaf base active entry de grad fixed live wheel')
def parse(s):
    tag,*ints=s.split()
    need(tag=='A',s[:100])
    v=iter(map(int,ints))
    def take(n):return tuple(next(v) for _ in range(n))
    i=next(v);base=take(3);on=take(3);entry=next(v);de=take(3);grad=take(3)
    fixed=take(next(v));live=tuple((next(v),take(3)) for _ in range(next(v)))
    wheel=tuple(take(next(v)) for _ in range(3))
    need(next(v,None) is None and min(base)>0 and set(on)<={0,1} and entry>=0,s[:100])
    need(all(d>=g>=0 and (a or d==0) for d,g,a in zip(de,grad,on)))
    need(all(h>25 for h in itertools.chain(fixed,(h for h,c in live),*wheel)),'run length')
    need(sum(fixed)+sum(h for h,c in live)<=entry,'transient')
    for j in range(3):
        need(grad[j]+sum(c[j] for h,c in live)==de[j] and sum(wheel[j])<=grad[j],j,s[:146])
    return Profile(i,base,on,entry,de,grad,fixed,live,wheel)
def location(record):
    t,d,o,*v=map(int,record.split())
    need(len(v)==6+5*d and 0<=d<=3)
    gaps=tuple((a,m,q) for a,m,b,q,w in zip(*(v[k::5] for k in range(6,11)),strict=True))
    return Label(tuple(v[:6]),gaps)
def sample(label,p,inc):
    d=len(label.axes)
    need(len(inc)==3 and min(inc)>=0 and not any(k and not p.active[j] for j,k in enumerate(inc)))
    return grow(label.sites,label.axes,[p.base[j]-1+inc[j] for j in range(d)])
def at(p,r):
    need(r>=46)
    k=r-21
    b=p.entry-sum(h-k for h in p.fixed if h>k)
    w=[]
    for h,c in p.live:
        if h>k:b-=h-k
        if h<k:w.append((k-h,c))
    s=tuple(g-sum(h-k for h in x if h>k) for g,x in zip(p.grad,p.wheel))
    return b,s,tuple(w)
def dot(x,y):return sum(a*b for a,b in zip(x,y,strict=True))
def predict(p,r,inc):
    b,s,w=at(p,r)
    return p.entry+dot(p.de,inc),b+dot(s,inc)+sum(min(h,dot(c,inc)) for h,c in w)
def leaves(a,k,i,part):
    path=a.source/k/f'{i:04d}.txt'
    if part=='main':
        target=a.bank/k/path.name
        if not target.exists() and k=='near':
            ctr,h,s,l,*_=complete.audit_shard(k,i,path)
            if l<381637 and ctr['unresolved']==0:return []
        if a.partial and not target.exists():return None
        archive.run(a,k,i)
        return [v[2:]+'\n' for v in target.read_text(encoding='ascii').splitlines() if v.startswith('K ')]
    ctr,h,s,l,roots,inp,sha=complete.audit_shard(k,i,path)
    if not roots:return []
    out=[];failed=[]
    q=a.source/'deferred'/f'{k}-{i:04d}.txt'
    if a.partial and not q.exists():return None
    complete.validate(roots,complete.proof(None,q,inp),out.extend,q.name,failed)
    need(not failed,failed[:2])
    return out
def resolve(a,k,i,part):
    label=f'{k}-{i:04d}-{part}'
    v=leaves(a,k,i,part)
    if v is None:return None
    if not v:return (Counter(jobs=1),0,Fraction(0),0)
    data=''.join(v).encode('ascii')
    tag='input '+hashlib.sha256(data).hexdigest()+'\n'
    path=a.folder/(label+'.txt.gz')
    write=not path.exists() and a.exe
    if write:
        st=time.monotonic()
        y=subprocess.run([a.exe.resolve()],input=data,stdout=subprocess.PIPE,creationflags=flags)
        need(y.returncode==0,label,'failed',y.returncode)
        result=tag+y.stdout.decode('ascii').replace('\r\n','\n')
    else:result=gzip.decompress(path.read_bytes()).decode('ascii')
    need(result.startswith(tag),label,'input')
    rows=result.splitlines()
    text,*nums=rows[-1].split()
    n,u,b,t,r,g,h,cut,peak,m,z=map(int,nums)
    need(text=='total' and n==len(v) and r==len(rows)-2 and r<=b and cut<381637 and z>0,label)
    hits=0
    for s in rows[1:-1]:
        obj=parse(s);hits+=int(any(obj.grad))
        need(0<=obj.leaf<n and obj.entry<=peak and obj.active[int(v[obj.leaf].split()[1]):]==(0,)*(3-int(v[obj.leaf].split()[1])),label)
    need(hits==g,label,'positive')
    if write:
        path.parent.mkdir(exist_ok=True,parents=True)
        tmp=path.with_suffix('.partial')
        tmp.write_bytes(gzip.compress(result.encode('ascii'),compresslevel=6,mtime=0))
        tmp.replace(path)
        print(label,round(time.monotonic()-st,1),'s',n,'inputs',r,'kept',g,'unbounded',Fraction(m,2*z),flush=True)
    return Counter(jobs=1,leaves=n,work=u,branches=b,represented=t,kept=r,unbounded=g,top=h),cut,Fraction(m,2*z),peak
def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('bank',type=Path)
    p.add_argument('folder',type=Path)
    p.add_argument('--partial',action='store_true')
    p.add_argument('--family',choices=list(families))
    p.add_argument('--part',choices=['main','deferred'])
    p.add_argument('--jobs',type=int,default=1);p.add_argument('--exe',type=Path)
    p.set_defaults(bin=None)
    return p
def config(a):
    a.archive=a.bank
    items=[(k,i,z) for k,n in families.items() if not a.family or a.family==k
                       for i in range(n) if not a.partial or (a.source/k/f'{i:04d}.txt').exists()
                       for z in ('main','deferred') if not a.part or a.part==z]
    return items
def main():
    a=parser().parse_args();items=config(a)
    with ThreadPoolExecutor(a.jobs) as ex:
        out=[o for o in ex.map(lambda v:resolve(a,*v),items) if o is not None]
    if not a.partial:need(len(out)==len(items))
    if out:
        sumup=Counter()
        for s,*_ in out:sumup.update(s)
        print('jobs checked',len(out),'of',len(items),dict(sumup))
        print('discarded upper',max(o[1] for o in out),'base E',max(o[3] for o in out),'twice slope',max(o[2] for o in out))
    if a.partial or a.part or a.family:print('PARTIAL.')
if __name__=='__main__':main()
