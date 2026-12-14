"""Small-domain exhaustion, limiting cases, exact switch and parity tests.
Run from the archive root using Python 3.10 or later, without -O.
For a direct trajectory check of *every* retained row see ../verifier/.
For the two complete envelopes after removing the radius bound see limit.py.
"""
from __future__ import annotations
import random,sys
from solve import Joint,verify,HERE
sys.path[:0]=[str(HERE.parents[1]/'tools'),str(HERE.parent/'global'),str(HERE.parent/'strips')]
from placement import query as replay
from query import Table
from witness import W
from positive import inactive
import check_joint as bounds

def origin(j):
    """An early 01010 excludes a cost-zero placement. No visit after 2048
    is inferred from this screen. The five survivors are checked to permanence."""
    assert bytes([0,1,0,1,0]) not in W+W
    def possible(m):
        # The injection (x,y) -> x+10000y is collision-free at this depth.
        black={k%4+10000*(k//4) for k in range(16) if (m>>k)&1}
        p=d=word=0
        for t in range(2048):
            b=p in black
            word=((word<<1)+int(b))&31
            if t>=4 and word==10:return False
            if b:black.remove(p)
            else:black.add(p)
            d=(d+1-2*b)%4
            p+=(10000,1,-10000,-1)[d]
        return True
    masks=[m for m in range(65536) if m&15 and m&0x1111]
    assert len(masks)==57856
    keep=[m for m in masks if possible(m)]
    assert keep==[0x21ef,0xbd6e,0xbe1d,0xe56f,0xf86e]
    obs={m:replay(m,0,0,lengths=range(1,105)) for m in keep}
    assert all(v['N5']==0 for v in obs.values())
    assert [v['E'] for v in obs.values()]==[309,492,405,309,263]
    for r in [*range(1,105),None]:
        w='E' if r is None else 'N'+str(r)
        best=max(v[w] for v in obs.values())
        win=[m for m in keep if obs[m][w]==best]
        assert win==(keep if r and r<=5 else [0xbd6e])
        ans=j.query(0,0,r)
        assert ans['value']==best and int(ans['mask'],16) in win
    assert obs[0xbd6e]['N104']==492
    assert j.query(0,0,10**90)['value']==492
    print('PASS origin, 57856 masks, 5 cost-zero placements, all lengths')

def corner(j):
    test=[(8716,8884,6,34715),(8716,8886,6,34715),(8630,15448,5,8630),
          (10**15,1663,6,34715),(10**15,1664,6,34964),
          (198,None,None,12065),(199,None,None,'unbounded'),
          (3823,10**7,55981,484964),(3827,10**7,56073,485516)]
    for b,R,r,correct in test:
        z=j.query(b,R,r)
        assert z['value']==correct,(z,correct)
        if correct!='unbounded':verify(z)
    # On EF75 the moving match length is 671, so 672 is the final constant length.
    c,=[c for c in j.long if c.m==0xef75 and (c.x,c.y)==(-141,-123)]
    assert c.mobile==(672,6416)
    assert c.score(672,1)==c.score(672,0) and c.score(673,1)==c.score(673,0)+1
    assert c.end(142,673)==0 and c.end(143,673)==1
    for n in range(2):
        z=replay(c.m,c.x-2*n,c.y-2*n,lengths=[671,672,673,674])
        for r in [671,672,673,674]:assert z['N'+str(r)]==c.score(r,n)
    y,=[c for c in j.long if c.p==6]
    for r in (*range(1880,1900),55980,55981,56073,10**30):
        n=max(0,(r-1888+103)//104)
        assert y.end(None,r)==n and y.score(r,n)==6*r+149078
        assert not n or y.score(r,n-1)<y.score(r,n)
        assert y.end(139+2*n,r)==n-1 and y.end(140+2*n,r)==n
    print('PASS radius corners, onset threshold, EF75 at 672/673, Y parity')

def exact(j):
    # Include *both* sides of every change, even if the crossing is non-integral.
    s=(0x6e3e,-141-2*499929,-122-2*499929)
    def long(res,q):
        n=10*q+res
        return (0x4238,-146-2*n,-117-2*n)
    l3=long(3,9958);l4=long(4,9959)
    o=(0x597f,-140-2*499930,-123-2*499930)
    cases=[(104,{s}),(10175668,{s}),(10175669,{l3}),(10362747,{l3}),
           (10362748,{l4}),(10926770,{l4}),(10926771,{s,l4}),
           (10926772,{s}),(11577215,{s}),(11577216,{o}),(10**30,{o})]
    b=630000;R=10**6
    for r,wins in cases:
        a=list(j.possible(b,R,r))
        v=max(z[0] for z in a)
        assert {z[2:5] for z in a if z[0]==v}==wins
        if len(wins)>1:assert v==68961928
        for k in wins:assert replay(*k,lengths=[r])['N'+str(r)]==v
    print('PASS five strict intervals and the tie, endpoints checked by replay')

def extremes(j,t):
    for R in (864,865,1564,1664,1665,1683,1684,10**17,10**17+13):
        q=(R-164)//20
        a=(0x4238,-164-20*q,-135-20*q)
        rs=[None]
        if R>=1564:rs.append(10)
        if R>=1664:rs.extend([5,6,19,20,104,1040*q+7501,1040*q+7502,10**24])
        exp=replay(*a,lengths=[r for r in rs if r is not None])
        assert exp['E']==180588+6912*q
        for r in rs:
            d=j.query(10**50,R,r)
            assert d['value']==exp[d['objective']] and (int(d['mask'],16),d['x'],d['y'])==a
    print('PASS radius-only formulas and their witnesses')
    bounds.cs.reference()
    branches=bounds.get_branches()
    rng=random.Random(20261213)
    for b,R in [(3823,7221),(3823,8885),(5349,8887),(8631,8887),(8717,1664),
                (10000,1665),(3823,15449),(630000,10**6),(10**30,10**31+1)]:
        menu=bounds.value_menu(branches,b,R)
        for r in (5,6,10,11,19,20,103,104,105,672,673,72589,rng.randrange(105,2000000),10**32):
            if bounds.apply_menu(b,R,r):
                assert bounds.leaders(menu,r)[0]==j.query(b,R,r)['value'],(b,R,r)
    print('PASS comparison with the independent 28-endpoint evaluator')
    big=10**45
    Bs=[0,1,2,3,6,198,199,224,225,226,280,281,284,285,333,522,1419,3822,3823,3824,8011,8630,10**19]
    Rs=[0,1,2,7,8,9,137,138,139,140,141,142,145,146,147,159,160,161,209,210,211,512,1663,1664,8886,big,big+1]
    lengths=[1,4,5,6,10,11,18,19,20,21,99,100,103,104,105,241,242,673,1887,1888,1889,55980,55981,56073,10**33,None]
    for i in range(64):
        b,R,r=map(rng.choice,(Bs,Rs,lengths))
        d=j.query(b,R,r)
        assert d['feasible']
        verify(d)
        if r is not None:
            assert j.query(b,None,r)['value']==t.query(b,r)['value']==j.query(b,big,r)['value']
    print('PASS 64 deterministic queries including very large integer inputs')

def main():
    if not __debug__:raise RuntimeError('assertions required')
    inactive()
    j=Joint();t=Table()
    origin(j);corner(j);exact(j);extremes(j,t)
    print('PASS all compact joint checks')

if __name__=='__main__':main()
