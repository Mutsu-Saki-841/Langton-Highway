"""Exact plateaus and endpoint queries for normalized nonempty 4 by 4 masks.

  python -B query.py 7572
  python -B query.py 7572 1756 90380
  python -B query.py 27227 --equality
  python -B query.py 8716 8886 6
  python -B query.py --self-test

All integers are exact. A pair of arguments B R asks for the longest
entry time. With a third argument r the request is for the maximum N_r.
The option --equality selects the lower-error condition in INTERVALS.md.
"""
from __future__ import annotations

import argparse
from ast import literal_eval
from functools import cache
from itertools import accumulate
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
A = (1888, 3079, 3793, 4950, 4952, 6416)
P = tuple(accumulate(A))
ROOT_FEES = (517,290,299,299,285,356,976,339,852,310,312,309,309,498,599,504,299)
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


def require(test, label):
    if not test:
        raise ArithmeticError(label)


def array(path, name, nested=False):
    text = path.read_text(encoding="utf8")
    block = re.split(r"(?m)^def\s+" + name + r"\b", text, maxsplit=1)[1]
    i = block.index("[")
    end = "]]" if nested else "]"
    return literal_eval(block[i:block.index(end,i)+len(end)])


@cache
def laws():
    code = array(BASE.parent / "lean-exclusion/ExBoxKernel.lean", "cases18")
    source = BASE / "RadiusLawKernel.lean"
    early = array(source, "shortTime")
    suffix = array(BASE / "JointExampleKernel.lean", "shortLength")
    gains = array(source, "shortGain") + [111,113,115] + [116]*80
    times = array(source, "time")
    long = array(source, "bases", True)
    add = array(source, "gain")
    root = tuple((*z,e,f,l) for z,e,f,l in
                 zip(code[:17],early,ROOT_FEES,suffix,strict=True))
    require(len(root)==17 and code[17]==(0x4238,(-146,-117)), "short roots")
    require(len(long)==len(times)==10 and len(add)==100 and all(len(v)==100 for v in long),
            "long roots")
    return root,gains,times,long,add


@cache
def highway():
    word = bytes(array(BASE.parents[1] / "formal/Standard.lean", "word"))
    require(len(word)==104, "dictionary")
    return word


@cache
def trace(mask,x,y,e):
    ink = {(x+i%4,y+i//4) for i in range(16) if (mask>>i)&1}
    pos = (0,0)
    facing = 0
    steps = ((0,1),(1,0),(0,-1),(-1,0))
    bits = bytearray()
    for _ in range(e+208):
        bit = pos in ink
        bits.append(bit)
        if bit:
            ink.remove(pos)
        else:
            ink.add(pos)
        facing = (facing+1-2*bit)%4
        a,b = steps[facing]
        pos = pos[0]+a,pos[1]+b
    w = highway()
    require(bits[e:e+104]==bits[e+104:] and bytes(bits[e:e+104]) in w+w,
            (hex(mask),x,y,e,"entry phase"))
    require(not e or bits[e-1]!=bits[e+103], "earliest time")
    return bytes(bits)


@cache
def count(mask,x,y,e,r):
    bits = trace(mask,x,y,e)
    w = highway()*2
    good = {w[j:j+r] for j in range(104)}
    return sum(bits[i:i+r] not in good for i in range(e))


def six(k,r):
    return 149078+sum(min(r,104*k+a) for a in A)


def quick(k,r):
    return min(49799+220*k,43393+116*k+r)


def height(K):
    return 6912*K-158072


def last_time(K):
    return 141+2*((height(K)-174156)//624)


def last_width(K,r):
    h = height(K)
    if 149078+6*r<=h:
        return 142+2*((h-43393-r)//116)
    return 141+2*max((h-149078-p-(6-j)*r)//(104*j)
                     for j,p in enumerate(P,1))


def floor_width(K,equality=False):
    return 1040*K+(182 if equality else -35658)


def floor_radius(K,equality=False):
    return 20*K+(4 if equality else -666)


def ties(K,equality=False):
    """No unbounded iteration. The short progression is left compressed."""
    h = height(K)
    lo = floor_width(K,equality)
    radius = floor_radius(K,equality)
    ys = []
    for left,right,q,c in [(1889,3078,5,309038),(4953,6415,1,325812)]:
        z = 6912*K-c
        start = left + (z*pow(q,-1,624)-left)%624
        for d in range(start,right+1,624):
            n = (z-q*d)//624
            r = 104*n+d
            R = 140+2*n
            if r>=lo and R+1>=radius:
                require(six(n,r)==h and last_width(K,r)==R+1, "ordinary tie")
                ys.append(dict(r=r,R=[max(R,radius),R+1]))
    ys.sort(key=lambda v:v["r"])
    last = (h-149078)//6
    first = lo + (h-43393-lo)%116
    n = max(0,(last-first)//116+1)
    us = None
    if n:
        k = (h-43393-first)//116
        R = 141+2*k
        require(quick(k,first)==h and last_width(K,first)==R+1,"short tie")
        require(R-2*(n-1)>=radius,"truncated short pair")
        us = dict(first_width=first,last_width=first+116*(n-1),width_step=116,
                  count=n,first_radii=[R,R+1],radius_step=-2)
    return dict(ordinary_597F=ys,short_6E3E=us,distinct_widths=len(ys)+n)


def plateau(B,equality=False):
    K = (B+51)//63
    if B<7572 or (equality and (K<432 or B!=63*K+11)):
        if equality:
            raise ValueError("The lower-error equality requires B = 63 K + 11 and K >= 432.")
        raise ValueError("The plateau theorem requires B >= 7572.")
    a = 4+10*(K-41)
    R = floor_radius(K,equality)
    return dict(condition="lower_error_equality" if equality else "fourth_residue_plateau",
                B=B,K=K,budget_interval=[63*K+11 if equality else 63*K-51,63*K+11],
                value=height(K),mask="0x4238",anchor=[-146-2*a,-117-2*a],
                cost=63*K-51,entry_radii=[R,last_time(K)],
                first_width=floor_width(K,equality),ties=ties(K,equality))


def growth(B,R,r):
    """Generate the 27 positive endpoints. A missing r denotes entry time."""
    roots,rate,times,base,gain = laws()
    for j,(mask,(x,y),e,f,length) in enumerate(roots if r is not None else ()):
        k = min(B-f,(R-max(-x,-y))//2)
        if k<0:
            continue
        if r==5:
            v = f+k
        elif r<104:
            v = count(mask,x,y,e,r) + k*rate[r-5]
        else:
            v = e+220*k-max(0,length+104*k+104-r)
        yield v,mask,x-2*k,y-2*k,f+k,1
    for j,row in enumerate(base):
        q = min((B-row[0])//63,(R-146-2*j)//20)
        if q<0:
            continue
        k = j+10*q
        if r is None:
            v = times[j]+6912*q
        elif r<104:
            v = row[r-5] + gain[r-5]*q
        else:
            v = (times[j]+6912*q-sum(max(0,b+104*k+104-r) for b in (6462,5902,5126,5886))
                -(max(0,242-r) if j==2 else 0))
        yield v,0x4238,-146-2*k,-117-2*k,row[0]+63*q,1


def encode(v,mask,x,y,f,n):
    ans = dict(mask=f"0x{mask:04X}",anchor=[x,y],cost=f)
    if n>1:
        ans.update(count=n,step=[-2,-2],last_anchor=[x-2*(n-1),y-2*(n-1)])
    return ans


def scope(B,R,r):
    """Returns 0 outside the theorem, 1 for a value, 2 for every optimizer."""
    if r is None:
        return 2 if B>=3823 and R>=1396 else 0
    if r<5 or B<3823 or R<1664:
        return 0
    if B>=8717 or r>=72589 or (r>=11 and R>=7221):
        return 2
    if r==5:
        if B>=8631 and R>=1930:
            return 2
        return 1 if R>=15449 else 0
    return 2 if R>=8885 or (r<=10 and 2*B<=R+425) else 0


def query(B,R,r=None):
    level = scope(B,R,r)
    if not level:
        raise ValueError("Outside the endpoint region. Use advance/joint/solve.py for one witness.")
    options = list(growth(B,R,r))
    n = (R-140)//2
    if r is None:
        options.append((174156+624*n,0x597F,-140-2*n,-123-2*n,3823,1))
    elif r>=105:
        first = min(n,max(0,(r-1888+103)//104))
        options.append((six(n,r),0x597F,-140-2*first,-123-2*first,3823,n-first+1))
    if r==6 and 8605<=B<=8716 and 8885<=R<=8886:
        options.append((34715,0xB2F3,-92,-75,8605,1))
    best = max(v[0] for v in options)
    leaders = sorted(v for v in options if v[0]==best)
    if level==1:
        leaders = leaders[:1]
    out = dict(B=B,R=R,objective="entry_time" if r is None else f"N{r}",value=best,
               complete=level==2,placements=[encode(*v) for v in leaders])
    if level==2:
        out["count"] = sum(v[-1] for v in leaders)
    if B>=7572:
        K = (B+51)//63
        w = floor_width(K)
        if r is None or r>=w:
            a = floor_radius(K)
            z = last_time(K) if r is None else last_width(K,r)
            out["plateau_radii"] = [a,z]
            require((a<=R<=z)==(best==height(K)),"plateau consistency")
    return out


def self_test():
    roots,_,times,bases,_ = laws()
    for m,(x,y),e,f,_ in roots:
        require(count(m,x,y,e,5)==f,"root fee")
    for j,row in enumerate(bases):
        for r in (5,6,10,21,57,104):
            require(count(0x4238,-146-2*j,-117-2*j,times[j],r)==row[r-5],("deep",j,r))
    for K in range(121,931):
        h = height(K)
        for r in [floor_width(K),(h-149078)//6,(h-149078)//6+1,h,h+1000]:
            if r<floor_width(K):
                continue
            last = last_width(K,r)
            require(last>=last_time(K),"order")
            for R in (last,last+1):
                v = max(six((R-140)//2,r),quick((R-141)//2,r))
                require((v<=h)==(R==last),"endpoint pair")
        for mode,begin,onset in [(False,121,139),(True,432,458)]:
            if K<begin:
                continue
            gap = ties(K+377,mode)["distinct_widths"]-ties(K,mode)["distinct_widths"]
            if K>=onset:
                require(gap==364,"period")
            if K==onset-1:
                require(gap!=364,"initial exception")
    require(query(7572,1756,90380)["count"]==2,"first tie")
    require(query(8716,8886,6)["count"]==2,"boundary tie")
    require(query(8717,1664,6)["value"]>34715,"last obstruction")
    huge = 10**120 + 121
    require(query(63*huge-51,floor_radius(huge),floor_width(huge))["value"]==height(huge),
            "unbounded arithmetic")
    print("PASS. Lattice samples, interval boundaries, tie counts, and unbounded-integer queries.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("B",type=int,nargs="?")
    p.add_argument("R",type=int,nargs="?")
    p.add_argument("r",type=int,nargs="?")
    p.add_argument("--equality",action="store_true")
    p.add_argument("--self-test",action="store_true")
    args = p.parse_args()
    if args.self_test:
        self_test()
        return
    if args.B is None or args.B<0 or (args.R is not None and args.R<0):
        p.error("Use a nonnegative budget and optional nonnegative radius.")
    if args.equality and args.R is not None:
        p.error("--equality takes only B.")
    try:
        data = plateau(args.B,args.equality) if args.R is None else query(args.B,args.R,args.r)
    except ValueError as err:
        p.error(str(err))
    print(json.dumps(data,indent=2))


if __name__=="__main__":
    main()
