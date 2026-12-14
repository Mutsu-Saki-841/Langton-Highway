"""Check the exact six-letter minimum and optionally the larger root bank.

Default verification uses direct Cartesian replay of the 163 selected roots.
Pass --audit ./audit to compare the independent C++ checker and to process
every root in roots.txt.gz. Add --profiles for every short row in Python.
"""
import argparse
from collections import Counter
from functools import cache
import gzip
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from six import ROOT, START, LAST_TWO, table, triple, bins, minimum, solve, small_module
sys.path.insert(0,str(ROOT.parent))
from three import replay, profile, W

P = 624
M = 1780
CUT = 214
D = -12-12j
WAVE = (ROOT/"wave.txt").read_text(encoding="ascii").strip()


def require(ok,*why):
    if not ok:
        raise ArithmeticError(why or ("check failed",))


@cache
def factors(r):
    return {(W*2)[i:i+r] for i in range(104)}


def rates():
    require(len(W) == 104 and len(factors(20)) == 104)
    require(len(WAVE) == M and (WAVE*2).find(WAVE,1) == M)
    doubled = WAVE*2
    v = tuple(sum(doubled[j:j+r] not in factors(r) for j in range(M))
              for r in range(5,46))
    require(v[:6] == (32,163,346,554,747,918) and v[-2:] == (1779,1780))
    return v


def block(seq,p,h,a,b,word,period,sign):
    require(b-a >= 2*period)
    start = (word*2).find(seq[a:a+len(word)])
    require(0 <= start < len(word))
    copies = word*((b-a)//len(word)+2)
    require(seq[a:b] == copies[start:start+b-a])
    for i in range(a,b-period):
        require(h[i] == h[i+period] and p[i+period]-p[i] == sign*D)
    if len(word) == 104:
        require(a == 0 or seq[a-1] != word[start-1])
        require(seq[b] != word[(start+b-a)%104])


def height(z):
    return int(-z.real-z.imag)


def checked(row,deep=False):
    n,k,x,y,X,Y,g,h,e,t,a,b,u,v = row
    sites = [(x,y),(X,Y),(g,h)]
    seq,p,head,phase,drift,seen = replay(sites,e)
    require(phase == k and height(drift) >= 0)
    require(9977 < t <= a < b <= u < v <= e)
    require(min(-x-y,-X-Y) >= CUT+24 and -g-h < CUT)
    require(max(map(height,p[:9977+P])) < CUT)
    require(min(map(height,p[t-P:a+P])) >= CUT+24)
    require(max(map(height,p[b-P:u+M])) < CUT)
    require(min(map(height,p[v-M:])) >= CUT+24)
    require(all(complex(*q) in seen for q in sites))
    block(seq,p,head,9977,t,W,P,1)
    block(seq,p,head,a,b,W,P,-1)
    block(seq,p,head,u,v,WAVE,M,1)
    require(sum(seq[i:i+6] not in factors(6) for i in range(e)) == n)
    if deep:
        costs,_ = profile(seq)
        return tuple(costs[r] for r in range(5,46))
    return None


def standard_row(v):
    return (*v[2:9],9977,*v[9:14],CUT,0)


def cpp(exe,blob):
    run = subprocess.run([str(exe.resolve()),"-",str(ROOT/"wave.txt")],
                         input=blob,stdout=subprocess.PIPE,check=True)
    data = run.stdout.decode("ascii").splitlines()
    for i,line in enumerate(data):
        fields = tuple(map(int,line.split()))
        require(fields[0] == i and len(fields) == 52+fields[51])
        require(tuple(sorted(fields[52:])) == fields[52:])
    return [tuple(map(int,line.split())) for line in data]


def compare(exe,verified):
    data = "".join(" ".join(map(str,standard_row(v)))+"\n" for v in table())
    qr = cpp(exe,data.encode("ascii"))
    require(len(qr) == 163)
    for v,row,counts in zip(table(),qr,verified):
        require((row[1],row[2],row[11]) == (v[8],v[1],v[0]))
        if counts is not None:
            require(counts == row[10:51])
    print("Independent selected-root replay",len(qr))
    blob = gzip.decompress((ROOT/"roots.txt.gz").read_bytes())
    raw = [tuple(map(int,s.split())) for s in blob.decode("ascii").splitlines()]
    require(len(raw) == 10238 and sorted(set(raw)) == raw)
    allrows = cpp(exe,blob)
    require(len(allrows) == len(raw))
    require({v[2:14] for v in table()} <= {v[:12] for v in raw})
    print("Additional bank rows",len(raw),"total E",sum(v[6] for v in raw))
    print("Uncompressed bank sha256",sha256(blob).hexdigest())
    print("Residues realized at 5 through 10",
          [len({v[14+j]%v[20+j] for v in raw}) for j in range(6)])
    bridge = cpp(exe,(ROOT/"bridge.dat").read_bytes())
    require(len(bridge) == 1 and bridge[0][1:3] == (130965,103))
    require(bridge[0][1]%3028 == 761 and bridge[0][11] == 10496)
    print("Bridge entry",bridge[0][1],"modulo 3028",bridge[0][1]%3028)
    multi = gzip.decompress((ROOT/"cross.txt.gz").read_bytes())
    raw = [tuple(map(int,s.split())) for s in multi.splitlines()]
    cert = cpp(exe,multi)
    require(len(raw) == len(cert) == 1251)
    require(Counter(v[15] for v in raw) == Counter({1:1169,2:82}))
    a,b = raw[858],cert[858]
    lengths = (a[8]-a[7],a[10]-a[9],a[17]-a[16],*b[52:])
    n = a[6]-sum(max(0,m-75) for m in lengths)
    require(n == 125259 and n%1780 == 659)
    print("Extra-crossing bank",len(raw),"entry sum",sum(v[6] for v in raw))
    print("Row 858 at order 76",n,"modulo 1780",n%1780)


def price():
    one,two = bins()[1],bins()[2]
    require((len(one),len(two),max(one),max(two)) == (1012,13924,11371,LAST_TWO))
    require(set(one) <= set(two) and 885 in one)
    require(all(n in two for n in range(11,9104)) and 9104 not in two)
    require([n for n in range(11) if n in two] == [5])
    require(all(minimum(n) == small_module().witness(6,n)["mass"] for n in range(211)))
    hist = Counter(minimum(n) for n in range(LAST_TWO+1))
    require([hist[m] for m in (0,1,2,4,5)] == [1,1011,12912,1,2])
    print("One-site and two-site distinct totals",len(one),len(two),
          "maxima",max(one),max(two))
    print("Number with minimum mass 0,1,2,4,5",
          [hist[m] for m in (0,1,2,4,5)])
    for n in (0,1,2,3,5,11,210,211,885,7585,9103,9104,9521,11371,29901,29902):
        rec = solve(n)
        require(rec["mass"] == len(rec["sites"]) == minimum(n))
        seq,_,_,phase,_,first = replay(rec["sites"],rec["entry"])
        require(rec["phase"] == phase)
        require(all(complex(*p) in first for p in rec["sites"]))
        require(sum(seq[i:i+6] not in factors(6) for i in range(rec["entry"])) == n)
    require(solve(10**150) == triple(10**150))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profiles",action="store_true")
    parser.add_argument("--audit",type=Path)
    parser.add_argument("--wave-only",action="store_true",
                        help="check the upper construction without price bins")
    args = parser.parse_args()
    print("N5 through N45 increments",*rates())
    print("Wave sha256 without newline",sha256(WAVE.encode("ascii")).hexdigest())
    verified = []
    for j,v in enumerate(table()):
        verified.append(checked(v,args.profiles))
        for q in (24,10**80):
            n = v[0]+163*q
            x,y,a,b,c,d = v[2:8]
            require(triple(n) == dict(r=6,n=n,sites=[(x-12*q,y-12*q),
                    (a-12*q,b-12*q),(c,d)],entry=v[8]+3028*q,mass=3,phase=v[1]))
    print("Root count",len(table()),"total E",sum(v[8] for v in table()))
    print("Root price range",min(v[0] for v in table()),max(v[0] for v in table()))
    print("Low sites",sorted({v[6:8] for v in table()}))
    print("Three-site coverage starts at",START)
    if not args.wave_only:
        price()
    if args.audit:
        compare(args.audit,verified)
    for name in ("six.txt","wave.txt","high.txt","low.txt","roots.txt.gz",
                 "bridge.dat","cross.txt.gz"):
        print(sha256((ROOT/name).read_bytes()).hexdigest(),name)
    print("PASS")


if __name__ == "__main__":
    main()

