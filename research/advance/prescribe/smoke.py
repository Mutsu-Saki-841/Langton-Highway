"""Boundary, inverse and direct-replay tests of the public exact-target interface."""
from total import *
from collections import Counter
from random import Random
from ribbons import step,recorded,START
from finite import pointers,lines
import struct

def run():
    stats=Counter()
    for n in range(211):
        u=uniform(n)
        check(u['lower']==u['upper'] and u['upper']<=budget(n))
        for r in range(5,n+22):
            row=construct(r,n)
            check(row['mass']<=u['upper'] and
                  (r!=u['critical_window'] or row['mass']==u['upper']))
            check(row['minimum_proved'])
            if r>=n+12:check(row['mass']==u['entry_minimum'])
            stats['small']+=1
    from pair_query import motions
    moving=motions(1)+motions(2)
    check(max(len(w[5])for w in moving)==5 and max(w[1]for w in moving)<=267793)
    check(len(two())==3354)
    u=[uniform(n)for n in range(18000)]
    check(all(a['lower']==a['upper'] for a in u))
    check([a['n']for a in u if a['upper']==2]==sorted(two()))
    check(u[9977]['upper']==3 and u[9977]['entry_minimum']==0)
    check(max(a['upper']-a['entry_minimum']for a in u)==3)
    check(all(n in records(r)[1] or n in records(r)[2] for n in two()for r in range(5,11)))
    print('proved values or intervals through 17999',sorted(Counter(
        (a['lower'],a['upper'])for a in u).items()))
    group=read();scores=recorded()
    huge=10**120
    for r in [*range(5,START+1),202,3146,3147,17888,10**8,huge]:
        t=base(r)
        edge=(55*r+540800)//26
        cases=[211,212,t-1,t,t+1,t+50,huge+97]
        if edge>=t+1:cases.extend([edge-1,edge,edge+1])
        if r>=START:
            cases.extend([t+j for j in range(116)])
        for n in cases:
            row=construct(r,n,True)
            check(row['mass']<=4)
            if n>=t:
                q=row['row'];m=row['copies'];a=group[q]
                check(n==a.cost(scores[q],m,r) and a.E+220*m==row['entry'])
            e=row['entry']
            R=max(abs(i) for p in row['sites'] for i in p)
            check(e<=220*n-30689 and R<=2*n-354 and 110*R<=e+694)
            check(step(r)*e<=220*n+24178 and step(r)*R<=2*n+556)
            stats['geometric']+=1
    rng=Random(10577)
    probes=[(5,0),(5,2949),(5,199),(6,885),(6,9104),(7,55),
            (10,4542),(13,17999),(16,22000),(35,78),(39,78),
            (95,2258),(201,49999),(201,50000),(13888,50185),
            (10**18,210),(10**45,50126),(10**45,9977)]
    probes.extend((r,base(r)+rng.randint(-5,250))for r in [5,6,10,11,15,17,25,26,45,46,200,201,202])
    for j in range(21):probes.append((rng.randint(5,1600),rng.randint(211,51500)))
    for r,n in probes:
        for cert in (False,True):
            row=construct(r,n,cert)
            check(cert or len(row['sites'])<=uniform(n)['upper'])
            result=simulate(row)
            check(result['visited_initial']==row['mass'])
            stats['replayed']+=1
            stats['steps']+=result['steps']
    from three_case import GAPS
    covered={11:310400,46:261355,66:74005,68:133639,183:176557,297:381636,
             120:110723,118:128367,105:261500,250:268873,1412:450000,1413:320000}
    for r,n in covered.items():
        row=construct(r,n)
        check(row['minimum_proved'] and row['mass']<=3)
        stats[row['method']]+=1
        check(simulate(row)['visited_initial']==row['mass'])
    for r,e,d in (tuple(map(int,s.split()))for s in GAPS.read_text().splitlines()):
        for n in (e,e+d,e+huge*d):
            u=uniform(n)
            case=construct(r,n)
            check(u['lower']==case['lower_bound']==3 and u['upper']==case['mass'])
            if case['minimum_proved']:
                check(u['unresolved_windows']==[] and case['mass']==3)
            else:
                check(u['unresolved_windows']==[r] and case['mass']==4)
            stats['baseline '+case['method']]+=1
        for t in (r-1,r+1):check(construct(t,e)['mass']<=3)
    for r,n in ((56,212),(57,212),(13,2),(14,2),(297,381637),(415,381873),(46,626135),
                 (104,145750),(105,145750),(1100,104987),(2100,130900),(12001,286577)):
        row=construct(r,n)
        check(simulate(row)['visited_initial']==row['mass'])
        stats['boundaries']+=1
    for r,n in [(4,100),(5,-1),(1.0,0),(6,True)]:
        try:construct(r,n)
        except ValueError:continue
        raise RuntimeError('input validation')
    print('PASS',dict(stats))

if __name__=='__main__':run()
