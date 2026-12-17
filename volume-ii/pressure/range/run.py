"""Run cost shards, or validate and replay every archived shard."""
import argparse, hashlib, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

def need(v,*why):
    if not v:
        raise ValueError(why)

def one(args,j):
    path=args.directory/f'part{j:04d}.txt'
    if args.exe:
        t=time.monotonic()
        flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
        with path.open('xb') as f:
            subprocess.run([str(args.exe.resolve()),str(args.M),str(args.cut),str(j),str(args.parts)],
                           check=True, stdout=f, creationflags=flags)
        print(path.name,"seconds",round(time.monotonic()-t,2),flush=True)
    word,report=path.read_text(encoding='ascii').splitlines()
    x=re.fullmatch(r'peak M=(\d+) split=(\d+) part=(\d+)/(\d+) tasks=(\d+) assigned=(\d+) nodes=(\d+) tips=(\d+) longest=(\d+) multiplicity=(\d+) unresolved=0',report)
    need(x and word.startswith('word '),path,report)
    k,c,h,r,n,g,v,b,d,u=map(int,x.groups())
    word=word[5:]
    need((k,c,h,r)==(args.M,args.cut,j,args.parts),path,'metadata')
    need(g==(n+r-1-j)//r and 0<b<=v and len(word)==d and 0<u<=v,path,n,g,v,b,d,u)
    peak,start,margin=replay(word)
    need(peak<=k and start+margin<=k,path,peak,start,margin)
    return n,g,v,b,d,u,word

def replay(word):
    # Reverse recurrence. No intervals or threshold vectors.
    z=0j
    h=1j
    sites=[]
    net=draw=top=0
    for b in word:
        need(b in "01","bad letter")
        sites.append(z)
        net+=1 if b=="0" else -1
        need(net>=0,"a negative prefix",word)
        top=max(top,net)
        draw=max(draw,top-net)
        h*=(-1j if b=="0" else 1j)
        z+=h
    board={}
    peak=c=0
    for z,b in zip(reversed(sites),reversed(word)):
        need(board.get(z)!=b,'same colour',z,word)
        c+=int(b)-int(board.get(z,'0'))
        board[z]=b
        peak=max(peak,c)
    need(board.get(-1j,'0')=='0','the previous cell was white')
    return peak,c,draw

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('M',type=int)
    p.add_argument('cut',type=int)
    p.add_argument('parts',type=int)
    p.add_argument('--exe',type=Path,help='execute a new search; default reads existing records')
    p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int)
    a=p.parse_args()
    if a.stop is None:
        a.stop=a.parts
    need(0<=a.start<a.stop<=a.parts and a.jobs>=1,'shard range')
    if a.exe:
        a.directory.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(a.jobs) as pool:
        entries=list(pool.map(lambda j:one(a,j),range(a.start,a.stop)))
    sizes,assigned,v,b,d,w,words=map(list,zip(*entries))
    need(len(set(sizes))==1,'inconsistent splitting')
    if a.start or a.stop<a.parts:
        print("Partial run only.",a.start,a.stop,sum(v))
        return
    need(sizes[0]==sum(assigned),'coverage')
    n=max(d)
    best=sum(c for c,t in zip(w,d) if t==n)
    print(f"M={a.M} split={a.cut} parts={a.parts} tasks={sizes[0]} assigned={sum(assigned)}")
    print(f"nodes={sum(v)} forced_stops={sum(b)} longest={n} multiplicity={best} unresolved=0")
    s=words[d.index(n)]
    print("example",s)
    print("peak, initial cost, max drop",*replay(s))
    print("example SHA256",hashlib.sha256(s.encode('ascii')).hexdigest())
    print("All shard witnesses passed the independent reverse check.")
if __name__=='__main__':
    main()
