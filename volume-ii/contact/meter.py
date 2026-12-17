"""Reconstruct first-visit costs from the already certified cones.
The last integer in each group is a diagnostic for the prefix up to the
last contact. The full-horizon law uses only the first, total count.
"""
import argparse,gzip,sys,os,subprocess,time,hashlib
from pathlib import Path
from collections import namedtuple
ROOT=Path(__file__).resolve().parent
Q=ROOT.parent/'quartets'
sys.path.insert(0,str(Q))
import run,patch
from run import need
flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
Row=namedtuple('Row','n direction sites hits cuts strides')

def pair_rows():
    raw=(ROOT.parent/'triples'/'table.txt').read_bytes().replace(b'\r\n',b'\n')
    need(hashlib.sha256(raw).hexdigest()=='d2b8212920155f0a985423e1dcdc2abee5c93c5c2ccf488c9c6c35af244a7b12')
    count=0
    for s in raw.splitlines():
        if s.startswith(b'P '):
            a=[0]+list(map(int,s.split()[1:]))
            need(len(a)==33 and a[1]==count and not a[4])
            cuts=tuple((a[i],a[i+1],1,a[i+2]) for i in (11,14))
            yield Row(a[24],a[25],tuple(a[5:9]),tuple(a[20:22]),cuts,(1,1))
            count+=1
    need(count==506)

def form(z,h=()):
    k=len(z.first)
    c=tuple(v[:4] for v in z.cuts[:k])
    need(not z.rc)
    return Row(z.until,z.terminal,z.sites,z.first,c,h or tuple(t[2] for t in c))

def rows(i):
    if i==-1:
        yield from pair_rows()
        return
    if i==run.B:
        data=(Q/'residues.txt').read_bytes()
        for z,before,current,off in patch.verify(patch.roots(Q/'records'),data.splitlines()):
            yield form(z,tuple(v[2] for v in current))
        return
    for s in run.read(Q/'records'/f'{i:03d}.txt.gz')[:-1]:
        if s.startswith(b'P ') or s.split(maxsplit=5)[4]==b'0':
            yield form(run.parse(s))

def inp(z):
    d=len(z.hits)
    q=[d,z.n,z.direction]
    for i,t in enumerate(z.hits):q.extend((z.sites[2*i],z.sites[2*i+1],t))
    for c in z.cuts:q.extend(c)
    return (' '.join(map(str,q))+'\n').encode('ascii')

def check(i,rr,src):
    tag,n,t=src[-1].split()
    need(tag==b'done' and int(n)==len(rr)==len(src)-1 and int(t)==sum(z.n for z in rr),i,'footer')
    for j,(z,data) in enumerate(zip(rr,src[:-1],strict=True)):
        row,end,*p=map(int,data.split())
        d=len(z.hits);top=1<<d
        need(row==j and 0<=end<top and len(p)%4==0)
        where=set();tab=[]
        for k in range(0,len(p),4):
            r,m,c,b=p[k:k+4]
            need(0<=r<d and 0<=m<top and not m>>r&1 and 0<=b<=c and c and (r,m) not in where)
            where.add((r,m));tab.append((r,m,c,b))
        need({r for r,m in where}==set(range(d)))
        yield z,end,tuple(tab)

def piece(i,folder,exe=None,force=False):
    rr=list(rows(i))
    data=b''.join(map(inp,rr))
    key=b'input '+hashlib.sha256(data).hexdigest().encode()+b'\n'
    path=folder/('pairs.gz' if i==-1 else f'{i:03d}.txt.gz')
    new=exe and (force or not path.exists())
    if new:
        x=subprocess.run([exe.resolve()],input=data,check=True,stdout=subprocess.PIPE,creationflags=flags)
        raw=key+x.stdout.replace(b'\r\n',b'\n')
        if path.exists():need(gzip.decompress(path.read_bytes())==raw,i,'replay')
    else:raw=gzip.decompress(path.read_bytes())
    need(raw.startswith(key),'wrong input',i)
    vals=list(check(i,rr,raw[len(key):].splitlines()))
    if new and not path.exists():
        path.parent.mkdir(exist_ok=True,parents=True)
        tmp=path.with_suffix('.part')
        tmp.write_bytes(gzip.compress(raw,compresslevel=6,mtime=0));tmp.replace(path)
    return vals,hashlib.sha256(raw).digest()

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--exe',type=Path)
    a.add_argument('--out',type=Path,default=ROOT/'records')
    a.add_argument('--compare',action='store_true')
    a.add_argument('--start',type=int,default=-1)
    a.add_argument('--stop',type=int,default=run.B+1)
    o=a.parse_args()
    need(-1<=o.start<o.stop<=run.B+1 and (o.exe or not o.compare))
    dig=hashlib.sha256()
    num=[0]*5;work=[0]*5
    for i in range(o.start,o.stop):
        t=time.monotonic()
        items,s=piece(i,o.out,o.exe,o.compare)
        dig.update(s)
        for z,_,_ in items:
            d=len(z.hits);num[d]+=1;work[d]+=z.n
        if o.exe:print(i,len(items),round(time.monotonic()-t,3),'s',flush=True)
    print('families',*num,'steps',*work,'hash',dig.hexdigest())
    if o.start!=-1 or o.stop!=run.B+1:print('PARTIAL')
    else:
        need(num==[0,0,506,13759,448546])
        print('OK')
