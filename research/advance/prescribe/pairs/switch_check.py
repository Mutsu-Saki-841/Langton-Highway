"""Check the vertical recurrences and compare two computations of the columns."""
from switches import *
from fractions import Fraction
from math import gcd
from collections import Counter
from scale_masks import patterns,least,ALL
from pair_query import require
from last import threshold

def input_rows(p):return [tuple(map(int,s.split()))for s in p.read_bytes().splitlines()]

def check(ok,msg='column comparison failed'):require(ok,msg)

def increments():
    masks=patterns(2)
    hits=[0]*PERIOD
    w=[0]*PERIOD
    for k in (2,3,4):
        v=[t[k]for t in masks]
        u=[x^y for x,y in zip(v,v[1:]+v[:1])]
        flips=[];zeros=[]
        for i in range(PERIOD):
            a=sum(1-(x>>i&1) for x in v)
            h=sum(x>>i&1 for x in u)
            zeros.append(a);flips.append(h)
            w[i]+={2:10,3:5,4:3}[k]*a
            hits[i]+=(10 if k==2 else 5 if k==3 else 3)*h
        print('layer',k,'always possible',zeros.count(0),'always excluded',zeros.count(208),
              'switch range',min(flips),max(flips),'period',least(flips))
    out=[]
    for i,(s,c)in enumerate(zip(hits,w)):
        check(s%2==c%2==0)
        entry=threshold(FIRST+i)[0]
        z=1248+c//2
        d=z if entry==2 else (3120 if i%208==13 else 6240)
        out.append((s//2,z,d))
    return out

def verify(base,direct,second,write):
    vals=increments()
    rows=table()if not base else [r+v for r,v in zip(input_rows(base),vals,strict=True)]
    check(len(rows)==PERIOD)
    if direct:
        check(len(rows)==len(input_rows(direct)))
        for i,(x,y)in enumerate(zip(rows,input_rows(direct))):check(x[:7]==y,('base',i,x,y))
        print('direct base comparison',PERIOD)
    if second:
        check(len(rows)==len(input_rows(second)))
        for i,(x,y)in enumerate(zip(rows,input_rows(second))):
            j,m,a,b,t,z,d,dt,dz,dd=x
            check((i,m,a,b+dt,t+dt,z+dz,d+dd)==y,('next',i,x,y))
        print('independent shifted projection',PERIOD)
    for i,(j,m,a,b,t,z,d,dt,dz,dd)in enumerate(rows):
        check(i==j and m==threshold(FIRST+i)[0] and (dt,dz,dd)==vals[i])
        check(t==a+b and t%2==(3-m)%2 and z<=d)
        check(1<=a<=44 and t>=43 and b>=3)
    for i in range(3):
        steps=[x[i+7]for x in rows]
        offsets=[PERIOD*x[i+4]-(FIRST+x[0])*x[i+7]for x in rows]
        print(('changes','missed by two','price disagreement')[i],
          'slopes',len(set(steps)),'periods',least(steps),least(offsets),
          'min,max,mean',Fraction(min(steps),PERIOD),Fraction(max(steps),PERIOD),
          Fraction(sum(steps),PERIOD**2))
        check((least(steps),least(offsets))==(PERIOD,PERIOD))
        if i==0:
            check((len(set(steps)),min(steps),max(steps))==(28,0,640))
            check([j for j,x in enumerate(steps)if x==640]==list(range(569,PERIOD,624)))
            small=[a for a in rows if a[7]==0]
            check(len(small)==357 and min(a[4]for a in small)==43 and max(a[4]for a in small)==3289)
            print('zero-slope classes',len(small),'maximum intersection',sum(x==640 for x in steps))
        if i==1:check((min(steps),max(steps))==(1248,2510))
        if i==2:check((min(steps),max(steps))==(1248,6240))
    if base and write:
        s=''.join(' '.join(map(str,x))+'\n'for x in rows)
        SOURCE.write_bytes(gzip.compress(s.encode('ascii'),mtime=0))
        table.cache_clear()
    check(tuple(rows)==table())
    parents=input_rows(HERE.parent/'triple'/'gaps.txt')
    for i,step in ((305,555360),(569,6240),(5087,6240),(5088,6240)):
        n=FIRST+i
        check(step%PERIOD==0 and all((n-a)%gcd(step,p)for r,a,p in parents))
        v=rows[i]
        print('exact progression',n,step,'switches',v[4],v[7]*(step//PERIOD))
    print('PASS')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path)
    p.add_argument('--direct',type=Path)
    p.add_argument('--second',type=Path)
    p.add_argument('--write',action='store_true')
    v=p.parse_args()
    verify(v.base,v.direct,v.second,v.write)

