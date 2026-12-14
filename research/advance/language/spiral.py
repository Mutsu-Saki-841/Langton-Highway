"""Finite geometry for the non-context-free and indexing constructions.

All checks use integer arithmetic. No table of accepted or rejected words
is imported. Run using Python 3.10+ with asserts enabled.
"""
from pathlib import Path
from itertools import product
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'local'))
from memory import U, C, W, walk, legal, bbox, replay, DIRECTIONS, require

P = '010000111101000010'
Q = '1111000010010000111101000010'
X = P+Q
Y = Q+P


def run(v,h=0):
    x=y=0
    for i,c in enumerate(v):
        yield i,x,y,c
        h=(h+1-2*int(c)) % 4
        dx,dy=DIRECTIONS[h]
        x+=dx
        y+=dy


def first_conflict(v):
    last={}
    for i,x,y,c in run(v):
        if (x,y) in last and last[x,y][1]==c:
            return last[x,y][0],i,x,y,c
        last[x,y]=i,c
    return None


def spiral(i,j,k):
    lengths=[16*i, 12, 16*j+8, 24, 16*k+16, 36]
    return C.join(U*l for l in lengths)


def spiral_checks():
    require(len(U)==28 and len(C)==89 and len(W)==104)
    require(walk(U)==(0,-4,0) and bbox(U)==(0,3,-5,0))
    require(walk(C)==(13,-4,3) and bbox(C)==(0,14,-4,0))
    for v in (U*3,U*2+C+U*2):
        require(bool(replay(v)) and legal(v,9))
    # First leg. Last visits and the two ways of hitting the same cells.
    require([(i,b) for i,x,y,b in run(U) if (x,y)==(2,-2)]
            ==[(4,'1'),(8,'0'),(12,'1')])
    require([(i,b) for i,x,y,b in run(U) if x==0 and y in (-5,-1)]
            ==[(27,'0')])
    require([(i,b) for i,x,y,b in run(U,1) if (x,y)==(-2,-3)]
            ==[(5,'1'),(13,'0')])
    require([(i,b) for i,x,y,b in run(U,3) if (x,y)==(3,3)]
            ==[(14,'0'),(22,'1')])
    print('Legs',walk(U),bbox(U),'corner',walk(C),bbox(C))
    counts=[0,0,0]
    for i,j,k in product(range(1,6),repeat=3):
        a,b,c=16*i,16*j+8,16*k+16
        v=spiral(i,j,k)
        require(legal(v,9))
        failure=first_conflict(v)
        if a==b-8==c-16:
            require(failure is None)
            counts[0]+=1
        if b<a:
            require(failure==(28*(a-b-3)+12,28*(a+12+b+12)+89*3+5,2,10+4*(b-a),'1'))
            counts[1]+=1
        if b>a and c<b and a+c-b>=8:
            require(failure==(28*(a+c-b-1)+27,28*(a+12+b+24+c+8)+89*5+14,0,4*(b-a-c)-1,'0'))
            counts[2]+=1
    print('Spiral replay, diagonal and the two excluded sectors', counts)


def query(m,j):
    """Append after m codewords of length 46. Target j is zero-based."""
    assert 0<=j<m and j%4==0 and m%4==1 and m-j>=5
    d=(m-j-1)//4
    a,b=9,m+8
    c,t=a+7*d-1,b-d
    return U[4:]+U*a+C+U*b+C+U*c+C+U*t+'0'


def index_checks():
    require(Q==U[4:]+U[:4] and bbox(U[4:])==(-1,2,-1,3))
    require(walk(U[4:])==(2,2,2))
    for v in (P,Q):
        require(walk(v)==((1,3,0) if v==P else (0,4,0)))
        require(bbox(v)==((0,3,0,2) if v==P else (-1,2,-1,3)))
        for t in (P,Q):
            require(replay(v+t) and legal(v+t,9))
    for v in (X,Y):
        require(walk(v)==(1,7,0) and len(v)==46)
        require(bbox(v)==((0,3,0,6) if v==X else (-1,3,-1,6)))
        s=v+X+U[4:]+U*3
        require(bool(replay(s)) and legal(s,9))
    require(legal(U*2+'0',9) and replay(U*2+'0'))
    # The only codeword sharing heights with the return leg is the target.
    # Retain two cycles of that leg so all repeats of the last cells occur.
    for v in (X,Y):
        trail=list(run(v))
        tail=[(i+46,x-9,y,b) for i,x,y,b in run(U*2+'0',3)]
        last={}
        equal=[]
        for i,x,y,b in trail+tail:
            if (x,y) in last and last[x,y][1]==b:
                equal.append((last[x,y][0],i,x,y,b))
            last[x,y]=i,b
        require(not equal if v==X else equal==[(9,102,-1,0,'0')])
    replayed=0
    for size in range(1,6):
        m=4*size+1
        for digits in product([X,Y],repeat=size):
            first=''.join(t+X*3 for t in digits)+X
            for a,digit in enumerate(digits):
                j=4*a
                v=first+query(m,j)
                require(legal(v,9))
                require(walk(v[:-1])==(j-1,7*j,3))
                expected=None if digit==X else (46*j+9,len(v)-1,j-1,7*j,'0')
                require(first_conflict(v)==expected)
                replayed+=1
    print('Index end-position, physicality, conflict and legality',replayed)


def short_lengths():
    for j in range(3,34):
        b=j-2
        s=[1,1j]*2+[-1,1j]*b+[-1,-1j]*2+[1,-1j]*b
        prev=1j
        v=''
        for d in s:
            v+='1' if d/prev==1j else '0'
            prev=d
        require(walk(v)[:2]==(0,0))
        f=first_conflict(v+v[0])
        require(f==(0,4*j,0,0,v[0]) and bool(replay(v[1:]+v[0])))
    print('Minimal obstructions of lengths 4j+1, j=3..33 checked')


if __name__=='__main__':
    require(__debug__)
    spiral_checks()
    index_checks()
    short_lengths()
    print('PASS')

