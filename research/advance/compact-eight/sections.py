"""Independent short checks and a sparse pose decoder for SECTIONS.md.

The proof is by hand.  This file needs only the Python standard library.
Coordinates are ordinary integers. A heading is a unit vector, pointing
into the current read site.  A successful decode is necessary for a real
transition. It does not by itself certify reachability.
"""

from collections import Counter
from itertools import product

DIR=((0,1),(1,0),(0,-1),(-1,0))


def check(ok):
    if not ok:
        raise ArithmeticError("line-charge check failed")


def midpoint(p,d):
    return 2*p[0]-d[0],2*p[1]-d[1]


def row(m,j):
    x,y=m
    if y==2*j:
        return 2 if x%4==1 else 0
    return 1 if y>2*j else -1


def column(m,i):
    x,y=m
    if x==2*i:
        return 2 if y%4==1 else 0
    return 1 if x<2*i else -1


def axis_class(p,d):
    return (p[0]+p[1]+abs(d[0]))%2


def charges(removed,added):
    rs,cs=Counter(),Counter()
    for cells,sign in ((removed,-1),(added,1)):
        for x,y in cells:
            rs[y]+=sign*(-1 if x%2 else 1)
            cs[x]+=sign*(-1 if y%2 else 1)
    return rs,cs


def decode(p,d,removed,added):
    """Find the unique compatible final pose, or return None for inconsistent data.

    removed is the set of black-to-white changes. added gives white-to-black.
    Only these finite differences and the initial pose are needed.
    """
    if removed & added or d not in DIR:
        return None
    m=midpoint(p,d)
    n=len(removed)+len(added)
    rs,cs=charges(removed,added)

    def recover(start,charge,sign,change):
        # For a genuine result the absolute midpoint displacement is <= n.
        interval=range((start-n)//2-1,(start+n)//2+3)
        for j in interval:
            val=(sign*(charge(m,j)-change[j]))%4
            if val!=1:
                k=2*j-1 if val==3 else 2*j
                return k, set(interval)|set(change)
        return None,set()

    x,cols=recover(m[0],column,-1,cs)
    y,rows=recover(m[1],row,1,rs)
    if x is None or y is None or (x+y)%2!=1:
        return None
    end=x,y
    if max(abs(x-m[0]),abs(y-m[1]))>n:
        return None
    if any((row(m,j)-row(end,j)-rs[j])%4 for j in rows):
        return None
    if any((column(m,i)-column(end,i)-cs[i])%4 for i in cols):
        return None
    poses=[]
    for h in DIR:
        if (x+h[0])%2 or (y+h[1])%2:
            continue
        q=((x+h[0])//2,(y+h[1])//2)
        if axis_class(q,h)==axis_class(p,d):
            poses.append((q,h))
    check(len(poses)==1)
    return poses[0]


def turn(d,colour):
    return (d[1],-d[0]) if colour==0 else (-d[1],d[0])


def local_checks():
    total=0
    for x,y in product(range(4),repeat=2):
        for d,colour in product(DIR,(0,1)):
            h=turn(d,colour)
            a=midpoint((x,y),d)
            b=midpoint((x+h[0],y+h[1]),h)
            z=1-2*colour
            for j in range(y-2,y+3):
                check((row(a,j)-row(b,j)-(z*(-1 if x%2 else 1) if j==y else 0))%4==0)
            for i in range(x-2,x+3):
                check((column(a,i)-column(b,i)-(z*(-1 if y%2 else 1) if i==x else 0))%4==0)
            # Four identical turns return to the same state in pose space.
            q=(x,y)
            g=d
            square=set()
            for _ in range(4):
                square.add(q)
                g=turn(g,colour)
                q=q[0]+g[0],q[1]+g[1]
            check(len(square)==4 and q==(x,y) and g==d)
            total+=1
    print("Local transitions and square cycles",total)


def exhaustive_decoder(depth):
    count=0
    for p,d in product(((0,0),(-2,1)),DIR):
        first={}
        current={}

        def visit(q,h,t):
            nonlocal count
            removed={z for z in current if first[z] and not current[z]}
            added={z for z in current if current[z] and not first[z]}
            check(decode(p,d,removed,added)==(q,h))
            if t:
                check(removed or added)
            else:
                check(decode(p,d,set(),{(10**9,10**9)}) is None)
            count+=1
            if t==depth:
                return
            old=current.get(q)
            for b in (0,1) if old is None else (old,):
                if old is None:
                    first[q]=b
                current[q]=1-b
                g=turn(h,b)
                visit((q[0]+g[0],q[1]+g[1]),g,t+1)
            if old is None:
                del current[q],first[q]
            else:
                current[q]=old
        visit(p,d,0)
    print("Physical prefixes through length",depth,"including empty",count)


def weights():
    n=0
    for w in product(range(4),repeat=9):
        if any((w[i]+w[i+1]+w[i+3]+w[i+4])%4 for i in (0,1,3,4)):
            continue
        v=lambda x,y: (w[3*y+x]*(-1 if (x+y)%2 else 1))%4
        check(all((v(x,y)-v(x,0)-v(0,y)+v(0,0))%4==0
                  for x,y in product(range(3),repeat=2)))
        n+=1
    check(n==4**5)
    print("Three-by-three weights over Z/4",n,"out of",4**9)


if __name__=="__main__":
    local_checks()
    exhaustive_decoder(12)
    weights()

