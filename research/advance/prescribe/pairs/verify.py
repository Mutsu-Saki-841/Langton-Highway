"""Independent checks and regression tests for the exact pair query.

The exhaustive two-program recomputation is a separate stage. This script
also tests the inverse arithmetic on every two-parameter chart, checks the
old independent short-price masks and replays selected physical witnesses.
"""
from itertools import product
from collections import Counter
from random import Random
from pathlib import Path
from array import array
import gzip,sys
import pair_query as q

P=Path(__file__).resolve().parents[2]/'prices'
sys.path[:0]=[str(P),str(P/'tiny')]
from tiny_lookup import minimum
from three import replay,profile,check


def test_math():
    rng=Random(171113)
    for _ in range(7000):
        args=[sorted([rng.randint(0,10),rng.randint(0,10)])for _ in range(3)]
        a,b,t=rng.randrange(5),rng.randrange(6),rng.randrange(50)
        got=q.linear(a,b,t,*args)
        x,y,s=args
        valid={(i,j)for i in range(x[0],x[1]+1)for j in range(y[0],y[1]+1)
               if a*i+b*j==t and s[0]<=i+j<=s[1]}
        check((not valid and got is None)or got in valid)
    probes=0
    def brute(caps):
        nonlocal probes
        def val(i,j):
            return sum(min(c,104*k)for a,k in zip(caps,(i,j,i+j))for c in a)
        largest=max((x for l in caps for x in l),default=0)
        upper=(largest+103)//104+1
        # For large two-axis charts use planted solutions only.
        if upper<=16:
            actual={val(i,j)for i in range(upper+1)for j in range(upper+1)}
            for t in actual|{rng.randrange(sum(map(sum,caps))+3)for _ in range(12)}:
                z=q.increments(caps,t)
                check((t not in actual and z is None)or (z is not None and val(*z)==t))
                probes+=1
        else:
            for i,j in product((0,1,upper//2,upper),repeat=2):
                t=val(i,j)
                z=q.increments(caps,t)
                check(z is not None and val(*z)==t)
                probes+=1
    for _ in range(1500):
        brute([[rng.randint(1,490)for _ in range(rng.randrange(4))]for _ in range(3)])
    seen=0
    for i,e,a,b,f,w,x in q.motions(2):
        if not b:continue
        seen+=1
        for r in (x+2,max(u for _,u in w)+10**3,10**62+141):
            caps=[[],[],[]]
            for j,u in w:
                if u<r:caps[j-1].append(r-u)
            brute(caps)
    check(seen==506)
    print('arithmetic: 7000 box tests, capped sums',probes,'quadrants',seen)


def slices():
    # These masks were produced by a separate use of the diagonal program.
    data=gzip.decompress((P/'possible.txt.gz').read_bytes()).splitlines()
    check(len(data)==7502)
    seen=0
    for r in range(11,126):
        for n,line in enumerate(data):
            flag=line[r-5]-48
            least=(flag&-flag).bit_length()-1 if flag else 3
            z=q.best(r,n)
            m=3 if z is None else len(q.point(z[0])[0])if z[0]else 0
            check(m==least,(r,n,m,least))
            seen+=1
    print('old mask comparisons',seen)
    seen=0
    for r in range(11,231):
        for n in range(max(0,r-20),211):
            got=q.witness(r,n)
            check((3 if got is None else got['mass'])==min(3,minimum(r,n)))
            seen+=1
    print('small table intersections',seen)


def archive():
    check(len(q.blob('points'))==498686*12)
    card=0
    for r in range(11,105):
        a=array('I');a.frombytes(q.early(r))
        if sys.byteorder!='little':a.byteswap()
        check(max(a)<=498686)
        card+=len(a)-a.count(0)
    check(card==8311470)
    count=0
    for (m,h),(p,length)in q.blocks().items():
        prev=None
        for b,l,t,i in q.SEG.iter_unpack(q.blob('segments')[p:p+length*q.SEG.size]):
            if prev:
                a,x,y=prev
                check(a<b or (a==b and x<l and y<t))
            prev=b,l,t
            sites,e,_=q.point(i)
            check(len(sites)==m and 105<=l<=t<=1000000 and b>=-160 and
                  0<=b+h*l<=b+h*t<=e and (h>0 or t==1000000))
            count+=1
    print('nonempty short slots',card,'retained intervals',count)
    rows=q.motions(1)+q.motions(2)
    check(len(rows)==83203 and min(v[-1]for v in rows)==789)
    check(all((bool(t[3])or all(j==1 for j,_ in t[5]))for t in rows))


def literal():
    tests=[(11,5190),(56,212),(72,9977),(105,8500),(112,8500),(801,62042),
           (9000,277574),(32000,133010),(235000,539010),(94047,62481+5*94047)]
    rng=Random(1161780)
    # Plant values from one- and two-parameter charts. A different or
    # lower-mass realization is allowed, and is always replayed.
    for m in (1,2):
        rows=q.motions(m)
        for both in range(m):
            pool=[row for row in rows if int(bool(row[3]))==both]
            for i,e,a,b,f,w,x in rng.sample(pool,8):
                r=rng.randrange(x+100,max(y for _,y in w)+2150)
                u,v=rng.randrange(1,13),rng.randrange(1,13)if b else 0
                n=e-sum(max(0,l-r)for l in f)
                n+=sum(min(r-l,104*((u if k&1 else 0)+(v if k&2 else 0)))for k,l in w)
                tests.append((r,n))
    steps=0
    for r,n in tests:
        row=q.witness(r,n)
        check(row is not None,(r,n))
        e=row['entry'];sites=row['sites']
        text,_,_,k,_,first=replay(sites,e)
        check(k==row['phase'] and all(complex(*p)in first for p in sites))
        short,runs=profile(text)
        v=short[r]if r<=104 else e-sum(max(0,b-a+1-r)for a,b in runs)
        check(v==n,(r,n,row,v))
        steps+=e+104
    big=10**121
    check(q.witness(big,69010+2*big)['mass']==1)
    check(q.witness(big,62481+5*big)['mass']==2)
    check(q.witness(big,62482+5*big)is None)
    print('literal trajectories',len(tests),'steps',steps,'huge extremal probes 3')


if __name__=='__main__':
    archive()
    test_math()
    slices()
    literal()
    print('PASS')
