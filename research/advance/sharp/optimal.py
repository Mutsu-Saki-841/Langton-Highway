"""Sharp pointwise conversion and marginal cost bounds from N14.

Python 3.10+, stdlib. Run from any directory with assertions enabled.
The finite tests for r <= 39 and the 93-bit forcing criterion are
in ../local/locality.py. The graph here permits more paths than physical
words. Integer vertex labels certify an upper bound for all of them.
"""
from __future__ import annotations
import sys
from pathlib import Path
from itertools import product
from collections import deque
from functools import lru_cache
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'local'))
from locality import W,U,factors,replay,simulate,on,translated,DIRECTIONS,cyclic_defects
A='1100001001000011110100001011'
B=('0011110011000011001011011010110000110100001011110000100100001111'
   '01000010111100001001000011110100001011')
C='10000110100001011'
D=('00','1100001001000010111')

def moves(w,dir0=0):
    out=[]
    x=y=0
    h=dir0
    for t,c in enumerate(w):
        v=int(c)
        out.append((x,y,t,v))
        h=(h+1-2*v)%4
        dx,dy=DIRECTIONS[h]
        x+=dx;y+=dy
    return out,(x,y,h)

def check_fold():
    """Check all local data used in the two unbounded fold cases."""
    assert len(A)==28 and len(B)==102 and A=='1'+B[75:] and A in factors(U,28)
    cp,pc=moves(C);ap,pa=moves(A,3);bp,pb=moves(B,3)
    ar,pd=moves(A,1)
    dh=[moves(w,1)[0] for w in D]
    assert (pc,pa,pb,pd)==((1,0,3),(4,0,3),(-11,1,1),(-4,0,1))
    assert [(i,v) for x,y,i,v in cp if x==0 and y==1]==[(3,0)]
    assert max(y for x,y,i,v in ap)==0 and min(x for x,y,i,v in ap)==0
    assert min(x for x,y,i,v in bp if y==0)==-2
    assert min(x for x,y,i,v in bp if y==1)==-12
    for n,t in enumerate((30,54,82)):
        assert next((i,v) for x,y,i,v in bp if x==-1-4*n and y==1)==(t,0)
    assert min(y for x,y,i,v in ar)==0 and min(x for x,y,i,v in ar)==-5
    for log in (ar,dh[1]):
        assert next((i,v) for x,y,i,v in log if x==-2 and y==0)==(8,0)
    assert [(i,v) for x,y,i,v in ap if x==1 and y==0]==[(7,0)]
    assert [(i,v) for x,y,i,v in ap if x==2 and y==0][-1]==(16,1)
    assert next((i,v) for x,y,i,v in dh[0] if x==0 and y==-1)==(1,0)
    assert next((i,v) for x,y,i,v in dh[1] if x==-3 and y==-1)==(18,1)
    # These samples supplement the equal-coordinate argument in SHARP14.md.
    for n,p,w in product(range(8),range(8),D):
        assert replay(C+A*n+B+A*p+w) is None

def finite_filters():
    words=tuple((HERE/'forbidden.txt').read_text(encoding='ascii').split())
    assert len(words)==len(set(words))==28
    assert all(replay(w) is None for w in words)
    # Record the longest prefix of the infinite future which is a proper
    # suffix of a listed word. Every shorter such prefix can be recovered.
    proper={w[i:] for w in words for i in range(1,len(w)+1)}
    @lru_cache(None)
    def prepend(b,known):
        new=b+known
        if new.startswith(words):return None
        while new not in proper:new=new[:-1]
        return new
    return prepend

# Each pair in a subset is a remaining word to read from right to left
# and the choice to make after finishing it. Branches try to complete
# some occurrence of C A* B A* D as the scan proceeds to the left.
INITIAL=frozenset((d,0) for d in D)

@lru_cache(None)
def fold_prepend(b,partial):
    out=set(INITIAL)
    for w,flag in partial:
        if w[-1]!=b:continue
        if len(w)>1:out.add((w[:-1],flag))
        elif flag==0:out.update(((A,0),(B,1)))
        elif flag==1:out.update(((A,1),(C,2)))
        else:return None
    return frozenset(out)

L=180
SLOPES=[(20,2,1),(22,1,1),(39,1,2),(59,1,4),(74,2,11),(79,1,6)]
GOOD={r:factors(W,r) for r in range(5,L+1)}
def allowed(s):
    """The new cell just before s is (0,-1) in s's local frame."""
    x=y=h=0
    for c in s:
        if x==0 and y==-1:return ('1' if c=='0' else '0')
        h=(h+1-2*int(c))%4
        dx,dy=DIRECTIONS[h]
        x+=dx;y+=dy
    return '01'

@lru_cache(None)
def small_next(s):
    # A finite suffix state looks forward from its start for 180 bits,
    # stopping as soon as the third bad fourteen-letter word has ended.
    o=[]
    for b in allowed(s):
        v=(b+s)[:L]
        n=0
        for j in range(len(v)-13):
            if v[j:j+14] not in GOOD[14]:
                n+=1
                if n==3:
                    v=v[:j+14]
                    break
        o.append((b,v))
    return o

def graph(*, include_history=False):
    literal=finite_filters()
    states=[]
    ids={}
    def node(u):
        if u not in ids:
            ids[u]=len(states)
            states.append(u)
        return ids[u]
    # Initialise on the whole periodic future. Empty memory would still
    # cover every physical reading, but would admit extra paths for which
    # some of the stated inequalities fail. Each observed fixed point is
    # reached from the empty literal memory and the initial partial set.
    def seed(i):
        t='';h=INITIAL
        while True:
            old=t,h
            for b in reversed(W[i:]+W[:i]):
                t=literal(b,t)
                h=fold_prepend(b,h)
                assert t is not None and h is not None
            if (t,h)==old:return t,h
    for i in range(104):
        assert node(((W*3)[i:i+L],*seed(i)))==i
    out=[]
    costs=[]
    for j,(s,t,h) in enumerate(states):
        k=int(s[:14] not in GOOD[14])
        defective=[int(s[:r] not in GOOD[r]) for r in range(174,181)]
        def marginal(r):
            return int(s[:r] in GOOD[r] and s[:r+1] not in GOOD[r+1])
        costs.append([defective[0]-28*k,
            *(10*defective[r-174]-(r+106)*k for r in range(175,180)),
            *(q*marginal(r)-p*k for r,p,q in SLOPES)])
        path=[]
        for b,v in small_next(s):
            u=literal(b,t)
            g=fold_prepend(b,h)
            if u is not None and g is not None:
                path.append(node((v,u,g)))
        out.append(path)
        if j<104:assert (j-1)%104 in path or (j==0 and 103 in path)
    if include_history:
        return out,costs,[s for s,_,_ in states]
    return out,costs

def potentials(edges,weights):
    n=len(edges)
    labels=[None]*n
    labels[:104]=[0]*104
    q=deque(range(104))
    queued=set(q)
    pops=0
    while q:
        i=q.popleft();queued.remove(i)
        for j in edges[i]:
            t=labels[i]+weights[j]
            assert t<=0,("potential obstruction",i,j,t)
            if labels[j] is None or t>labels[j]:
                labels[j]=t
                if j not in queued:
                    q.append(j);queued.add(j)
        pops+=1
        assert pops<10_000_000
    assert all(v==0 for v in labels[:104])
    assert max(labels)==0 and None not in labels
    for i,path in enumerate(edges):
        for j in path:assert labels[j]-labels[i]>=weights[j]
    return min(labels),pops

H='00011011010110'
X=W[5:]+W[:5]
Y=W[95:]+W[:95]
Q=Y[:70]+('111100001001000011110100001011110000100100001111010000101100111'
          '10011000011001011001111001100001100101101101')+Y[-79:]

def turn_witness():
    """A 56-black-cell finite seed: Y^2 Q followed by Y forever."""
    assert len(Q)==256
    s=Y*2+Q
    log=replay(s+Y)
    (x,y,d),first,last,moves0=log
    (u,v,h),_,before,_=replay(s)
    dx=x-u;dy=y-v
    assert d==h and abs(dx)==abs(dy)==2
    ink=on(first)
    assert len(ink)==56
    initial=ink.copy()
    for i,j,*_ in moves0[:len(s)]:initial.symmetric_difference_update({(i,j)})
    final=on(last)
    delta=final ^ translated(initial,dx,dy)
    visited={(i,j) for i,j,*_ in moves0[len(s):]}
    for a,b in delta:
        for c,z in visited:
            # No element of the difference belongs to a strictly future copy.
            assert (a-c)%dx or (a-c)//dx<=0 or b!=z+((a-c)//dx)*dy
    w=s+Y*4
    assert simulate(ink,len(w))==w
    e=len(s)-79
    assert w[e-1]!=w[e-1+104]
    assert w[e:len(s)]==Y[-79:]
    bad=[i-208 for i in range(e) if w[i:i+14] not in GOOD[14]]
    assert bad==[59,87,138,139,140,141,142,143,175,176]
    for r in range(174,180):
        assert sum(w[i:i+r] not in GOOD[r] for i in range(e))==r+106
    return sorted(ink)

def arbitrary_bridges():
    """All concatenations over X,H are consistent, including the two-sided ones."""
    assert H[:9]==X[:9] and H[-12:]==X[-12:]
    assert H[1:10] not in factors(W,9)
    for literal,delta,span in ((X,(2,2,0),(-3,7)),(H,(3,1,0),(-2,4))):
        pose,grid,_,_=replay(literal)
        dist=[x+y for x,y in grid]
        assert (pose,(min(dist),max(dist)))==(delta,span)
    for x,y,z in product((X,H),repeat=3):assert replay(x+y+z)
    # New first-black cells, depending on the previous (at most) two letters.
    mass=lambda s:len(on(replay(s)[1]))
    assert [(mass(p+X)-mass(p),mass(p+H)-mass(p))
            for p in ('',X,H,X+X,X+H,H+X,H+H)]==[
        (12,7),(0,3),(10,5),(0,3),(8,5),(0,3),(10,5)]
    assert cyclic_defects(U,39)==28
    for r in (9,14,41,176,179,180,253,401,697):
        d=1+r//104;n=3
        s=(X*d+H)*n
        w=s+X*(d+4)
        seed=on(replay(w)[1])
        assert len(seed)==12+11*n
        assert simulate(seed,len(w))==w
        assert sum(w[i:i+r] not in factors(W,r) for i in range(len(s)))==n*(r-8)

ENDS=[
    (102, '0', 14, 1, 4, 1),
    (16, '01000011110100001011001111001100001100101101101', 26, 2, 58, 1),
    (0, '0100001111010000101100111100110000110010110110101100001101100001100001', 24, 4, 73, 1),
    (16, '10000110010110110101100001101100001100001101000010111100001001000011110100001011110000100100001111010000101111000010010000111101000010000111101000010110011110011000011001', 43, 11, 78, 2)]

def check_ends():
    for i,s,m,k,r,a in ENDS:
        y=W[i:]+W[:i]
        e=len(s)
        (x,y0,d),first,last,log=replay(s+y)
        (u,v,h),_,_,_=replay(s)
        dx=x-u;dy=y0-v
        assert abs(dx)==abs(dy)==2 and h==d
        ink=on(first);initial=ink.copy()
        assert len(ink)==m and s[-1]!=y[-1]
        for b,c,*_ in log[:e]:initial.symmetric_difference_update({(b,c)})
        diff=on(last)^translated(initial,dx,dy)
        for b,c in diff:
            for g,z,*_ in log[e:]:
                assert (b-g)%dx or (b-g)//dx<=0 or c!=z+((b-g)//dx)*dy
        w=s+y*4
        assert simulate(ink,len(w))==w
        N=lambda length:sum(w[j:j+length] not in GOOD[length] for j in range(e))
        assert N(14)==k
        if r==4:assert all(N(j)==1 for j in range(5,181))
        else:assert N(r+1)-N(r)==a
        print('Tail phase, onset, mass, N14, test length, marginal',i,e,m,k,r,a)
    # Limits for shorter windows on U^n followed by a standard tail.
    for r in range(14,39):
        assert cyclic_defects(U,r+1)-cyclic_defects(U,r)==(2 if r in (20,21) else 1)

def main():
    if not __debug__:raise RuntimeError("Please enable assertions")
    check_fold()
    arbitrary_bridges()
    print('Fold and repeatable witnesses passed.')
    print('Finite turn seed',turn_witness())
    check_ends()
    edges,weights=graph()
    print('Vertices, edges',len(edges),sum(map(len,edges)))
    for title,c in zip([*range(174,180),*('delta(%d)'%r for r,p,q in SLOPES)],zip(*weights)):
        print('Minimum potential and queue pops for',title,*potentials(edges,c))
    print('PASS')
if __name__=='__main__':main()
