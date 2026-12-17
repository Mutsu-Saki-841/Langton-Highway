"""Resolve the full-dimensional exceptional cones modulo lower-dimensional faces."""
from collections import Counter
from pathlib import Path
from itertools import product
from math import gcd,prod,lcm
import subprocess,os,hashlib,argparse
import run
from run import need,ROOT,B

def roots(folder,partial=False):
    records={}
    for i in range(B):
        f=folder/f'{i:03}.txt.gz'
        if partial and not f.exists():continue
        for z in run.read(f)[:-1]:
            if z.split(maxsplit=5)[4]==b'0':continue
            p=run.parse(z)
            need(not p.parent and (p.group,p.item) not in records,p)
            records[p.group,p.item]=p
    return records
def shift(s,axes,k):
    z=list(s)
    for (a,m,h),j in zip(axes,k,strict=True):
        v=j*h*(2 if a>0 else -2)
        for i in range(4):
            if m>>i&1:z[2*i]+=v;z[2*i+1]+=v*(1 if abs(a)==1 else -1)
    return tuple(z)
def options(z):
    return tuple(v[:3] for v in z.cuts)
def call(proc,key,sites,axes):
    data=(*key,*sites,*[t for u in axes for t in u])
    proc.stdin.write((' '.join(map(str,data))+'\n').encode('ascii'));proc.stdin.flush()
    result=proc.stdout.readline().replace(b'\r\n',b'\n')
    need(result.startswith(b'C '),data)
    return result
def codes(axes,z):
    stride=options(z)
    need(all(a==b and m==r and h>=1 and q>=1 for (a,m,h),(b,r,q) in zip(axes,stride,strict=True)))
    sizes=tuple(q//gcd(q,h) for (a,m,h),(b,r,q) in zip(axes,stride))
    nxt=tuple((a,m,lcm(q,h)) for (a,m,h),(b,r,q) in zip(axes,stride))
    return sizes,nxt
def make(roots,proc):
    def visit(key,s,axes,level):
        need(level<16,'too many stages',key)
        for off in [0,24,96,224,384]:
            k=[(off+h-1)//h for a,m,h in axes]
            t=shift(s,axes,k)
            b=call(proc,key,t,axes)
            z=run.parse(b)
            if z.rc:continue
            yield (' '.join(map(str,k))+' ').encode()+b
            size,nxt=codes(axes,z)
            it=product(*(range(n) for n in size));next(it)
            for y in it:yield from visit(key,shift(t,axes,y),nxt,level+1)
            return
        raise ValueError(('unresolved',key,s,axes,z))
    for key,z in sorted(roots.items()):
        yield from visit(key,z.sites,options(z),0)
def verify(roots,rows,proc=None):
    # Explicit stack. Every disjoint nonzero class of a node feeds one child.
    seq=iter(rows)
    for key,old in sorted(roots.items()):
        stack=[(old.sites,options(old))]
        while stack:
            s,axes=stack.pop()
            *sk,row=next(seq).split(b' ',4)
            k=tuple(map(int,sk))
            need(len(k)==4 and min(k)>=0)
            t=shift(s,axes,k)
            z=run.parse(row);run.check(z,patch=True)
            need(z.sites==t and z.rc==0 and (z.group,z.item)==key and z.slot==-1)
            if proc:
                check=call(proc,key,t,axes)
                need(row.strip()==check.strip(),key,'replay')
            size,nxt=codes(axes,z)
            yield z,axes,nxt,k
            n=prod(size)
            for v in range(n-1,0,-1):
                steps=[]
                for j in reversed(size):
                    v,b=divmod(v,j);steps.append(b)
                stack.append((shift(t,axes,steps[::-1]),nxt))
    need(next(seq,None)==None,'extra certificates')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',type=Path,default=ROOT/'records')
    p.add_argument('--out',type=Path,default=ROOT/'residues.txt')
    p.add_argument('--partial',action='store_true')
    p.add_argument('--exe',type=Path)
    p.add_argument('--make',action='store_true')
    a=p.parse_args()
    ex=roots(a.dir,a.partial)
    if a.partial:
        print('PARTIAL.')
        need(not a.make or a.out.resolve().parent!=ROOT.resolve())
    print('roots',len(ex),flush=True)
    proc=None
    if a.exe:proc=subprocess.Popen([a.exe.resolve()],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name=='nt' else 0)
    try:
        if a.make:
            need(proc)
            raw=b''.join(make(ex,proc))
        else:raw=a.out.read_bytes().replace(b'\r\n',b'\n')
        result=Counter();cost=0;off=0
        for z,s,t,k in verify(ex,raw.splitlines(),None if a.make else proc):
            result[tuple(u[2] for u in s),tuple(u[2] for u in t)]+=1
            cost+=z.until
            off+=int(any(k))
        print('leaves',sum(result.values()),'steps',cost,'positive shifts',off)
        print('multiplicities',sorted(result.items()))
        print('sha256 LF',hashlib.sha256(raw).hexdigest())
        if a.make:a.out.write_bytes(raw)
        if not a.exe:print('Only the partitions have been checked.')
    finally:
        if proc:
            proc.stdin.close();proc.stdout.close()
            need(proc.wait()==0)
if __name__=='__main__':main()
