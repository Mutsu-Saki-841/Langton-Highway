"""Uniform truncated profile on arbitrary finite seeds. See CLIPPED.md."""
from __future__ import annotations
from collections import Counter
import json, argparse, sys
from gaps import solve,reduce_seed,threshold

def cut(m,B):
    return threshold(m,9,B)+4*((B+104)//104)

def normal(seed,B):
    return reduce_seed(seed,cut(len(seed),B))[0]

def last_step(seed,k,B):
    """Safe step bound on the final canonical representative.

    Excludes up to five optional scouting runs of at most 400000 steps each.
    The absolute bounds are conservative. No loop runs up to this bound.
    """
    m=len(seed)
    base,_=reduce_seed(seed,threshold(m,k,B))
    d=sum(max(x)-min(x) for x in zip((0,0),*base))
    a=B if k>=21 else 9*B+3 if k>=14 else 217*m+351020*(B+1)
    D=d+7*a+20
    return 105+min((13*(D+2)**2-52*m+474*a+1160)//6,(a+1)*(26*D+337))

def profile(seed,B,limit=None):
    C=B+1
    f=solve(seed,9,B,limit)
    if f is None:
        return dict(entry=C,at_9_to_19=[C]*11,affine=[[20,C,0]])
    small=[min(C,f.count(k)) for k in range(9,20)]
    h=Counter(b-a+f.shifts[i] for i,(a,b) in enumerate(f.matches))
    x,y,d=20,min(C,f.count(20)),len(f.matches)
    lines=[]
    # Each row (x,y,d) means y+(r-x)d until the next row, left closed.
    for ell,n in sorted(h.items()):
        if y==C:
            d=0
            break
        lines.append([x,y,d])
        u=ell+1
        assert u>x and d>0
        if y+d*(u-x)>=C:
            x+=(C-y+d-1)//d
            y=C
            d=0
            break
        x,y,d=u,y+d*(u-x),d-n
    assert d==0 and y==min(C,f.entry)
    lines.append([x,y,0])
    assert x<=B+21
    return dict(entry=y,at_9_to_19=small,affine=lines)

def value(result,k):
    if k<9:
        raise ValueError('the uniform clipped profile starts at 9')
    if k<20:
        return result['at_9_to_19'][k-9]
    for x,y,d in reversed(result['affine']):
        if k>=x:
            return y+(k-x)*d
    raise AssertionError('missing interval')

def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    if hasattr(sys,'set_int_max_str_digits'):
        sys.set_int_max_str_digits(0)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed',help='JSON array of pairs, or @file')
    parser.add_argument('budget',type=int)
    parser.add_argument('--reduce-only',action='store_true')
    parser.add_argument('--limit',type=int)
    args=parser.parse_args()
    s=args.seed
    if s.startswith('@'):
        with open(s[1:],encoding='utf8') as h:
            s=h.read()
    points=list(map(tuple,json.loads(s)))
    if (any(len(p)!=2 or any(type(c)!=int for c in p) for p in points)
            or len(set(points))!=len(points)):
        raise ValueError('the seed must be a list of distinct integer pairs')
    b=args.budget
    out=dict(ceiling=b+1,gap_cutoff=cut(len(points),b),
             representative=normal(points,b),canonical_steps_at_most=last_step(points,9,b))
    if not args.reduce_only:
        out.update(profile(points,b,args.limit))
    print(json.dumps(out,indent=2))
if __name__=='__main__':
    main()

