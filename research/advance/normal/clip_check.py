"""Deterministic comparison of the compact graph and direct count formula."""
from clip import *
from check import mask
from gaps import trace,lift
for seed in ([],[(0,0)],[(-145,-117)],mask(3)):
    ref=lift(seed,[],*trace(seed,limit=500000))
    for b in sorted(set([0,ref.count(9)-1,ref.count(9),ref.count(21),
                         ref.count(100),ref.entry-1,ref.entry])):
        out=profile(seed,b)
        assert out['entry']==min(b+1,ref.entry)
        for k in list(range(9,100))+[104,105,5000,b+21,b+22,10**75]:
            assert value(out,k)==min(b+1,ref.count(k))
        assert out['affine'][-1][0]<=b+21
        assert ref.entry<=last_step(seed,9,max(ref.entry,b))
    print('mass',len(seed),'entry',ref.entry)
for b in (66000,150000,1000000):
    point=mask(10**60)
    q=normal(point,b)
    assert q==normal(q,b) and q!=point
    a=profile(point,b)
    c=profile(q,b)
    assert a==c
    assert a['entry']==b+1 and value(a,9)==65999
    assert value(a,10**70)==b+1
    print('ceiling',b+1,'breakpoints',len(a['affine']))
print('PASS')

