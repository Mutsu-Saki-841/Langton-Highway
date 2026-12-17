"""Join each original shard, direct receipt and optional transfer tree by key.

Run from the study root. The optional workspace paths are the directories
given to referee.py rebuild and direct. This index audits counts and file
identity only. It never runs an ant or certifies a gluing argument.

    python -B distribution/shards.py --verify output/audit/shards.tsv
    python -B distribution/shards.py --rebuilt clean-main --replayed clean-direct
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

HOME = Path(__file__).resolve().parents[1]
MAIN = HOME/"triples/all"
DIRECT = HOME/"triples/replay/direct"
NAMES = ("near", "outer", "inner", "planes", "spaces")
PARTS = (1024, 768, 768, 1024, 46)
FWD = (0, 157, 13002, 2289, 523)
HEADER = ("family shard roots handoffs primary_points primary_bands "
          "direct_points direct_bands leaf_points leaf_bands "
          "primary_sha256_lf direct_sha256_lf tree_sha256_lf").split()

def require(condition, *info):
    if not condition:
        raise ValueError(info)

def payload(base, other, key):
    path = base/key
    require(path.is_file() and not path.is_symlink(), "invalid input", path)
    data = path.read_bytes().replace(b"\r\n", b"\n")
    require(b"\r" not in data and data.endswith(b"\n"), "line endings", path)
    if other:
        fresh = other/key
        require(fresh.is_file() and not fresh.is_symlink() and
                fresh.resolve().is_relative_to(other.resolve()) and
                fresh.read_bytes().replace(b"\r\n", b"\n") == data, "reproduction differs", fresh)
    return data.decode("ascii").splitlines(), sha256(data).hexdigest()

def row(i, j, rebuilt=None, replayed=None):
    family = NAMES[i]
    key = Path(family)/f"{j:04d}.txt"
    main, hexa = payload(MAIN, rebuilt, key)
    direct, hexb = payload(DIRECT, replayed, key)
    a = {k:int(v) for k,v in re.findall(r"\b(\w+)=(\d+)", main[-1])}
    ds = direct[2].split()
    require(ds[:3]==["DIRECT", str(i), str(j)] and direct[1].split()[-1]==hexa,
            "receipt binding", key)
    b = dict(zip(ds[3::2], map(int, ds[4::2]), strict=True))
    require(2*len(b)+3==len(ds), "duplicate counters", key)
    if i==0:
        roots = points = a["cases"]
        bands = 0
    elif i in (1, 2):
        roots, bands = a["roots"], a["closed"]
        points = a["cases"]-roots
    else:
        roots = a["slab"]+a["outer"]+(a["near"] if i==4 else 0)
        dims = [line.split() for line in main[-6:-2]]
        require([z[:2] for z in dims]==[["dim",str(k)] for k in range(4)], "dimension", key)
        points = int(dims[0][4])
        bands = sum(int(z[4]) for z in dims[1:])
    u = sum(line.startswith("U ") for line in main)
    require(roots==b["roots"] and u==a["unresolved"]==b["deferred"], "root counts", key)
    leaves0 = leaves1 = 0
    hexc = "-"
    if u:
        key2 = Path("deferred")/(family+"-"+key.name)
        tree, hexc = payload(MAIN, rebuilt, key2)
        require(tree[-1].split()[:2]==["total", str(u)], "handoffs", key2)
        leaves0 = sum(t.startswith("P ") for t in tree)
        leaves1 = sum(t.startswith("B ") for t in tree)
        require(leaves0+leaves1>=u, "missing leaves", key2)
    return [family, f"{j:04d}", roots, u, points, bands, b["points"], b["strips"],
            leaves0, leaves1, hexa, hexb, hexc]

def index(rebuilt, replayed):
    rows = []
    trees = set()
    for i,(family,n) in enumerate(zip(NAMES,PARTS,strict=True)):
        names = {f"{j:04d}.txt" for j in range(n)}
        for folder in (MAIN,DIRECT,rebuilt,replayed):
            if folder:
                require(names=={p.name for p in (folder/family).glob("*.txt")}, "membership", folder, family)
        batch = [row(i,j,rebuilt,replayed) for j in range(n)]
        pending = sum(r[3] for r in batch)
        require(pending==FWD[i], family, "pending inputs", pending)
        for r in batch:
            if r[3]:
                trees.add(f"{r[0]}-{r[1]}.txt")
        print(family, n, "roots", sum(r[2] for r in batch), "handoffs", pending, flush=True)
        rows.extend(batch)
    require(len(trees)==1317, "tree count")
    for folder in (MAIN,rebuilt):
        if folder:
            require(trees=={p.name for p in (folder/"deferred").glob("*.txt")}, "tree membership", folder)
    t = Counter({k:sum(r[k] for r in rows) for k in range(2,10)})
    require(len(rows)==3630 and t[2]==2424241268 and t[3]==15971 and t[4]+t[5]==2997580092
            and (t[8],t[9])==(21639,206671), "aggregate counts", t)
    print("Primary points and bands", t[4], t[5])
    print("Alternate points and bands", t[6], t[7])
    print("Shards with different endpoint counts", sum(r[4:6]!=r[6:8] for r in rows))
    print("Transfer files, points and bands",len(trees), t[8], t[9])
    if rebuilt:
        print("Matched 3630 regenerated primary records and 1317 regenerated trees after LF normalization.")
    if replayed:
        print("Matched 3630 regenerated direct receipts after LF normalization.")
    return "".join("\t".join(map(str,r))+"\n" for r in [HEADER]+rows).encode("ascii")

def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--rebuilt",type=Path,help="workspace for the full primary regeneration")
    p.add_argument("--replayed",type=Path,help="workspace for the full direct replay")
    out=p.add_mutually_exclusive_group()
    out.add_argument("--create",type=Path,help="save the TSV to a new path")
    out.add_argument("--verify",type=Path,help="compare the entire TSV with a prior index")
    a = p.parse_args()
    def workspace(path, folder, original, mode):
        if path is None:
            return None
        import json
        d=(path/folder).resolve()
        require(d.is_dir() and not d.samefile(original), "specify a separate workspace", d)
        require(json.loads((path/"resume.json").read_bytes())["mode"]==mode,"wrong workspace",path)
        return d
    data = index(workspace(a.rebuilt,"all",MAIN,"rebuild"),workspace(a.replayed,"direct",DIRECT,"direct"))
    if a.create:
        with a.create.open("xb") as stream:
            stream.write(data)
    if a.verify:
        require(a.verify.read_bytes().replace(b"\r\n",b"\n")==data,"stale index")
    print("SHARD INDEX PASS. SHA-256",sha256(data).hexdigest())
    print("This is a comparison of counts and normalized files. No geometry was rerun.")

if __name__=="__main__":
    main()
