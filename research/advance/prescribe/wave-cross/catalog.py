"""Packing and consistency checks for the two forms of the archived wave bank."""
from collections import Counter
import gzip
from hashlib import sha256

from wave_query import HERE, ROOTS, MATCHES, CAPS, expand, require
from wave_api import rates

HOLES=HERE/'holes.txt.gz'
ORIGINAL_HOLES=HERE/'original-holes.txt.gz'
N=42376
LOW=119166


def ascii_lines(rows):
    return ''.join(' '.join(map(str,v))+'\n' for v in rows).encode('ascii')


def integers(blob):
    return (tuple(map(int,t.split())) for t in blob.splitlines())


def archive(path,raw,write=False):
    if write:
        path.write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
    require(gzip.decompress(path.read_bytes())==raw,f'mismatch in {path.name}')
    print(path.name,'uncompressed SHA256',sha256(raw).hexdigest(),flush=True)


def physical(source,base,scores,base_scores,write=False):
    """Verify that every original row is the indicated expansion of its new root."""
    source,base,scores,base_scores=(b'\n'.join(d.splitlines())+b'\n'
                                    for d in (source,base,scores,base_scores))
    increments=rates()[5:]
    meta=[]
    hist=Counter()
    total0=total1=0
    for i,(v,w,vp,wp) in enumerate(zip(*(integers(d) for d in
                                        (source,base,scores,base_scores)),strict=True)):
        step=sum(w[12::3])
        q,h=divmod(v[6]-w[6],step)
        require(not h and q>=0,('contraction',i))
        restored=expand(w,q)
        require(restored[:8]+(v[8],)+restored[9:]==v,('round trip',i))
        require(vp[0]==wp[0]==i and vp[1]==v[6] and wp[1]==w[6],('number',i))
        require(vp[2]==wp[2] and vp[3]==max(map(abs,v[:6]))
                and wp[3]==max(map(abs,w[:6])),('pose or radius',i))
        require((wp[4]+12*q,wp[5]-12*q,wp[6])==vp[4:7],('radius terms',i))
        require(vp[48:]==wp[48:] and len(wp)==49+wp[48],('long matches',i))
        require(tuple(t+q*u for t,u in zip(wp[7:48],increments,strict=True))==vp[7:48],
                ('price relation',i))
        fixed=[l for l in wp[49:] if l>=201]
        meta.append((wp[2],v[8],q,len(fixed),*fixed))
        hist[q]+=1
        total0+=v[6]
        total1+=w[6]
    require(len(meta)==N,'record count')
    print('Physical input / output SHA256 with LF',sha256(source).hexdigest(),
          sha256(scores).hexdigest())
    print('Contracted full output SHA256 with LF',sha256(base_scores).hexdigest())
    print('Entries before and after contraction',total0,total1)
    print('Contraction histogram',sorted(hist.items()))
    archive(ROOTS,base,write)
    archive(MATCHES,ascii_lines(meta),write)


def numerical(old,new,write=False):
    """Pack only the nonconstant part of either exact threshold sequence."""
    def normalize(data):
        caps,holes=data
        require(min(caps)==201 and len(caps)==max(caps)-200,'threshold labels')
        last=max(caps)
        t=caps[last]
        stop=max(r for r,h in caps.items() if h!=t)+1
        require(not t[1:] and all(n>=LOW for r,n in holes),'terminal class')
        require(len(holes)==len(set(holes)),'repeated gap')
        require(all(n<caps[r][0] and n%1780 not in caps[r][1:] for r,n in holes),
                'gap classification')
        print('Terminal threshold',t[0],'from',stop,'computed to',last)
        for a,b in ((201,1412),(1413,last)):
            gaps=[(r,n) for r,n in holes if a<=r<=b]
            top=max(caps[r][0] for r in range(a,b+1))
            first=next(r for r in range(a,b+1) if caps[r][0]==top)
            print('Range',a,b,'absent classes',sum(len(caps[r])-1 for r in range(a,b+1)),
                  'maximum present-class threshold',top,'first attained at',first,
                  'remaining pairs',len(gaps),'distinct prices',len({n for r,n in gaps}))
        return stop
    a=normalize(old)
    b=normalize(new)
    require((a,b)==(32254,27886),'stabilization')
    rows=[]
    for r in range(201,max(a,b)+1):
        h0=old[0][r]
        h1=new[0][r]
        require(h0[1:]==h1[1:] and h1[0]<=h0[0],('threshold comparison',r))
        rows.append((r,h1[0],*h0))
    require(set(new[1])<=set(old[1]),'old witness lost')
    archive(CAPS,ascii_lines(rows),write)
    archive(HOLES,ascii_lines(sorted(new[1])),write)
    archive(ORIGINAL_HOLES,ascii_lines(sorted(old[1])),write)
