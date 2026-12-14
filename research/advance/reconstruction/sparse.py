"""Physical words of exact entry time and mass with no bad six-letter window.

Each arm has N slots for W or J, and ends with C. All coordinates exported
are ordinary x,y with the initial ant at the origin facing north.
"""
from collections import Counter
from dataclasses import dataclass
from functools import cache
from pathlib import Path
import argparse
from bridges import W,step,simulate,path,need

C='101100001101101011000011010000101100111100110000110010110011110011000011001011011010110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
J='1011000011011000011000011010000101111000010010000111101000010000111101000010110011110011010000111101000010000111101000010110010010110110'


def uv(p):
    x,y=p[:2]
    return y-x,-x-y

def xy(u,v):
    need((u+v)%2==0)
    return -(u+v)//2,(u-v)//2

def frame(i,p):
    u,v=p
    for _ in range(i%4):u,v=-v,u
    return u,v

def add(o,p):return o[0]+p[0],o[1]+p[1]

@cache
def offsets(word):
    pre='' if word==W else W*4
    track,first,_=simulate(pre+word+W*4)
    seen=set(t[:2]for t in track[:len(pre)])
    return tuple(sorted((uv(p)[0]-len(pre)//26,uv(p)[1])for p in first-seen))

@cache
def good(r):
    return {(W*2)[i:i+r]for i in range(104)}

def matches(w):
    return [i for i in range(len(w)-44)if w[i:i+45]in good(45)]

@cache
def bad(w,r):
    z=W+w+W
    return sum(z[i:i+r]not in good(r)for i in range(len(z)+1-r))

def hull(points):
    """Vertices of the convex hull in positive order."""
    def side(a):
        v=[]
        for t in a:
            while len(v)>=2:
                x,y=v[-2];u,w=v[-1]
                if (u-x)*(t[1]-y)>(w-y)*(t[0]-x):break
                v.pop()
            v.append(t)
        return v[:-1]
    a=sorted(points)
    return tuple(side(a)+side(reversed(a)))


@dataclass(frozen=True)
class Spiral:
    lengths:tuple
    marks:tuple

    def __post_init__(self):
        need(len(self.marks)==len(self.lengths) and len(self.lengths)>0)
        need(min(self.lengths)>=20)
        need(all(y>=x+32 for x,y in zip(self.lengths,self.lengths[1:])))
        for n,row in zip(self.lengths,self.marks):
            need(not row or (row[0]>=8 and row[-1]+9<=n))
            need(all(y-x>=9 for x,y in zip(row,row[1:])))

    @property
    def m(self):return 13+31*len(self.lengths)+sum(map(len,self.marks))

    @property
    def e(self):
        return 104*sum(self.lengths)+171*len(self.lengths)+32*sum(map(len,self.marks))-88

    def sites(self):
        pts=set(offsets(W));o=(0,0)
        for i,(n,row)in enumerate(zip(self.lengths,self.marks)):
            for marks,w in [(row,J),((n,),C)]:
                for index in marks:
                    for u,v in offsets(w):
                        p=add(o,frame(i,(4*index+u,v)))
                        need(p not in pts)
                        pts.add(p)
            o=add(o,frame(i,(4*n+11,5)))
        need(len(pts)==self.m)
        return {xy(*v)for v in pts}

    def trace(self):
        w=[]
        for n,row in zip(self.lengths,self.marks):
            start=0
            for j in row:
                w.extend([W*(j-start),J])
                start=j+1
            w.extend([W*(n-start),C])
        return ''.join(w)

    def segments(self):
        """Lengths of finite maximal standard matches of at least 45."""
        left=0
        for n,row in zip(self.lengths,self.marks):
            start=0
            for j in row:
                yield left+104*(j-start)+89
                left=11
                start=j+1
            yield left+104*(n-start)+14
            left=88

    def count(self,r):
        need(r>=1)
        if r<=44:
            return len(self.lengths)*bad(C,r)+sum(map(len,self.marks))*bad(J,r)
        return self.e-sum(max(0,s+1-r)for s in self.segments())

    def save(self,dest):
        pts=self.sites()
        dest.write_text(''.join('%d %d\n'%p for p in sorted(pts)),encoding='ascii',newline='\n')


def slot_count(e,m,a):
    need(a>=1 and m>=13+31*a)
    t=m-13-31*a
    x=e-171*a+88-32*t
    need(x%104==0)
    return x//104,t

def lengths(e,m,a):
    n,t=slot_count(e,m,a)
    w,r=divmod(n-16*a*(a-1),a)
    need(w>=20)
    return tuple(w+32*i+int(i>=a-r)for i in range(a)),t

def arms(e,m):
    """Feasible arm counts for this explicit spacing rule."""
    u=(pow(11,-1,104)*(e-32*m-16))%104
    if u==0:u=104
    for a in range(u,1+(m-13)//31,104):
        n,t=slot_count(e,m,a)
        if n<20*a+16*a*(a-1):break
        if sum((n0-8)//9 for n0 in lengths(e,m,a)[0])>=t:yield a

def spread(v,t):
    capacity=[(i-8)//9 for i in v]
    total=sum(capacity);need(total>=t)
    y=prev=0;out=[]
    for n,r in zip(v,capacity):
        y+=r
        a=y*t//total
        q=a-prev
        out.append(tuple(8+(j+1)*(n-8-9*q)//(q+1)+9*j for j in range(q)))
        prev=a
    need(prev==t)
    return tuple(out)

def sample(e,m,a=None):
    if a is None:
        a=max(arms(e,m),default=None)
        need(a is not None,'parameters too small or dense for this sufficient spacing rule')
    v,t=lengths(e,m,a)
    z=Spiral(v,spread(v,t))
    need((z.e,z.m)==(e,m))
    return z

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('e',type=int)
    p.add_argument('m',type=int)
    p.add_argument('--arms',type=int)
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    z=sample(a.e,a.m,a.arms)
    print('E M phase',z.e,z.m,16,'arms',len(z.lengths),'changes',sum(map(len,z.marks)))
    print('N6 N7 N9 N45',*(z.count(r)for r in (6,7,9,45)))
    if a.save:z.save(a.save)


