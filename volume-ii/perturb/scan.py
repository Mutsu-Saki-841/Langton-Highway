"""Execute, reconcile, or independently recount finite pilot groups."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse, os, re, subprocess, time
from jobs import require, data, HORIZON

HERE=Path(__file__).resolve().parent
PILOTS=HERE/"pilots.txt"
ROW=re.compile(r'(group|part) (\d+) pilots=(\d+) options=(\d+) reused=(\d+) direct=(\d+) work=(\d+) max=(\d+) witness=(\d+),(\d+),(\d+),(-?\d+),(-?\d+)')

def parse(s,kind,n):
    row=ROW.fullmatch(s)
    require(row and row[1]==kind and int(row[2])==n,s)
    v=tuple(map(int,row.groups()[2:]))
    p,o,r,d,w,best,i,variant,t,x,y=v
    require(o==r+d and w>=d>0 and 0<=t<HORIZON and t<best<=t+800000,s)
    require(0<=variant<(12 if i>=1564 else 1),s)
    if kind=="group":
        require(n==i and p==(12 if i>=1564 else 1) and (i>=1564 or r==0),s)
    return v

def totals(rows):
    best=max(rows,key=lambda a:a[5])
    return tuple(map(sum,zip(*(row[:5] for row in rows))))+best[5:]

def each(j,a):
    path=a.directory/f"part{j:03d}.txt"
    if a.exe:
        start=time.monotonic()
        flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
        args=[str(a.exe.resolve()),str(PILOTS),str(j),str(a.shards)]
        if a.unshared:
            args+=["unshared"]
        with path.open("xb") as f:
            subprocess.run(args,check=True,stdout=f,creationflags=flags)
        print("finished",j,round(time.monotonic()-start,1),"s",flush=True)
    lines=path.read_text(encoding="ascii").splitlines()
    jobs=range(j,8609,a.shards)
    expect=f"shard {j}/{a.shards} groups={len(jobs)} reuse={int(not a.unshared)} unresolved=0"
    require(len(lines)==len(jobs)+2 and lines[-1]==expect,path,"coverage")
    rows=[parse(lines[k],"group",i) for k,i in enumerate(jobs)]
    require(totals(rows)==parse(lines[-2],"part",j),path,"totals")
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    p.add_argument("shards",type=int)
    p.add_argument("--exe",type=Path,help="run new calculation, default audits archived outputs")
    p.add_argument("--start",type=int,default=0)
    p.add_argument("--stop",type=int)
    p.add_argument("--jobs",type=int,default=1)
    p.add_argument("--unshared",action="store_true")
    a=p.parse_args()
    if a.stop is None:
        a.stop=a.shards
    require(0<=a.start<a.stop<=a.shards<=8609 and a.jobs>0,"input range")
    require(data()==PILOTS.read_bytes().replace(b'\r\n',b'\n'),"pilot regeneration")
    if a.exe:
        a.directory.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(a.jobs) as pool:
        rows=sum(list(pool.map(lambda j:each(j,a),range(a.start,a.stop))),[])
    full=a.start==0 and a.stop==a.shards
    alltot=totals(rows)
    if full:
        require(len(rows)==8609 and alltot[0]==86104,"incomplete")
    print("complete" if full else "partial only",a.start,a.stop,"groups",len(rows))
    print("pilots, options, reused, direct, steps",*alltot[:5])
    print("latest full time, group, variant, site time, x, y",*alltot[5:])
    for title,cond in (('early',lambda r:r[6]<1564),('late',lambda r:r[6]>=1564)):
        subset=[r for r in rows if cond(r)]
        if subset:
            print(title,len(subset),*totals(subset))
if __name__=='__main__':
    main()
