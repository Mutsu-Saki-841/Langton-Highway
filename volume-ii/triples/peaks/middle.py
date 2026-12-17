"""All positive-width integer switches between C, D and G, 476 <= R < 1411.
Outputs inclusive width ranges of winning family names. The parameter
interval within D is supplied by winner.labels(), not by this table.
"""
import argparse,hashlib
from functools import lru_cache
from collections import Counter
from pathlib import Path
from winner import val,labels,select,TABLE,need

F='CDG'
@lru_cache(1024)
def cuts(j,n):
    v,e,g,p,f,a,m=TABLE[j]
    return frozenset([*(h+21 for h in f+m if h>=25),
                      *(h+21+n*w for h,w,_,_ in a if h+n*w>=25)])
@lru_cache(262144)
def get(j,n,r):return val(j,n,r)
def spans(R):
    need(476<=R<=1410)
    L=(0,(R-444)//2,(R-399)//46)
    def scores(x):return [get(j,n,x) for j,n in zip(F,L)]
    def best(x):
        y=scores(x);m=max(y)
        return ''.join(j for j,k in zip(F,y) if k==m)
    b={*range(5,47)}
    for j,n in zip(F,L):b.update(cuts(j,n))
    points=sorted(b)
    for left,right in zip(points,points[1:]):
        if right==left+1:continue
        a=scores(left);z=scores(right)
        w=right-left
        need(all((x-y)%w==0 for x,y in zip(a,z)))
        for i,j in ((0,1),(0,2),(1,2)):
            c=a[i]-a[j];s=((z[i]-z[j])-c)//w
            if s:
                t=left+(-c)//s
                b.update(v for v in (t,t+1) if left<=v<=right)
    points=sorted(b)
    out=[]
    for j,lo in enumerate(points):
        hi=points[j+1]-1 if j<len(points)-1 else None
        tag=best(lo)
        need(tag==best(hi));need(tag)
        if out and out[-1][2]==tag:out[-1][1]=hi
        else:out.append([lo,hi,tag])
    return out
def replay(exe):
    # Evaluate physical coordinates on both sides of the tie,
    # including the last rejected D, and several additional switch points.
    import players,itertools
    from winner import coordinates
    samples={('C',0),('G',16),*(('D',t) for t in range(347,369))}
    for R in (476,1042,1043,1058,1068,1088,1089,1181,1273,1319,1365,1410):
        samples.add(('G',(R-399)//46))
        samples.add(('D',(R-444)//2))
    queries=(5,6,7,8,9,11,12,21,36,37,45,46,94,95,140,141,2439,2440,
             15804,21807,33813,39816,39833,39834,39835,45965,51822,52013,52569,9999999)
    tests=[(tuple(itertools.chain.from_iterable(coordinates(k,n))),val(k,n),queries)
           for k,n in sorted(samples)]
    z,tail,sha=players.run(exe,tests)
    matched=[]
    for (e,j,dx,dy,*v),(k,n) in zip(z,sorted(samples),strict=True):
        need(e==val(k,n) and all(y==val(k,n,r) for r,y in zip(queries,v,strict=True)))
        if k=='D' and 347<=n<=368 or k=='G' and n==16:
            a=v[queries.index(39834)]
            need(a==970326 if n!=347 else a<970326)
            if a==970326:matched.append((k,n))
    need(len(matched)==22 and labels(1180,39834)==(970326,{'D':(348,368),'G':(16,16)}))
    print(tail,sha,'queries',len(samples)*len(queries),'tie',len(matched))

def verify(out):
    whole=Counter();tally=Counter();heavy=Counter();n9=Counter();dp=[]
    records=[];test=0;twins=[]
    fixed=TABLE['D']
    need(fixed[2:4]==(832,0) and sorted(fixed[5])==[(h,104,0,0)
         for h in (3698,3738,4207,4721,10639,10726,11263,14780)])
    need(not fixed[6] and not any(fixed[0][45:]))
    begin=476;prev=None
    for R in range(476,1411):
        v=spans(R)
        if v!=prev:
            if prev is not None:records.extend((begin,R-1,l,h or '*',k) for l,h,k in prev)
            begin=R;prev=v
        if len(v)==1:whole[v[0][2]]+=1
        e,who=select(R)
        key=''.join(who)
        tally[key]+=1
        n9[''.join(select(R,9)[1])]+=1
        for a,b,k in v:
            if len(k)>1:twins.append((R,a,b,k))
            if 'D' in k:dp.append((R,a,b))
            w,gg=labels(R,a)
            need(''.join(gg)==k)
            for name,(j,l) in gg.items():
                need(val(name,j,a)==w==val(name,l,a))
                if j:need(val(name,j-1,a)<w)
                test+=1
            heavy[R,a,k]=sum(l-j+1 for j,l in gg.values())
        need(v[-1][-1]==key)
        if R<=1042:need(v==[[5,None,'C']])
        if R>=1089:need(key=='G')
        need(''.join(select(R,5)[1])=='C')
        need(''.join(select(R,9)[1])==('C' if R<=1364 else 'G'))
    records.extend((begin,1410,l,h or '*',k) for l,h,k in prev)
    print('whole',dict(whole),'entry',dict(tally),'N9',dict(n9))
    print('different families tie',len(twins),'first+last',twins[:2],twins[-2:])
    print('D ranges',len(dp),'first+last',dp[:1],dp[-1:])
    print('largest simultaneous count',heavy.most_common(3))
    print('boundary comparisons',test)
    raw=''.join(' '.join(map(str,row))+'\n' for row in records).encode('ascii')
    if out:out.write_bytes(raw)
    else:need(Path(__file__).with_name('middle.txt').read_bytes().replace(b'\r\n',b'\n')==raw)
    print('rows',len(records),'sha256',hashlib.sha256(raw).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--table',type=Path)
    p.add_argument('--radius',type=int)
    p.add_argument('--replay',type=Path)
    a=p.parse_args()
    if a.radius is not None:print(spans(a.radius))
    else:verify(a.table)
    if a.replay:replay(a.replay)
