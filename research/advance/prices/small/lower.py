"""Finite obstruction certificates for the small-target pointwise theorem.

Run with --binary ./bound and optionally --second ./independent to regenerate
the prefix lists. Without those options only the saved lists are checked.
"""
from collections import Counter
import argparse
from pathlib import Path
import subprocess
from lookup import EXCEPTIONS, HERE, uniform, witness
from verify import STEP, certify, factors, first_candidate, prefix, profile, require


# Each pair below is (target n, obstructing window r). Every positive claim
# about smaller thresholds is verified independently by verify.py.
POINTS = {
    2: [(162,41),(197,76)],
    3: [(126,34),(142,39),(150,41),(158,41),(161,28),(163,28),(164,37),
        (166,39),(167,40),(168,41),(170,41),(172,37),(173,32),(174,35),
        (175,33),(176,34),(177,36),(178,40),(179,41),(182,32),(187,37),
        (191,38),(192,39),(193,40),(194,41),(198,40),(199,41)],
    4: [(67,34),(70,39),(71,27),(72,39),(80,34),(83,27),(85,33),
        (86,34),(87,39),(90,34),(100,33),(101,38),(102,39),(106,37),
        (108,39),(110,39),(111,33),(113,37),(114,38),(115,39),(117,38),
        (118,34),(121,37),(123,39),(124,56),(125,32),(127,34),(130,40),
        (131,38),(132,39)],
    5: [(n,r) for n,rs in EXCEPTIONS.items() for r in rs],
    10: [(20,19)],
    11: [(11,19)],
}
GROUP = {f"u{m}": (m, min(r for n,r in pairs), max(n for n,r in pairs), pairs)
         for m,pairs in POINTS.items()}
GROUP.update({
    "six4": (4,6,1,[(0,6),(1,6)]),
    "six3": (3,6,2,[(2,6)]),
    "six2": (2,6,10,[(n,6) for n in range(3,11) if n != 5]),
})
T = 600
H = 140


def search(exe, name):
    m,r,b,_ = GROUP[name]
    cmd = [str(Path(exe).resolve()),str(m),str(r),str(b),str(T)]
    run = subprocess.run(cmd,check=True,capture_output=True,text=True)
    rows = sorted(tuple(map(int,s.split())) for s in run.stdout.splitlines())
    require(len(set(rows)) == len(rows))
    print(name,run.stderr.strip())
    return rows


def encode(records):
    return "".join(" ".join(map(str,row))+"\n" for row in records).encode("ascii")


def compare(path, data, write):
    if write:
        path.write_bytes(data)
    else:
        require(path.read_bytes() == data,"regeneration mismatch",path)


def shift_guard(sites, k0=25):
    """Minimum new cost over admissible phases of a late extra black contact.

    At each of the 104 phases represented at times T to T+103 we test the
    changed trajectory for H steps. Disjointness of a translated discrepancy
    set certifies all later hits in the same phase, with no time cutoff.
    """
    w,_,poses = prefix(sites,T+208)
    tested = []
    for t in range(T,T+104):
        x,y,d = poses[t]
        if w[t] == "1" or (x,y) in {pt[:2] for pt in poses[t-104:t]}:
            continue
        x1,y1,d1 = poses[t+104]
        dx,dy = x1-x,y1-y
        require(d == d1 and abs(dx) == abs(dy) == 2)
        ink = prefix(sites,t)[1]
        later = prefix(sites,t+104)[1]
        require((x,y) not in ink)
        discrepancy = later ^ {(i+dx,j+dy) for i,j in ink}
        # At fixed line label, the projection increases by eight per shift.
        last = {}
        for i,j in discrepancy:
            label = (i*dy-j*dx, i%2)
            last[label] = max(last.get(label,-10**20),i*dx+j*dy)
        ink.add((x,y))
        recent = w[t-k0+1:t]
        count = 0
        for _ in range(H):
            require(last.get((x*dy-y*dx,x%2),-10**20) < x*dx+y*dy+8,
                    "translation overlap",sites,t)
            bit = (x,y) in ink
            recent = (recent+("1" if bit else "0"))[-k0:]
            count += recent not in factors(k0)
            ink.symmetric_difference_update({(x,y)})
            d = (d+1+2*bit) % 4
            a,b = STEP[d]
            x += a
            y += b
        tested.append(count)
    require(len(tested) == 22)
    return min(tested)


def leaf(name, row):
    """Reconstruct a prefix and determine the exact obstruction certificate."""
    m,r,b,pairs = GROUP[name]
    cost,q,*v = row
    sites = tuple(zip(v[::2],v[1::2]))
    require(q == len(set(sites)) and len(v) == 2*q and q <= m)
    bits,_,poses = prefix(sites,T)
    require(tuple(dict.fromkeys(z[:2] for z in poses[:-1] if z[:2] in sites)) == sites)
    require(cost == sum(bits[i:i+r] not in factors(r) for i in range(T-r+1)) <= b)
    if q == m:
        # This is a deterministic continuation. A failed time search would
        # be an error, never a reason to reject an unverified leaf.
        whole,_,_ = prefix(sites,1500)
        for t in range(T,len(whole)):
            cost += whole[t+1-r:t+1] not in factors(r)
            if cost > b:
                return -(t+1),-1,-1,-1
        trial = first_candidate(whole)
    else:
        trial = first_candidate(bits)
    require(trial is not None,"unresolved",name,row)
    e,p = trial
    text = certify(sites,e,p)
    v = profile(text,p)
    require(all(v[k] != n for n,k in pairs),"counterexample",row)
    if name == "six2":
        require(v[6] == 5 and q == 2)
    if q == m:
        return e,p,-1,-1
    require(q+1 == m and r >= 25 and e+104 <= T)
    # At t>=T every old failure is evaluated on a completed prefix, before
    # any altered read. The new failures at length 25 start after all of them.
    require(all(e+k <= T for n,k in pairs))
    slack = max(n-v[k] for n,k in pairs)
    extra = shift_guard(sites)
    require(extra > slack,name,row,slack,extra)
    return e,p,slack,extra


def pointwise(write):
    supplied = (HERE.parent.parent/"spectrum"/"table.txt").read_text(encoding="ascii")
    lower = {int(s.split()[0]):int(s.split()[1]) for s in supplied.splitlines()
             if s and not s.startswith("#")}
    obstruction = {}
    for m,pairs in POINTS.items():
        for n,r in pairs:
            require(lower[n] == m,n,r)
            obstruction[n] = max(obstruction.get(n,0),r)
    require(len(obstruction) == 72)
    out = []
    for n in range(211):
        entry = lower[n]
        high = max(witness(r,n)["mass"] for r in range(5,n+22))
        require(high == entry+int(n in obstruction))
        require(witness(n+21,n)["mass"] == entry)
        r = obstruction.get(n,n+21)
        require(witness(r,n)["mass"] == high)
        out.append((n,entry,high,r))
    compare(HERE/"pointwise.txt",encode(out),write)
    for n,low,high,r in out:
        require(uniform(n) == dict(n=n,entry_minimum=low,minimum=high,critical_window=r))
    six = [witness(6,n)["mass"] for n in range(11)]
    require(six == [5,5,4,3,3,2,3,3,3,3,3])
    print("Exact six-letter minima at targets 0 through 10",six)
    print("Uniform mass exceeds entry minimum by one at",len(obstruction),"targets")
    print("Lower certificates by mass",dict(sorted(Counter(lower[n] for n in obstruction).items())))


def verify(binary=None,second=None,write=False):
    path = HERE/"leaves.txt"
    if not binary:
        if second or write:
            raise ValueError("supply --binary before --second or --write")
        saved = {name:[] for name in GROUP}
        for s in path.read_text(encoding="ascii").splitlines():
            name,*fields = s.split()
            saved[name].append(tuple(map(int,fields[:-4])))
        print("Replaying saved leaves. Use --binary to check exhaustive coverage.")
    records = []
    for name in GROUP:
        rows = search(binary,name) if binary else saved[name]
        if second:
            require(rows == search(second,name),"enumerator disagreement",name)
        certs = [leaf(name,row) for row in rows]
        records.extend((name,*row,*cert) for row,cert in zip(rows,certs))
        short = [(s,x) for e,p,s,x in certs if x >= 0]
        expired = [-e for e,p,s,x in certs if e < 0]
        print(name,"leaves",len(rows),"over budget",len(expired),"by",max(expired,default=0),
              "spare",len(short),"slack",max((s for s,x in short),default=None),
              "new cost",min((x for s,x in short),default=None))
    compare(path,encode(records),write)
    pointwise(write)
    print("PASS")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",type=Path)
    p.add_argument("--second",type=Path)
    p.add_argument("--write",action="store_true")
    a = p.parse_args()
    verify(a.binary,a.second,a.write)

