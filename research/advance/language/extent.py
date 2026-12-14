"""Bounds on the degree of the counting numerator. See LANGUAGE.md.
All geometry is in integer coordinates, and both end positions are included.
"""
from ten import Graph, T,W,A,B,require, walk, run, rotor, step, offset, factors
from functools import lru_cache
from itertools import chain

@lru_cache(maxsize=50000)
def span(v):
    a=[(0,0)]+[(x+y,x-y)for _,x,y,c in run(v)]
    x,y,_=walk(v)
    a.append((x+y,x-y))
    return max(max(t)-min(t) for t in zip(*a))

def stats(v):
    n=s=d=0
    for w in v:
        n+=1
        s=max(s,len(w))
        d=max(d,span(w))
    return n,s,d


def left(g,z):
    yield z
    for t in g.rev[z]:
        if t not in g.src:
            for w in left(g,t):yield w+z[-1]

def right(g,z):
    yield ''
    for t in g.out[z]:
        if t not in g.src:
            for w in right(g,t):yield t[-1]+w

def acyclic(g):
    @lru_cache(None)
    def longest(z):
        return max([0]+[1+longest(t) for t in g.out[z] if t not in g.src])
    return 149+max(longest(z) for z in g.out if z not in g.src)

def after(g,v,u=''):
    for w in right(g,v):
        yield u+w
    for t in g.out[v]:
        if t in g.H and g.phase[t]!=0:
            yield from after(g,t,u+t[-1])
def past(g,z):
    idx=g.src[z]
    for t in g.cc[idx]:
        a=g.arc(t,z)
        for s in left(g,t):
            yield s+a

def towards_exit(seq):
    # Reset the position after each full lap but retain its visited cells.
    x=y=h=0
    cells=[(0,0)]
    deltas=[]
    for u,lap in seq:
        a,b=x,y
        for c in u:
            h=(h+1-2*int(c))%4
            dx,dy=((0,1),(1,0),(0,-1),(-1,0))[h]
            x+=dx;y+=dy
            cells.append((x,y))
        if lap:
            deltas.append((x-a,y-b))
            x,y=a,b
    def project(x,y):
        return (x+y,x-y,-x-y,y-x)[h]
    vs=[project(a-x,b-y)for a,b in cells]
    require([project(a,b)for a,b in deltas]==([2,4] if len(deltas)==2 else [4]))
    return min(vs),max(vs)

def controlled_pre(g,d,both):
    if not both:
        for s in past(g,d):
            yield s,towards_exit([(s,0),(rotor(d,W),1)])
    else:
        for i,j,z,r,w in g.links:
            if j!=1:
                continue
            for s in past(g,z):
                b=w+g.arc(r,d)
                yield s+b,towards_exit([(s,0),(rotor(z,T),1),(b,0),(rotor(d,W),1)])


def main():
    require(__debug__)
    g=Graph()
    g.checks()
    require(acyclic(g)==355)
    print('without cyclic component',355)
    sizes=[]
    for i,c in enumerate(g.cc):
        a=stats(s for z in c for s in left(g,z))
        b=stats(s for z in c for s in right(g,z))
        print(i,'initial',a,'final',b)
        sizes.append((a[1:],b[1:]))
    require(sizes==[((195,20),(177,24)),((316,28),(128,17)),((331,38),(41,9))])
    require(stats(w for i,j,z,t,w in g.links if j==1)==(2,138,13))
    for v,limit in ((T,6),(W,13)):
        require(max(map(span,factors(v,len(v))))==limit)
    a=stats(s+g.to_zero(z) for z in g.H for s in left(g,z))
    b=stats(u for z in g.H for u in after(g,z))
    print('to first H-zero',a,'H suffix after last return',b)
    require(a[1:]==(415,40) and b[1:]==(141,18))
    a=stats(w+g.to_zero(t) for i,j,z,t,w in g.links if i==0 and j==2)
    b=stats(w+u for i,j,z,t,w in g.links if i==1 and j==2 for u in after(g,t))
    print('T to H-zero',a,'W to short H-end',b)
    require(a[1:]==(237,26) and b[1:]==(227,20))
    # Every trajectory ending in H after W uses the same W exit vertex.
    [d]=set(z for i,j,z,t,w in g.links if i==1 and j==2)
    for both in (False,True):
        p=list(controlled_pre(g,d,both))
        v=len(p),max(len(s)for s,_ in p),min(x[0]for _,x in p),max(x[1]for _,x in p)
        print('via TW' if both else 'via W',v)
        require(v==((156,355,-29,5) if both else (956,331,-27,5)))
    # Normalize the A heading to north. Its oriented ideal increment is four.
    for sign in [1,-1]:
        r=[0]
        for u in [A,B,B+A,B*2,B*2+A]:
            r.extend(sign*x-y for i,x,y,c in run(u))
            r.append(sign*walk(u)[0]-walk(u)[1])
        print('A-B core including lap endpoints',sign,min(r),max(r))
        require(max(r)-min(r)<=26)
        if sign==1:require(max(r)-min(r)==20)
    for i,j,z,t,w in g.links:
        if j!=2:continue
        m,h,e=g.split(t,w)
        require(h<=6 and len(m)<=23 and span(m)<=10)
        if i==1:require(m=='11')
    # Bound all powers after saturation of each independent gap.
    # Reserve one endpoint copy and more than one free period.
    # The printed degree includes the full common denominator degree.
    table=[('no H, T and/or W',587,88,1,104),
           ('H alone',760,78,0,140),
           ('TH, incomplete H',496,67,1,0),
           ('TH, completed H',484,86,1,84),
           ('WH or TWH, incomplete H',582,54,1,104),
           ('WH or TWH, completed H',600,54,1,188)]
    for name,L,M,t,v in table:
        degree=L+24*t*((M+4)//2+2)+v*((M+4)//4+2)+268
        print(name,L,M,degree)
        require(degree<=4700)
    print('PASS')


if __name__=='__main__':
    main()
