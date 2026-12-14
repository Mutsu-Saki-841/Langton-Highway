"""Certify the union laws at 6..10, count fibres and compare all low-cost profiles."""
from __future__ import annotations
from menu import *
from collections import defaultdict,Counter
from itertools import accumulate,chain,combinations
from math import prod

PRICE=HERE.parent/'budget/data'
def xrows(path):
    with gzip.open(DATA/(path+'.csv.gz'),'rt') as t:
        for v in csv.reader(t):yield tuple(map(int,v))
def table(name):
    with (gzip.open(PRICE/name,'rt') if name.endswith('.gz') else (PRICE/name).open()) as t:
        yield from csv.DictReader(t)
def saving(name,z,write):
    path=DATA/name
    if write:path.write_text(z,encoding='utf-8',newline='\n')
    else:assert path.read_text(encoding='utf-8')==z,path
def savecsv(name,head,rows,write):
    f=io.StringIO()
    c=csv.writer(f,lineterminator='\n')
    c.writerow(head);c.writerows(rows)
    saving(name,f.getvalue(),write)

def check_prices(write):
    # Fixed-cost maxima on the extra shapes are attained at listed points
    # or at every point of an ordinary ray. Compare both budget conventions.
    p=list(xrows('extra_finalists'))
    allb=defaultdict(list)
    for x in p:allb[x[5]].append(x)
    sq={(int(z['r']),int(z['B'])):(int(z['M_exact']),int(z['M'])) for z in table('exact-comparison.csv')}
    slopes=[7,16,24,36,47]
    deficits=[586,1671,2208,3841,5463]
    start=[285,280,299,280,280]
    ceiling=[285,282,300,284,281]
    thresholds=[];new=[]
    for j,(s,a,t,u) in enumerate(zip(slopes,deficits,start,ceiling)):
        r=j+6
        gap=lambda x:s*(x[5] if x[5]>=t else u)-a-x[r]
        y=min(p,key=gap)
        assert gap(y)>0
        mx=-1;exact_changes=[];ceiling_changes=[]
        for b in range(max(t,u)+1):
            point,v=sq[r,b] if (r,b) in sq else (s*b-a,s*b-a)
            assert (r,b) in sq or b>=max(t,u)
            top=max((z[r] for z in allb[b]),default=-1)
            if b<t:
                assert all(not w[4] for w in allb[b] if w[r]>=max(point,top))
            mx=max(mx,top,point)
            new.append((r,b,point,max(point,top),v,mx))
            if top>point:exact_changes.append(b)
            if mx>v:ceiling_changes.append(b)
        assert max(exact_changes)<t-1 and max(ceiling_changes)<u-1
        thresholds.append(dict(r=r,exact=t,ceiling=u,linear_gap=gap(y),closest=[*meta(y[0]),y[1],y[2],y[5],y[r]],
            exact_changes=len(exact_changes),ceiling_changes=len(ceiling_changes),
            last_exact_change=max(exact_changes),last_ceiling_change=max(ceiling_changes)))
    savecsv('prices.csv',['r','b','exact_square','exact_union','ceiling_square','ceiling_union'],new,write)
    print('price gaps',[z['linear_gap'] for z in thresholds])
    print('strict changes',[z['exact_changes'] for z in thresholds],[z['ceiling_changes'] for z in thresholds])
    return thresholds

def inventory(write):
    h={f:(n,o) for f,n,o in xrows('extra_counts')}
    infinite=[];low=0;bins=[]
    for z in table('fibres.csv.gz'):
        b=int(z['N5'])
        n,o=h.get(b,(0,0))
        solo=int(z['singletons'])+n
        rays=int(z['ordinary_rays'])+o
        if rays:infinite.append(b)
        if b<199:low+=solo
        bins.append((b,solo,rays,int(z['positive_short']),int(z['positive_long'])))
    assert min(infinite)==199 and max(infinite)==8011
    assert max(f for f,(n,o) in h.items() if o)==5731
    assert [b for b in infinite if b>5947]==[6266,6316,6321,6622,7172,8011]
    assert min(b for b in range(199,8012) if b not in infinite)==2309
    assert sum(x[1] for x in bins)==249776830+3515
    assert sum(x[2] for x in bins)==2192508-18
    assert [(f,n) for f,(n,o) in h.items() if f>=8012]==[(8255,1)]
    # An inactive placement has the blank word and cannot change the result.
    savecsv('fibres.csv',['N5','isolated','ordinary','short','long'],bins,write)
    print('infinite',len(infinite),'low population',low)
    return infinite,low

def high(infinite):
    # On high finite fibres, the square proof already puts 17 short points
    # first. It remains to dominate every additional isolated placement.
    inf=set(infinite)
    extra=[v for v in xrows('extra_high') if v[5] not in inf]
    assert not any(v[4] for v in extra)
    small=[min((s*v[5]-t-v[r],v[5]) for v in extra)
           for r,s,t in zip(range(6,12),(7,16,24,36,47,58),(2721,7583,10524,17767,24894,32519))]
    long=min((68*v[5]-39476-v[3],v[5]) for v in extra)
    assert min((*small,long))[0]>0
    print('margins over',len(extra),'isolates',small,long)
    return dict(isolates=len(extra),gaps=[*small,long])

def low_observers():
    # An all-length maximizer necessarily maximizes E. Keep ALL such points.
    best=defaultdict(set)
    for z in table('onset-bins.csv.gz'):
        b=int(z['N5'])
        if b<199:
            assert z['group']=='E'
            best[b].add(tuple(int(z[k]) for k in ('E','mask','x','y')))
    for m,x,y,e,p,b,*v in xrows('extra_finalists'):
        if b<199:
            assert p==0
            best[b].add((e,m,x,y))
    out={}
    for b in range(199):
        e=max(best[b])[0]
        out[b]=sorted(v for v in best[b] if v[0]==e)
    return out

def measure(w):
    sys.path.insert(0,str(HERE.parents[1]/'tools'))
    from placement import trace,W
    e,ix,x,y=w
    box,m=meta(ix);wd=int(box.split('x')[0])
    s,a,dx,dy,bits,poses=trace({(x+k%wd,y+k//wd) for k in range(16) if m>>k&1})
    assert a==e
    # Left-to-right phase links deduced independently from the initial seed.
    count=[None]*20
    for r in range(5,20):
        good={(W+W)[i:i+r] for i in range(104)}
        count[r]=sum(bytes(bits[i:i+r]) not in good for i in range(e))
    ph={(W+W)[i:i+20]:i for i in range(104)}
    lens=[];run=0;prev=None
    for i in range(e):
        p=ph.get(bytes(bits[i:i+20]))
        if run and p!=(prev+1)%104:lens.append(run+19);run=0
        if p is not None:run+=1
        prev=p
    if run:lens.append(run+19)
    return count,lens

def interval(a):
    out=[]
    for r in sorted(a):
        if out and out[-1][1]==r-1:out[-1][1]=r
        else:out.append([r,r])
    return out

def constraint(losses):
    out=[]
    for d,k in sorted(losses,key=lambda w:(len(w[0]),w[1])):
        if not any(z<=d for z,_ in out):out.append((d,k))
    assert all(any(z<=d for z,_ in out) for d,_ in losses)
    return out

def low(write):
    targets={};records={}
    largest=0
    for b in range(199):
        best=[0]*20
        curves=[]
        for k,v in iter_rows(b,True,False):
            if k=='S':best[v[1]]=max(best[v[1]],v[2])
            if k!='C':continue
            assert not v[5]
            e=v[4];c=dict(zip(v[6::2],v[7::2]))
            curves.append((e,c));largest=max(largest,max(c,default=0))
        targets[b]=best,curves
    choices=low_observers()
    for b,cl in choices.items():
        for w in cl:
            v,l=measure(w)
            assert v[5]==b
            largest=max(largest,max(l,default=0));records[w]=(v,l)
    last=largest+1
    def curve(e,c):
        diff=sum(c.values())
        v=e-sum((k-19)*n for k,n in c.items())
        out=[v]
        for r in range(20,last):
            v+=diff;diff-=c.get(r,0)
            out.append(v)
        assert out[-1]==e and not diff
        return out
    env={b:v[6:]+[max(x) for x in zip(*(curve(e,c) for e,c in curves))]
         for b,(v,curves) in targets.items()}
    profiles={w:v[6:]+curve(w[0],Counter(l)) for w,(v,l) in records.items()}
    losses=[];wins=[];ids=[];low={}
    for exact in [True,False]:
        values=[0]*(last-5);option=[]
        for b in range(199):
            if exact:
                values=env[b]
                option=choices[b]
            else:
                values=list(map(max,values,env[b]))
                option=[w for w in option+choices[b] if w[0]==values[-1]]
            assert option
            pool=[];bad=[]
            for w in option:
                assert all(x<=y for x,y in zip(profiles[w],values,strict=True))
                missed={r for r,(x,y) in enumerate(zip(profiles[w],values),6) if x<y}
                if missed:bad.append((missed,(b,*w)))
                else:pool.append(w)
            if exact:losses.extend(bad)
            if pool:
                assert len(pool)==1
                if exact:wins.append(b)
                low.setdefault('exact' if exact else 'ceiling',[]).append(b)
                e,ix,x,y=pool[0];group,m=meta(ix)
                ids.append(('exact' if exact else 'ceiling',b,group,hex(m),x,y,e))
    savecsv('low.csv',['constraint','budget','group','mask','x','y','E'],ids,write)
    con=constraint(losses)
    assert [k for k in con if k[1][0] in wins]==[]
    assert constraint([(g,w) for g,w in losses if w[0] not in wins])==con
    assert any(max(g)<=10 for g,w in con)
    sets=[]
    for g,w in con:
        b,e,ix,x,y=w;group,m=meta(ix)
        sets.append([b,e,group,hex(m),x,y,interval(g)])
    print('low',low,len(records),'onset winners; common saturation',last)
    for s in sets:print('necessary',s)
    return dict(saturation=last,low_onset_winners=len(records),success=low,tests=sets)

def main(write):
    if not __debug__:raise RuntimeError('enable assertions')
    t=check_prices(write)
    infinite,n=inventory(write)
    h=high(infinite)
    k=low(write)
    out=dict(thresholds=t,infinite_fibres=len(infinite),low_placements=n,separation=h,low=k)
    saving('costs.json',json.dumps(out,indent=2)+'\n',write)
    print('PASS')
if __name__=='__main__':main('--write' in sys.argv)
