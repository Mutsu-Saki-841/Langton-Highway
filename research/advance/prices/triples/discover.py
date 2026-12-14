"""Optional finite discovery replay. Compile discover.cpp first.

python -B discover.py ./discover [--survey]

Without --survey the upper and lower endpoint lists are read from local
files. With it they are generated from the two-site first-contact lists.
The script checks the regenerated integer tables without replacing them.
"""
import argparse
import csv
import gzip
from pathlib import Path
import subprocess
from six import ROOT, recorded_phase


def require(ok,*why):
    if not ok:
        raise ArithmeticError(why or ("discovery mismatch",))


def encode(rows):
    return "".join(" ".join(map(str,row))+"\n" for row in rows).encode("ascii")


def read(name):
    return [tuple(map(int,line.split())) for line in
            (ROOT/name).read_text(encoding="ascii").splitlines()]


def candidates():
    data = ROOT.parent.parent/"pair-audit"
    parents = {}
    with (data/"parents.csv").open(encoding="ascii") as f:
        for p in csv.DictReader(f):
            t = int(p["t1"])
            if t >= 13097:
                parents[t] = tuple(int(p[k]) for k in ("x1","y1","dx","dy"))
    require(len(parents) == 22)
    index = len(parents)
    with gzip.open(data/"children.csv.gz","rt",encoding="ascii") as f:
        next(f)
        for line in f:
            s,_,a,b,code = line.strip().split(",")
            if code not in ("R","r") or int(s) not in parents:
                continue
            x,y,dx,dy = parents[int(s)]
            for j in range(61 if code == "r" else 1):
                yield index,x-200,y-200,int(a)-200+j*dx,int(b)-200+j*dy
                index += 1
    require(index == 53101)


def command(exe,action,rows=()):
    p = subprocess.run([str(exe.resolve()),action],input=encode(rows),
                       stdout=subprocess.PIPE,check=True)
    return [tuple(map(int,line.split())) for line in p.stdout.splitlines()]


def replay(exe,survey=False):
    high,low = read("high.txt"),read("low.txt")
    if survey:
        require(command(exe,"caps",candidates()) == high,"upper endpoints")
        require(command(exe,"feet") == low,"lower endpoints")
        print("Regenerated endpoints",len(high),len(low))
    pairs = ((i,j,t,x,y,a,b,c,d,age) for i,t,x,y,a,b in high for j,c,d,age in low)
    full = sorted(command(exe,"combine",pairs))
    require(len(full) == 10238 and all(len(z) == 30 for z in full))
    require(encode(z[:-1] for z in full) == gzip.decompress((ROOT/"roots.txt.gz").read_bytes()),
            "root bank")
    print("Candidate joins",6*len(high)*len(low),"accepted",len(full))
    eligible = [z for z in full if z[12] <= 214 <= z[29] and z[13] != 1
                and z[27] in (2,46,48,51,52)]
    selected = []
    for residue in range(163):
        z = min((v for v in eligible if v[15]%163 == residue),
                key=lambda v:(v[15],v[6],v))
        coords = tuple(zip(z[:6:2],z[1:6:2]))
        selected.append((z[15],recorded_phase(coords,z[6]),*z[:12]))
    require(encode(selected) == (ROOT/"six.txt").read_bytes(),"six-letter table")
    print("Eligible at common cut",len(eligible),"selected",len(selected))
    source = next(z for z in full if z[26:29] == (32850,1,5))
    bridge = (*(x-40 for x in source[:6]),source[6]+2080,9977,
              *(x+2080 for x in source[7:12]),source[12]+80,0)
    require(bridge == tuple(map(int,(ROOT/"bridge.dat").read_text().split())))
    print("PASS")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("exe",type=Path)
    p.add_argument("--survey",action="store_true")
    a = p.parse_args()
    replay(a.exe,a.survey)

