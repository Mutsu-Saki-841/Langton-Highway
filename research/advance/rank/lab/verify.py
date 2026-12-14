"""Compare the HTML against law.py and replay independent Cartesian trajectories.

Python 3.10+ and Node.js 18+. No network, browser or packages needed.
"""
from __future__ import annotations
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import law
import build

W=law.gaps.W
assert W==build.W


def encode(points):
    return " ".join(sorted(f"{x},{y}" for x,y in points))


def cases():
    # Raw counts are used at every census change, including subcritical ties.
    small={}
    for k in (5,6,7,8):
        with gzip.open(HERE.parent/"data"/f"f{k}.txt.gz","rt",encoding="ascii") as f:
            small[k]=[tuple(map(int,x.split()[:4])) for x in f if not x.startswith("CLOSED")]
    lengths=[*range(1,142),207,208,209,1024,4096,30000,40001,10**30+31,10**66]
    masses=[*range(24),31,512,513,10**28+3]
    inputs=[]
    for k in lengths:
        for m in masses:
            b=law.base(m,k)[0]
            d=law.price(k,m,1)
            budgets={0,b,max(0,b-1),b+1,10**40}
            if d is not None:
                budgets.update((max(d-1,0),d,d+1))
            if 5<=k<=8 and m<=16:
                for a,c,_,_ in small[k]:
                    if a<=m and (d is None or c<d):
                        budgets.update((c,max(0,c-1)))
            n=(0,1,5,64)[(k+3*m)%4]
            if k>=10**30:
                n=10**25+7
            inputs.append([str(m),str(k),str(n),list(map(str,sorted(budgets)))])
    return inputs,small


def check_case(spec,row,small,counts):
    mm,kk,nn,amounts=spec
    m,k,n=map(int,(mm,kk,nn))
    b,seed=law.base(m,k)
    d=law.price(k,m,1)
    gotb,gotd,minseed,family,obs=row
    assert (int(gotb),None if gotd is None else int(gotd),minseed)==(b,d,encode(seed)),(spec,row)
    if not m:
        assert family is None
    else:
        ex=law.family(k,m,n)
        expected=[encode(ex["base_seed"]),encode(ex["added"]),str(ex["N_k"]),str(ex["entry"]),
                  str(ex["first_difference"]),ex["entry_phase"],*map(str,ex["shift_per_period"]),
                  ex["departure_phase"],ex["bridge"],ex["return_phase"]]
        assert family==expected,(spec,family,expected)
    assert len(obs)==len(amounts)
    for amount,items in zip(amounts,obs):
        B=int(amount)
        nstreams,e=None,None
        if B<b:
            status="none"
            nstreams=0
        elif d is not None and B>=d:
            status="delay"
        else:
            status="finite"
            if m==0:
                nstreams,e=1,9977
            elif k in small:
                options=[q for q in small[k] if q[0]<=m and q[1]<=B]
                nstreams,e=sum(q[2] for q in options),max(q[3] for q in options)
                if B in (b,d-1):
                    assert law.finite_counts(k,m,B)==(nstreams,e)
            elif k>=9 and B==0:
                e=0 if k>=13 else 12*m-(97 if m%2 else 106)
        assert items[:3]==[status,nstreams,None if e is None else str(e)],(spec,amount,items,status,nstreams,e)
        if items[3] is not None:
            c=int(items[3])
            assert b<=c<=B and e is not None
            if k in small:
                assert any(z[0]<=m and z[1]==c and z[3]==e for z in small[k])
        elif e and m and m<=512:
            raise AssertionError(("missing maximum",k,m,B,e))
        counts[status]+=1


def check_frames(records):
    # The tested JS uses a set of coordinate strings and integer headings.
    # Here the ant is a Gaussian integer with multiplication for turns.
    total=0
    runs=defaultdict(int)
    for points,e,p,digest,kind in records:
        seed={complex(*map(int,s.split(","))) for s in points.split()}
        board=seed.copy()
        z,h=0j,1j
        report=hashlib.sha256()
        stream=[]
        for t in range(e+209):
            hit=z in board
            stream.append("1" if hit else "0")
            heading=(1j,1,-1j,-1).index(h)
            report.update(struct.pack("<iiHBB",int(z.real),int(z.imag),len(board),heading,hit))
            board.symmetric_difference_update({z})
            h*=1j if hit else -1j
            z+=h
        assert report.hexdigest()==digest,(points,e,p,kind)
        w="".join(stream)
        assert w[e:]==law.gaps.phase(p,209)
        assert not e or w[e-1]!=W[(p-1)%104]
        # Exact infinite continuation at a complete phase-zero boundary.
        u=e+(-p)%104
        where,lane=list(law.gaps.actual(w[:u]))[-1][:2]
        ink={(int(s.real),int(s.imag)) for s in seed}
        for a,_,t in law.gaps.actual(w[:u]):
            if t<u:
                ink.symmetric_difference_update({a})
        assert law.gaps.next_break(0,lane,*where,ink) is None,(kind,e,p)
        total+=len(stream)
        runs[kind]+=1
    print("Exact replay hashes and infinite tails",len(records),"distinct seeds,",total,"frames.")
    print("First occurrence by view",dict(sorted(runs.items())))


def main():
    if not __debug__:
        raise RuntimeError("Keep Python assertions enabled")
    assert build.build()==build.OUT.read_bytes()
    inp,small=cases()
    raw=subprocess.run(["node",str(HERE/"check-data.cjs")],check=True,
        input=json.dumps(inp).encode("utf-8"),stdout=subprocess.PIPE,cwd=HERE)
    out=json.loads(raw.stdout)
    assert len(out["rows"])==len(inp)
    counts=defaultdict(int)
    for spec,row in zip(inp,out["rows"]):
        check_case(spec,row,small,counts)
    print("Independent law.py queries",len(inp),"across",sum(counts.values()),"budget cases",dict(sorted(counts.items())))
    print("Base types",out["baseTypes"],"bridges",out["bridgeTypes"],"including",out["canonical"],"canonical winners")
    print("Engine simulations: base",out["minima"],"delayed",out["delays"],"distinct maximum additions",out["maximum"])
    print("Stored finite maximizers",out["census"],"symbolic delays",out["symbolic"],"frames",out["steps"])
    check_frames(out["lives"])
    for k in range(1,15):
        threshold=next((m for m in range(1,23) if law.price(k,m,1)==0),None)
        assert threshold==([1]*4+[4,6,14,16]+[None]*6)[k-1]
    print("PASS. Static HTML, thresholds, coordinates, timings, censuses and trajectories.")


if __name__=="__main__":
    main()
