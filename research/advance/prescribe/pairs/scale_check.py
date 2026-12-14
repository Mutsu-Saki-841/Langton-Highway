"""Verify exact count tables, all leading residues, neighboring changes, and last ties."""
from scale import *
from scale_masks import least,patterns,compare,PERIOD
from collections import Counter
from pair_query import require,blob

def pack(source):
    if source.stat().st_size==0:raise ValueError('empty source')
    return b''.join(t.strip()+b'\n'for t in source.read_bytes().splitlines())

def check(b,why='arithmetic verification'):require(b,why)

def verify():
    a=tables()
    check(len(a)==PERIOD and all(len(t)==26 and t[0]==i for i,t in enumerate(a)))
    for m in (1,2):
        p=patterns(m);off=1+12*(m-1)
        for i,t in enumerate(a):
            check(all(0<=v<=i+BASE for v in t[off:off+12:2]))
            check([f.bit_count()for f in p[i%208]]+[0]==list(t[off+1:off+12:2]),'scaled residues')
        sizes=[sum(t[off:off+12:2])for t in a]
        delta=[sum(t[off+1:off+12:2])for t in a]
        const=[x*PERIOD-y*(BASE+j)for j,(x,y)in enumerate(zip(sizes,delta))]
        print('budget',m,'periods',least(delta),least(const),'distinct slopes',len(set(delta)))
        check((least(delta),least(const),len(set(delta)))==((1,208,1)if m==1 else(208,6240,108)))
        u=min(delta);v=max(delta)
        print('extreme slopes',Fraction(u,PERIOD),Fraction(v,PERIOD),'average',
              Fraction(sum(delta),PERIOD**2))
        if m==1:
            check(u==v==1290)
            z=Counter(y-x for x,y in zip(sizes,sizes[1:]+[sizes[0]+delta[0]]))
            print('increments in 208 widths',sorted((k,a//30)for k,a in z.items()))
            continue
        check((u,v,sum(delta))==(18864,19328,118881630))
        check([j for j in range(208)if delta[j]==u]==[64,168,187])
        check([j for j in range(208)if delta[j]==v]==[98])
        print('adjacent changes in the number of totals')
        final=[];last=equal=-1;fixed=set()
        ds=[]
        for i in range(PERIOD):
            r=BASE+i
            d=delta[(i+1)%PERIOD]-delta[i]
            b=count(r+1)-count(r)
            plus,minus=compare(p[i%208],p[(i+1)%208])
            check(d==plus-minus)
            final.append((d>0)-(d<0)if d else(b>0)-(b<0))
            ds.append(d)
            if d==0:
                check(b!=0);fixed.add((i%208,(b>0)-(b<0)))
            else:
                q=(-b)//d
                t=r+q*PERIOD
                if q>=0:
                    check(d*(b+d*q)<=0 and d*(b+d*(q+1))>0)
                    last=max(last,t)
                    if b+d*q==0:equal=max(equal,t)
        check(fixed=={(30,1),(191,-1)}and least(final)==208 and final[:208].count(-1)==100)
        print('last sign exception',last,'last equality',equal,'common count',count(last))
        check(last==equal==1322826 and count(last)==count(last+1)==4140457)
        check((min(ds),max(ds),ds.index(min(ds)),ds.index(max(ds)))==(-267,275,150,97))
        print('stable signs',Counter(final[:208]),'decreasing classes',
              [i for i,d in enumerate(final[:208])if d<0])
        for r in (312097,312150,1322826):
            print(r,count(r),count(r+1),'step pair',delta[r%PERIOD],delta[(r+1)%PERIOD])
    g=[v[-1]for v in a]
    print('gap shift',min(g),max(g),'distinct',len(set(g)),'period',least(g))
    check((min(g),max(g),least(g),len(set(g)))==(79244,86321,3120,453))
    check([i for i,q in enumerate(g)if q==79244]==list(range(275,PERIOD,312)))
    check([i for i,q in enumerate(g)if q==86321]==list(range(384,PERIOD,624)))
    print('PASS')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--table',type=Path,help='uncompressed output of scale.cpp')
    p.add_argument('--write',action='store_true',help='rebuild shipped data from --table')
    p.add_argument('--extract',type=Path,help='write data needed by scale_direct.cpp in this directory')
    a=p.parse_args()
    if a.table:
        b=pack(a.table)
        if a.write:TABLE.write_bytes(gzip.compress(b,mtime=0))
        check(b==gzip.decompress(TABLE.read_bytes()),'disagreement with shipped data')
    if a.extract:
        a.extract.mkdir(exist_ok=True)
        for f in ('points','rays'):(a.extract/(f+'.bin')).write_bytes(blob(f))
        (a.extract/'scale.txt').write_bytes(gzip.decompress(TABLE.read_bytes()))
    verify()

