"""Rebuild and check the complete leading-dimensional table. No downloads."""
from pathlib import Path
import sys
import subprocess
import tempfile

def main():
    if len(sys.argv)!=3:
        raise SystemExit("usage: python -B run.py path/to/main path/to/cross")
    a,b=map(lambda x:Path(x).resolve(strict=True),sys.argv[1:])
    root=Path(__file__).resolve().parent
    parents=root/'parents.txt'
    ref=root/'table.txt'
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"tri.dat"
        with path.open("wb") as f:
            subprocess.run([a,parents,"256","0","506"],stdout=f,check=True)
        if path.read_text(encoding='ascii')!=ref.read_text(encoding='ascii'):
            raise ValueError("generated table differs")
        print(path.read_text(encoding='ascii').splitlines()[-1],flush=True)
        subprocess.run([b,parents,path],check=True)
    for s in ('special.py','count.py'):
        subprocess.run([sys.executable,'-B',root/s],check=True)
    print("All 13750 leading-dimensional cones, including the mixed-period cone, verified.")

if __name__=="__main__":main()
