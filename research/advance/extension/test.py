"""Regression tests mixing the exact and ceiling menus with fresh ant replays."""
from menu import *
from random import Random
from itertools import chain
from collections import Counter
from invert import preimage,records
sys.path.insert(0,str(HERE.parents[1]/'tools'))
sys.path.insert(0,str(HERE.parent/'global'))
import placement
from query import Table

def run():
    if not __debug__:raise RuntimeError('enable assertions')
    square=Table()
    extended=Table(DATA/'surface')
    rng=Random(14529179)
    tally=Counter()
    table_rows=[]
    # Compare the at-most menus to the completely separate univariate sweep.
    for m in (False,True):
        budgets=[0,1,3,7,8,9,10,199,225,226,227,271,280,281,285,299,300,1990,2701,2702,
                 3823,5731,7172,8255,8631,8771,10**35]
        lengths=[6,7,8,9,10,11,19,20,21,44,45,103,104,1273,1376,43423,51654,51753,10**31]
        for b in budgets:
            for r in rng.sample(lengths,6):
                v=query(b,r,square=m)
                q=(square if m else extended).query(b,r)
                assert q['value']==v['value'],(v,q)
                tally['no_radius']+=1
        # In a small range independently accumulate ALL exact rows, including zero.
        for R in (0,7,8,15,142,None):
            for r in (1,5,8,18,20,61,104,None):
                best=-1
                for b in range(23):
                    v=query(b,r,R,square=m,exact=True)
                    if v['feasible']:best=max(v['value'],best)
                    if b in (0,2,8,10,22):
                        w=query(b,r,R,square=m)
                        assert best==w['value'],(w,best)
                        tally['prefix']+=1
    # Long ramps and both coordinate parities. A separate interpreter
    # reconstructs each ant without reading any of the tables.
    for b,r,R,exact,m in [
        (8,10,None,True,False),(33,8,None,True,False),(225,10**40,None,True,False),
        (2701,51654,8179,False,False),(2701,51753,None,False,False),
        (5731,10**36,10**35,True,False),(5731,None,10**60,True,False),
        (7172,1279366,None,True,False),(8255,6,89,True,False),
        (8630,19,11,False,True),(8011,1000000,None,True,True),
        (10**37,10**40,None,True,True),(10**36,10**39,10**36,False,False),
        (630000,10926771,1000000,False,False),(27227,449462,8644,False,False),
        (0,104,0,True,False),(0,1,0,True,False)]:
        ans=query(b,r,R,exact=exact,square=m,replay=True)
        assert ans['replayed']
        tally['replay']+=1
    for _ in range(125):
        b=rng.choice((8,33,225,226,227,280,281,3795,5109,5110,5731,5732,8011,8255,8631,rng.randrange(9342)))
        R=rng.choice((None,None,0,8,11,75,89,142,1503,8179,8630,10**6))
        r=rng.choice((1,5,6,8,10,11,12,19,20,21,45,104,1376,10**11,None))
        ans=query(b,r,R,exact=rng.choice((True,False)),replay=True)
        if ans.get('replayed'):tally['replay']+=1
        elif not ans['feasible']:tally['infeasible']+=1
        else:
            w=ans['ray']
            assert ans['value']=='unbounded' and r==R==None
            for n in (0,10**20):
                z=placement.query(int(w['mask'],16),w['x']-2*n,w['y']-2*n,
                                   width=int(w['group'].split('x')[0]))
                assert z['N5']==w['N5'] and z['E']==w['E']+n*w['step_E']
            tally['unbounded']+=1
    # The unreduced high-cost inversion never uses winning representatives.
    d=records()
    for b in (5109,5110,5731,5732,5947,6622,7172,8011,8255,8605,8631,10**26):
        for z,i in d.eligible(b):
            n=(10**15 if z.ordinary else i)
            m,x,y,e=z.placed(n)
            group,h=meta(m)
            for r in (6,10,11,19):
                sol=preimage(b,r,z.score(r,n),e,d)
                assert dict(kind='point',group=group,mask=f'0x{h:04X}',x=x,y=y) in sol
                if b>=5110:assert len(sol)==1
                tally['inverse']+=1
    assert len(preimage(5109,6,20145,187089,d))==2
    print('PASS',dict(sorted(tally.items())))
if __name__=='__main__':run()
