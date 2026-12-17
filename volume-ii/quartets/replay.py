"""Cartesian verification of the four-dimensional cones and asymptotic E.
With --exe, rerun missing shards. Without it, check the stored projections.
The geometric verification is the executable, not the format checks.
"""
import argparse,subprocess,gzip,time,os,hashlib
from collections import Counter,namedtuple
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import run,patch
from run import parse,need,B,ROOT
Formula=namedtuple("Formula","group item entry n9 cap coeff")
def decode(line):
    z=tuple(map(int,line.split()))
    need(len(z)==12)
    return Formula(*z[:4],z[4:8],z[8:12])
def match(p,z):
    need((p.group,p.item)==(z.group,z.item) and 0<=p.n9<=p.entry and min(p.cap)>=5)
    need(all(u[1]<=v<=w[4] and (v-u[1])%(104*w[2])==0
             for v,u,w in zip(p.coeff,z.stats,z.cuts)))
    need(p.entry<=z.until+sum((k-1)*t[4] for k,t in zip(p.cap,z.cuts)))
def inputfile(i,folder,extras):
    if i==B:
        return b''.join(l.split(b' ',4)[4]+b'\n' for l in extras.read_bytes().splitlines())
    return gzip.decompress((folder/f'{i:03}.txt.gz').read_bytes()).replace(b'\r\n',b'\n')
def items(raw):
    for line in raw.splitlines():
        if line.startswith(b'C ') and line.split(maxsplit=5)[4]==b'0':yield run.parse(line)
def key(raw):
    return b'input '+hashlib.sha256(raw).hexdigest().encode()+b'\n'
def projected(path,raw):
    code=key(raw)
    buf=gzip.decompress(path.read_bytes())
    need(buf.startswith(code))
    for z,b in zip(items(raw),buf.splitlines()[1:-1],strict=True):
        p=decode(b);match(p,z)
        yield z,p
def verify(a,i):
    raw=inputfile(i,a.dir,a.patch)
    out=a.curves/f'{i:03d}.txt.gz'
    head=key(raw)
    t=time.monotonic()
    fresh=a.exe and (a.compare or not out.exists())
    if fresh:
        q=subprocess.run([a.exe.resolve()],input=raw,creationflags=
                         subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name=='nt' else 0,
                         stdout=subprocess.PIPE)
        need(q.returncode==0,i)
        buf=head+q.stdout.replace(b'\r\n',b'\n')
        if out.exists():need(gzip.decompress(out.read_bytes())==buf,"second run",out)
    else:buf=gzip.decompress(out.read_bytes())
    need(buf.startswith(head))
    data=buf.splitlines()
    tag,count,steps,expanded,off=data[-1].split()
    x,y,z,h=map(int,(count,steps,expanded,off))
    need(tag==b'checked' and x==len(data)-2)
    n=0;length=0;volume=0;d=0;delayed=0
    for l in raw.splitlines():
        if l.startswith(b'end '):continue
        r=parse(l)
        length+=r.until
        if r.parent or r.rc:continue
        n+=1;v=decode(data[n]);match(v,r)
        volume+=r.until+sum((j-1)*b[4] for b,j in zip(r.cuts,v.cap))
        d=max(d,abs(v.n9-r.n9-sum((j-1)*b[2] for b,j in zip(r.stats,v.cap))))
        delayed+=int(v.entry!=r.entry+sum((j-1)*c for j,c in zip(v.cap,v.coeff)))
    need((x,y,z,h)==(n,length,volume,d),i)
    if fresh:
        if not out.exists():
            out.parent.mkdir(parents=True,exist_ok=True)
            tmp=out.with_suffix('.part')
            tmp.write_bytes(gzip.compress(buf,compresslevel=6,mtime=0))
            tmp.replace(out)
        print(i,round(time.monotonic()-t,1),'s',x,'rank 4 tests',y,'steps',d,'N9',delayed,'E changes',flush=True)
    return Counter(cones=n,steps=length,expanded=volume,nonlinear_E=delayed),d,hashlib.sha256(buf).digest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',type=Path,default=ROOT/'records')
    p.add_argument('--curves',type=Path,default=ROOT/'curves')
    p.add_argument('--patch',type=Path,default=ROOT/'residues.txt')
    p.add_argument('--exe',type=Path);p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int,default=B+1)
    p.add_argument('--compare',action='store_true')
    a=p.parse_args()
    if a.start or a.stop!=B+1:print("PARTIAL.")
    else:list(patch.verify(patch.roots(a.dir),a.patch.read_bytes().splitlines()))
    total=Counter();s=hashlib.sha256();peak=0
    with ThreadPoolExecutor(a.jobs) as pool:
        for item,largest,d in pool.map(lambda i:verify(a,i),range(a.start,a.stop)):
            total.update(item);peak=max(peak,largest);s.update(d)
    print(dict(total),'max adjustment N9',peak);print('aggregate',s.hexdigest())
if __name__=='__main__':main()
