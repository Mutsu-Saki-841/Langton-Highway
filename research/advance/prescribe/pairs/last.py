"""The first width of permanent equality with the entry price, for every target.

This small query uses only the compressed finite table and the 22 translated
one-site charts. Run last_check.py to verify it from the physical projections.
"""
from pathlib import Path
from functools import cache
from bisect import bisect_right
import sys, argparse, json, gzip

HERE=Path(__file__).resolve().parent
BOUND=106259
END=10012
SINGLE={14:10012,43:10013,2:10179,19:10287,95:10541,91:10548,31:10591,
        66:11876,62:12273,88:13532,13:13621,103:15664,89:16284,71:16343,
        36:17237,68:17379,27:18194,92:18325,26:22460,42:25554,3:42373}
COSTS=frozenset(SINGLE.values())

def eventual(n):
    # n >= 106259.  The two growing intervals have offsets 3106 and 3193.
    if n%208==13:return 1,(n-68923)//2
    c=SINGLE.get(n%104)
    if c is None:return 2,n-END+1
    while c+1 in COSTS:c+=1
    return 1,n-c

@cache
def index():
    text=gzip.decompress((HERE/'last.txt.gz').read_bytes())
    # Nondefault rows only. The default is available from 13222 on.
    out={n:(m,r)for n,m,r in (map(int,s.split())for s in text.splitlines())}
    return out

def threshold(n):
    """Return lambda(n), the first width R >= 5 with mu_r(n)=lambda(n) for all r>=R."""
    if type(n)!=int or n<0:raise ValueError('need n>=0')
    if n>=BOUND:return eventual(n)
    return index()[n]if n<13222 else index().get(n,(2,n-END+1))

@cache
def tradeoffs():
    return [tuple(map(int,z.split())) for z in (HERE/'offsets.txt').read_bytes().splitlines()]

def floor_for(d):
    """Least q, p for all r>=max(q,n-d), or all n>=p,r>=max(5,n-d)."""
    if type(d)!=int:raise ValueError('need integer d')
    if d>=END:return None,None
    rows=tradeoffs()
    i=bisect_right([v[0] for v in rows],d)
    return (5,0)if i==0 else rows[i-1][1:3]

def main():
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    a=argparse.ArgumentParser(description=__doc__)
    p=a.add_mutually_exclusive_group(required=True)
    p.add_argument('--n',type=int)
    p.add_argument('--offset',type=int)
    b=a.parse_args()
    if b.n is not None:
        m,r=threshold(b.n)
        print(json.dumps(dict(n=b.n,entry_price=m,stable_from=r,last_unequal=r-1 if r>5 else None)))
    else:
        q,p=floor_for(b.offset)
        print(json.dumps(dict(offset=b.offset,finite=q is not None,width_floor=q,target_floor=p)))

if __name__=='__main__':main()
