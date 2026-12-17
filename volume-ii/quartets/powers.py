"""Recover the full positive-ray mixture for fixed defect window lengths.
Input work: only mixed cones; prepare the complete quartet data first.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from functools import lru_cache
import sys,os,subprocess,gzip,argparse,hashlib
from math import prod
import area,run,patch
from run import ROOT,need,B
W=b'10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
V=F(2804307,1280)

def inputs():
    for i in range(B):
        for t in run.read(ROOT/'records'/f'{i:03d}.txt.gz')[:-1]:
            if not t.startswith(b'C '):continue
            z=run.parse(t)
            if z.rc or not any(k[1] for k in z.stats):continue
            yield t,z,tuple(k[2] for k in z.cuts)
    rest=(ROOT/'residues.txt').read_bytes().splitlines()
    for row,(z,s,t,k) in zip(rest,patch.verify(patch.roots(ROOT/'records'),rest),strict=True):
        if any(k[1] for k in z.stats):yield row.split(b' ',4)[4],z,tuple(c[2] for c in t)

@lru_cache(None)
def prices(w):
    q=len(w)
    need(q>0 and w==min(w[j:]+w[:j] for j in range(q)))
    d=(w+w).find(w,1)
    need(d==q,'nonprimitive root',d,q)
    ns=tuple(sum((w+w)[j:j+r] not in W*2 for j in range(q)) for r in range(1,22))
    bad=[j for j in range(q) if (w+w)[j:j+21] not in W*2]
    need(bad and q>=21 and ns[:4]==(0,0,0,0))
    gaps=tuple(sorted(b-a-1 for a,b in zip(bad,bad[1:]+[bad[0]+q]) if b>a+1))
    need(sum(gaps)+ns[-1]==q)
    return ns,gaps

def price(w,r):
    ns,gaps=prices(w)
    return ns[r-1] if r<=21 else len(w)-sum(max(0,21-r+h) for h in gaps)
def check(exe,items):
    raw=b''.join(r+b'\n' for r,z,s in items)
    z=subprocess.run([exe.resolve()],input=raw,stdout=subprocess.PIPE,check=True,
        creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name=='nt' else 0)
    p=iter(z.stdout.splitlines())
    for _,z,_ in items:
        labels=[[] for j in range(4)];row=next(p)
        while row.startswith(b'ring '):
            _,i,m,w=row.split()
            i=int(i);m=int(m)
            a=(w+w).find(w,1)
            need(a>0 and len(w)%a==0)
            n=len(w)//a
            need(m==price(w[:a],9)*n)
            labels[i].extend([w[:a]]*n)
            row=next(p)
        g,t,e,n,*rec=map(int,row.split())
        need((g,t)==(z.group,z.item) and e>=n>=0 and len(rec)==8)
        for ws,(_,k,a,_) in zip(labels,z.stats,strict=True):
            need(sum(map(len,ws))==k and sum(price(w,9) for w in ws)==a)
        yield labels
    record=next(p)
    need(record.startswith(b'checked ') and int(record.split()[1])==len(items) and next(p,None) is None)
    print(record.decode())
def compute(path):
    items=list(inputs());counter=Counter();owners={}
    for (r,z,stride),labels in zip(items,check(path,items),strict=True):
        cells=area.cells(area.shape(z))
        for v in cells:
            knot=[]
            for x in v:
                here=Counter()
                for b,(a,m,q,*_),words in zip(x,z.cuts,labels,strict=True):
                    if b:
                        for u in words:
                            here[u]+=F(1,2*q)
                            owners.setdefault(u,(z.group,z.item,z.sites))
                knot.append(tuple(sorted(here.items())))
            counter[tuple(sorted(knot))]+=F(1,384*prod(stride))
    for u in sorted(owners,key=lambda w:(len(w),w)):
        a,g=prices(u)
        print('root',len(u),'N1..N21',*a,'stable at',21+max(g,default=0),'example',*owners[u])
    need(sum(counter.values())==F(1391,3840))
    print(len(counter),'components with at least one growing defect direction')
    return counter

def save(folder,law):
    words=sorted({w for c in law for v in c for w,a in v},key=lambda w:(len(w),w))
    idx={w:i for i,w in enumerate(words)}
    def term(v):
        return ','.join(f'{idx[w]}*{a}' for w,a in v) or '0'
    rows=''.join(' '.join([*(term(v) for v in c),str(n)])+'\n' for c,n in sorted(law.items()))
    buf=(''.join(f'{i} '+w.decode()+'\n' for i,w in enumerate(words))+'\n'+rows).encode()
    if folder:folder.write_bytes(gzip.compress(buf,compresslevel=9,mtime=0))
    else:need(buf==gzip.decompress((ROOT/'powers.txt.gz').read_bytes()))
    print('sha256 uncompressed',hashlib.sha256(buf).hexdigest())

def load(path):
    ws,rows=gzip.decompress(path.read_bytes()).decode().split('\n\n')
    words=[r.split()[1].encode() for r in ws.splitlines()]
    def term(v):
        if v=='0':return ()
        return tuple((words[int(d)],F(x)) for d,x in (u.split('*') for u in v.split(',')))
    law={}
    for line in rows.splitlines():
        *ts,n=line.split()
        need(len(ts)==5);law[tuple(map(term,ts))]=F(n)
    need(sum(law.values())==F(1391,3840))
    return law

def report(law,r):
    need(r>=1)
    ans=Counter()
    for c,h in law.items():
        k=tuple(sorted(sum((a*price(w,r) for w,a in v),F()) for v in c))
        if k[-1]:ans[k]+=h
    print('window',r,'positive mass',sum(ans.values(),F())/V,'mean of law',sum(sum(v)*h for v,h in ans.items())/(5*V))
    for v,h in sorted(ans.items()):print(*v,'weight',h)
    if r==9:
        need(ans=={tuple(map(F,t.split()[:5])):F(t.split()[-1]) for t in
                  (ROOT/'law.txt').read_text(encoding='ascii').splitlines()})
    return ans
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path)
    p.add_argument('--write',type=Path)
    p.add_argument('window',type=int,nargs='*')
    a=p.parse_args()
    if a.exe:
        law=compute(a.exe);save(a.write,law)
    else:law=load(ROOT/'powers.txt.gz')
    for r in a.window or [5,9,21,1000000]:report(law,r)
