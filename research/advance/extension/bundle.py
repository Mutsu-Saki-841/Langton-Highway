"""Pack the compressed values of the retained records, organized by exact cost."""
from __future__ import annotations
import csv,gzip,itertools,sys,zipfile,json,hashlib
from pathlib import Path
from menu import HERE,DATA,BOXES,Curve,meta

def pack(p,name):
    DATA.mkdir(parents=True,exist_ok=True)
    path=DATA/(name+'_exact.zip')
    total=[0,0,0]
    h={}
    x=y=0
    with (p/(name+'_exact.raw')).open('rb') as src,zipfile.ZipFile(path,'w') as out:
        for key,g in itertools.groupby(src,lambda a: int(a.split(b',',2)[1]) if a[0]!=ord('T') else -1):
            if key<0:
                assert next(g).startswith(b'T,') and not list(g)
                break
            line=next(g)
            assert line.startswith(b'H,') and key not in h and 0<=key<=8630
            v=tuple(map(int,line.split(b',')[2:]))
            assert len(v)==3
            for j,n in enumerate(v):total[j]+=n
            h[key]=v
            block=bytearray(line)
            lengths=set()
            nc=0
            for row in g:
                assert row[0:1] in {b'C',b'S'}
                if row[0:1]==b'S':
                    f,r,score,m,i,j=map(int,row[2:].split(b','))
                    assert f==key and 5<=r<=19 and score>=f and (r!=5 or score==f)
                    lengths.add(r);x+=1
                else:
                    f,m,i,j,a,u,*w=map(int,row[2:].split(b','))
                    assert f==key and 0<=u<=6 and len(w)>=u and (len(w)-u)%2==0
                    assert u==0 or (w[0]>=672 and i<0 and j<0)
                    assert all(k>=20 for k in w[u::2]) and all(k>=1 for k in w[u+1::2])
                    nc+=1;y+=1
                assert (m<65536)==(name=='square') and meta(m)[1]>0
                block+=row
            assert (nc and lengths==set(range(5,20))) or sum(v[:2])==0
            zi=zipfile.ZipInfo(str(key)+'.csv',date_time=(2026,12,14,0,0,0))
            zi.compress_type=zipfile.ZIP_DEFLATED
            out.writestr(zi,block,compresslevel=7)
    if name=='square':
        assert total==[210200761+2939,1832942,27]
        with gzip.open(HERE.parent/'budget/data/counts.csv.gz','rt') as inp:
            tab=csv.reader(inp);next(tab)
            assert h=={int(f):tuple(map(int,v)) for f,*v in tab if any(map(int,v))}
    else:
        assert total==[249776830-210200761+3515-2939,2192508-1832960,0]
        with (p/'extra_ceiling.raw').open('rb') as inp,(DATA/'extra_ceiling.csv.gz').open('wb') as f:
            with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='',compresslevel=7) as out:
                for row in inp:
                    if row.startswith((b'S,',b'C,')):out.write(row)
    print('PASS',name,total,len(h),'costs,',x,'short and',y,'curves',flush=True)
    return h

if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    p=Path(sys.argv[1])
    for name in sys.argv[2:] or ('square','extra'):pack(p,name)

