"""Evaluate one placement, including very large integer translations.

Python 3.10+, no third-party dependencies or archived census data.
Example: python tools/placement.py 1176 -42 -15 --length 25
The mask is hexadecimal. The row stride is four unless --width is supplied.
"""
import argparse
from functools import cache
import json
from witness import GOOD, P, W, V, MOTIF, require
import wordruns

def step(x,y,d,b):
    d=(d+1-2*b)%4
    a,c=V[d]
    return x+a,y+c,d

def trace(seed):
    """Finite support, earliest certified standard tile and its exact onset."""
    ink=set(seed)
    pose=[]
    bits=bytearray()
    x=y=d=0
    suffix=int(''.join(map(str,W[-16:])),2)
    reg=0
    for _ in range(600000):
        pose.append((x,y,d))
        bit=int((x,y) in ink)
        ink.symmetric_difference_update({(x,y)})
        bits.append(bit)
        reg=((reg<<1)|bit)&65535
        x,y,d=step(x,y,d,bit)
        if reg!=suffix or not bits.endswith(W):
            continue
        s=len(bits)-P
        # If a preceding contiguous W was rejected, this block cannot
        # initiate W forever either. Otherwise that preceding W was
        # permanent, and the translated fields must have agreed at every
        # future site by comparing its first read in the two walks.
        if s>=P and bits[s-P:s]==W:
            continue
        a,b,facing=pose[s]
        dx,dy=x-a,y-b
        require(d==facing and abs(dx)==abs(dy)==2,'target displacement')
        old=ink.copy()
        starts=set()
        for u,v,_ in pose[s:]:
            starts.add((u,v))
            old.symmetric_difference_update({(u,v)})
        # Test the finite symmetric difference, using forward-ray membership.
        changed=old ^ {(u-dx,v-dy) for u,v in ink}
        rays={}
        for u,v in starts:
            key=(u*dy-v*dx,u%2)
            rays[key]=min(u*dx,rays.get(key,u*dx))
        if any((u*dy-v*dx,u%2) in rays and u*dx>=rays[u*dy-v*dx,u%2]
               for u,v in changed):
            continue
        e=s
        while e>0 and bits[e-1]==bits[e-1+P]: e-=1
        pose.append((x,y,d))
        return s,e,dx,dy,bits,pose
    raise ValueError('replay guard reached, no conclusion')

@cache
def blank():
    s,e,dx,dy,w,p=trace(set())
    require((s,e,dx,dy)==(9977,9977,-2,-2),'blank')
    return set((x,y) for x,y,_ in p[:s]),set((x,y) for x,y,_ in p[s:-1])

def active(seed):
    start,tile=blank()
    return bool(seed&start) or any(x-y==a-b and x<=a and (x-a)%2==0
                                  for x,y in seed for a,b in tile)

def find_cut(root,height,k):
    s,e,dx,dy,bits,pos=root
    q=4*k
    lo,hi=map(lambda f:f(-x-y for x,y,d in pos[s:-1]),(min,max))
    dh=-dx-dy
    # Extend until all remaining blocks are on a fixed side of every cut,
    # or until the orbit translates parallel to the cuts.
    while (dh>0 and lo+dh<height) or (dh<0 and hi+dh>=1):
        bits.extend(W)
        pos.extend([(x+dx,y+dy,d) for x,y,d in pos[-P:]])
        lo+=dh;hi+=dh
    logs=[[] for _ in range(height+1)]
    for t,((x,y,d),(a,b,f)) in enumerate(zip(pos,pos[1:])):
        h=max(-x-y,-a-b)
        if 1<=h<=height:
            tag=-1 if t+1<e else (t+1-s)%P
            logs[h].append(((a-b,f,tag,bytes(bits[max(0,t-8):t+1])),t+1))
    u,v,_=pos[e-1]
    for c in range(1,height-q+1):
        if c<=-u-v<c+q or not (hi+dh<c or lo+dh>=c+q):
            continue
        a,b=logs[c],logs[c+q]
        if not a or len(a)!=len(b) or any(x[0]!=y[0] for x,y in zip(a,b)):
            continue
        delay=sum(c<=-x-y<c+q for x,y,d in pos[:e])
        return c,delay,[(x[1],y[1]) for x,y in zip(a,b)]
    return None

def expand(word,links,n):
    """Join logged excursions for exactly n extra copies. Each entry in
    links is the pair of arrival times of one matched crossing."""
    if not n:
        return word
    jumps={}
    for j,(lo,hi) in enumerate(links):
        if j%2: jumps[lo]=(-1,hi)
        else: jumps[hi]=(1,lo)
    t=i=0
    spans={}
    stops=sorted(jumps)+[len(word)]
    out=[]
    # A crossing of an internal interface resumes at its matched arrival
    # time, one strip over. An exterior crossing uses the original successor.
    for _ in range((n+1)*len(links)+2):
        if t==len(word):break
        if t not in spans:
            u=next(v for v in stops if v>t)
            spans[t]=word[t:u],u
        chunk,t=spans[t]
        out.append(chunk)
        if t in jumps:
            d,target=jumps[t]
            if 0<=i+d<=n:
                t=target;i+=d
    require(t==len(word),'strip expansion')
    return b''.join(out)

def defects(bits,limit,r):
    if r<=4:return 0
    if r==5:
        return sum(bits[i:i+5]==MOTIF for i in range(limit))
    tile=W*((r+2*P-1)//P)
    dictionary=GOOD if r==10 else {tile[i:i+r] for i in range(P)}
    return sum(bits[i:i+r] not in dictionary for i in range(limit))

def answer(root,rs,n=0,cut=None):
    s,e,dx,dy,bits,pos=root
    c,delay,links=cut or (None,0,[])
    onset=e+n*delay
    requested=[r for r in rs if r<wordruns.WIDTH]
    words={0:bytes(bits)+W*((max(requested,default=1)+P-1)//P)}
    hist=None
    def cost(t,r):
        if t not in words:words[t]=expand(words[0],links,t)
        u=e+delay*t
        word=words[t]
        require((not u or word[u-1]!=word[u+P-1]) and word[u:u+P]==word[u+P:u+2*P],
                'alignment after splicing')
        return defects(word,u,r)
    result={'E':onset,'drift':[dx,dy]}
    width=4*cut_stride(links,pos) if cut else 4
    for r in sorted(rs):
        if r>=onset+P:
            result['N'+str(r)]=onset
            continue
        if r>=wordruns.WIDTH:
            if hist is None:
                hist=wordruns.histogram(words[0],links,n,onset)
            result['N'+str(r)]=wordruns.count(onset,hist,r)
            continue
        # Equation (2) needs at most two boundary zones of this many strips.
        # The matched history gives the same claim immediately up to ten.
        edge=(r-1+width-1)//width
        j=min(n,0 if r<=10 else 2*edge-1)
        z=cost(j,r)
        if n>j:z+=(n-j)*(cost(j+1,r)-z)
        result['N'+str(r)]=z
    if cut:
        result.update(cuts=[c,c+width],crossings=len(links),
                      inserted=n,step_gain=delay)
    return result

def cut_stride(links,pos):
    a,b=links[0]
    h=lambda j:-pos[j][0]-pos[j][1]
    return (h(b)-h(a))//4

def supported(s):
    w,h=[max(z)+1 for z in zip(*s)]
    if w*h<=12 or max(w,h)<=4:return True
    reach={next(iter(s))}
    for _ in range(len(s)-1):
        reach|={(x+a,y+b) for x,y in reach for a,b in V}&s
    return len(s)<=7 and reach==s

def query(m,x,y,width=4,lengths=()):
    rs={5,10,*lengths}
    require(all(r>0 for r in rs),'length must be positive')
    require(0<=m<65536 and 1<=width<=16,'mask or width outside the census')
    shape={(i%width,i//width) for i in range(16) if m>>i&1}
    if not shape:
        return dict(active=False,**answer(trace(set()),rs))
    require(min(a for a,b in shape)==min(b for a,b in shape)==0,'normalize the mask to the lower left')
    require(supported(shape),'outside the enumerated domain')
    def seed(u,v):return {(a+u,b+v) for a,b in shape}
    if not active(seed(x,y)):
        return dict(active=False,**answer(trace(set()),rs))
    height=-x-y-max(a+b for a,b in shape)
    k=10 if shape=={(3,0),(0,1),(1,1),(1,2),(2,3)} and x-y==-29 and x%2==0 else 1
    n=max(0,(height-256)//(4*k))
    while n>=0:
        bx,by=x+2*k*n,y+2*k*n
        root=trace(seed(bx,by))
        cut=find_cut(root,height-4*k*n,k) if n else None
        if cut or n==0:
            return dict(active=True,verified_anchor=[bx,by],**answer(root,rs,n,cut))
        if height-4*k*n>=1200:
            raise ValueError('cut guard reached, no conclusion')
        n-=1

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mask',type=lambda s:int(s,16))
    p.add_argument('x',type=int);p.add_argument('y',type=int)
    p.add_argument('--width',type=int,default=4)
    p.add_argument('--length',type=int,nargs='+',default=[])
    a=p.parse_args()
    print(json.dumps(query(a.mask,a.x,a.y,a.width,a.length),indent=2))
