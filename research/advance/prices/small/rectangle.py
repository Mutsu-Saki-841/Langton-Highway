"""Exact minimum verification for r = 6,...,10 and n = 0,...,210.

Run verify.py first for the upper witnesses. Pass --binary ./bound to
verify exhaustive prefix coverage, and optionally --second ./independent.
Without a binary only the saved leaves and the one-site census are replayed.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import subprocess
from lookup import HERE, witness
from verify import certify, factors, first_candidate, prefix, profile, require

T = 900
H = 500


def encode(records):
    return "".join(" ".join(map(str,row))+"\n" for row in records).encode("ascii")


def compare(path,data,write):
    if write:
        path.write_bytes(data)
    else:
        require(path.read_bytes() == data,"regeneration mismatch",path)


def census():
    """Every one-site board with N6 at most 210, by a first hit on blank."""
    tape,_,poses = prefix((),3000)
    count = 0
    for boundary in range(6,len(tape)+1):
        count += tape[boundary-6:boundary] not in factors(6)
        if count > 210:
            break
    require(count > 210)
    sites = tuple(dict.fromkeys(z[:2] for z in poses[:boundary]))
    records = []
    for x,y in sites:
        seed = ((x,y),)
        bits = prefix(seed,3500)[0]
        count = 0
        for end in range(6,len(bits)+1):
            count += bits[end-6:end] not in factors(6)
            if count > 210:
                records.append(("S",x,y,-end,-1))
                break
        else:
            trial = first_candidate(bits)
            require(trial is not None,"unresolved one-site word",seed)
            e,p = trial
            text = certify(seed,e,p)
            costs = profile(text,p,10)[6:]
            for r,n in enumerate(costs,6):
                if n <= 210:
                    require(witness(r,n)["mass"] == 1,r,n,seed)
            records.append(("S",x,y,e,p,*costs))
    print("Blank bound",boundary,"sites",len(records),
          "settled",sum(row[3]>=0 for row in records),
          "last excess",max(-row[3] for row in records))
    return records


def cases():
    """For each (r,m), rule out all targets assigned m+1 cells in our table."""
    todo = defaultdict(set)
    for r in range(6,11):
        for n in range(211):
            m = witness(r,n)["mass"]-1
            require(m >= 0)
            if m >= 2:
                todo[r,m].add(n)
    return dict(sorted(todo.items()))


def compare_five():
    """Optional comparison to the external complete one- and two-site bins."""
    import gzip
    best = {199:0}
    with gzip.open(HERE.parent/"price-bins.txt.gz","rt",encoding="ascii") as f:
        next(f)
        for line in f:
            m,r,n,*v = map(int,line.split())
            if r == 5 and n <= 210:
                require(m in (1,2) and sum(v[:3]) > 0)
                best[n] = min(best.get(n,3),m)
    require(profile(certify((),9977,0),0,5)[5] == 199)
    for n in range(211):
        require(best.get(n,3) == witness(5,n)["mass"],"five-letter discrepancy",n)
    print("Five-letter row agrees with the external one- and two-site bins")


def search(exe,r,m,b):
    cmd = [str(Path(exe).resolve()),str(m),str(r),str(b),str(T)]
    run = subprocess.run(cmd,check=True,capture_output=True,text=True)
    rows = sorted(tuple(map(int,s.split())) for s in run.stdout.splitlines())
    ver,nodes,tag,hits = run.stderr.split()
    require(ver == "nodes" and tag == "hits" and len(rows) == len(set(rows)) == int(hits))
    return rows,int(nodes)


def changes(sites,r,goals,base):
    """Enumerate all phases of one extra site. Use absolute coordinates."""
    w,_,poses = prefix(sites,T+208)
    records = []
    b = max(goals)
    for t in range(T,T+104):
        x,y,d = poses[t]
        if w[t] == "1" or (x,y) in {z[:2] for z in poses[t-104:t]}:
            continue
        require((x,y) not in {z[:2] for z in poses[:t]})
        x1,y1,d1 = poses[t+104]
        dx,dy = x1-x,y1-y
        require(d1 == d and abs(dx) == abs(dy) == 2)
        a = prefix(sites,t)[1]
        after = prefix(sites,t+104)[1]
        diff = after ^ {(i+dx,j+dy) for i,j in a}
        new = sites+((x,y),)
        text,_,path = prefix(new,t+H)
        require(text[:t] == w[:t] and text[t] == "1")
        price = base
        for end in range(t+1,t+H+1):
            price += text[end-r:end] not in factors(r)
            if price > b:
                e,p = -end,-1
                break
        else:
            trial = first_candidate(text)
            require(trial is not None,"unresolved changed word",new)
            e,p = trial
            require(t <= e and e+104 <= t+H)
            before = certify(new,e,p)
            require(profile(before,p,r)[r] == price)
            require(path[e+104] == (path[e][0]+dx,path[e][1]+dy,path[e][2]))
            end = e+104
        # Every tested future cell displaced by j*d, j>=1, misses diff.
        # In the settled case the changed tail also drifts by d. Thus its
        # infinite footprint is covered by this same positive orbit test.
        height = {}
        for i,j in diff:
            key = i*dy-j*dx,i%2
            height[key] = max(height.get(key,-10**20),i*dx+j*dy)
        for i,j,_ in path[t:end]:
            require(height.get((i*dy-j*dx,i%2),-10**20) < i*dx+j*dy+8,
                    "translation overlap",new,t)
        require(price not in goals,"cheaper delayed change",r,new)
        records.append((t,x,y,e,p,price))
    require(len(records) == 22,len(records))
    return records


def leaf(row,r,m,goals):
    cost,q,*v = row
    b = max(goals)
    seed = tuple(zip(v[::2],v[1::2]))
    require(len(v) == 2*q and len(set(seed)) == q and q in (m,m-1))
    w,_,path = prefix(seed,1500)
    require(tuple(dict.fromkeys(z[:2] for z in path[:T] if z[:2] in seed)) == seed)
    require(sum(w[i:i+r] not in factors(r) for i in range(T-r+1)) == cost <= b)
    total = cost
    for end in range(T+1,len(w)+1):
        total += w[end-r:end] not in factors(r)
        if total > b:
            require(q == m)
            return (-end,-1,total),[]
    trial = first_candidate(w)
    require(trial is not None,"unresolved leaf",r,m,seed)
    e,p = trial
    text = certify(seed,e,p)
    price = profile(text,p,r)[r]
    require(total == price and price not in goals,"cheaper leaf",r,m,seed)
    tails = []
    if q < m:
        require(e+104 <= T and e+r <= T and price == cost)
        tails = changes(seed,r,goals,price)
    return (e,p,price),tails


def verify(binary=None,second=None,write=False,five=False):
    path = HERE/"short-leaves.txt"
    todo = cases()
    if not binary:
        if second or write:
            raise ValueError("supply --binary before --second or --write")
        saved = defaultdict(list)
        for s in path.read_text(encoding="ascii").splitlines():
            label,*fields = s.split()
            if label == "L":
                r,m,i,*v = map(int,fields)
                saved[r,m].append(tuple(v[:-3]))
        print("Replaying saved leaves. Use --binary to check exhaustive coverage.")
    records = census()
    total_nodes = 0
    for (r,m),goals in todo.items():
        b = max(goals)
        if binary:
            rows,nodes = search(binary,r,m,b)
            total_nodes += nodes
            if second:
                require((rows,nodes) == search(second,r,m,b),"enumerator disagreement",r,m)
        else:
            rows,nodes = saved[r,m],None
        expired = spare = 0
        for i,row in enumerate(rows):
            cert,changes_ = leaf(row,r,m,goals)
            records.append(("L",r,m,i,*row,*cert))
            records.extend(("D",r,m,i,*data) for data in changes_)
            expired += int(cert[0]<0)
            spare += int(bool(changes_))
        print("r m b",r,m,b,"nodes",nodes,"leaves",len(rows),"expired",expired,"spare",spare)
    compare(path,encode(records),write)
    table = [(n,*(witness(r,n)["mass"] for r in range(6,11))) for n in range(211)]
    compare(HERE/"rectangle.txt",encode(table),write)
    if binary:
        print("Groups",len(todo),"prefix nodes",total_nodes)
    print("Records",dict(Counter(row[0] for row in records)))
    print("Delayed changes below or at the cap",
          sum(row[0]=="D" and row[-3]>=0 for row in records))
    print("Last expiry of modified trace after impact",
          max(-row[-3]-row[4] for row in records if row[0]=="D" and row[-3]<0))
    print("Prices above two for n in 51 to 210",
          [(r,n,witness(r,n)["mass"]) for r in range(6,11) for n in range(51,211)
           if witness(r,n)["mass"]>2])
    if five:
        compare_five()
    print("PASS")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",type=Path)
    p.add_argument("--second",type=Path)
    p.add_argument("--write",action="store_true")
    p.add_argument("--five",action="store_true")
    a = p.parse_args()
    verify(a.binary,a.second,a.write,a.five)

