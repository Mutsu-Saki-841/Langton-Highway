"""Replay inner shards with tied maximizers, recording every equal candidate.

Compile temporary copies of sweep.cpp. The only edits are diagnostics to
stderr. The original and instrumented stdout must match after LF normalization
for each lane count. This is optional forensic work, not a proof prerequisite.
"""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from hashlib import sha256
import os
import re
import subprocess
from lanes import ARCHIVE, classify, load, need

PLAN = "313a0a713da4f3db2ce8c124d3a9f1bc27713ea4cab5568ec74f23f438ef3628"

def trace(source):
    cost="if(cost>maxSlope)"
    duration="if(valid&&s.t+s.at>worst)"
    need(source.count(cost)==source.count(duration)==1,"unexpected source")
    source=source.replace(cost,
        'if(cost==observe_cost)std::fprintf(stderr,"C %d %d %d\\n",int(cost),group,s.at);\n            '+cost)
    source=source.replace(duration,
        'if(valid&&s.t+s.at==observe_time)std::fprintf(stderr,"T %d %d %d %d %d %d\\n",'
        's.t+s.at,group,s.at,X(s.loc),Y(s.loc),s.t);\n    '+duration)
    return ('#include <cstdlib>\n'
            'static const int observe_cost=std::getenv("OBS_COST")?std::atoi(std::getenv("OBS_COST")):-1;\n'
            'static const int observe_time=std::getenv("OBS_TIME")?std::atoi(std::getenv("OBS_TIME")):-1;\n'
            +source)

def witness(data):
    c,g,k,_=map(int,data[3].split()[1:])
    ma,who=re.search(r" worst=(\d+) at=([\d,-]+) ",data[4]).groups()
    return (c,g,k), (int(ma),*map(int,who.split(",")))

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("three",type=Path)
    p.add_argument("four",type=Path)
    p.add_argument("--plans",type=Path,required=True)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--jobs",type=int,default=1)
    p.add_argument("--cxx",default="g++")
    p.add_argument("--shards",type=int,nargs="+")
    a=p.parse_args()
    need(a.jobs>0 and not a.work.exists(),"use positive jobs and a new directory")
    table=a.plans/"d1.bin"
    need(sha256(table.read_bytes()).hexdigest()==PLAN,"wrong pair inputs")
    work=a.work.resolve()
    work.mkdir(parents=True)
    unit=work/"trace-sweep.cpp"
    unit.write_text(trace((ARCHIVE.parent/"sweep.cpp").read_text(encoding="utf8")),encoding="utf8")
    for n in (3,4):
        flags=["-Wl,--stack,67108864"] if os.name=="nt" else []
        subprocess.run([a.cxx,"-O3","-std=c++17",f"-DLANES={n}", *flags, "-I",str(ARCHIVE.parent),
                        str(unit),"-o",str(work/f"trace{n}.exe")],check=True)
    tasks=[]
    for j in a.shards if a.shards is not None else range(768):
        need(0<=j<768,"invalid shard")
        name=f"{j:04d}.txt"
        three=load(a.three/name)
        four=load(a.four/name)
        old=load(ARCHIVE/name)
        need(old[0] in (three[0],four[0]),"missing archived run",j)
        if "witness" in classify(three, four):
            tasks.append((j,three,four))
    need(tasks,"no ties selected")

    def check(t):
        j,three,four=t
        pairs=[witness(data) for data in (three,four)]
        wanted={kind:{u[idx] for u in pairs} for idx,kind in enumerate("CT") if pairs[0][idx]!=pairs[1][idx]}
        env=os.environ.copy()
        for k,field in (("C","OBS_COST"),("T","OBS_TIME")):
            env[field]=str(next(iter(wanted[k]))[0]) if k in wanted else "-1"
        for n,data in [(3,three),(4,four)]:
            run=subprocess.run([str(work/f"trace{n}.exe"),str(table.resolve()),str(j),"82675","768","1"],
                               env=env,capture_output=True,check=True)
            need(run.stdout.replace(b"\r\n",b"\n")==data[0],"trace changed output",j,n)
            seen={k:set() for k in wanted}
            (work/f"trace{n}-{j:04d}.txt").write_bytes(run.stderr)
            for line in run.stderr.decode("ascii").splitlines():
                k,*values=line.split()
                seen[k].add(tuple(map(int,values)))
            for k,v in wanted.items():
                need(len(v)==2 and len({row[0] for row in v})==1 and v<=seen[k],
                     "both tied representatives must actually occur",k,j,n,v)
        return f"{j:04}  "+"  ".join(k+" "+str(sorted(v)) for k,v in wanted.items())

    with ThreadPoolExecutor(a.jobs)as pool:
        for result in pool.map(check,tasks):
            print(result,flush=True)
    print("TIE CHECK PASS.",len(tasks),"shards. Both maximizers occur in each fresh run.")
    print("All instrumented runs matched the corresponding uninstrumented output.")
if __name__=="__main__":
    main()
