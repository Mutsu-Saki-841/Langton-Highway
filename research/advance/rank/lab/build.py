"""Build the standalone rank notebook from verified change points and bridges.

Python 3.10+, standard library only. Use --check to compare without writing.
"""
from __future__ import annotations

import argparse
from functools import cache
import json
import gzip
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
RANK = HERE.parent
OUT = HERE/"langton-thresholds.html"
AUDIT = runpy.run_path(str(RANK/"audit"/"seams.py"))
W = AUDIT["W"]
PHASES = {(W*2)[i:i+104]:i for i in range(104)}
V = ((0,1),(1,0),(0,-1),(-1,0))
# Only widths with completed below-threshold classification are listed.
SUBCRITICAL = [5, 6, 7, 8]


def rotate(a, b, d):
    return ((a,b),(b,-a),(-a,-b),(-b,a))[d % 4]


def xy(c):
    return int(c.real), int(c.imag)


INK, ROAD, _, _, _ = AUDIT["replay"](W)
INK = {xy(z) for z in INK}
ROAD = {xy(z) for z in ROAD}


def on_trace(p):
    x,y = p
    return any(u-x == y-v and x <= u and (u-x) % 2 == 0 for u,v in ROAD)


def play(seed, steps):
    ink = set(seed)
    x = y = h = 0
    path, seq = [], []
    for _ in range(steps):
        pos = (x,y)
        path.append(pos)
        bit = pos in ink
        seq.append("1" if bit else "0")
        ink.symmetric_difference_update((pos,))
        h = (h + 1 - 2*bit) % 4
        u,v = V[h]
        x,y = x+u,y+v
    return "".join(seq),path,ink,x,y,h


def north(tape,x,y,h):
    return {rotate(a-x,b-y,-h) for a,b in tape}


def standard_seed():
    seq, _, tape, x,y,h = play(INK,4)
    assert seq == W[:4] and len(tape) == 11
    return tuple(sorted(north(tape,x,y,h)))


def cyclic(p,n):
    return (W*(2+n//104))[p:p+n]


def matches(prefix,p):
    """Longest legal word at every start strictly before entry."""
    e = len(prefix)
    w = prefix+cyclic(p,104)
    result = []
    for i in range(e):
        j = 0
        while j < 20 and w[i:i+j+1] in W*2:
            j += 1
        if j == 20:
            phase = (W*2).index(w[i:i+j])
            while i+j < len(w) and w[i+j] == W[(phase+j) % 104]:
                j += 1
            assert i+j < len(w)
        result.append(j)
    return result


@cache
def specimen(seed,e):
    """Direct physical replay, exact phase, infinite tail, insertion height."""
    w,_,_,_,_,_ = play(seed,e+208)
    p = PHASES[w[e:e+104]]
    assert w[e:] == cyclic(p,208)
    assert not e or w[e-1] != W[(p-1) % 104]
    u = e + (-p)%104
    seq,path,tape,x,y,h = play(seed,u)
    assert seq == w[:u]
    outside = north(tape,x,y,h) ^ INK
    assert all(not on_trace(q) for q in outside), (seed,e,p)
    # The rest of the old path and all old seed sites must be below
    # -116 in the moving frame, apart from the shared 32 W periods.
    high = max((b-a for a,b in north(path+list(seed),x,y,h)),default=0)
    safe = max(32, (high+117+3)//4)
    assert high-4*safe < -116
    return dict(cells=seed,e=e,p=p,u=u,x=x,y=y,h=h,safe=safe,w=w[:e]), matches(w[:e],p)


def best_examples(lines,rows,k):
    """Store one seed whenever the running maximum can actually change."""
    selected = set()
    for cap in range(max(a for a,_,_,_ in rows)+1):
        current = -1
        eligible = [j for j,(a,b,n,e) in enumerate(rows) if a <= cap]
        for j in sorted(eligible,key=lambda i:(rows[i][1],-rows[i][3],i)):
            if rows[j][3] > current:
                selected.add(j)
                current = rows[j][3]
    for j in sorted(selected):
        a,b,n,e = rows[j]
        w,p = lines[j].split()[4].split(":")
        p = int(p)
        assert len(w)==e and w[-1] != W[(p-1)%104]
        seq = w+cyclic(p,(-p)%104)+W
        initial,_,black,last,h = AUDIT["replay"](seq)
        seed = sorted(map(xy,initial))
        assert len(seed)==a and sum(seq[i:i+k] not in W*2 for i in range(e))==b
        after = north(map(xy,black),*xy(last),(1j,1,-1j,-1).index(h))
        assert all(not on_trace(z) for z in after ^ INK)
        rows[j].extend([p,seed])
    return len(selected)


def pack():
    refs, ids, lens = [], {}, []
    def add(seed,e):
        key = tuple(sorted(seed)),e
        if key not in ids:
            data,profile = specimen(*key)
            ids[key] = len(refs)
            refs.append(data)
            lens.append(profile)
        return ids[key]
    blank = add([],9977)
    std = add(standard_seed(),0)
    assert blank == 0 and std == 1 and refs[std]["p"] == 4
    blank_cost = [sum(x < k for x in lens[blank]) for k in range(max(lens[blank])+2)]
    tables = [[]]
    for m in range(1,11):
        rows = []
        lines = (RANK/"data"/f"m{m}.txt").read_text(encoding="utf-8").splitlines()
        end = lines[-1].split()
        assert end[:3] == ["CLOSED",str(m),"K"]
        for line in lines[:-1]:
            mass,k,c,e,*sites = line.split()
            k,c,e = map(int,(k,c,e))
            seed = tuple(tuple(map(int,p.split(","))) for p in sites)
            assert int(mass) == m and len(set(seed)) == len(seed) <= m
            assert k == 5 if not rows else k > rows[-1][0]
            idx = add(seed,e)
            assert sum(j < k for j in lens[idx]) == c
            rows.append([k,c,idx])
        assert rows[-1][1] == refs[rows[-1][2]]["e"] == int(end[-1])
        for a,b in zip(rows,rows[1:]):
            assert a[1] <= b[1]
            assert sum(j < b[0]-1 for j in lens[a[2]]) == a[1]
        tables.append(rows)
    pre = AUDIT["replay"](W*32,AUDIT["START"])[0]
    bridges = []
    for t,p,a,q in AUDIT["BRIDGES"]:
        old = W*32+W[:p]
        seq = old+a+W[q:]+W*6
        req,tr,black,z,h = AUDIT["replay"](seq,AUDIT["START"])
        extra = req-pre
        assert len(extra)==t and not set(tr[:len(old)]) & extra
        assert h == 1j and AUDIT["f"](z) >= 0
        AUDIT["check_road"](black,z,AUDIT["replay"](W)[0])
        b = AUDIT["right_start"](p,a,q)
        costs = [0]+[AUDIT["charge"](k,p,a,q) for k in range(1,133)]
        assert costs[132] == 132+b-p-1
        bridges.append(dict(t=t,p=p,a=a,q=q,b=b,delta=sorted(map(xy,extra)),cost=costs))
    for k in range(1,133):
        for t in range(1,12):
            assert min(g["cost"][k] for g in bridges if g["t"]<=t)==AUDIT["goal"](t,k)
    census = {}
    maxima = 0
    for k in SUBCRITICAL:
        with gzip.open(RANK/"data"/f"f{k}.txt.gz", "rt", encoding="ascii") as src:
            lines = src.read().splitlines()
        end = lines[-1].split()
        assert end[:3] == ["CLOSED","k",str(k)] and end[-2] == "tails"
        rows = [list(map(int,line.split()[:4])) for line in lines[:-1]]
        assert sum(n for _,_,n,_ in rows) == int(end[-1])
        assert len({(a,c) for a,c,_,_ in rows}) == len(rows)
        maxima += best_examples(lines,rows,k)
        census[k] = rows
    print("Finite counts for windows 5 to 8", list(map(len,census.values())), "maximizers",maxima)
    print("Seeds",len(refs),"change points",sum(map(len,tables)),
          "bridges",len(bridges),"blank saturated at",len(blank_cost)-1,
          "shared periods",sorted({r["safe"] for r in refs}))
    return dict(W=W,refs=refs,tables=tables,empty=blank_cost,bridges=bridges,
                classified=SUBCRITICAL,census=census)


def build():
    data = json.dumps(pack(),ensure_ascii=False,separators=(",",":"))
    assert "</" not in data
    page = (HERE/"page.html").read_text(encoding="utf-8")
    for key, src in (("DATA",data),("STYLE","style.css"),("CORE","core.js"),("VIEW","view.js")):
        mark = "@@"+key+"@@"
        assert page.count(mark) == 1
        value = src if key=="DATA" else (HERE/src).read_text(encoding="utf-8")
        page = page.replace(mark,value.rstrip())
    assert "@@" not in page
    return page.encode("utf-8")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",action="store_true",help="compare the HTML instead of writing")
    opts = cli.parse_args()
    content = build()
    if opts.check:
        if OUT.read_bytes()!=content:
            raise AssertionError("Rebuild "+OUT.name)
        print("Verified",OUT.name,len(content),"bytes")
    else:
        OUT.write_bytes(content)
        print("Wrote",OUT.name,len(content),"bytes")
