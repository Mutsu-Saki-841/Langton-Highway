"""Disjoint black points and arithmetic segments in the two diagonals.

The geographic gap never determines either the height of a tree or the
number of operations.  The only positions used as segment endpoints and
query lines lie in a specified union of windows around the input levels.
All black segments have step four. Axes 0,1 denote X=x+y and Y=x-y.
"""
from bisect import bisect_right

def need(b,*w):
    if not b:raise ValueError(w)

class Node:
    __slots__=('k','v','lo','hi','level')
    def __init__(self,key,val):
        self.k=key;self.v=val;self.lo=self.hi=None;self.level=1
def height(x):return x.level if x else 0
def fix(x):
    x.level=1+max(height(x.lo),height(x.hi))
    return x
def left(x):
    h=x.hi;x.hi=h.lo;h.lo=fix(x)
    return fix(h)
def right(x):
    h=x.lo;x.lo=h.hi;h.hi=fix(x)
    return fix(h)
def balance(x):
    a=height(x.lo)-height(x.hi)
    if a>1:
        if height(x.lo.lo)<height(x.lo.hi):x.lo=left(x.lo)
        return right(x)
    if a<-1:
        if height(x.hi.hi)<height(x.hi.lo):x.hi=right(x.hi)
        return left(x)
    return fix(x)
def put(x,k,v):
    if x is None:return Node(k,v)
    if k<x.k:x.lo=put(x.lo,k,v)
    elif x.k<k:x.hi=put(x.hi,k,v)
    else:raise ValueError(('overlapping key',k))
    return balance(x)
def remove(x,k):
    if x is None:raise ValueError(('missing key',k))
    if k<x.k:x.lo=remove(x.lo,k)
    elif x.k<k:x.hi=remove(x.hi,k)
    else:
        if x.lo is None:return x.hi
        if x.hi is None:return x.lo
        y=x.hi
        while y.lo is not None:y=y.lo
        x.k,x.v=y.k,y.v
        x.hi=remove(x.hi,y.k)
    return balance(x)
def seek(x,k,sign):
    """First key >=k for sign=1, last <=k for sign=-1."""
    found=None
    while x is not None:
        if k<x.k:
            if sign>0:found=x
            x=x.lo
        elif k>x.k:
            if sign<0:found=x
            x=x.hi
        else:return x
    return found
def each(x):
    if x:
        yield from each(x.lo)
        yield x.k,x.v
        yield from each(x.hi)

class Windows:
    """Dense indices only on the union of input neighbourhoods."""
    def __init__(self,base,radius):
        intervals=[]
        for x in sorted(base):
            l=x-radius;r=x+radius
            if intervals and intervals[-1][1]+1>=l:intervals[-1][1]=r
            else:intervals.append([l,r])
        self.left=[];self.right=[];self.offset=[]
        size=0
        for l,r in intervals:
            self.left.append(l);self.right.append(r);self.offset.append(size-l)
            size+=r-l+1
        self.capacity=1<<(size-1).bit_length()
    def leaf(self,x):
        j=bisect_right(self.left,x)-1
        if j<0 or x>self.right[j]:raise ValueError(('outside index windows',x))
        return self.capacity+x+self.offset[j]
    def cover(self,a,b):
        u=self.leaf(a);v=self.leaf(b)+1
        while u<v:
            if u&1:yield u;u+=1
            if v&1:v-=1;yield v
            u>>=1;v>>=1

class Board:
    """Call add only for white cells and empty arithmetic segments."""
    def __init__(self,seeds,budget):
        self.roots=[[0]+[p[a] for p in seeds] for a in (0,1)]
        self.bound=min(budget+1,max(len(seeds),32))
        self.index=[Windows(r,4096*(self.bound+2)) for r in self.roots]
        self.pts=[None,None]
        self.runs=[None,None]
        self.cross=[None,None]
        self.blacks=0;self.long=0
        for u,v in seeds:self.point(u,v,True)
    def ensure(self,n):
        if n<=self.bound:return
        while n>self.bound:self.bound*=2
        self.index=[Windows(r,4096*(self.bound+2)) for r in self.roots]
        self.cross=[None,None]
        for a in (0,1):
            h=None
            for (f,res,l),r in each(self.runs[a]):
                for j in self.index[a].cover(l,r):
                    h=put(h,(j,res,f%4,f),1)
            self.cross[a]=h
    def point(self,x,y,add):
        a=(y,x%4,x);b=(x,y%4,y)
        if add:
            self.pts[0]=put(self.pts[0],a,1)
            self.pts[1]=put(self.pts[1],b,1)
            self.blacks+=1
        else:
            self.pts[0]=remove(self.pts[0],a)
            self.pts[1]=remove(self.pts[1],b)
            self.blacks-=1
    def change(self,a,f,l,r,add):
        if r<l:return
        need((l-r)%4==0,'stride',a,f,l,r)
        if l==r:
            self.point(l,f,add) if a==0 else self.point(f,l,add)
            return
        key=(f,l%4,l)
        self.runs[a]=put(self.runs[a],key,r) if add else remove(self.runs[a],key)
        self.long+=1 if add else -1
        self.blacks+=(1+(r-l)//4)*(1 if add else -1)
        h=self.cross[a]
        for j in self.index[a].cover(l,r):
            key=(j,l%4,f%4,f)
            h=put(h,key,1) if add else remove(h,key)
        self.cross[a]=h
    def read(self,p,flip=False):
        x,y=p
        q=(y,x%4,x)
        z=seek(self.pts[0],q,-1)
        if z and z.k==q:
            if flip:self.point(x,y,False)
            return 1
        for a in (0,1):
            if not self.runs[a]:continue
            u,f=p[a],p[1-a]
            z=seek(self.runs[a],(f,u%4,u),-1)
            if z and z.k[:2]==(f,u%4) and z.v>=u:
                if flip:
                    l,r=z.k[2],z.v
                    self.change(a,f,l,r,False)
                    self.change(a,f,l,u-4,True)
                    self.change(a,f,u+4,r,True)
                return 1
        if flip:self.point(x,y,True)
        return 0

    def first(self,a,f,x,sign):
        """First black coordinate in x+4*sign*N, at fixed other axis f."""
        key=(f,x%4,x)
        pt=seek(self.pts[a],key,sign)
        best=pt.k[2] if pt and pt.k[:2]==key[:2] else None
        if self.runs[a]:
            prev=seek(self.runs[a],key,-1)
            if prev and prev.k[:2]==key[:2]:
                if prev.v>=x:return x
                if sign<0 and (best is None or prev.v>best):best=prev.v
            if sign>0:
                after=seek(self.runs[a],key,1)
                if after and after.k[:2]==key[:2] and (best is None or after.k[2]<best):best=after.k[2]
        b=1-a
        if self.cross[b]:
            i=self.index[b].leaf(f)
            while i:
                q=(i,f%4,x%4,x)
                z=seek(self.cross[b],q,sign)
                if z and z.k[:3]==q[:3] and (best is None or (z.k[3]-best)*sign<0):
                    best=z.k[3]
                i>>=1
        return best
