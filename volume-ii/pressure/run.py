"""Run disjoint shards locally. Logs are created once, never overwritten."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys
import os
import subprocess
import time


def run(shard):
    t=time.monotonic()
    path=folder/f'{shard:03d}.txt'
    flags=(subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW) if os.name=='nt' else 0
    with path.open('xb') as out:
        subprocess.run([str(exe),str(budget),str(shard),str(parts)],stdout=out,check=True,
                       creationflags=flags)
    if not path.read_bytes().strip().endswith(b' done'):
        raise RuntimeError(path)
    print('shard',shard,'seconds',round(time.monotonic()-t,1),flush=True)


if __name__=='__main__':
    exe=Path(sys.argv[1]).resolve()
    folder=Path(sys.argv[2])
    folder.mkdir(exist_ok=True)
    budget,parts,workers=map(int,sys.argv[3:])
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run,range(parts)))
