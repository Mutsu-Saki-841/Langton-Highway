"""Reconcile all 12 runs with the archived masks and store independent witnesses."""
from __future__ import annotations
from menu import *
from collections import defaultdict,Counter
from itertools import chain

def gzip_bytes(file,vals):
    with file.open('wb') as raw:
        with gzip.GzipFile(filename='',mode='wb',mtime=0,fileobj=raw,compresslevel=8) as out:
            for row in vals:out.write((','.join(map(str,row))+'\n').encode('ascii'))

def masks():
    with gzip.open(HERE.parents[1]/'data/shapes.csv.gz','rt') as inp:
        return {(z['group'],int(z['mask'],16)):z for z in csv.DictReader(inp) if z['group']!='4x4'}

def pair_test():
    sys.path.insert(0,str(HERE.parents[1]/'tools'))
    import placement
    tests=0
    for s in BOXES:
        w,h=map(int,s.split('x'))
        for x in range(-7,8):
            for y in range(-7,8):
                for i in range(w):
                    for j in range(h):
                        tests+=1
                        assert placement.active({(x+i,y),(x,y+j)})
    assert not placement.active({(-8,-7)})
    return tests

def main(path):
    assert __debug__
    groupmasks=masks()
    assert len(groupmasks)==9910
    total=[0]*6
    cost=defaultdict(Counter)
    moving=defaultdict(Counter)
    unit={}
    seen=set()
    kept=set()
    ties=defaultdict(set)
    minima={}
    caps=Counter()
    for i,g in enumerate(BOXES[1:],1):
        groups=defaultdict(list)
        for mode in 'nr':
            f=path/(mode+g+'.csv')
            hist={}
            large=Counter()
            top={}
            dmax={}
            stats=[0,0,0,0,0]
            done=False
            for line in f.open('rb'):
                assert not done
                k=line[:1]
                if k==b'C':continue
                if k==b'S':
                    if line.split(b',',3)[2] not in (b'6',b'7',b'8',b'9',b'10'):continue
                    b,r,y,*_=map(int,line[2:].split(b','))
                    dmax[b,r]=max(y,dmax.get((b,r),-1))
                    continue
                v=tuple(map(int,line[2:].split(b',')))
                if k==b'M':
                    m,n,p,o,t,e,x,y,z,a,b=v
                    assert (g,m) in groupmasks
                    assert not (mode=='n' and (p or o)) and not(mode=='r' and n)
                    groups[m].append(v)
                    for j,u in enumerate((1,n,p,o,t)):stats[j]+=u
                elif k==b'H':
                    b,n,o=v
                    assert b not in hist and (b>=199 or not o)
                    hist[b]=(n,o)
                    cost[b].update({0:n,1:o})
                elif k in (b'X',b'V'):
                    m,x,y,e,p,b,*scores=v
                    assert (g,m) in groupmasks and 0<=p<=5 and len(scores)==14
                    assert [b,*scores,e]==sorted([b,*scores,e])
                    w=(m+65536*i,*v[1:])
                    if k==b'X':
                        for j,y in enumerate(scores[:5],6):top[b,j]=max(y,top.get((b,j),-1))
                        ties[b].add(w)
                    else:
                        assert b>=2309 and w[:3] not in seen
                        seen.add(w[:3])
                        large[b,int(p>0)]+=1
                        kept.add(w)
                elif k==b'L':
                    p,m,n=v
                    assert 1<=p<=5 and m>=671 and n>0
                    moving[p][m]+=n
                else:
                    assert k==b'T'
                    assert stats==list(v[:5])
                    assert sum(w[0] for w in hist.values())==v[1]+v[2]
                    assert sum(w[1] for w in hist.values())==v[3]
                    for j,u in enumerate(v):total[j]+=u
                    unit[mode+g]=v
                    done=True
            assert done and top==dmax
            for b,(n,o) in hist.items():
                if b>=2309:assert (large[b,0],large[b,1])==(n,o)
        for m,duo in groups.items():
            z=groupmasks.pop((g,m))
            assert len(duo)==2
            u,v=duo
            assert [u[1],v[2],v[3],u[4]+v[4]]==[int(z[k]) for k in ('direct','extra','rays','steps')]
            for j,names in ((5,('max_base_E','Ex','Ey')),(8,('max_base_D','Dx','Dy'))):
                expected=tuple(int(z[k]) for k in names)
                # The archive takes the larger tuple of the two per-unit
                # representatives on a cross-unit tie (tools/report.py).
                best=max(w[j:j+3] for w in duo)
                assert expected==best,(g,m,expected,best)
        print('PASS',g,len(groups),'masks, positions and aligned lengths checked',flush=True)
    assert not groupmasks
    assert total[:5]==[19820,39576069,576,359548,4056474277912-3404660693189]
    assert sum(v.total() for v in moving.values())==359548
    selected=[]
    for b in sorted(ties):
        q=ties[b]
        best=tuple(max(w[j] for w in q) for j in (3,6,7,8,9,10))
        for w in sorted(q):
            if any(w[j]==mx for j,mx in zip((3,6,7,8,9,10),best)):
                selected.append(w)
    assert len({x[:3] for x in selected})==len(selected)
    gzip_bytes(DATA/'extra_finalists.csv.gz',selected)
    gzip_bytes(DATA/'extra_high.csv.gz',sorted(kept))
    gzip_bytes(DATA/'extra_counts.csv.gz',((f,z[0],z[1]) for f,z in sorted(cost.items())))
    record=dict(units=unit,sums=total,mask_count=9910,retained_finalists=len(selected),
        high_from=2309,high_count=len(kept),inactive_checks=pair_test(),
        ordin_by_p={k:v.total() for k,v in sorted(moving.items())},
        shortest_growing={k:min(v) for k,v in sorted(moving.items())})
    print(json.dumps(record,indent=2))
    (DATA/'audit.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main(Path(sys.argv[1]))
