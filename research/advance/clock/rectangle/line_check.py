"""Optional finite checks for LINES.md. Only the Python standard library is used."""

from fractions import Fraction
from itertools import product
from math import prod

from even_check import PORTS, plateau, port, require, signed, two_arms

X, Y = (1, 0), (0, 1)


def interval(p, e, d):
    x, y = p
    u, v = e
    return tuple((x+i*u, y+i*v) for i in range(d))


def all_hits(T, L):
    """All fully visited odd intervals on a finite signed path."""
    ans = {}
    for x, y in T:
        for e in (X, Y):
            u, v = e
            value = T[x,y]
            for i in range(1, L):
                q = x+i*u, y+i*v
                if q not in T:
                    break
                value *= T[q]
                if not i % 2:
                    ans[(x,y), e, i+1] = value
    return ans


def new_terms(T, block, L):
    """Terms gained by setting one block product to +1 and all other free spins iid."""
    A = set(block)
    require(not A.intersection(T))
    p = x,y = block[0]
    ans = {}
    for e in (X,Y):
        u,v = e
        for d in range(3,L+1,2):
            for i in range(d):
                a = x-i*u, y-i*v
                I = interval(a,e,d)
                if {q for q in I if q not in T} == A:
                    ans[a,e,d] = prod(T[q] for q in I if q in T)
    return ans


def arms():
    count = 0
    for k in range(1,32):
        for K in (2,3,7,32,65):
            path = plateau(k)
            B = k,-k
            left,right = two_arms(path,K)
            reads = left[::-1] + path + right
            require(len(reads) == len(set(reads)))
            T = signed([(-K-1,-K)] + reads + [(right[-1][0],right[-1][1]-1)])
            require(all(T[q] == -1 for q in path))
            require(all(T[q] == 1 for q in left+right))
            terms = all_hits(T,17)
            require(terms == {((-2,-1),X,3):-1, ((-1,-1),X,3):1,
                              ((k-1,-k-2),Y,3):-1, ((k-1,-k-1),Y,3):1},k,K)
            for p,e in [((0,0),X),(B,Y)]:
                for d in range(3,18,2):
                    block = interval(p,e,d)[1:]
                    require(new_terms(T,block,17) == {(p,e,d):-1},k,K,p,e,d)
            for a,b in [(Fraction(2),Fraction(1)),(Fraction(5,4),Fraction(14,9)),
                        (Fraction(17,5), Fraction(97,100))]:
                H, V = (a-1)/(a*a*b), (b-1)/(a*b*b)
                for e,r in [(X,H),(Y,(a/b)**k*V)]:
                    total = sum(a**x*b**y*v for ((x,y),axis,_),v in terms.items() if axis==e)
                    require(total == r)
            count += 1
    print("Two-arm paths",count,"max tested interval length",17)


def crossing():
    # Central index 0 shared between two blocks. Uniform conditional law
    # on assignments with both specified products. Test all marginal moments.
    count = 0
    for m,n in [(2,2),(2,4),(4,4),(4,6)]:
        horizontal = tuple(range(m))
        vertical = (0,)+tuple(range(m,m+n-1))
        for sign_x,sign_y in product([-1,1],repeat=2):
            configs = [a for a in product([-1,1],repeat=m+n-1)
                       if prod(a[i] for i in horizontal)==sign_x
                       and prod(a[i] for i in vertical)==sign_y]
            require(len(configs)==2**(m+n-3))
            S = set(configs)
            require(all(tuple(-t for t in a) in S for a in configs))
            for ids,want in [(horizontal,sign_x),(vertical,sign_y)]:
                for mask in range(1,1<<len(ids)):
                    sel = [i for j,i in enumerate(ids) if mask>>j & 1]
                    total = sum(prod(a[i] for i in sel) for a in configs)
                    require(total == (len(configs)*want if mask+1==1<<len(ids) else 0))
            count += 1
    print("Crossing block laws",count)


def tile(i,w):
    T = [(x,y+2) for x,y in port(PORTS[i][1])]
    T.append((2,1))
    for x in range(3,w):
        T.append((x,x%2))
        T.append((x,1-x%2 if x<w-1 else 2))
    return T


def snake(w,h,cols,pairs,choose):
    width = w*cols
    points = [(-1,2)]
    for r in range(2*pairs):
        east = r%2 == 0
        y = 2+h*r
        for j in range(cols):
            for a,b in tile(choose(j,r),w):
                x = w*j+a
                points.append((x if east else width-1-x, h*r+b))
        if r+1<2*pairs:
            for k in range(h):
                x = width+k%2 if east else -1-k%2
                points.extend([(x,y+k),(x,y+k+1)])
    points.extend([(-1,y),(-1,y-1),(-2,y-1),(-2,y-2)])
    for k in range(y-4):
        x = -3-k%2
        points.extend([(x,y-2-k),(x,y-3-k)])
    require(points[-1][1]==2)
    require(len(points[1:-1])==len(set(points[1:-1])))
    require(all(-4<=x<=width+1 and 0<=y<2*pairs*h for x,y in points[1:]))
    return signed(points)


def snakes():
    count, gained = 0, 0
    for L in (3,5,9,15):
        w, h = 2*L+10, 2*L+11
        period = {}
        T = signed([(-1,2)] + tile(1,w) + [(w,2)])
        for (x,y),g in T.items():
            period[x,y] = g
            period[w-1-x,h+y] = -g
        require(sum(period.values())==0)
        for e in (X,Y):
            for d in range(3,L+1,2):
                total = 0
                for p in period:
                    total += prod(period.get((x%w,y%(2*h)),0) for x,y in interval(p,e,d))
                require(total==0,L,e,d)
        for cols,pairs in [(1,1),(2,3),(5,4)]:
            for i in range(len(PORTS)):
                for var in (False,True):
                    T = snake(w,h,cols,pairs,lambda j,r:(i+2*j+3*r)%4 if var else i)
                    count += 1
                    if i != 1 or var:
                        continue
                    for j,r in product(range(cols),range(0,2*pairs,2)):
                        for p,e in [((j*w+2,r*h+4),X),((j*w,r*h+3),Y)]:
                            for d in range(3,L+1,2):
                                block = interval(p,e,d)[1:]
                                require(new_terms(T,block,L)=={(p,e,d):T[p]},L,p,e,d)
                                gained += 1
    print("Snakes",count,"period cancellations at lengths 3, 5, 9, 15")
    print("Isolated block gains",gained)


if __name__ == "__main__":
    arms()
    crossing()
    snakes()
    print("PASS")
