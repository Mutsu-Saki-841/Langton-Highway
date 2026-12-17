"""Compare two independently generated sweeps of inner rays with the archive.

Python 3.11+, standard library. Supply the two directories of 768 raw
inner shards from separate runs of sweep.cpp built with LANES=3 and
LANES=4 respectively. The strict production replay in referee.py is
separate. It never sorts or changes a row to obtain agreement.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASE = HERE.parent if HERE.name=="distribution" else HERE
ARCHIVE = BASE/"triples/all/inner"

def need(ok, *info):
    if not ok:
        raise ValueError(info)

def load(p):
    raw = p.read_bytes().replace(b"\r\n",b"\n")
    need(raw.endswith(b"\n") and b"\r" not in raw,"line breaks",p)
    lines=raw.decode("ascii").splitlines()
    u=lines[:-3]
    exposure, hist, summary=lines[-3:]
    need(all(v.startswith(("U ","F ")) for v in u) and hist.startswith("hist ") and summary.startswith("sweep 1 "),
         "unexpected records",p)
    a=exposure.split()
    need(len(a)==5 and a[0]=="exposure","exposure",p)
    summary, count = re.subn(r" at=-?\d+(?:,-?\d+){4} ", " at=* ",summary)
    need(count==1,"maximizer",p)
    # These keys are for the diagnostic only. They retain the complete
    # multiplicity of U and F rows, both maxima, histogram, work and hash.
    key=(Counter(u), a[1], a[-1], hist, summary)
    return raw,key,u,exposure,lines[-1]

def classify(a, b):
    need(a[1]==b[1],"transfer parameters, counts, histogram, extrema or work differ")
    if a[0]==b[0]:
        return "same"
    changes=[]
    for i,what in [(2,"order"),(3,"cost-witness"),(4,"time-witness")]:
        if a[i]!=b[i]:
            changes.append(what)
    need(changes,"unexpected text difference")
    return "+".join(changes)

def compare(first, second, split, *, partial=False):
    want={f"{i:04}.txt" for i in range(768)}
    for folder in [ARCHIVE,first,second]:
        names={p.name for p in folder.glob("*.txt")}
        need(names<=want and (partial or names==want),"membership",folder)
    lines=["shard\tlanes3_vs_archive\tlanes4_vs_archive\tall_changes\tsha256_lf_archive\tsha256_lf_lanes3\tsha256_lf_lanes4"]
    singles={3:[],4:[]}
    results=Counter()
    for j in range(768):
        name=f"{j:04}.txt"
        if partial and not all((folder/name).exists() for folder in (first,second)):
            continue
        a,b,c=[load(folder/name) for folder in (ARCHIVE,first,second)]
        try:
            bdiff,cdiff,change = classify(a,b),classify(a,c),classify(b,c)
        except ValueError as e:
            raise ValueError(name,e) from e
        need(bdiff=="same" or cdiff=="same","neither raw file matches",name)
        if bdiff!=cdiff:
            singles[3 if bdiff=="same" else 4].append(j)
        results[change]+=1
        lines.append("\t".join([f"{j:04}",bdiff,cdiff,change,
                                *[sha256(r[0]).hexdigest() for r in (a,b,c)]]))
    print("Shards tested:",len(lines)-1)
    for k,v in singles.items():
        print("Only",k,"lanes reproduce the archived order and witnesses:",len(v),
              "first and last", (v[0],v[-1]) if v else None)
    print("Both lane settings agree with the archive:",results["same"])
    for k,c in sorted(results.items()):
        if k!="same":print(k,c)
    intervals=(max(singles[3],default=-1)+1,min(singles[4],default=768))
    print("Possible single switches from three lanes to four, inclusive:",*intervals)
    if not partial:
        need(intervals[0]<=split<=intervals[1],"layout mismatch",split,intervals)
        print("Exact reconstruction using three lanes on [0,%d) and four on [%d,768)."%(split,split))
        print("No difference in U/F row multisets, maxima, histograms, work or accumulated hashes.")
        print("These comparisons do not verify the geometric certificates.")
    else:
        print("Partial diagnostic only.")
    return ("\n".join(lines)+"\n").encode("ascii")

def keyed_tree(root, shard, entries):
    """Bind each ordered B/L/P subtree to its full input row before comparing."""
    path=root/("inner-"+shard.name)
    handoffs=[s for s in entries if s.startswith("U ")]
    if not handoffs:
        need(not path.exists(),"orphan tree",path)
        return None
    rows=path.read_text(encoding="ascii").splitlines()
    need(re.fullmatch("input [0-9a-f]{64}",rows[0]),"bad input digest",path)
    need(rows[-1].split()[:2]==["total",str(len(handoffs))],"bad tree count",path)
    bodies=[[] for _ in handoffs]
    last=-1
    for s in rows[1:-1]:
        tag,i,rest=s.split(" ",2)
        k=int(i)
        need(tag in ("B","L","P") and last<=k<=last+1 and 0<=k<len(handoffs),"bad tree",path)
        bodies[k].append((tag,rest))
        last=k
    need(all(bodies),"missing subtree",path)
    return rows[-1],Counter((k,tuple(v)) for k,v in zip(handoffs,bodies,strict=True))


def compare_trees(first,second,left,right):
    trees=roots=actions=0
    names=set()
    for j in range(768):
        key=Path(f"{j:04d}.txt")
        a,b,c=[load(folder/key)[2] for folder in (ARCHIVE,first,second)]
        archived=keyed_tree(ARCHIVE.parent/"deferred",key,a)
        need(archived==keyed_tree(left,key,b)==keyed_tree(right,key,c),
             "subtree for a specific handoff differs",key)
        if archived:
            names.add("inner-"+key.name)
            trees+=1
            roots+=archived[1].total()
            actions+=sum(len(body)*n for (_,body),n in archived[1].items())
    for d in (ARCHIVE.parent/"deferred",left,right):
        need({p.name for p in d.glob("inner-*.txt")}==names,"tree membership",d)
    need(roots==13002,"number of inner handoffs",roots)
    print("TREE ORDER CHECK PASS.",trees,"tree files per layout,",roots,
          "input rows,",actions,"B/L/P actions per layout.")
    print("The full U row, multiplicity, ordered subtree and terminal totals agree.")
    print("Input hashes and geometry must also be checked on each tree by complete.py.")


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("three",type=Path)
    p.add_argument("four",type=Path)
    p.add_argument("--split",type=int,default=386)
    p.add_argument("--create",type=Path)
    p.add_argument("--verify",type=Path)
    p.add_argument("--trees",nargs=2,type=Path,metavar=("TREES3","TREES4"),
                   help="also compare regenerated inner subtrees using the full U row as key")
    a=p.parse_args()
    need(len({f.resolve() for f in (a.three,a.four,ARCHIVE)})==3,"use two independent directories")
    data=compare(a.three,a.four,a.split)
    if a.trees:
        need(len({p.resolve() for p in (*a.trees,ARCHIVE.parent/"deferred")})==3,
             "use two fresh directories of proof trees")
        compare_trees(a.three,a.four,*a.trees)
    if a.create:
        with a.create.open("xb") as out:out.write(data)
    if a.verify:
        need(a.verify.read_bytes().replace(b"\r\n",b"\n")==data,"saved table differs")
    print("LANE CHECK PASS. TSV SHA-256",sha256(data).hexdigest())
if __name__=="__main__":
    main()
