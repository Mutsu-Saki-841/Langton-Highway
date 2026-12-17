"""Repeat the three-cell checks. Python 3.11+.

    python -B referee.py read
    python -B referee.py sample --work clean-sample
    python -B referee.py forest --work clean-forest
    python -B referee.py rebuild --work clean-main --jobs 1
    python -B referee.py direct --work clean-direct --jobs 1

Run in the extracted Highway-II directory or use distribution/referee.py
in a working tree. The primary enumeration (rebuild) and alternate traversal
(direct) each require an explicit request.
Read needs no compiler. Other modes use GCC and a new workspace, except
when resuming a previously initialized rebuild or direct check. No mode writes to the
distributed data. Use a local, trusted directory and one driver per job.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from shutil import which
import os
import re
import subprocess
import sys
import time

HOME = Path(__file__).resolve().parent
if HOME.name == "distribution":
    HOME = HOME.parent
ALL = HOME/"triples/all"
REPLAY = HOME/"triples/replay"
PYTHON = [sys.executable, "-X", "utf8", "-B", "-S"]
ENV = {k:v for k,v in os.environ.items() if k not in ("PYTHONPATH","PYTHONHOME","PYTHONOPTIMIZE")}
ENV.update(PYTHONNOUSERSITE="1",PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
FAMILIES = (("near",1024,"points","spots","near"),("outer",768,"outer","lines","line"),
            ("inner",768,"inner","lines","line"),("planes",1024,"planes","towersAll","high"),
            ("spaces",46,"spaces","towers","high"))
def need(condition,*context):
    if not condition:
        raise ValueError(context)
def raw(p):
    return Path(p).read_text(encoding="utf8")
def run(args, *, contains=(), same=None, report=None):
    args=list(map(str,args))
    shown=["python"]+args[1:] if args[0]==sys.executable else args
    print("\n$",subprocess.list2cmdline(shown),flush=True)
    t=time.monotonic()
    p=subprocess.run(args,cwd=HOME,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                     text=True,encoding="utf8",errors="replace")
    if p.stderr:
        print(p.stderr.rstrip(),file=sys.stderr,flush=True)
    if p.stdout:
        print(p.stdout.rstrip(),flush=True)
    p.check_returncode()
    s=p.stdout.strip()
    for marker in contains:
        need(marker in s,args,marker)
    if same:
        need(p.stdout==raw(same),"transcript differs",str(same))
    if report:
        report.write_text(p.stdout,encoding="utf8",newline="\n")
    print("OK in %.2f s"%(time.monotonic()-t),flush=True)
    return s
def py(*args,**kw):
    return run(PYTHON+list(args),**kw)
def layout_check():
    """Validate the order index against the distributed inner records.

    This verifies file identity in the index. Regenerating both alternatives
    is a separate optional diagnostic documented in the English guide.
    """
    table=HOME/"inner-layout.tsv"
    if not table.exists():
        table=HOME/"output/audit/lanes.tsv"
    header,*rows=raw(table).splitlines()
    need(header.split()==["shard","lanes3_vs_archive","lanes4_vs_archive","all_changes",
                         "sha256_lf_archive","sha256_lf_lanes3","sha256_lf_lanes4"]
         and len(rows)==768,"layout index")
    counts=Counter()
    for i,line in enumerate(rows):
        sid,three,four,status,h,h3,h4=line.split("\t")
        need(sid==f"{i:04}" and all(re.fullmatch("[0-9a-f]{64}",x) for x in (h,h3,h4)),
             "layout row",i)
        need((three=="same")== (h==h3) and (four=="same")== (h==h4) and
             (status=="same")== (h3==h4),"layout labels",i)
        d=sha256(raw(ALL/"inner"/(sid+".txt")).encode("ascii")).hexdigest()
        need(d==h==(h3 if i<INNER_SPLIT else h4),"inner layout digest",i)
        counts["both" if h3==h4 else "three" if h==h3 else "four"]+=1
    print("Archived inner layout matches all 768 indexed files:",dict(counts))


def reconcile():
    """Aggregate clocks independently of the terminal table in full.txt.

    Near and outer share parents. Inner and planes share parents. Count
    each parent once, but use all five disjoint sets of handoffs.
    """
    pair = raw(REPLAY/"pair/full.txt")
    contacts = raw(ALL/"contact_check.txt")
    expected = re.findall(r"^parents (\d+)  pair steps (\d+)  U contacts (\d+)  "
                          r"three-site reads to contact (\d+)  latest third contact (\d+)$",
                          contacts, re.M)
    need(len(expected) == 1, "missing or duplicate contact summary")
    items = []
    for name, n, *_ in FAMILIES:
        rows = steps = transferred = reads = 0
        latest = -1
        for i in range(n):
            # run.py all has already checked H* A OK, source and program hashes.
            ending = raw(REPLAY/"direct"/name/f"{i:04d}.txt").splitlines()[-1]
            parents, t, u, count, last = map(int, ending.split()[1:])
            rows += parents
            steps += t
            transferred += u
            reads += count
            latest = max(latest, last)
        items.append((rows, steps, transferred, reads, latest))
    need(items[0][:2] == items[1][:2] and items[2][:2] == items[3][:2],
         "shared parent clocks do not agree")
    sums = [items[i] for i in [0, 3, 4]]
    for d, (rows, steps, *_) in enumerate(sums):
        q = re.findall(rf"^d{d} rows=(\d+) steps=(\d+) max E=", pair, re.M)
        need(len(q) == 1 and int(q[0][0]) == rows and steps-int(q[0][1]) == 104*rows,
             "wrong extra period count", d)
    totals = tuple(sum(x[k] for x in (sums if k < 2 else items)) for k in range(4))
    actual = (*totals, max(x[4] for x in items))
    need(actual == tuple(map(int, expected[0])), "clock or handoff discrepancy", actual)
    print("Direct / pair / contact totals agree by dimension. Parents, steps, handoffs, reads, last:", *actual)

def read_check():
    py("paper/check.py","--examples",contains=("Shards, original roots, transferred roots: 3630 2424241268 15971",
                                              "Replayed regions: 228310"))
    py("triples/all/inventory.py",same=ALL/"inventory.txt")
    py("triples/all/complete.py","triples/all",
       contains=("guarded leaves 0","global 971194 1460","No independent geometric replay requested."))
    py("triples/replay/run.py","all",same=REPLAY/"full.txt",
       contains=("roots 2424241268","deferred 15971","All direct receipts present"))
    py("triples/replay/negative.py",contains=("5 passed, 78 mutations rejected.",))
    reconcile()
    layout_check()
    print("READ PASS. Stored partitions and receipts agree. Only the small examples were simulated.")
# The archive changes how many boards the inner sweep interleaves per thread.
# A lane count affects transfer order and tie-breaking. A job count does not.
INNER_SPLIT = 386

def primary_ranges(family,n,target,batch):
    segments=[(0,n,target)]
    if family=="inner":
        segments=[(0,INNER_SPLIT,"lines3"),(INNER_SPLIT,n,"lines")]
    for lo,hi,executable in segments:
        for start in range(lo,hi,batch):
            yield start,min(hi,start+batch),executable


def samples():
    # The first two inner shards exercise a permutation of handoffs and a tie.
    # The third is the ray with one exceptional point and 23 progressions.
    for family,n,kind,target,verifier in FAMILIES:
        for j in {"inner":(11,56,720),"spaces":(45,)}.get(family,(0,)):
            match,=[e for start,stop,e in primary_ranges(family,n,target,n) if start<=j<stop]
            yield family,n,kind,match,verifier,j


def build_targets(build):
    primary = {"spots":build("spots","triples/all/points.cpp","LANES=4"),
               "lines":build("lines","triples/all/sweep.cpp","LANES=4"),
               "lines3":build("lines3","triples/all/sweep.cpp","LANES=3"),
               "towersAll":build("towersAll","triples/all/surface.cpp","SAVE_PASSAGES"),
               "towers":build("towers","triples/all/surface.cpp")}
    return primary,build("resolve","triples/all/residual.cpp")


def identity(work, mode="rebuild"):
    """Bind the programs and parent tables when continuing an interrupted run."""
    files = [Path(__file__).resolve()]
    for base in (ALL, HOME/"triples/peaks", HOME/"triples/spectrum"):
        files += [p for p in base.iterdir() if p.is_file() and
                  p.suffix in ({".py",".cpp",".h",".hpp"} if base==ALL else {".h",".hpp"})]
    files += [HOME/"triples/parents.py", ALL/"results.txt", ALL/"inventory.txt"]
    if mode=="direct":
        files.extend(p for p in REPLAY.rglob("*") if p.is_file() and
                     p.suffix in (".py",".h",".hpp",".cpp"))
        files.append(REPLAY/"full.txt")
    def digest(p):
        need(p.is_file() and not p.is_symlink(), "missing or linked file", p)
        return sha256(p.read_bytes()).hexdigest()
    src = {p.relative_to(HOME).as_posix():digest(p) for p in files}
    generated = [t+".exe" for t in ("spots","lines","lines3","towers","towersAll","resolve","witness")]
    if mode=="direct":
        generated=["direct-"+s+".exe" for s in ("near","line","high")]
    generated += [f"plans/d{d}.bin" for d in range(3)]
    return dict(version=3, mode=mode, source=src, built={s:digest(work/s) for s in generated})


def rebuild(a, work, build):
    """Create all primary shards from scratch. Compare, then build a fresh forest."""
    import json
    stamp = work/"resume.json"
    plans = work/"plans"
    fresh = work/"all"
    py("triples/all/inventory.py",same=ALL/"inventory.txt")
    if not a.resume:
        build_targets(build)
        stamp.write_text(json.dumps(identity(work),sort_keys=True,indent=1)+"\n",
                         encoding="ascii",newline="\n")
    saved = json.loads(stamp.read_text(encoding="ascii"))
    need(saved.get("version")==3 and saved.get("mode")=="rebuild",
         "incompatible layout or mode; use a new workspace")
    need(saved==identity(work),"resume inputs changed")
    def checkpoint():
        if (work/"PAUSE").exists():
            print("PAUSED at a batch boundary. Remove PAUSE before continuing with --resume.")
            raise SystemExit(2)
    logs = work/"logs"
    logs.mkdir(exist_ok=True)
    batch = 3*a.jobs
    for family,n,kind,target,_ in FAMILIES:
        folder = fresh/family
        for start,stop,exe in primary_ranges(family,n,target,batch):
            checkpoint()
            command = PYTHON+["triples/all/work.py",kind,str(folder),str(n),
                    "--plans",str(plans),"--exe",str(work/(exe+".exe")),
                    "--jobs",str(a.jobs),"--start",str(start),"--stop",str(stop)]
            tic=time.monotonic()
            log=logs/f"{family}-{start:04d}-{stop:04d}.txt"
            with log.open("w",encoding="utf8") as stream:
                run_status=subprocess.run(command,cwd=HOME,env=ENV,stdout=stream,stderr=subprocess.STDOUT)
            need(run_status.returncode==0,"shard generation failed",log)
            for j in range(start,stop):
                file=Path(family)/f"{j:04d}.txt"
                generated=fresh/file
                need(generated.resolve().is_relative_to(fresh.resolve())
                     and not generated.is_symlink(),"unexpected output",file)
                # Preserve tied representatives and the order of all U rows.
                # No sorting, deletion or relabelling is allowed here.
                need(generated.read_text(encoding="ascii")==(ALL/file).read_text(encoding="ascii"),
                     "primary shard differs; inspect the original files",file)
            print(f"PRIMARY {family} {stop}/{n}  matched [{start},{stop})  {exe}  "
                  f"{time.monotonic()-tic:.2f} s",flush=True)
        need({p.name for p in folder.glob("*.txt")}=={f"{i:04d}.txt" for i in range(n)},
             "unexpected primary file",family)
    checkpoint()
    py("triples/all/complete.py",fresh,"--plans",plans,"--produce",work/"resolve.exe",
       "--check",work/"witness.exe","--save-rejects",work/"rejects.txt",
       same=ALL/"results.txt",report=work/"reconstructed.txt")
    archived={p.name for p in (ALL/"deferred").glob("*.txt")}
    produced={p.name for p in (fresh/"deferred").glob("*.txt")}
    need(len(archived)==1317 and produced==archived,"regenerated forest names")
    for name in sorted(archived):
        need((fresh/"deferred"/name).read_text(encoding="ascii")==
             (ALL/"deferred"/name).read_text(encoding="ascii"),"proof file differs",name)
    need(saved==identity(work),"source or executable changed during run")
    print("REBUILD PASS. 3630 primary shards and 1317 proof files match after LF normalization.")
    print("The 228310 transferred regions also passed the endpoint replay. Direct verification is separate.")

def direct_targets(build):
    return {k:build("direct-"+k,"triples/replay/recheck.cpp",k.upper()+"_CHECK")
            for k in ("near","line","high")}


def direct_check(a, work, build):
    """Run the alternate geometry programs on every primary partition."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    from threading import Event
    import json
    py("triples/all/inventory.py",same=ALL/"inventory.txt")
    stamp=work/"resume.json"
    fresh=work/"direct"
    if not a.resume:
        direct_targets(build)
        stamp.write_text(json.dumps(identity(work,"direct"),sort_keys=True,indent=1)+"\n",
                         encoding="ascii",newline="\n")
    saved=json.loads(stamp.read_text(encoding="ascii"))
    need(saved==identity(work,"direct"),"incompatible direct replay or changed inputs")
    pause=work/"PAUSE"
    def compare(file):
        p=fresh/file
        need(not p.is_symlink() and p.resolve().is_relative_to(fresh.resolve())
             and raw(p)==raw(REPLAY/"direct"/file),"direct receipt differs",file)
    need(not fresh.is_symlink() and fresh.resolve().is_relative_to(work),"invalid output directory")
    tasks=[]
    completed=Counter()
    for family,n,_,_,verifier in FAMILIES:
        for j in range(n):
            file=Path(family)/f"{j:04d}.txt"
            if (fresh/file).exists():
                compare(file)
                completed[family]+=1
                continue
            # Schedule expensive shards first. This figure affects order only.
            line=raw(ALL/file).splitlines()[-1]
            cost=int(re.search(r"\bwork=(\d+)",line)[1])
            tasks.append((cost,family,j,verifier,file))
    tasks.sort(reverse=True)
    stop=Event()
    def one(job):
        if stop.is_set() or pause.exists():
            stop.set()
            return None
        _,family,j,verifier,file=job
        cmd=PYTHON+["triples/replay/run.py",family,"--plans",str(work/"plans"),
                    "--exe",str(work/("direct-"+verifier+".exe")),"--folder",str(fresh),
                    "--start",str(j),"--stop",str(j+1)]
        p=subprocess.run(cmd,cwd=HOME,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                         text=True,encoding="utf8",errors="replace")
        need(p.returncode==0 and "Partial run." in p.stdout,"direct replay failed",file,p.stdout)
        compare(file)
        return family
    print("DIRECT matched before this invocation",dict(completed),"to do",len(tasks),flush=True)
    start=time.monotonic()
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        pending=[pool.submit(one,t) for t in tasks]
        try:
            for job in as_completed(pending):
                key=job.result()
                if key is None:
                    continue
                completed[key]+=1
                total=sum(completed.values())
                if total%50==0 or total==3630 or total<=3:
                    print(f"DIRECT {total}/3630 {dict(completed)}  {time.monotonic()-start:.2f} s",flush=True)
        except BaseException:
            stop.set()
            raise
    if stop.is_set():
        print("PAUSED after active shards. Remove PAUSE before continuing with --resume.")
        raise SystemExit(2)
    need(completed==Counter({f:n for f,n,*_ in FAMILIES}), "incomplete direct pass",completed)
    py("triples/replay/run.py","all","--folder",fresh,
       same=REPLAY/"full.txt",report=work/"direct-full.txt")
    need(saved==identity(work,"direct"),"changed inputs during direct replay")
    print("DIRECT PASS. All 3630 direct receipts and the aggregate match after LF normalization.")
    print("This shares the original parent plans, partition rules and contact checker.")


def geometry(a):
    compiler=which(a.cxx)
    need(compiler,"C++ compiler unavailable",a.cxx)
    work=a.work.resolve()
    if a.resume:
        need(work.is_dir() and (work/"resume.json").is_file(),"not an initialized run",work)
    else:
        need(not work.exists(),"choose a new workspace",work)
    need(not any(work.is_relative_to(p) for p in
             (HOME/"paper",HOME/"triples",HOME.parent/"Langton-Highway",HOME.parent/"research",HOME/"output")),
         "keep the workspace out of the source and evidence directories")
    work.mkdir(parents=True,exist_ok=a.resume)
    plans=work/"plans"
    if not a.resume:
        run([compiler,"--version"])
    def build(target,unit,*defs):
        dest=work/(target+".exe")
        args=[compiler,"-O3","-std=c++17",*["-D"+v for v in defs]]
        if os.name=="nt":
            args+=["-Wl,--stack,67108864"]
        run([*args,unit,"-o",dest])
        return dest
    if not a.resume:
        py("triples/all/baseline.py",contains=("matched parents.csv","matched children.csv.gz"),report=work/"baseline.txt")
        py("triples/all/plan.py","--out",plans,report=work/"inputs.txt")
        if a.mode!="direct":
            witness=build("witness","triples/all/witness.cpp","CLEAN_ENDPOINT")
    if a.mode=="direct":
        direct_check(a,work,build)
        return
    if a.mode=="rebuild":
        rebuild(a, work, build)
        return
    if a.mode=="forest":
        pair=build("pair","triples/replay/pair/audit.cpp")
        contact=build("contacts","triples/all/contact_check.cpp")
        py("triples/replay/pair/run.py","all","--plans",plans,"--exe",pair,
           same=REPLAY/"pair/full.txt",report=work/"pair.txt")
        py("triples/all/contact_check.py","--plans",plans,"--exe",contact,"--all-parents","--progress","100000",
           same=ALL/"contact_check.txt",report=work/"contacts.txt")
        py("triples/all/complete.py","triples/all","--plans",plans,"--check",witness,
           same=ALL/"results.txt",report=work/"forest.txt")
        print("FOREST PASS. Input cover, contact checks and all transferred regions verified.")
        print("This command does not replay the directly accepted regions.")
        return
    main,resolve=build_targets(build)
    direct=direct_targets(build)
    fresh=work/"all"
    expected_trees=set()
    for family,n,kind,target,verifier,j in samples():
        window=["--start",j,"--stop",j+1]
        py("triples/all/work.py",kind,fresh/family,n,"--plans",plans,"--exe",main[target],
           "--jobs",1,*window,contains=("Partial run.",))
        file=Path(family)/f"{j:04}.txt"
        need(raw(fresh/file)==raw(ALL/file), "regenerated shard differs",file)
        if any(line.startswith("U ") for line in raw(fresh/file).splitlines()):
            expected_trees.add(family+"-"+file.name)
        py("triples/replay/run.py",family,"--plans",plans,"--exe",direct[verifier],
           "--folder",work/"direct",*window,contains=("Partial run.",))
        actual=raw(work/"direct"/file)
        saved=raw(REPLAY/"direct"/file)
        need(actual==saved,"direct receipt differs",file)
        print("MATCH",file.as_posix(),sha256(actual.encode()).hexdigest(),flush=True)
    py("triples/all/complete.py",fresh,"--plans",plans,"--produce",resolve,"--check",witness,
       "--partial",contains=("guarded leaves 0","Deferred roots checked","PARTIAL results only."),
       report=work/"sample-forest.txt")
    need({p.name for p in (fresh/"deferred").glob("*.txt")}==expected_trees,"sample tree names")
    for name in sorted(expected_trees):
        need(raw(fresh/"deferred"/name)==raw(ALL/"deferred"/name),"sample tree differs",name)
    print("SAMPLE PASS. Seven primary shards, their direct receipts and associated trees match.")
    print("Partial geometry only. A sample cannot certify global coverage.")
def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("mode",choices=["read","forest","sample","rebuild","direct"],nargs="?",default="read")
    ap.add_argument("--work",type=Path)
    ap.add_argument("--cxx",default="g++")
    ap.add_argument("--jobs",type=int,default=1,help="workers for rebuild or direct (default 1)")
    ap.add_argument("--resume",action="store_true",help="continue an initialized rebuild or direct replay")
    a=ap.parse_args()
    need(a.jobs>0 and (a.mode in ("rebuild","direct") or (a.jobs==1 and not a.resume)),
         "use positive jobs; --resume and multiple workers are for rebuild or direct")
    need(sys.version_info>=(3,11) and not sys.flags.optimize and sys.byteorder=="little",
         "use Python 3.11+ without optimization on a little-endian machine")
    print("Python",sys.version.split()[0],flush=True)
    if a.mode=="read":
        need(a.work is None,"read does not use --work")
        read_check()
    else:
        need(a.work is not None,"specify --work and an unused path")
        geometry(a)
if __name__=="__main__":
    main()
