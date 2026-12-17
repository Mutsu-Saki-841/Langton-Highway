"""Run all C search shards with separate logs. No network and no writes to input files."""
import sys,os,time,subprocess,pathlib,concurrent.futures,hashlib
def shard(job):
    exe,rel,dst=job
    with dst.open("xb") as f:
        t=time.time()
        p=subprocess.run([str(exe),*map(str,rel)],stdout=f,stderr=subprocess.STDOUT,
            creationflags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0)
        print(dst,p.returncode,round(time.time()-t,1),flush=True)
        if p.returncode: return False
    return 'unresolved=0' in dst.read_text()
def main():
    if len(sys.argv)!=6:raise SystemExit("run.py executable logfolder budget parts workers")
    exe=pathlib.Path(sys.argv[1]).resolve()
    d=pathlib.Path(sys.argv[2]);d.mkdir(parents=True,exist_ok=True)
    budget,parts,cpu=map(int,sys.argv[3:])
    with concurrent.futures.ThreadPoolExecutor(cpu) as pool:
        ok=list(pool.map(shard,[(exe,[budget,j,parts],d/f'part{j:03}.txt') for j in range(parts)]))
    if not all(ok):raise SystemExit("At least one shard failed")
    print("all shard processes exited cleanly",len(ok))
if __name__=='__main__':main()
