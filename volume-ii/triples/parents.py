"""The two-dimensional part of the disjoint first-contact partition.
Read the original uncompressed parent and child checksums before use.
Run from any directory, Python >=3.10.
"""
import csv, gzip, hashlib, io, sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
BASE=(ROOT if (ROOT/"research").is_dir() else ROOT/"Langton-Highway")/"research"/"advance"/"pair-audit"

def require(v,*why):
    if not v:
        raise ValueError(why)

def make(d=BASE):
    a=(d/"parents.csv").read_bytes().replace(b"\r\n",b"\n")
    c=gzip.decompress((d/"children.csv.gz").read_bytes()).replace(b"\r\n",b"\n")
    print("parents SHA-256",hashlib.sha256(a).hexdigest())
    print("children SHA-256",hashlib.sha256(c).hexdigest())
    require(hashlib.sha256(a).hexdigest()=="4ee2c0f1ca0a534c6d75e75bdb4562a4addda876a977662b7f00e40d9ce39be0")
    require(hashlib.sha256(c).hexdigest()=="c883c9110e916669dd0fcd0dc3a51029d46b6a161f5384b5a96b6a3056a2f7fe")
    parents={r['t1']:r for r in csv.DictReader(io.StringIO(a.decode("ascii"))) if int(r["c"])}
    require(len(parents)==22)
    plan=[]
    by=Counter()
    for t1,t2,x,y,code in csv.reader(io.StringIO(c.decode("ascii"))):
        if t1 not in parents or code not in ("M","l","r"):
            continue
        r=parents[t1]
        ax=(1 if r["dx"]==r["dy"] else 2)*(1 if int(r["dx"])>0 else -1)
        # The first contact and the second need not occur in the order
        # of the two spatial gaps. A bit identifies each translated cell.
        a=(-1,3 if code=="r" else 1)
        b=(-1,3) if code=="M" else (ax,2)
        line=(int(r['x1']),int(r['y1']),int(x),int(y),*a,*b)
        plan.append(' '.join(map(str,line)))
        by[code]+=1
    require(len(plan)==len(set(plan))==506 and by==dict(M=22,l=22,r=462))
    print("pilot quadrants",dict(by))
    return ("\n".join(plan)+"\n").encode("ascii")

if __name__=="__main__":
    out=make(Path(sys.argv[1]) if len(sys.argv)>1 else BASE)
    file=Path(__file__).with_name("parents.txt")
    print("output SHA-256",hashlib.sha256(out).hexdigest())
    if file.exists():
        require(file.read_bytes().replace(b"\r\n",b"\n")==out)
    else:
        file.write_bytes(out)
