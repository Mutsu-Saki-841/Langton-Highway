"""Sharp minimum and explicit seed for 5 <= r <= 10 and any integer n >= 0.

The initial pose is the origin facing north. Use solve(r,n) for a fresh
witness dictionary, minimum(r,n) for just the mass, or triple(r,n) for a
three-cell wave in its covered range.
"""
from functools import cache
import gzip
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
RANGE = range(6,11)
ALL = range(5,11)
BLANK = dict(zip(ALL,(199,885,1718,2850,3794,4542)))
STEP = dict(zip(ALL,(32,163,346,554,747,918)))
START = dict(zip(ALL,(833,4329,10012,17203,26979,33051)))
LAST_TWO = dict(zip(ALL,(7501,29901,57247,92461,122604,146154)))
DIRECTION = ((-12,-12),(-12,12),(12,12),(12,-12))
# Additional projection of the same 918 rows, verified by verify_short.py.
FIVE = ((864,850),(769,601),(802,366),(835,495),(836,375),(773,587),(806,619),(775,711),
        (776,618),(809,139),(810,626),(779,636),(812,1),(813,309),(814,185),(815,165),
        (816,129),(817,623),(786,128),(787,136),(788,149),(789,188),(854,758),(791,179),
        (824,881),(793,195),(794,175),(795,253),(796,583),(829,52),(862,660),(831,18))


@cache
def support():
    spec = importlib.util.spec_from_file_location("_six_support",ROOT/"six.py")
    if spec is None or spec.loader is None:
        raise ImportError("six.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate(r,n):
    if type(r) is not int or r not in ALL or type(n) is not int or n < 0:
        raise ValueError("need integers 5 <= r <= 10 and n >= 0")


@cache
def records():
    rows = tuple(tuple(map(int,line.split())) for line in
                 (ROOT/"short.txt").read_text(encoding="ascii").splitlines())
    if len(rows) != 918 or any(len(v) != 21 or v[20]%918 != i
                              for i,v in enumerate(rows)):
        raise ValueError("invalid wave table")
    return rows


@cache
def index(r):
    if r == 5:
        return FIVE
    step = STEP[r]
    best = [None]*step
    for i,v in enumerate(records()):
        cost = v[10+r]
        j = cost%step
        if best[j] is None or (cost,i) < best[j]:
            best[j] = (cost,i)
    if None in best or max(t for t,i in best)-step+1 != START[r]:
        raise ValueError("missing residue or incorrect threshold")
    return tuple(best)


def locate(r,n):
    validate(r,n)
    step = STEP[r]
    cost,i = index(r)[n%step]
    q = (n-cost)//step
    if q < 0:
        raise ValueError("outside this three-site bank")
    return i,q


def triple(r,n):
    i,q = locate(r,n)
    row = records()[i]
    x,y,a,b,c,d = row[:6]
    u,v = DIRECTION[row[14]]
    sites = [(x+q*u,y+q*v),(a+q*u,b+q*v),(c,d)]
    return dict(r=r,n=n,sites=sites,entry=row[6]+3028*q,mass=3,phase=row[15])


@cache
def bins(r):
    ans = {1:{},2:{}}
    with gzip.open(ROOT.parent/"price-bins.txt.gz","rt",encoding="ascii") as f:
        next(f)
        for line in f:
            m,j,n,p,l,q,e,x,y,u,v = map(int,line.split())
            if j != r:
                continue
            if m not in ans or n in ans[m] or p+l+q < 1:
                raise ValueError("bad price bins")
            ans[m][n] = (e,((x,y),(u,v))[:m])
    return ans


def minimum(r,n):
    validate(r,n)
    if n <= 210:
        return support().small_module().witness(r,n)["mass"]
    if n == BLANK[r]:
        return 0
    if n > LAST_TWO[r]:
        return 3
    b = bins(r)
    return 1 if n in b[1] else 2 if n in b[2] else 3


def solve(r,n):
    validate(r,n)
    if n <= 210:
        return support().small_module().witness(r,n)
    m = minimum(r,n)
    if not m:
        return dict(r=r,n=n,sites=[],entry=9977,mass=0,phase=0)
    if m == 3:
        return triple(r,n)
    e,sites = bins(r)[m][n]
    return dict(r=r,n=n,sites=list(sites),entry=e,mass=m,
                phase=support().recorded_phase(sites,e))


if __name__ == "__main__":
    if hasattr(sys,"set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    if len(sys.argv) != 3:
        raise SystemExit("usage: python -B short.py WINDOW TARGET")
    print(json.dumps(solve(*map(int,sys.argv[1:]))))

