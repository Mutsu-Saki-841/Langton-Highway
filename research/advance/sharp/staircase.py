"""Local tests for two growing sequences of turns, from AFFINE.md."""
from __future__ import annotations
from affine import witness
from optimal import GOOD, moves, on, replay
from gate import R, G, M, P, Z, turn

def footprint(word, heading=0):
    log, (x, y, d) = moves(word, heading)
    f = lambda x,y: (x+y, y, -7*x-5*y)
    return (f(x,y),d), [(min(t),max(t))
                        for t in zip(*(f(i,j) for i,j,*_ in log))]

def counts(s):
    w = s+R*3
    return [sum(w[t:t+r] not in GOOD[r] for t in range(len(s)))
            for r in (14,174,175,176,177,178,179)]

def mass(s):
    return len(on(replay(s)[1]))

def local():
    assert P == R*2+R[:7] and len(M)==28 and len(Z)==145
    assert footprint(R) == (((0,-2,-4),0),[(-1,9),(-3,3),(-61,3)])
    assert footprint(G) == (((-2,-7,0),0),[(-3,9),(-8,3),(-65,5)])
    assert footprint(turn(0)) == (((20,2,-136),2),[(-1,24),(-6,4),(-162,3)])
    assert footprint(P)[0] == ((1,-3,-13),3)
    assert footprint(P)[1][:2] == [(-1,9),(-5,3)]
    assert footprint(M,3)[0][0][:2] == (4,0)
    assert footprint(M,3)[0][1] == 3 and footprint(Z,3)[0][1] == 2
    assert footprint(M,3)[1][:2] == [(-2,5),(-3,0)]
    assert footprint(Z,3)[1][:2] == [(-2,23),(-3,7)]
    assert footprint(Z,3)[0][0][:2] == (19,5)
    assert all(mass(R*n)==14 for n in range(1,6))
    assert mass(M*2)-mass(M)==5
    assert mass(G*2)-mass(G)==11
    assert counts(R) == [0]*7
    assert counts(G) == [6,*range(166,172)]
    for n in range(12):
        a,b = turn(n),turn(0)+G*n
        assert a[:180]==b[:180]==(R*2)[:180]
        assert counts(a)==[10+n,*range(280+28*n,286+28*n)]
        assert counts(b)==[10+6*n,*(280+r+(166+r)*n for r in range(6))]
        assert mass(R*4+a+R*4) == 53+5*n
        assert mass(R*4+b+R*4) == 53+11*n

def word(family,n):
    return ''.join((turn(4*j) if family == 1 else turn(0)+G*(8*j))
                   + R*(128*(j+1)) for j in range(n))

def samples():
    for n in (1,2,3,5):
        for family in (1,2):
            s = word(family,n)
            row,_ = witness(s)
            mass0,k,*values = row
            c = n*(n-1)//2
            assert k == 10*n+(4 if family==1 else 48)*c
            assert mass0 == 14+39*n+(20 if family==1 else 88)*c
            if family==1:
                assert values == [28*k+j*n for j in range(1,5)]
            else:
                assert all(6*v-(166+j)*k == (20-4*j)*n for j,v in enumerate(values,1))
            print('Family, n, initial mass, K, N175..178',family,n,*row)

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    local()
    samples()
    print('PASS')
