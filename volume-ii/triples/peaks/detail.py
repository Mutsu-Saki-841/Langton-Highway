"""Replay every retained seed, including all unexported inverse branches.

Build triples/spectrum/expand.cpp with -DRADII -DBOTH -DDETAIL.
The executable checks that every visited fragment/layer has multiplicity
one. It emits unabridged A data for *every* P line.  Independently check
the deletion rule, the P-grid, and Q fields, including all long endpoints.
Use the root directory and one process. No cached result is consumed.
"""
from collections import Counter
import argparse
import gzip
import hashlib
from pathlib import Path
import subprocess
import precision, sections
from sections import f,need

def unpack(p,head):
    lines=gzip.decompress(p.read_bytes()).splitlines()
    need(len(lines)>=2 and lines[0]+b'\n'==head and lines[-1].startswith(b'total '),p)
    return lines[1:-1],tuple(map(int,lines[-1].split()[1:]))
def ceiling(p):
    # At r=1411 all capped contributions are at most (1390-h)_+.
    # A growing standard run then costs exactly 1390-h relative to E0.
    need(not any(p.grad))
    return p.entry-sum(max(h-1390,0) for h in p.fixed)+sum(1390-h for h,c in p.live)
def tally(p,x):
    return p.entry-sum(max(h-x,0) for h in p.fixed)-sum(max(h-x,0) for h,c in p.live)
def one(a,k,i,b,hashall):
    label=f'{k}-{i:04d}-{b}'
    name=label+'.txt.gz'
    v=sections.leaves(a,k,i,b)
    if not v:
        need(not (a.directory/name).exists(),label)
        return Counter(empty=1)
    original,head=sections.auth(v)
    raw=subprocess.run([str(a.exe)],input=original,stdout=subprocess.PIPE,
                 check=True,creationflags=sections.flags).stdout.replace(b'\r\n',b'\n')
    hashall.update(label.encode('ascii')+b'\n'+head+hashlib.sha256(raw).digest())
    *new,footer=raw.splitlines()
    need(footer.startswith(b'total '),label)
    allcounts=tuple(map(int,footer.split()[1:]))
    P,c=unpack(a.directory/name,head)
    need(len(c)==len(allcounts)==11 and c[0]==len(v) and allcounts[2]==allcounts[4]
         and c[:4]==allcounts[:4] and c[5:7]==allcounts[5:7] and c[8:]==allcounts[8:],label,c,allcounts)
    need([s for s in new if not s.startswith(b'A ')]==P,'P or W/G mismatch',label)
    sections.check_body(b'\n'.join(P).decode('ascii'),v,c)
    P=[s[2:] for s in P if s.startswith(b'P ')]
    full=[s for s in new if s.startswith(b'A ')]
    need(len(P)==len(full)==c[2],label)
    if b!='extra':
        A,ac=unpack(a.folder/name,head)
        Q,qc=unpack(a.ratings/name,head)
        need(ac==c and qc==allcounts and len(Q)==len(P),'archive length',label)
    else:
        need(not (a.folder/name).exists() and not (a.ratings/name).exists())
        A=[];Q=None
    need(len(A)==c[4])
    keep=0;high=0
    for index,(base,ap) in enumerate(zip(P,full,strict=True)):
        need(ap.startswith(b'A '+base+b' '),label,index)
        p=f.parse(ap.decode('ascii'))
        if keep<len(A) and ap==A[keep]:keep+=1
        else:
            need(not any(p.grad),label,index,'lost unbounded profile')
            h=ceiling(p)
            need(0<=h<381637,label,index,'lost target',h)
            high=max(h,high)
        if Q is not None:
            t=precision.parse(Q[index])
            need(p[:6]==t[:6] and p.live==t.live and
                 tuple(sorted(p.fixed+(0,0,0),reverse=True)[:3])==t.fixed
                 and (tally(p,25),tally(p,119))==t.value[17:19],
                 label,index,'incompatible Q',p,t)
    need(high==c[7] and keep==len(A),label,high,c[7],keep,len(A))
    return Counter(files=1,leaves=len(v),cases=len(P),retained=keep,
                   skipped=len(P)-keep,max_skip=high,Q=len(Q) if Q else 0,
                   steps=c[1],represented=c[3])
def main():
    p=argparse.ArgumentParser(description=__doc__)
    precision.arguments(p)
    p.add_argument('--exe',type=Path,required=True)
    p.add_argument('--sample',help='one input such as inner-0720-deferred')
    a=p.parse_args()
    a.bank=a.archive;a.exe=a.exe.resolve()
    need(not a.partial)
    H=hashlib.sha256()
    if a.sample is not None:
        k,i,b=a.sample.split('-')
        need(0<=int(i)<sections.families[k] and b in ('main','extra','deferred'))
        print('sample',a.sample,dict(one(a,k,int(i),b,H)),H.hexdigest())
        return
    total=Counter()
    for k,n in sections.families.items():
        for i in range(n):
            for b in ('main','extra','deferred'):
                r=one(a,k,i,b,H)
                high=r.pop('max_skip',0)
                total.update(r)
                total['max_skip']=max(high,total['max_skip'])
            if (i+1)%100==0 or i+1==n:print(k,i+1,'of',n,dict(total),flush=True)
    need(total['files']==len(list(a.directory.glob('*.txt.gz'))))
    need(total['leaves']==478307 and total['cases']==1320973 and total['Q']==1013384
         and total['retained']==231337 and total['max_skip']<381637)
    print('all expanded',dict(total))
    print('aggregate sha256',H.hexdigest())
if __name__=='__main__':main()
