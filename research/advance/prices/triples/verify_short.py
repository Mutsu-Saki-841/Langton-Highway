"""Verify six exact short-window spectra and their common 918 roots.

Pass --pairs to replay every positive witness used from the one- and
two-site bins. Their exhaustiveness is the independent two-site result.
"""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from short import ROOT,ALL,BLANK,STEP,START,LAST_TWO,DIRECTION
from short import records,index,bins,minimum,locate,solve,triple
sys.path.insert(0,str(ROOT.parent))
from three import W,replay

def require(ok,*why):
    if not ok:
        raise ArithmeticError(why or ("check failed",))


def audit(exe,data):
    run = subprocess.run([str(Path(exe).resolve()),"-",str(ROOT/"wave.txt")],
                         input=data,stdout=subprocess.PIPE,check=True)
    return [tuple(map(int,line.split())) for line in run.stdout.splitlines()]


def all_pairs(exe):
    refs = {(9977,()):dict(BLANK)}
    for r in ALL:
        for m,prices in bins(r).items():
            for n,key in prices.items():
                require(len(key[1]) == m)
                checks = refs.setdefault(key,{})
                require(r not in checks)
                checks[r] = n
    keys = sorted(refs)
    data = []
    for e,sites in keys:
        values = (len(sites),e,*(x for p in sites for x in p),*(0,)*(4-2*len(sites)))
        data.append(" ".join(map(str,values))+"\n")
    replies = audit(exe,"".join(data).encode("ascii"))
    require(len(replies) == len(keys))
    for j,((e,sites),row) in enumerate(zip(keys,replies)):
        require(len(row) == 9 and row[:2] == (j,e))
        for r,n in refs[e,sites].items():
            require(row[r-2] == n,j,r,n,sites)
    print("Blank plus one- and two-site witness replays",len(replies),
          "verified prices",sum(map(len,refs.values())))


def verify(exe,pairs=False):
    tab = records()
    rows = audit(exe,(ROOT/"short.txt").read_bytes())
    require(len(rows) == len(tab) == 918)
    for i,(v,a) in enumerate(zip(tab,rows)):
        require(a[:3] == (i,v[6],v[15]) and a[11:16] == v[16:])
        require(a[3] == max(abs(k) for k in v[:6]))
        require(len(a) == 52+a[51])
    print("Common bank",len(rows),"total E",sum(a[1] for a in rows))
    print("Angles",dict(sorted(Counter(v[14] for v in tab).items())))
    seq,_,_,_,_,_ = replay((),9977)
    for r in ALL:
        ok = {(W*2)[i:i+r] for i in range(104)}
        require(sum(seq[i:i+r] not in ok for i in range(9977)) == BLANK[r])
        one,two = bins(r)[1],bins(r)[2]
        require(BLANK[r] in one and set(one) <= set(two) and max(two) == LAST_TWO[r])
        for n in range(211):
            m = minimum(r,n)
            best = (0 if n == BLANK[r] else 1 if n in one else 2 if n in two else 3)
            require(min(3,m) == best,r,n,m)
        q = STEP[r]
        first = [None]*q
        for i,v in enumerate(tab):
            z = rows[i][r+5]
            j = z%q
            if first[j] is None or z < first[j][0]:
                first[j] = (z,i)
        require(None not in first and tuple(first) == index(r))
        cut = max(n for n,i in first)-q+1
        require(cut == START[r])
        # Direct finite gap test. Above the computed cut every class works.
        missing = [n for n in range(211,cut)
                   if n not in two and n < first[n%q][0]]
        require(not missing,r,missing[:10])
        for n in range(211,cut+q):
            if n in two:
                continue
            i,j = locate(r,n)
            require(j >= 0 and rows[i][r+5]+j*q == n)
        # Check all residue indices and very large coordinate arithmetic.
        for n in range(10**120,10**120+q):
            i,j = locate(r,n)
            v = tab[i]
            require(rows[i][r+5]+j*q == n and solve(r,n) == triple(r,n))
            site = solve(r,n)
            a,b = DIRECTION[v[14]]
            require(site["sites"] == [(v[0]+j*a,v[1]+j*b),(v[2]+j*a,v[3]+j*b),
                                      (v[4],v[5])])
            require(site["entry"] == v[6]+3028*j and site["phase"] == v[15])
        first_gap = next(n for n in range(211,LAST_TWO[r]+2) if n not in two)
        small = [minimum(r,n) for n in range(211)]
        thresholds = [1+max((n for n,m in enumerate(small) if m>cap),default=-1)
                      for cap in range(3,14)]
        print("r",r,"step",q,"wave cut",cut,"first gap after 210",first_gap,
              "maxima",max(one),max(two),"true masses 0,1,2",1,len(one)-1,len(two)-len(one))
        print("  sharp cuts at masses 3..13",*thresholds)
        print("  targets above three",
              {m:[n for n,z in enumerate(small) if z == m]
               for m in range(4,14) if m in small})
        for n in (0,1,5,210,211,BLANK[r],first_gap,cut,LAST_TWO[r],LAST_TWO[r]+1):
            rec = solve(r,n)
            text,_,_,phase,_,seen = replay(rec["sites"],rec["entry"])
            require(len(rec["sites"]) == rec["mass"] == minimum(r,n) and rec["phase"] == phase)
            require(all(complex(*p) in seen for p in rec["sites"]))
            require(sum(text[j:j+r] not in ok for j in range(rec["entry"])) == n)
    if pairs:
        all_pairs(exe)
    print("short.txt sha256",sha256((ROOT/"short.txt").read_bytes()).hexdigest())
    print("PASS")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("audit",type=Path)
    p.add_argument("--pairs",action="store_true")
    a = p.parse_args()
    verify(a.audit,a.pairs)

