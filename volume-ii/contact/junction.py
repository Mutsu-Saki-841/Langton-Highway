"""Finite alternating-read certificates for transverse old-road crossings.
Local x is east, y north, W starts with incoming direction north.
A phase-zero copy of W advances (-2,2). Rotations are clockwise.
The only inputs are the eight small time offsets and the word W.
"""
from hashlib import sha256
from one import W,STEPS,need
from check import trace

def rot(p,h):
    x,y=p
    return ((x,y),(y,-x),(-x,-y),(-y,x))[h%4]
def plus(p,q):return p[0]+q[0],p[1]+q[1]
def sub(p,q):return p[0]-q[0],p[1]-q[1]
def times(k,p):return p[0]*k,p[1]*k
def norm(p):return abs(p[0])+abs(p[1])
def advance(p,h,c):
    h=(h+1-2*c)%4
    return plus(p,STEPS[h]),h
def phase(p):return p[0]%2,(p[1]-p[0])%4

D=(-2,2)
# A word starting 32 cycles before the reference crossing and ending on W.
B=32
PAD=160
offset={(1,0,1):26680,(1,0,3):2928,(1,1,1):2806,(1,1,3):42623,
        (-1,0,1):8726,(-1,0,3):1870,(-1,1,1):8626,(-1,1,3):18936}
I={z for z,v in trace(5*W)[1].items() if v[0][1]=='1'}
def anchors(h,t,j,depth=PAD):
    return plus((t,t+j),rot(times(-depth,D),h)),times(-depth,D)
def seeds(p,h):
    return {plus(p,rot(z,h)) for z in I}
def read_steps(p,h,n,grid):
    data=[];sites=set()
    for _ in range(n):
        sites.add(p)
        bit=int(p in grid);data.append(str(bit))
        grid.symmetric_difference_update((p,))
        p,h=advance(p,h,bit)
    return p,h,''.join(data),sites

def joined(seq):
    # Check the old and new local paths as one ordered list of visits,
    # without preloading a board or relying on the search.
    first=set();last={}
    for p,h,word in seq:
        for c in word:
            if p in last:need(c!=last[p],p,'not alternating')
            elif c=='1':first.add(p)
            last[p]=c
            p,h=advance(p,h,int(c))
    return first

def crossing(h,t,j,report=False):
    need(h in (1,-1) and t in (0,1) and j in (1,3))
    old,new=anchors(h,t,j)
    board=seeds(old,h)|seeds(new,0)
    need(len(board)==26)
    oldend,od,oldword,oldset=read_steps(old,h%4,2*PAD*104,board)
    need(oldword==W*(2*PAD) and od==h%4 and oldend==plus((t,t+j),rot(times(PAD,D),h)))
    p,d,prefix,leading=read_steps(new,0,(PAD-B)*104,board)
    need(prefix==W*(PAD-B) and d==0 and p==times(-B,D))
    q,a,word,sites=read_steps(p,d,B*104+offset[h,t,j],board)
    end,dir,tail,tailset=read_steps(q,a,PAD*104,board)
    need(tail==W*PAD and dir==a and end==plus(q,rot(times(PAD,D),a)))
    need(joined([(old,h,oldword),(new,0,prefix+word+tail)])==seeds(old,h)|seeds(new,0))
    need(not leading&oldset)
    first=next(i for i,c in enumerate(word) if c!=W[i%104])
    need(first>B*104-500)
    # All interactions outside verified pure W tails are in a finite square.
    limit=max(map(norm,sites|{q}));need(limit<=248)
    # Any not-yet-represented cycle starts at >= 4*PAD - |anchor|_1.
    need(4*PAD-max(norm(q),norm((t,t+j)))-10>248)
    # Parallel rays must stay far apart, even where the complete words
    # run to infinity. Nonparallel W strips meet only in the central box.
    def band(o,d):
        return {plus(o,rot(z,d)) for z in trace(W)[1]}
    def transverse(o,d):return {sum(rot(z,-d)) for z in band(o,d)}
    def axis(o,d):return {rot(z,-d)[1]-rot(z,-d)[0] for z in band(o,d)}
    need(min(axis((0,0),0))==0 and max(axis((0,0),0))==10)
    for o,d0 in (((t,t+j),h),((0,0),0)):
        if (a-d0)%2==0:
            if a==d0==0:
                need(min(axis(q,0))>10-4*B)
            else:
                u={sum(rot(z,-a)) for z in band(o,d0)}
                need(u.isdisjoint(transverse(q,a)))
        else:
            need(max(map(abs,transverse(o,d0)|transverse(q,a)))<248)
    need((a==0)==((t,j)!=(1,3)))
    need(a==(1 if h==1 else 2) if (t,j)==(1,3) else a==0)
    if report:
        print(h,t,j,first-B*104,len(word),*q,a,limit,*phase(q),sha256(word.encode('ascii')).hexdigest())
    return word,q,a

def center(p,a,q,h):
    # p and q are phase-0 reference points on the incoming and old roads.
    # q+m*R_h D - (p+n*R_a D) is the rotated canonical representative.
    r=(h-a)%4;need(r in (1,3));r=1 if r==1 else -1
    u,v=rot(sub(q,p),-a)
    t,j=phase((u,v));need(j in (1,3))
    n=(v-u-j)//4
    m=(t-u-2*n)//(2*r)
    diff=sub(plus(q,rot(times(m,D),h)),plus(p,rot(times(n,D),a)))
    need(rot(diff,-a)==(t,t+j))
    return n,m,(r,t,j)

if __name__=='__main__':
    for t,j in ((0,1),(0,3),(1,1),(1,3)):
        for a in range(4):
            for r in (1,-1):
                for n,m in ((0,0),(-32,98),(177,-211)):
                    p=rot(times(-n,D),a)
                    q=rot(sub((t,t+j),rot(times(m,D),r)),a)
                    need(center(p,a,q,a+r)==(n,m,(r,t,j)))
    for z in offset:crossing(*z,report=True)
    print('OK')
