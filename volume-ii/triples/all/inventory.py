"""Read-only integrity check and census for the archived three-cell proof.
No calls to the simulator. Compare the SHA-256 of each ordered family with
results.txt. This is intentionally strict about the chosen record order.
"""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

# Input summaries in the order in which complete.py traverses them.
ROOT = Path(__file__).resolve().parent
FAMILIES = dict(near=1024, outer=768, inner=768, planes=1024, spaces=46)


def require(what, *msg):
    if not what:
        raise ValueError(msg)


def count(src, reference):
    report = reference.read_text(encoding="utf-8-sig").splitlines()
    require(report[-1] == "All partitions and all deferred regions verified (phase 0, height >= 5).")
    require(report[-2] == "Deferred roots checked against parent plans.")
    require("guarded leaves 0" in report and "global 971194 1460" in report)
    totals = Counter()
    rows = {}
    deferred = Counter()
    trees = set()
    for family, n in FAMILIES.items():
        h = sha256()
        d = Counter()
        leaves = Counter()
        m = 0
        for j in range(n):
            file = src / family / f"{j:04d}.txt"
            raw = file.read_bytes().replace(b"\r\n", b"\n")
            h.update(f"{file.name} {sha256(raw).hexdigest()}\n".encode("ascii"))
            text = raw.decode("ascii").splitlines()
            line = text[-1]
            values = {key:int(value) for key, value in re.findall(r"(\w+)=(\d+)", line)}
            d.update(values)
            if family in ("planes", "spaces"):
                for k in range(4):
                    tag, dim, _, _, ok, _ = text[k-6].split()
                    require(tag == "dim" and int(dim) == k)
                    d[f"closed_dim_{k}"] += int(ok)
            roots = sum(s.startswith("U ") for s in text)
            require(roots == values["unresolved"], file)
            if not roots:
                continue
            tree = src / "deferred" / f"{family}-{file.name}"
            trees.add(tree)
            header, body = tree.read_text(encoding="ascii").split("\n",1)
            require(re.fullmatch(r"input [0-9a-f]{64}", header), tree)
            h.update(body.encode("ascii"))
            for line in body.splitlines():
                t = line.split()
                tag = t[0]
                require(tag in ("L","P","B","total"), tree)
                if tag in ("B","P"):
                    deg = int(t[3]) if tag == "B" else 0
                    require(int(tag == "B") <= deg <= (3 if tag == "B" else 0))
                    leaves[deg] += 1
                if tag == "total":
                    require(int(t[1]) == roots, tree)
            m += roots
        head, = (k for k,s in enumerate(report) if s.strip().startswith(family+" "))
        require(report[head].split()[:4] == [family,str(n),"of",str(n)])
        require(h.hexdigest() == report[head].split()[-1], family,"changed order or data")
        for label, line in enumerate(report[head+1:head+3]):
            x = {k:int(v) for k,v in re.findall(r"(\w+)=(\d+)",line)}
            if label == 0:
                if family == "near":
                    x["cases"] = x.pop("finite")
                for k in ("cases","finite","roots","rows","unresolved","work","near",
                          "slab","outer","closed",*(f"closed_dim_{i}" for i in range(4))):
                    if k in d or k in x:
                        require(d[k] == x.get(k,0), family,k,d[k],x.get(k,0))
            else:
                require(leaves[0] == x.get("P",0) and sum(leaves.values()) == x.get("replayed",0) == x.get("endpoint",0))
                deferred.update(x)
        rows[family] = d
        totals.update(leaves)
        print(family, n, "digest matches", "deferred", m, "leaves", *(leaves[k] for k in range(4)))
    require(trees == set((src/"deferred").glob("*.txt")), "extra certificates")
    a,b,c,d,e = rows.values()
    roots = [a["cases"], b["roots"] + c["roots"], d["outer"] + d["slab"] + e["near"], e["outer"] + e["slab"]]
    require(roots == [2275879588,145697828,2650102,13750],roots)
    main = [d[f"closed_dim_{i}"]+e[f"closed_dim_{i}"] for i in range(4)]
    # The last attempt on a line belongs to the inserted tail or a U root.
    main[0] += a["cases"] + b["cases"] + c["cases"] - roots[1]
    main[1] += b["closed"] + c["closed"]
    final = [main[i]+totals[i] for i in range(4)]
    pending = sum(d["unresolved"] for d in rows.values())
    require(pending == 15971 and deferred["replayed"] == 228310)
    require(final == [2828674475,166336991,2783177,13759], final)
    print("roots by dimension",*roots,"total",sum(roots))
    print("main by dimension",*main,"total",sum(main))
    print("deferred by dimension",*(totals[i] for i in range(4)),"total",sum(totals.values()))
    print("final by dimension",*final,"total",sum(final))
    print("deferred trees",len(trees),"roots",pending,"splits",deferred["L"])
    print("work fields",sum(d["work"] for d in rows.values()),deferred["work"])
    print("OK. Matched archived records. No geometric replay in this command.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", nargs="?", default=ROOT, type=Path)
    p.add_argument("--reference", default=ROOT/"results.txt", type=Path)
    args = p.parse_args()
    count(args.source,args.reference)
