"""Exact full-tape prices for n <= 210 and 11 <= r <= n+20.

No flags verifies the upper bank, then replays the archived leaves.
For a complete lower certificate, pass --run ./profile --audit ./literal.
"""
from __future__ import annotations
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from itertools import accumulate
from pathlib import Path
import subprocess
from tiny_lookup import HERE,W,tables,witness,minimum

H=1200
AFTER=2400
CHANGE=600
P=len(W)
K=230
END=210
PERIOD=W.encode('ascii')
LEAVES=HERE/'tiny-leaves.txt'
NORTH,EAST,SOUTH,WEST=(0,1),(1,0),(0,-1),(-1,0)
TURNS=(NORTH,EAST,SOUTH,WEST)


def check(ok,*note):
    if not ok:raise ArithmeticError(note)


def standard(p,length):
    return (PERIOD*(length//P+2))[p:p+length]


@cache
def language(length):
    return frozenset(standard(p,length) for p in range(P))


def trace(sites,length):
    """Generate literal reads, head positions and heading at each boundary."""
    black=set(sites)
    bits=bytearray()
    places=[]
    faces=[]
    x=y=d=0
    for _ in range(length):
        places.append((x,y))
        faces.append(d)
        if (x,y) in black:
            black.remove((x,y))
            bits.append(49)
            d=(d-1)%4
        else:
            black.add((x,y))
            bits.append(48)
            d=(d+1)%4
        a,b=TURNS[d]
        x+=a
        y+=b
    return bytes(bits),places+[(x,y)],faces+[d]


def board(sites,places,t):
    result=set(sites)
    for a in places[:t]:result.symmetric_difference_update((a,))
    return result


def shift_difference(sites,path,t):
    _,places,faces=path
    i,j=places[t]
    x,y=places[t+P]
    dx,dy=x-i,y-j
    check(abs(dx)==abs(dy)==2 and faces[t+P]==faces[t],'translation')
    a=board(sites,places,t)
    b=board(sites,places,t+P)
    return (dx,dy),b^{(x+dx,y+dy) for x,y in a}


def misses(d,changes,footprint):
    """No q+j*d for q in footprint and j>=1 is in changes."""
    dx,dy=d
    # Label parallel lines and take the last discrepancy in each.
    far={}
    for x,y in changes:
        name=(x*dy-y*dx,x%2)
        prod=x*dx+y*dy
        if name not in far or prod>far[name]:far[name]=prod
    for x,y in footprint:
        name=(x*dy-y*dx,x%2)
        if name in far and far[name]>=x*dx+y*dy+8:return False
    return True


def confirm(sites,path,e,p):
    bits,places,_=path
    check(e>=0 and 0<=p<P and bits[e:e+P]==standard(p,P),'bad period',sites,e,p)
    check(not e or bits[e-1]!=PERIOD[p-1],'earlier period',sites,e,p)
    d,diff=shift_difference(sites,path,e)
    check(misses(d,diff,places[e:e+P]),'period collision',sites,e,p)
    return d


def candidate(bits):
    phase=(PERIOD*2).find(bits[-P:])
    check(0<=phase<P,'missing candidate',bits[-P:])
    e=len(bits)-P
    while e>0 and PERIOD[phase-1]==bits[e-1]:
        phase=(phase-1)%P
        e-=1
    return e,phase


def failures(bits,width,limit):
    """For each start i, report the first observed failure at length j<=width."""
    for i in range(limit):
        lo=0
        end=min(width,len(bits)-i)
        hi=end+1
        while lo+1<hi:
            mid=(lo+hi)//2
            if bits[i:i+mid] in language(mid):lo=mid
            else:hi=mid
        if hi<=end:yield i+hi,hi


def prices(bits,e,p):
    """Exact N_r at all 1 <= r <= 230, given the certified tail."""
    hist=[0]*(K+1)
    for _,w in failures(bits[:e]+standard(p,K),K,e):hist[w]+=1
    return list(accumulate(hist))


def over(bits,cuts):
    """First boundary at which every bound in cuts is strictly exceeded."""
    times=[0]*len(cuts)
    rcap=cuts[-1][0]
    events=sorted(failures(bits,rcap,len(bits)))
    possible=len(cuts)
    for at,w in events:
        for j in range(len(cuts)-1,-1,-1):
            r,b=cuts[j]
            if r<w:break
            times[j]+=1
            if times[j]==b+1:possible-=1
        if not possible:return at
    return None


def upper():
    check(P==104 and len(language(20))==104,'phase condition')
    seeds,plans=tables()
    check(len(set(seeds))==len(seeds),'repeated row')
    pages=[]
    for e,p,s in seeds:
        path=trace(s,e+P)
        d=confirm(s,path,e,p)
        for site in set(s)-set(path[1][:-1]):
            check(not misses(d,[site],path[1][e:e+P]),'unused cell',site)
        pages.append(prices(path[0],e,p))
    seen=set()
    middle=set()
    expected={}
    rows=[]
    for n,(cuts,ids) in enumerate(plans):
        j=0
        row=[n]
        for r in range(5,n+22):
            if j+1<len(cuts) and r==cuts[j+1]:j+=1
            i=ids[j]
            seen.add(i)
            e,p,s=seeds[i]
            check(witness(r,n)==dict(r=r,n=n,sites=list(s),entry=e,mass=len(s),phase=p))
            check(pages[i][min(K,r)]==n if r<=K else e==n,'price',r,n)
            if r==n+21:
                check(e==n and witness(10**50,n)['sites']==list(s),'tail',n)
            elif r>=11:
                middle.add(i)
                expected[n,r]=len(s)
            row.append(len(s))
        rows.append(row)
    check(seen==set(range(len(seeds))) and len(expected)==24265,'missing cases')
    table=[list(map(int,w.split())) for w in
           (HERE/'tiny-table.txt').read_text(encoding='ascii').splitlines()]
    check(table==rows,'inconsistent mass table')
    print('Upper bank',len(seeds),'seeds,',sum(len(q) for _,q in plans),'intervals,',
          len(middle),'seeds in the middle range.')
    print('Middle masses',sorted(Counter(expected.values()).items()))
    return expected


def check_outer():
    """Compare boundary rows with the published neighboring tables."""
    from importlib.util import module_from_spec,spec_from_file_location
    spec=spec_from_file_location('outer_small',HERE.parent/'small'/'lookup.py')
    old=module_from_spec(spec)
    spec.loader.exec_module(old)
    for n in range(211):
        for r in (*range(5,11),n+21):
            check(minimum(r,n)==old.witness(r,n)['mass'],'outer reference',n,r)
        check(max(minimum(r,n) for r in range(5,n+22))==old.uniform(n)['minimum'],'worst',n)
    print('Outer rows and pointwise maxima agree with small/lookup.py.')


def groups(values):
    """Pareto-reduce only the budget tests. Actual target sets remain intact."""
    prices=sorted(set(values.values()))
    check(min(prices)==1 and max(prices)==13,'unexpected mass range')
    blank=trace((),H)[0]
    check(over(blank,[(11,210)]) is not None,'blank not excluded')
    for m in range(1,13):
        by_width={}
        for (n,r),v in values.items():
            if v==m+1:by_width[r]=max(n,by_width.get(r,-1))
        cuts=[]
        for r,b in sorted(by_width.items()):
            if not cuts or b>cuts[-1][1]:cuts.append((r,b))
        check(cuts and cuts[-1][0]<=63,'no cuts',m)
        yield m,cuts


def enumerate_group(exe,m,cuts):
    args=[str(exe.resolve()),str(m),str(H),*(str(j) for pair in cuts for j in pair)]
    result=subprocess.run(args,capture_output=True,text=True,check=True)
    rows=sorted(tuple(map(int,s.split())) for s in result.stdout.splitlines())
    label,count,second,leaves=result.stderr.split()
    check(label=='nodes' and second=='leaves' and
          len(rows)==len(set(rows))==int(leaves),'bad search report',m)
    return int(count),rows


def read_saved():
    groups={}
    for line in LEAVES.read_text(encoding='ascii').splitlines():
        code,*rest=line.split()
        m,*fields=map(int,rest)
        if code=='G':groups[m]=fields[0],[]
        if code=='L':groups[m][1].append(tuple(fields[1:-2]))
    return groups


def no_target(costs,used,expected):
    for r in range(11,K+1):
        n=costs[r]
        if (n,r) in expected:check(expected[n,r]<=used,'cheaper solution',n,r,used)


def continuation(sites,path,cuts,expected):
    """Return (entry, phase), or (-stopping_length,-1) on strict excess."""
    at=over(path[0],cuts)
    if at is not None:return -at,-1,None
    e,p=candidate(path[0])
    d=confirm(sites,path,e,p)
    no_target(prices(path[0],e,p),len(sites),expected)
    return e,p,d


def postponed(sites,base,e,cuts,expected):
    bits,places,_=base
    check(e+K<=H and e+P<=H,'entry too late',sites)
    changes=[]
    for t in range(H,H+P):
        cell=places[t]
        if bits[t]==49 or cell in places[t-P:t]:continue
        check(cell not in places[:t],'not a first visit')
        d,diff=shift_difference(sites,base,t)
        shifted=sites+(cell,)
        path=trace(shifted,t+CHANGE)
        check(path[0][:t]==bits[:t] and path[0][t]==49,'not an impact')
        a,p,g=continuation(shifted,path,cuts,expected)
        if a<0:
            end=-a
            check(t<end,'premature exclusion')
        else:
            end=a+P
            check(a>=t and d==g,'different drift',sites,t)
        check(misses(d,diff,path[1][t:end]),'collision',sites,t,a)
        changes.append((t,*cell,a,p))
    check(len(changes)==22,'wrong number of phases',sites)
    return changes


def verify_leaf(row,m,cuts,expected):
    q,*v=row
    sites=tuple(zip(v[0::2],v[1::2]))
    check(len(v)==2*q and len(set(sites))==q and m-1<=q<=m,'leaf',row)
    path=trace(sites,AFTER)
    order=tuple(dict.fromkeys(z for z in path[1][:H] if z in sites))
    check(order==sites,'wrong first-contact order',sites)
    bits=path[0][:H]
    check(over(bits,cuts) is None,'did not survive',row)
    e,p,_=continuation(sites,path,cuts,expected)
    if e<0:check(q==m and H<-e,'unresolved spare',m,row)
    late=postponed(sites,path,e,cuts,expected) if q<m else []
    return e,p,late


def verify(exe=None,audit=None,jobs=1,write=False,outer=False):
    expected=upper()
    if outer:check_outer()
    schedule=list(groups(expected))
    if exe:
        def worker(work):
            m,cuts=work
            result=enumerate_group(exe,m,cuts)
            if audit:
                check(result==enumerate_group(audit,m,cuts),'enumerator disagreement',m)
            return m,result
        with ThreadPoolExecutor(jobs) as pool:
            cached=dict(pool.map(worker,schedule))
    else:
        print('Replaying stored leaves only. The exhaustive search is skipped.')
        cached=read_saved()
    records=[]
    total=0
    stops=[]
    impacts=[]
    for m,cuts in schedule:
        count,rows=cached[m]
        total+=count
        records.append(('G',m,count,len(rows),*(k for pair in cuts for k in pair)))
        full=late=reentered=0
        for i,row in enumerate(rows):
            e,p,changes=verify_leaf(row,m,cuts,expected)
            records.append(('L',m,i,*row,e,p))
            if e<0:stops.append(-e)
            else:full+=1
            if changes:late+=1
            for t,x,y,a,b in changes:
                records.append(('D',m,i,t,x,y,a,b))
                impacts.append((m,i,t,x,y,a,b))
                if a>=0:reentered+=1
        print('m nodes leaves over spare reentries',m,count,len(rows),len(rows)-full,
              late,reentered,flush=True)
    encoded=''.join(' '.join(map(str,row))+'\n' for row in records).encode('ascii')
    if write:LEAVES.write_bytes(encoded)
    else:check(LEAVES.read_text(encoding='ascii')==encoded.decode('ascii'),'archive mismatch')
    print('Nodes',total,'records',dict(Counter(row[0] for row in records)))
    print('Base failures',len(stops),'latest stop',max(stops))
    print('Delayed excesses',sum(z[-2]<0 for z in impacts),'latest lag',
          max(-a-t for _,_,t,_,_,a,_ in impacts if a<0))
    if exe:print('PASS. Exhaustive prefix search'+(' in two implementations.' if audit else '.'))
    else:print('PASS. Upper bank and saved leaf continuations only.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',type=Path,help='C++ prefix enumerator')
    p.add_argument('--audit',type=Path,help='independent second enumerator')
    p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--outer',action='store_true',help='also compare the neighboring published rows')
    p.add_argument('--write',action='store_true',help='regenerate tiny-leaves.txt using both enumerators')
    args=p.parse_args()
    if args.jobs<1 or args.audit and not args.run:p.error('Use --jobs >= 1 and --audit only with --run.')
    if args.write and not (args.run and args.audit):p.error('Use --write only with --run and --audit.')
    verify(args.run,args.audit,args.jobs,args.write,args.outer)


if __name__=='__main__':main()
