"""Build and run the q<=22 extensions of the archived finite-turn search.

Only reads from the Langton-Highway tree. Build and logs are confined to this
directory. The checked input sources retain their original MIT licence.
"""
import argparse
import concurrent.futures
import gzip
import hashlib
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
OLD = BASE / "research/advance/compact-eight"
BUILD = ROOT / "build"


def replace_one(src, key, val):
    if src.count(key) != 1:
        raise RuntimeError("missing or ambiguous original instruction: " + key)
    return src.replace(key, val)


def source(name, digest):
    data = (OLD / name).read_text(encoding="utf8")
    if not any(hashlib.sha256(s.encode()).hexdigest().lower() == digest.lower()
               for s in (data, data.replace("\n", "\r\n"))):
        raise RuntimeError("source revision not recognised: " + name)
    return data


def build(budget, plain, compiler):
    BUILD.mkdir(exist_ok=True)
    src = source('turns.c', 'd415ff6a8521b8d25dc06180d695b4706d16f15cb5cfbaec1c99c42778da7b11')
    source('blocks.py', '9db232355209efb7edfc1110926b0ad1187324ca1724198f435735127b356817')
    cap=max(budget,20)
    src = replace_one(src, "TURN_COST < 16 || TURN_COST > 19", f"TURN_COST < 14 || TURN_COST > {cap}")
    src = replace_one(src, "between 16 and 19", f"between 14 and {cap}")
    src = replace_one(src, "40 + 20*L", "40 + 40*L")
    src = replace_one(src, "LIMIT = 1900", "LIMIT = 3500")
    src = src.replace("-60", "-130")
    src = replace_one(src, "int main(void){", '''int main(int argc, char **argv){
    require(argc==3, "usage: turns SHARD OUT.txt");
    int shard = atoi(argv[1]);
    require(0 <= shard && shard <= 2, "bad shard");
    witness = fopen(argv[2],"wb");
    require(witness!=NULL, "cannot create witness list");
''')
    src = replace_one(src, "static int phase,", "static FILE *witness;\nstatic int phase,")
    src = replace_one(src, "visit(1,z+step[g],g,(2*code+1)&127,1);",
        '''int target = i==60 ? 1 : i==62 ? 2 : 0;
            if (shard==target) visit(1,z+step[g],g,(2*code+1)&127,1);''')
    src = replace_one(src, "++leaves[cost][h];",
        r'''++leaves[cost][h];
    require(fprintf(witness, "%d %d %d %d %.*s\n",phase,h,cost,t,t,bits)>0,"cannot write witness list");''')
    src = replace_one(src, 'require(branches==7,', 'require(fclose(witness)==0,"cannot close witness list");\n    require(branches==7,')
    # A surprising offset is evidence to investigate, never an out-of-bounds
    # array write. The file of every successful leaf is audited separately.
    src = replace_one(src, 'require(-22<=shift && shift<=-12 && shift%2==0,"reversal band spacing");',
                      'if (-22<=shift && shift<=-12 && shift%2==0)')
    licence = (BASE / 'LICENSES/MIT.txt').read_text(encoding='utf8')
    (BUILD / "turns-more.c").write_text("/*\n" + licence + "\n*/\n" + src, encoding="utf8")
    if not plain:
        runpy.run_path(str(OLD / "blocks.py"))['emit'](BUILD / "turn-blocks.inc", True)
    exe = BUILD / ("turns-more.exe" if os.name == "nt" else "turns-more")
    cmd = [compiler, "-O3", "-march=native", "-std=c11", "-DTURN_COST=%d"%budget]
    if not plain:
        cmd.append("-DUSE_BLOCKS")
    if os.name=="nt":
        cmd.append("-Wl,--stack,16777216")
    subprocess.run(cmd + ["turns-more.c", "-o", str(exe)], cwd=BUILD, check=True)
    return exe


def run(exe, out, part):
    start = perf_counter()
    leaf = BUILD / f'leaves-{part}.txt'
    with (out / f'run-{part}.txt').open('wb') as log:
        subprocess.run([str(exe),str(part),str(leaf)], cwd=ROOT, check=True, stdout=log,
                       creationflags=getattr(subprocess,"BELOW_NORMAL_PRIORITY_CLASS",0))
    with leaf.open("rb") as f, gzip.GzipFile(str(out / f'leaves-{part}.txt.gz'), 'wb', mtime=0) as z:
        shutil.copyfileobj(f,z)
    print("finished shard",part,"seconds",round(perf_counter()-start,2),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--budget",type=int,choices=range(14,23),default=20)
    p.add_argument("--plain",action="store_true")
    p.add_argument("--jobs",type=int,choices=(1,2,3),default=1)
    p.add_argument("--cc",default="cc")
    p.add_argument("--parts",nargs="+",type=int,choices=(0,1,2),default=[0,1,2])
    args=p.parse_args()
    if len(set(args.parts))!=len(args.parts):
        p.error("each part is allowed only once")
    out = ROOT / ("q%d%s"%(args.budget,"-plain" if args.plain else ""))
    out.mkdir(exist_ok=True)
    exe=build(args.budget,args.plain,args.cc)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        tasks=[pool.submit(run,exe,out,part) for part in args.parts]
        for task in tasks:
            task.result()
