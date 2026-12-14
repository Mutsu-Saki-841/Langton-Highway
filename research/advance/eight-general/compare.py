"""Re-run or compare the native exhaustive certificates. Python 3.10+."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import subprocess

from check import ROOT, check, decode, delayed, records


def main_rows(pairs):
    rows=[]
    counts=[[0,0,0]for _ in range(17)]
    for out,err in pairs:
        here=[decode(s)for s in out.splitlines()]
        head,*body=err.splitlines()
        meta=head.split()
        check(meta[0:3]==["cost","16","nodes"] and
              meta[4]=="top" and meta[6:9]==["unsolved","0","closed"])
        check(len(here)==int(meta[9]) and len(body)==17)
        nodes=depth=0
        for i,line in enumerate(body):
            j,n,t,e=map(int,line.split())
            check(i==j)
            nodes+=n
            depth=max(depth,t)
            count,top,entry=counts[i]
            counts[i]=[count+n,max(top,t),max(entry,e)]
        check(nodes==int(meta[3]) and depth==int(meta[5]))
        rows+=here
    details=["budget 16 nodes "+str(sum(r[0]for r in counts))+
             " top "+str(max(r[1]for r in counts))+" closed "+str(len(rows))]
    details+=[" ".join(map(str,[i]+r))for i,r in enumerate(counts)]
    return sorted(rows),"\n".join(details)


def audit_rows(pairs):
    rows=[]
    total=depth=0
    for i,(out,err) in enumerate(pairs):
        part,count,n,t=map(int,err.split())
        check(part==i and n==len(out.splitlines()))
        total+=count
        depth=max(depth,t)
        for line in out.splitlines():
            fields=line.split()
            c,e,p=map(int,fields[:3])
            u=fields[3] if e else ""
            check(len(u)==e)
            rows.append((c,e,p,u))
    return sorted(rows),f"audit 16 nodes {total} top {depth} closed {len(rows)}"


def confirm(name,pairs):
    if name=="budget":
        rows,stats=main_rows(pairs)
        check(rows==records())
        check(stats==(ROOT/"budget.txt").read_text().strip())
        print(stats.splitlines()[0])
    elif name=="check_budget":
        rows,stats=audit_rows(pairs)
        target=[(c,e,p,u)for c,t,e,p,u in records()]
        # The independent cut is one period earlier. Delay n=6 has
        # already moved to the parametric family in that convention.
        target.remove(delayed(6))
        check(rows==sorted(target))
        check(stats==(ROOT/"check_budget.txt").read_text().strip())
        print(stats)
    else:
        (out,err),=pairs
        check(not err and out.strip()==(ROOT/f"{name}.txt").read_text().strip())
        print(out.splitlines()[0])


def cli():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name",choices=("budget","check_budget","horizon","record"))
    parser.add_argument("executable",type=Path)
    parser.add_argument("--jobs",type=int,default=1)
    args=parser.parse_args()
    exe=args.executable.resolve()
    if not exe.is_file() and exe.with_suffix(".exe").is_file():
        exe=exe.with_suffix(".exe")
    check(exe.is_file() and 1<=args.jobs<=64,"executable or jobs")
    workers=args.jobs if args.name in ("budget","check_budget")else 1
    def job(i):
        extra=["16",str(workers),str(i)]if args.name in ("budget","check_budget")else[]
        r=subprocess.run([str(exe),*extra],capture_output=True,text=True,check=True)
        return r.stdout,r.stderr
    with ThreadPoolExecutor(max_workers=workers)as pool:
        confirm(args.name,list(pool.map(job,range(workers))))
    print("matches the distributed evidence")


if __name__=="__main__":
    cli()
