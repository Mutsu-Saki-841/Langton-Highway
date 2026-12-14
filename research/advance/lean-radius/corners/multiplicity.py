"""Exact multiplicity of winning ordinary rays in both shape domains.

The arithmetic is over integers. Every affine interval includes its left
endpoint and excludes its right endpoint. None denotes positive infinity.
"""
from __future__ import annotations

import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json
from itertools import groupby
from pathlib import Path

from remote import HERE,check,menu
from harvest import ELITES

RECORDS=HERE/'multiplicity.csv'


def pieces(start,c,p,terms):
    """The function c + p*r - sum(max(t-r,0))."""
    cuts=Counter(t for t in terms if t>start)
    s=p+sum(cuts.values())
    a=c-sum(k*v for k,v in cuts.items())
    out=[(start,s,a)]
    for k,v in sorted(cuts.items()):
        s-=v
        a+=k*v
        out.append((k,s,a))
    return out


def common(left,right):
    """Simultaneous affine pieces covering every integer from start."""
    i=j=0
    x=left[0][0]
    check(x==right[0][0],x,right[0])
    while True:
        _,p,c=left[i]
        _,q,d=right[j]
        if i+1<len(left):
            stop=left[i+1][0]
            if j+1<len(right):stop=min(stop,right[j+1][0])
        elif j+1<len(right):stop=right[j+1][0]
        else:stop=None
        yield x,stop,p,c,q,d
        if stop is None:return
        if i+1<len(left) and left[i+1][0]==stop:i+=1
        if j+1<len(right) and right[j+1][0]==stop:j+=1
        x=stop


def upper(left,right):
    if not left:return right
    out=[]
    def add(t,p,c):
        if not out or out[-1][1:]!=(p,c):out.append((t,p,c))
    for x,y,p,c,q,d in common(left,right):
        if p==q:
            add(x,p,max(c,d))
            continue
        if p>q:p,c,q,d=q,d,p,c
        # The higher slope takes over at the first integer >= (c-d)/(q-p).
        a=-((d-c)//(q-p))
        if a>x:add(x,p,c)
        if y is None or a<y:add(max(x,a),q,d)
    return out


def ties(left,right):
    """Where a proposed maximizing curve agrees with the envelope."""
    for x,y,p,c,q,d in common(left,right):
        if p==q:
            if c==d:yield x,y,p,c
        elif (d-c)%(p-q)==0:
            a=(d-c)//(p-q)
            if x<=a and (y is None or a<y):yield a,a+1,p,c


def curve(start,c):
    return pieces(start,c.base,c.p,(t+1 for t,n in zip(c.terms[::2],c.terms[1::2])
                                      if t>=start for _ in range(n)))


def growth(start,g,n):
    terms=[t+1 for t in g.fixed]+[t+1+n*g.k*104 for t in g.mobile]
    return pieces(start,g.e+g.delay*n,0,terms)


def active(union,elites):
    start=663 if union else 701
    menurows=menu.ceiling_group(True)[20]
    if union:menurows=sorted(menurows+menu.ceiling_group(False)[20],key=lambda c:c.f)
    check(all(a.f<=b.f for a,b in zip(menurows,menurows[1:])), 'cost order')
    best=[]
    j=0
    active_rows=[]
    for f,tied in groupby(elites,key=lambda t:t[0]):
        while j<len(menurows) and menurows[j].f<=f:
            c=menurows[j]
            j+=1
            if not c.p and best and c.base<=best[0][1]*start+best[0][2]:
                continue
            best=upper(best,curve(start,c))
        # The last affordable endpoint of each strictly increasing family
        # dominates all its earlier terms at the same budget.
        for g in menu.positive():
            n=g.end(f,None)
            if n>=0:best=upper(best,growth(start,g,n))
        for t in tied:
            _,m,x,y,a,p,*z=t
            if not union and m>=65536:continue
            profile=pieces(start,a,p,z[p:])
            for lo,hi,s,c in ties(profile,best):
                active_rows.append((lo,hi,s,c,f,m,x,y,z[0]))
    return active_rows


def cuts(active):
    # A simultaneous change requires a start, an end, or an integer
    # crossing of two distinct affine pieces in their common lifetime.
    ends={6}
    for i,(x,y,p,c,*_) in enumerate(active):
        ends.add(x)
        if y is not None:ends.add(y)
        for j in range(i):
            a,b,q,d=active[j][:4]
            if p==q or (d-c)%(p-q):continue
            r=(d-c)//(p-q)
            if max(x,a)<=r and (y is None or r<y) and (b is None or r<b):
                ends.update([r,r+1])
    return sorted(ends)


def winners(active,r):
    rows=defaultdict(list)
    for x,y,p,c,b,m,i,j,t in active:
        if x<=r and (y is None or r<y):
            rows[p*r+c].append((b,m,i,j,max(0,(r-t+103)//104)))
    return rows


def schedule(active):
    result=[]
    for r in cuts(active):
        h=max(map(len,winners(active,r).values()),default=0)
        if not result or h!=result[-1][1]:result.append((r,h))
    return result


def load():
    with gzip.open(ELITES,'rt',encoding='ascii') as h:
        data=[tuple(map(int,t)) for t in csv.reader(h)]
    check(data==sorted(set(data)),'invalid candidate ledger')
    return data


def example(answers,r,union,budget=None,replay=False):
    groups=winners(answers,r)
    top=max(map(len,groups.values()),default=0)
    info=dict(domain='union' if union else 'square',r=r,h=top)
    if budget is None:
        if not top:return info
        budget=min(max(t[0] for t in z) for z in groups.values() if len(z)==top)
    value=menu.query(budget,r,square=not union)['value']
    rows=[t for t in groups.get(value,()) if t[0]<=budget]
    info.update(B=budget,value=value,ray_count=len(rows),rays=[])
    if replay:
        import sys
        sys.path.insert(0,str(HERE.parents[2]/'tools'))
        import placement
    for f,m,x,y,k in sorted(rows):
        label,mask=menu.meta(m)
        a,b=x-2*k,y-2*k
        if replay:
            width=int(label.split('x')[0])
            for j in [0,1]:
                z=placement.query(mask,a-2*j,b-2*j,width=width,lengths=[r])
                check(z['N5']==f and z['N'+str(r)]==value,'replay',f,m,x,y,k,r,j)
        info['rays'].append(dict(group=label,mask=f'0x{mask:04X}',first_anchor=[a,b],
                                 cost=f,root=[x,y],step=[-2,-2]))
    if replay:info['replayed']=True
    return info


def perimeter(answers,union):
    """Cross-check the changes without using the incremental envelope."""
    contacts=0
    by_position=defaultdict(set)
    for lo,hi,s,c,b,m,x,y,t in answers:
        key=(b,m,x,y)
        for r in (lo,hi-1 if hi is not None else 10**20):
            check(menu.query(b,r,square=not union)['value']==s*r+c,
                  'envelope mismatch',lo,hi,b,m,x,y,r)
            by_position[key].add(r)
            contacts+=1
    n=0
    for r,h in schedule(answers):
        data=example(answers,r,union,replay=True)
        check(data['h']==h==data.get('ray_count',0),r,h,data)
        n+=data.get('ray_count',0)
    print('Boundary values checked',contacts,'rays replayed',n)


def run(data,scope,detail=False):
    seq=[]
    for u in scope:
        selected=active(u,data)
        name='union' if u else 'square'
        if detail:perimeter(selected,u)
        for r,h in schedule(selected):seq.append((name,r,h))
    return seq


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('width',nargs='?',type=int)
    p.add_argument('--union',action='store_true',help='use the union in a single query')
    p.add_argument('--budget',type=int,help='report the winning ordinary rays at this budget')
    p.add_argument('--replay',action='store_true',help='replay individual witnesses or audit both schedules')
    args=p.parse_args()
    data=load()
    if args.width is not None:
        if args.width<6 or (args.budget is not None and args.budget<0):
            p.error('Use r >= 6 and a nonnegative budget.')
        answers=active(args.union,data)
        info=example(answers,args.width,args.union,args.budget,args.replay)
        if args.budget is None:check(info.get('ray_count',0)==info['h'],'attainment')
        print(json.dumps(info,indent=2))
    else:
        if args.budget is not None or args.union:
            p.error('Specify a width for a single query.')
        seq=run(data,[False,True],args.replay)
        with RECORDS.open(encoding='ascii') as f:
            rows=csv.reader(f)
            check(next(rows)==['domain','from','h'],'header')
            check(seq==[(name,int(r),int(n)) for name,r,n in rows],'schedule mismatch')
        for row in seq:print(*row)
        print('PASS. Complete multiplicity schedules.')


if __name__=='__main__':main()
