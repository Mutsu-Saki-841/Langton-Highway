"""Enumerate and archive every first closure. A saved word has its
mandatory final W^7 removed. Give --exe to compute missing pieces.
"""
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import time,os,subprocess,hashlib,argparse,gzip,re,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'connections'))
from replay import W,PHASES
TAIL=W.encode()*7
def need(ok,*msg):
    if not ok:raise ValueError(msg)
def compress(raw):
    out=[]
    for row in raw.splitlines():
        if row.startswith((b'end ',b'cost ')):out.append(row)
        else:
            need(row.endswith(TAIL))
            out.append(row[:-728])
    return b'\n'.join(out)+b'\n'
def inspect(buf,B,j,m):
    s=buf.splitlines()
    h=s[-B-2].split()
    tag,b,k,n,q,low=h
    need(tag==b'end' and tuple(map(int,(b,k,n)))==(B,j,m) and -90<=int(low)<=0)
    f=Counter()
    for line in s[:-B-2]:
        a,d,z,t,c=line.split(b' ')
        need(int(a) in PHASES and int(d)<4 and 11<=int(z)<=B and int(t)==len(c)+728)
        f[int(z),int(d)]+=1
    out=Counter();deep={}
    for i,l in enumerate(s[-B-1:]):
        head,*row=l.split()
        e,v,w,*r=map(int,row)
        need(head==b'cost' and i==e and 0<=w<3600 and r==[f[i,k] for k in range(4)])
        out[i]=v;deep[i]=w
    return out,deep,f,int(low),int(q)
def path(a,i):return a.out/f'{i:04d}.txt.gz'
def read(p):return gzip.decompress(p.read_bytes())
def each(folder):
    for p in sorted(folder.glob('*.txt.gz')):
        for line in read(p).splitlines():
            if line.startswith(b'end '):break
            i,h,q,t,c=line.split(b' ')
            yield int(i),int(h),int(q),c
def earlier(folder,part):
    lines=gzip.decompress((folder/f'leaves-{part}.txt.gz').read_bytes()).splitlines()
    for line in lines:
        a,h,q,t,v=line.split()
        need(v.endswith(TAIL) and int(t)==len(v))
        yield int(a),int(h),int(q),v[:-728]
def crosscheck(a):
    already=ROOT.parent/'q22'
    new=sorted((p,h,q,c) for p,h,q,c in each(a.out) if q<=22)
    old=sorted(x for j in range(3) for x in earlier(already,j))
    need(new==old and len(new)==222978)
    print('same 222978 words as the independent q<=22 enumeration')
def piece(a,i):
    p=path(a,i);fresh=not p.exists()
    if fresh:
        need(a.exe,"missing",p)
        t=time.time()
        z=subprocess.run([a.exe.resolve(),str(a.budget),str(i),str(a.parts)],
                         stdout=subprocess.PIPE,check=True,
                         creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name=='nt' else 0)
        buf=compress(z.stdout)
    else:buf=read(p)
    out=inspect(buf,a.budget,i,a.parts)
    if fresh:
        tmp=p.with_suffix('.part')
        tmp.write_bytes(gzip.compress(buf,compresslevel=6,mtime=0))
        tmp.replace(p)
        print(i,round(time.time()-t,2),'s',sum(out[0].values()),'states',sum(out[2].values()),
              'words',min(out[3],0),'min',max(out[1].values()),flush=True)
    return *out,hashlib.sha256(buf).digest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    p.add_argument('--budget',type=int,default=24)
    p.add_argument('--parts',type=int,default=1024)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int)
    p.add_argument('--exe',type=Path)
    p.add_argument('--jobs',type=int,default=1)
    a=p.parse_args()
    if a.exe:a.out.mkdir(exist_ok=True,parents=True)
    tot=Counter();n=Counter();depth=Counter();least=0;allq=set()
    tags=hashlib.sha256()
    with ThreadPoolExecutor(a.jobs) as e:
        for r,d,f,h,q,digest in e.map(lambda i:piece(a,i),range(a.start,a.stop or a.parts)):
            tot.update(r);n.update(f);depth|=Counter(d)
            least=min(least,h);allq.add(q);tags.update(digest)
    need(len(allq)==1,"different prefix trees")
    print("cut count",allq.pop(),"range floor",least-40,"steps",sum(tot.values()),
          "words",sum(n.values()),'max depth',max(depth.values()))
    for b in range(a.budget+1):
        print(b,tot[b],depth[b],*(n[b,j] for j in range(4)))
    print('aggregate',tags.hexdigest())
    if a.start or (a.stop or a.parts)<a.parts:print('PARTIAL.')
    elif a.budget>=22:
        need(sum(tot[j] for j in range(23))==5097591695467)
        crosscheck(a)
if __name__=='__main__':main()
