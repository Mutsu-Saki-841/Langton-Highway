"""Determine all intervals where A strictly beats G, with optional replays."""
from pathlib import Path
import argparse,itertools,collections
from winner import need
from winner import val,select,coordinates,threshold,verify

def classify(k,d,rows):
    wins=[r for f,r,c,s,q,t in rows if d==f and k>q]
    bands=[]
    for _,block in itertools.groupby(enumerate(wins),lambda j:j[1]-j[0]):
        x=[y for i,y in block];bands.append((x[0],x[-1]))
    tie=threshold(k,d)
    if tie>364:
        need(bands and bands[-1][1]==364)
        bands[-1]=(bands[-1][0],tie-1)
    else:
        need(tie<364)
        tie=None
    return bands,tie
def check(rows):
    need(not any(r[-1] for r in rows))
    for d in [1,2]:
        cnt=collections.defaultdict(list)
        for k in range(22-d,125):
            bands,tie=classify(k,d,rows)
            if not bands:need(tie is None)
            cnt[len(bands)].append(k)
            if k==124:need(bands==[(6,tie-1)])
        # Consecutiveness is checked on every integer, not just endpoints.
        for h in (0,2):need(cnt[h]==list(range(min(cnt[h]),max(cnt[h])+1)))
        need(max(cnt)==2)
        print('delta',d,'A empty k',min(cnt[0]),max(cnt[0]),'split k',min(cnt[2]),max(cnt[2]))
    for R in [1411,2956,2957,2974,2975,3601,3738,3739,6176,6177]:
        k=(R-473)//46;n=(R-399)//46
        print('R',R,'k n',k,n,'A and tie',*classify(k,n-k,rows))

def replay(exe,rows):
    import players
    tests=[];hits=[]
    for R in (1411,2956,2957,2975,3601,3619,3738,3739,4447,6176,6177,12000):
        k=(R-473)//46;n=(R-399)//46
        bands,t=classify(k,n-k,rows)
        widths=tuple(range(5,366))+((t-1,t,t+1) if t else ())+(52*R,60*R)
        for r in widths:
            label='A' if any(a<=r<=b for a,b in bands) else 'G'
            if r==t:label='AG'
            need(''.join(sorted(select(R,r)[1]))==label)
        for name,j in [('A',k),('G',n)]:
            x=tuple(itertools.chain.from_iterable(coordinates(name,j)))
            tests.append((x,val(name,j),widths))
            hits.append((name,j,R))
    replies,footer,sha=players.run(exe,tests)
    for (name,j,R),(s,e,w),(u,h,x,y,*v) in zip(hits,tests,replies,strict=True):
        need(e==u and max(map(abs,s))<=R)
        need(all(val(name,j,r)==a for r,a in zip(w,v,strict=True)))
    print(footer,sha,'queries',sum(len(t[2]) for t in tests))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--replay',type=Path)
    p.add_argument('--radius',type=int)
    a=p.parse_args()
    rows=verify()
    if a.radius is not None:
        R=a.radius;need(R>=1411);k=(R-473)//46;n=(R-399)//46
        print('R',R,'k n',k,n,'A and tie',*classify(k,n-k,rows))
    else:check(rows)
    if a.replay:replay(a.replay,rows)
