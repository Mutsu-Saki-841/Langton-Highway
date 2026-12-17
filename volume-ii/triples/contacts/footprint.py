"""All radii, for all first contacts. Regenerate the single-seed V distribution.

Neither an entry histogram nor the parent counts alone give this distribution.
The two input tables keep *which* parent a second contact belongs to.
"""
import argparse,csv,gzip,itertools,hashlib
from collections import Counter
from pathlib import Path
from collect import D,need
from plan import parents,checked

T=140
def inputs(base):
    P=list(csv.DictReader(checked(base/'parents.csv',
        '4ee2c0f1ca0a534c6d75e75bdb4562a4addda876a977662b7f00e40d9ce39be0')))
    A=csv.reader(checked(base/'children.csv.gz',
        'c883c9110e916669dd0fcd0dc3a51029d46b6a161f5384b5a96b6a3056a2f7fe'))
    need(next(A)==['t1','t2','x2','y2','code'])
    need(len(P)==2058)
    out=[];prev=-1
    for i,(p,(t,rows)) in enumerate(zip(P,itertools.groupby(A,key=lambda row:row[0]),strict=True)):
        x,y=int(p['x1']),int(p['y1'])
        r=max(abs(x),abs(y))
        dx,dy=int(p['dx']),int(p['dy'])
        far=int(p['c'])>0
        need(t==p['t1'] and prev<int(t) and far==(i>=2036)==(int(t)>=13097))
        need(r<=T and (not far or (x+y<=0 and int(t)<13201)) and abs(dx)==abs(dy)==2)
        prev=int(t)
        sizes=Counter()
        for _,t2,u,v,c in rows:
            u,v=int(u),int(v)
            q=max(abs(u),abs(v))
            need(int(t2)>prev and q<=T)
            need(c in (('L','R','M','l','r') if far else ('L','l')))
            if c in ('R','M','r'):need(u+v<=0)
            if c in ('l','r'):need(dx*u+dy*v>=0)
            if c=='r':need(dx+dy<=0)
            if c=='M':need(q<=r)
            sizes[c,q]+=1
        amounts=tuple(sum(n for (a,q),n in sizes.items() if a==j) for j in 'LRMlr')
        need(amounts==tuple(int(p[k]) for k in ('fixed','right','slab','tail_fixed','tail_right')))
        special=prev==13097+72
        need(amounts[3:]==((22,0) if not far or special else (0,22)))
        need(amounts[2]==(22 if special else 0) and not int(p['tail_slab']))
        # prefix sums of multiplicities and truncated rays for fast repeated queries.
        l=[0]*(T+2);b=[0]*(T+2);z=[0]*(T+2);w=[0]*(T+2)
        for (a,q),n in sizes.items():
            if a=='L':l[q]+=n
            if a=='R':b[q]+=n
            if a=='l':z[q]+=n
            if a=='r':w[q]+=n
        def steps(x):
            y=list(itertools.accumulate(x))
            for j in range(2,len(y)):y[j]+=y[j-2]
            return y
        left=[n+m for n,m in zip(itertools.accumulate(l),steps(z))]
        right=[n+m for n,m in zip(itertools.accumulate(b),steps(w))]
        out.append((r,x,y,left,right,special))
    need(sum(p[-1] for p in out)==1)
    return out

def sites(data,R):
    """Yield (point, k, V, type). R<=141. Used also for direct checks."""
    need(0<=R<=T+1)
    order=0
    for r,x,y,L,B,s in data[:2036]:
        if r<=R:
            order+=1
            yield (x,y),0,order+L[R],'fixed'
    # At k the unshifted margin remaining is t. Chronological order is k then i.
    far=data[2036:]
    for k in range(R//2+1):
        t=R-2*k
        for r,x,y,L,B,s in far:
            if r<=t:
                order+=1
                yield (x-2*k,y-2*k),k,order+L[R]+B[t]+(22*(k+1) if s else 0),'special' if s else 'moving'

def generate(data):
    finite=[]
    for R in range(T):
        P=list(sites(data,R))
        need(len(P)==len({p for p,k,v,s in P}))
        X=Counter(v for p,k,v,s in P)
        need(min(X)>=1 and max(X)<=(2*R+1)**2)
        finite.append(' '.join(map(str,[R,*itertools.chain.from_iterable(sorted(X.items()))])))
    for e in (0,1):
        R=T+e
        fixed=Counter();bulk=Counter();special=[]
        for p,k,v,s in sites(data,R):
            if s=='fixed':
                fixed[11,v-11*R]+=1
            elif not k:
                if s=='special':special.append(v-11*R)
                else:bulk[v-11*R]+=1
            else:
                slope=33 if s=='special' else 11
                fixed[slope,v-slope*R]+=1
        need(sum(bulk.values())==21 and len(special)==1)
        print('parity',e,'fixed and boundary',sum(fixed.values()),'ordinary',sorted(bulk.items()),
              'exceptional',special,'offsets',[(d,min(b for a,b in fixed if a==d),
                  max(b for a,b in fixed if a==d)) for d in (11,33)])
        finite.append(' '.join(map(str,[e,special[0],*itertools.chain.from_iterable(sorted(bulk.items()))])))
        finite.extend(f'{a} {b} {n}' for (a,b),n in sorted(fixed.items()))
        finite.append('end')
    return ('\n'.join(finite)+'\n').encode('ascii')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pair',type=Path,default=parents.BASE)
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    raw=generate(inputs(a.pair))
    if a.out:a.out.write_bytes(gzip.compress(raw,compresslevel=9,mtime=0))
    else:need(raw==gzip.decompress((D/'one_table.txt.gz').read_bytes()))
    print('one_table.txt bytes',len(raw),'sha256',hashlib.sha256(raw).hexdigest())
