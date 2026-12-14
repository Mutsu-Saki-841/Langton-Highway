"""Check arithmetic, labels and optional prior prices after the two C++ walks.

Run as python -B audit.py ROOTS SCORES LANES [--prices ORIGINAL] [--verify EXE].
No external packages. Inputs may be .gz. Line hashes normalize CRLF to LF.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip
from cascade_api import need, rates, reduced, score, verify


def read(path):
    h=sha256()
    with (gzip.open if path.suffix=='.gz' else open)(path,'rb') as f:
        for row in f:
            h.update(row.rstrip(b'\r\n')+b'\n')
            yield tuple(map(int,row.split()))
    print('sha256',path.name,h.hexdigest())


def inspect(args):
    names=('strict','uniform','lane','direct')
    hist={name:Counter() for name in (*names,'capacity','m','high')}
    total={name:[0,0,0,0,0] for name in ('base',*names)}
    sample={}
    spans=Counter()
    smallest=10**9
    n=0
    rates0=rates()
    need(rates0[45:65]==tuple(range(7624,7664,2)),'45-64 slope')
    print('N5..N66 increments',*rates0[5:])
    inputs=[args.roots,args.scores,args.lanes]
    if args.prices: inputs.append(args.prices)
    for i,(v,s,a,*prior) in enumerate(zip(*map(read,inputs),strict=True)):
        n+=1
        p=score(i,v,s)
        g=reduced(i,p,a)
        L=g.maximum
        if prior:
            prev,=prior
            need((p.N(46),p.N(66),p.phase)==prev[:3] and p.lengths==prev[7:],
                 ('earlier prices',i))
        hist['m'][v[9]]+=1
        ax,ay=((-1,-1),(-1,1),(1,1),(1,-1))[v[7]]
        high=sum(ax*x+ay*y>=v[8]+72 for x,y in zip(v[:6:2],v[1:6:2],strict=True))
        hist['high'][high]+=1
        spans[v[12::3]]+=1
        hist['capacity'][a[4]]+=1
        for name,j in zip(names,(1,2,3,5),strict=True):
            hist[name][a[j]]+=1
        j=g.sites(-L)
        need(len(set(j))==3 and max(max(abs(x),abs(y)) for x,y in j)==g.R(-L),
             ('compressed radius',i))
        for name,t in zip(('base',*names),(0,a[1],a[2],a[3],a[5]),strict=True):
            row=total[name]
            row[0]+=t
            row[1]+=p.row[6]-t*sum(v[12::3])
            row[2]+=max(p.A-36*t,p.B+36*t,p.C)
            row[3]+=p.prices[41]-rates0[46]*t
            row[4]+=p.prices[61]-rates0[66]*t
        for x,y,k in zip(v[10::3],v[11::3],v[12::3],strict=True):
            if k==1872:smallest=min(smallest,y-x+1-k*L)
        if i==37:sample['id37']=p
        sample.setdefault((v[12::3],high,L),p)
    need(n>0,'empty audit')
    print('rows',n,'distinct period orders',len(spans),'min contracted W length plus 1',smallest)
    for name,h in hist.items():print(name,sorted(h.items()))
    print('method total_q total_E total_radius total_N46 total_N66')
    for name,row in total.items():print(name,*row)
    if args.verify:
        pack=[(p,q) for p in sample.values() for q in (1,3,11)]
        got=verify(args.verify,[p.expand(q) for p,q in pack],jobs=args.jobs)
        for i,((p,q),pp) in enumerate(zip(pack,got,strict=True)):
            need((p.R(q),p.entry(q),p.phase,p.lengths)==
                 (pp.radius,pp.entry(),pp.phase,pp.lengths),('expansion metadata',i))
            need(all(pp.N(r)==p.N(r,q) for r in range(5,67)),('expansion prices',i))
        print('additional positive-parameter physical checks',len(pack))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for argument in ('roots','scores','lanes'):parser.add_argument(argument,type=Path)
    parser.add_argument('--prices',type=Path)
    parser.add_argument('--verify',type=Path)
    parser.add_argument('--jobs',type=int,default=1)
    inspect(parser.parse_args())
