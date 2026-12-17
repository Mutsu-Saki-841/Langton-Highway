"""Lossless audit of the second search. The layer of exact cost c is
independent of all larger caps since prefix costs are nondecreasing."""
import argparse
import hashlib
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import re
import sys
import time
import subprocess

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from audit import verify,require,digest

HEADS=HERE/'heads.txt'


def check_heads():
    data=HEADS.read_bytes().replace(b'\r\n',b'\n')
    require(hashlib.sha256(data).hexdigest()=='636bd0debf9f9fe42e84faabfac7b6ccb7338daf60fd35340333303e8fe81653',
            'incorrect independent head list')


def solve(options):
    exe=options.run.resolve()
    dest=options.folder
    dest.mkdir(exist_ok=True,parents=True)
    def one(j):
        output=dest / f'part{j:03d}.txt'
        start=time.monotonic()
        flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
        with output.open('xb') as out:
            subprocess.run([str(exe),str(HEADS),str(options.cap),str(j),str(options.parts)],check=True,
                           stdout=out,creationflags=flags)
        require('unresolved=0' in output.read_text(encoding='ascii'), ('missing success',output))
        print(output.name, 'seconds',round(time.monotonic()-start,2),flush=True)
    with ThreadPoolExecutor(options.jobs) as pool:
        list(pool.map(one,range(options.start,options.stop)))


def read_file(path,cap,j,parts):
    lines=path.read_text(encoding='ascii').splitlines()
    end=re.fullmatch(r'second budget=(\d+) part=(\d+)/(\d+) assigned=(\d+) tasks=(\d+) '
                     r'visits=(\d+) closed=(\d+) depth=(\d+) unresolved=0',lines[-1])
    require(end,(path,'missing exit'))
    b,num,p,assigned,nodes,visits,closed,depth=map(int,end.groups())
    require((b,num,p)==(cap,j,parts) and assigned==len(range(j,nodes,parts)),(path,'shard'))
    strata=[list(map(int,l.split()[1:])) for l in lines if l.startswith('layer ')]
    require(len(strata)==cap+1 and all(len(row)==320 and row[0]==i and min(row)>=0 and
            sum(row[4:])==row[1] for i,row in enumerate(strata)),(path,'strata'))
    require(sum(row[1] for row in strata)==visits and sum(row[3] for row in strata)==closed
            and max(row[2] for row in strata)==depth and depth<3032, (path,'accounting'))
    h=list(map(int,lines[-2].split()[1:]))
    c=list(map(int,lines[-3].split()[1:]))
    require(h==[sum(v) for v in list(zip(*strata))[4:]] and c==[row[3] for row in strata],
            (path,'head and cost projections'))
    reports=[tuple(map(int,re.findall(r'\d+',l))) for l in lines if l.startswith('head=')]
    require([row[0] for row in reports]==list(range(1,6))+list(range(20,301,20)), (path,'stages'))
    prev=(0,0,0,0)
    for i,m,v,d,k in reports:
        require(v==sum(h[:i]) and all(a<=b<=c for a,b,c in zip(
            prev,(m,v,d,k),(assigned,visits,depth,closed))),(path,i))
        prev=(m,v,d,k)
    return nodes,strata


def combine(folder,cap,parts):
    tables=[]
    tasks=set()
    for j in range(parts):
        size,rows=read_file(folder/f'part{j:03d}.txt',cap,j,parts)
        tables.append(rows)
        tasks.add(size)
    require(len(tasks)==1,'inconsistent split population')
    print('cap',cap,'shards',parts,'tasks',next(iter(tasks)))
    return report(tables,cap)


def report(tables,cap):
    print('fee | nodes | terminals | cumulative nodes | terminal total | depth | sha256 of cumulative head counts')
    head=[0]*316
    cost=[]
    visits=0
    depth=0
    cumulative={}
    for i in range(cap+1):
        entries=[s[i] for s in tables]
        n=sum(row[1] for row in entries)
        visits+=n
        depth=max(depth,max(row[2] for row in entries))
        cost.append(sum(row[3] for row in entries))
        for k in range(316):
            head[k]+=sum(row[k+4] for row in entries)
        require(sum(head)==visits,'projection')
        cumulative[i]=(visits,sum(cost),depth,cost.copy(),head.copy())
        if i>=13:print(i,n,cost[-1],visits,sum(cost),depth,digest(head))
    return cumulative


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('cap',type=int)
    ap.add_argument('parts',type=int)
    ap.add_argument('--run',type=Path,help='start new jobs with given binary before audit')
    ap.add_argument('--jobs',type=int,default=1)
    ap.add_argument('--start',type=int,default=0,help='first shard in a partial run')
    ap.add_argument('--stop',type=int,help='exclusive upper limit of a partial run')
    ap.add_argument('--compare',action='append',nargs=4,metavar=('PRIMARY','BUDGET','PARTS','GUARD'))
    args=ap.parse_args()
    check_heads()
    if args.stop is None:args.stop=args.parts
    require(0<=args.start<args.stop<=args.parts and args.jobs>=1,'input range')
    if args.run:
        solve(args)
        if args.start>0 or args.stop<args.parts:
            print('Partial run only. Run again without --run when every shard has ended.')
            return
    tbl=combine(args.folder,args.cap,args.parts)
    for src,b,p,h in args.compare or []:
        other=verify(Path(src),int(b),int(p),int(h))
        require(other==tbl[int(b)],f'cross-check failed, budget {b}')
        print('Complete agreement with primary search at',b)
    print('All checks passed.')


if __name__=='__main__':main()
