"""Replay the two necessary-prefix searches. All thresholds are inclusive."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,re,subprocess,os,time

def need(b,*why):
    if not b:raise ValueError(why)

def replay(w,M,q,mode):
    z=0j;h=1j
    new={}
    g=0
    low=0
    peak=0
    fall=0
    p=[]
    for i,b in enumerate(w):
        need(b in '01')
        p.append(z)
        if z not in new:
            need((z!=-1j and (mode!=1 or z.real+z.imag<2)) or b=='0','previous or halfplane',i)
        else:
            need(new[z]!=b,'colour alternation',i)
        new[z]=b
        g+=1 if b=='0' else -1
        low=min(low,g)
        peak=max(peak,g)
        fall=max(fall,peak-g)
        h*=(-1j if b=='0' else 1j)
        z+=h
    c=[0]*(len(w)+1)
    seen={}
    for i in reversed(range(len(w))):
        c[i]=c[i+1]+int(w[i])-seen.get(p[i],0)
        seen[p[i]]=int(w[i])
    up=0;t=c[0]
    for k in c:
        t=min(t,k);up=max(up,k-t)
    need(max(c)<=M,'peak')
    if mode==1:
        need(w[:15]=="000010000111101"[:len(w)],'record')
        need(low>=q+4-M and c[0]<=M-4 and max(up,fall)<=M-q,low,fall,c[0],up)
    else:
        need(low>=0 and c[0]<=q and max(up,fall)+(q if mode==2 else c[0])<=M)
    return c[0],max(c),low,fall,up

def one(a,j):
    path=a.directory/f'part{j:04d}.txt'
    if a.exe and not path.exists():
        start=time.monotonic()
        temp=path.with_suffix('.partial')
        flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
        with temp.open('wb') as f:
            subprocess.run([a.exe.resolve(),*map(str,(a.M,a.split,j,a.parts,a.q,a.mode))],
                           check=True,stdout=f,creationflags=flags)
        temp.replace(path)
        print("verified",j,round(time.monotonic()-start,2),"s",flush=True)
    w,r=path.read_text(encoding='ascii').splitlines()
    match=re.fullmatch(r'mode=(\d+) cutoff=(\d+) M=(\d+) split=(\d+) part=(\d+)/(\d+) tasks=(\d+) assigned=(\d+) nodes=(\d+) tips=(\d+) longest=(\d+) multiplicity=(\d+) unresolved=0',r)
    need(w.startswith('word ') and match,path)
    v=list(map(int,match.groups()))
    need(v[:6]==[a.mode,a.q,a.M,a.split,j,a.parts],path,'inputs')
    count,g,n,t,l,k=v[6:]
    need(g==len(range(j,count,a.parts)) and 0<k<=n and 0<=t<=n and 0<l==len(w)-5<4096,path,'split')
    replay(w[5:],a.M,a.q,a.mode)
    return count,g,n,t,l,k,w[5:]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    for s in ('M','q','mode','split','parts'):p.add_argument(s,type=int)
    p.add_argument("--exe",type=Path)
    p.add_argument("--jobs",type=int,default=1)
    p.add_argument("--start",type=int,default=0)
    p.add_argument("--stop",type=int)
    a=p.parse_args()
    if a.stop is None:a.stop=a.parts
    need(a.mode in (0,1,2) and 0<=a.start<a.stop<=a.parts and a.jobs>0)
    if a.exe:a.directory.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(a.jobs) as pool:
        rows=list(pool.map(lambda j:one(a,j),range(a.start,a.stop)))
    s,g,n,t,l,k,w=map(list,zip(*rows))
    need(len(set(s))==1)
    if a.start or a.stop<a.parts:
        print("partial",a.start,a.stop,"nodes",sum(n));return
    need(s[0]==sum(g))
    longest=max(l)
    example=w[l.index(longest)]
    print(f"mode={a.mode} cutoff={a.q} M={a.M} split={a.split} parts={a.parts} tasks={s[0]} assigned={sum(g)}")
    print(f"nodes={sum(n)} tips={sum(t)} longest={longest} multiplicity={sum(x for i,x in enumerate(k) if l[i]==longest)} unresolved=0")
    print("example",example)
    print('start peak low fall rise',*replay(example,a.M,a.q,a.mode))
    print("example SHA-256",hashlib.sha256(example.encode('ascii')).hexdigest())
    print("All shard witnesses verified.")
if __name__=='__main__':main()
