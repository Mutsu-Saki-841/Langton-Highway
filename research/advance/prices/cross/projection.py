"""Uniform prefix/middle/suffix dissection and sharp spatial observation bounds.

The functions cut(q), records(q), black(q), memory(q,h) are formulae for
arbitrarily large arguments. The main loop checks their finite proof inputs.
"""
from __future__ import annotations

import argparse
from collections import Counter

from cuts import H, ROOTS, W, need, replay
from audit import below, history, terminal

OFFSETS = (70,79,80,83)
LAST = (70,79,80,81,90,93,344,351,352,353,354,355,356,357,358,
        359,366,377,378,379,380,381,382,385,386,387,388)


def cut(q):
    need(q >= 225)
    return 4*q-888


def records(q):
    need(q >= 225)
    if q < 228:
        return (10559,10979,11280)[q-225]
    return 11512+220*(q-228)


def black(q):
    need(q >= 225)
    if q < 228:
        return (742,788,827)[q-225]
    return 857+24*(q-228)


def memory(q,h):
    """Largest shared number of prior bits under the inclusive filter H <= h.

    -1: even the basic positions and reads differ.  None: no finite limit.
    """
    j = cut(q)-h
    if j <= 0:
        return -1
    if j <= 4:
        return (2,4,5,8)[j-1]
    if h >= 8:
        u,v = divmod(j-5,4)
        return 116*u+OFFSETS[v]
    if h >= -19:
        return 116*(q-225)+LAST[7-h]
    return None


def form(z):
    n = z.price-225
    s = 10212+104*n
    t = z.E-(794+116*n)
    return z.word[:10212],z.word[10212:s],z.word[s:t],z.word[t:t+116*n],z.word[t+116*n:z.E]


def extrema(poses):
    return min(map(H,poses)),max(map(H,poses))


def slice_log(z,i,j,h,k):
    return [(z.poses[t],history(z,t,k),z.word[t]) for t in range(i,j)
            if H(z.poses[t]) <= h]


def first_at(poses,h):
    return next(t for t,p in enumerate(poses) if H(p) <= h)


def verify():
    z0 = {d:replay(d,225) for d in ROOTS}
    z1 = replay('A',226)
    P,U,_,R,S = form(z1)
    M = {d:form(z)[2] for d,z in z0.items()}
    need((len(P),len(U),list(map(len,M.values())),len(R),len(S)) ==
         (10212,104,[1289,2285,2353,841],116,794))
    need(U == W[27:]+W[:27])
    need(M['X'][0] != M['A'][0] and M['A'][-1] != M['B'][-1])
    print('Common P,U,M[A,B,C,X],R,S:',len(P),len(U),list(map(len,M.values())),len(R),len(S))
    print('U =',U)
    print('R =',R)
    ranges = {}
    for d in ROOTS:
        for b in range(225,232):
            z = replay(d,b)
            n = b-225
            need(form(z) == (P,U*n,M[d],R*n,S))
            need(z.poses[z.E] == z1.poses[z1.E])
            need(max(map(H,z.poses[z.E:])) < 22 and H(z.drift)==0)
            need(min(map(H,z.cells)) >= 13+4*n)
        t = z0[d]
        need(t.poses[10212] == (-22,4,0,-1))
        need(t.poses[t.E-794] == (-23,10,-1,0))
        ranges[d] = extrema(t.poses[10212:t.E-794])
        need(ranges[d][0] == 8)
    a = 10212
    b = a+104
    c = b+len(M['A'])
    t = c+116
    need(z1.poses[a] == (-22,4,0,-1) and z1.poses[b] == (-24,2,0,-1))
    need(z1.poses[c] == (-25,8,-1,0) and z1.poses[t] == (-23,10,-1,0))
    need([extrema(z1.poses[i:j]) for i,j in ((0,a),(a,b),(c,t),(t,z1.E))] ==
         [(-35,21),(14,23),(8,21),(-19,17)])
    print('Height bounds P [-35,21], U [14,23], R [8,21], S [-19,17], M',ranges)
    print('All 28 checks b=225..231 passed. The layer proof needs only 225..230.')

    # For q=225 the variable middle projects to exactly one of five logs.
    # At q>225 the five alternatives are translated without further change.
    choices = [(z,10212,z.E-794) for z in z0.values()]+[(z1,c,t)]
    for h in (11,10,9,8):
        k = memory(225,h)
        need(all(first_at(z.poses[i:j],h) >= k+1 for z,i,j in choices))
        logs = [slice_log(z,i,j,h,k) for z,i,j in choices]
        need(all(x == logs[0] for x in logs))
        longer = [slice_log(z,i,j,h,k+1) for z,i,j in choices]
        need(longer[0] != longer[1])
        need(first_at(z1.poses[t:z1.E],h) >= k)
        print(f'  height <= {h}, projected middle events={len(logs[0])}, sharp memory={k}')
    # The initial part of the common suffix is R translated by 4(q-226)
    # when q>225.  These four entry times cover the top four heights.
    need(tuple(first_at(z1.poses[c:t],h) for h in (11,10,9,8)) == OFFSETS)
    need(tuple(first_at(z1.poses[t:z1.E],h) for h in range(7,-20,-1)) == LAST)
    need(all(first_at(z1.poses[c:t],h+4)>=memory(225,h) for h in (11,10,9,8)))
    print('First return times R to 11..8:',OFFSETS)
    print('First return times S to 7..-19:',LAST)

    # At one height above the common projection there is exactly one
    # discrepancy of tape colour at E-1, hence at every later instant.
    a0,b0 = z0['A'],z0['B']
    need({p for p in terminal(a0)^terminal(b0) if H(p)<=12} == {(-22,10)})
    need(len(below(a0,13)) == 1+len(below(b0,13)))
    need(below(a0,12,3)[9804] == ((-20,9,1,0),'110','0'))
    need(below(b0,12,3)[9804] == ((-20,9,1,0),'010','0'))
    need(max(map(H,z1.poses[z1.E-1:])) < 12)
    for q in range(225,232):
        x,y = (replay(d,q) for d in 'AB')
        hx = cut(q)
        need(len(below(x,hx)) == records(q))
        need(sum(H(p)<hx for p in terminal(x)) == black(q))
        need({p for p in terminal(x)^terminal(y) if H(p)<=hx} == {(428-2*q,460-2*q)})
        need(below(x,hx,2) == below(y,hx,2))
        need(len(below(x,hx+1)) == 1+len(below(y,hx+1)))
    template = replay('A',230)
    addresses = Counter(p[:2] for p in template.poses[:template.E-1] if 22 <= H(p) < 26)
    need(len(addresses)==34 and sum(addresses.values())==220)
    need(sum(t%2 for t in addresses.values())==24)
    print('Shared log lengths at q=225..231:',tuple(records(q) for q in range(225,232)))
    print('Shared ink sizes at E-1:',tuple(black(q) for q in range(225,232)))
    print('Each inserted slab adds 220 events and 24 black sites.')
    print('PASS')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('q',type=int,nargs='?',help='minimum price >=225')
    p.add_argument('h',type=int,nargs='?',help='inclusive height ceiling')
    args = p.parse_args()
    if args.q is None:
        verify()
    else:
        q = args.q
        h = cut(q)-1 if args.h is None else args.h
        print('sharp cut',cut(q),'event count',records(q),'ink count',black(q))
        print('for H <=',h,'maximum common memory',memory(q,h))
