"""Sharp finite prefix for the common-maximizer problem at every exact cost.

Verifies the last possible obstruction at cost 7172, plus the five other
ordinary costs above 5947. With --replay it simulates the six large
witnesses directly at their given anchors and the critical ray through
its six insertions. The short-window and inverse certificates are inputs.
"""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import sys
import direct
from inverse import CounterObserver, STRIPS, HERE, check, rows
from onsets import emit,csvtext

R=1279366
UPPER=(6266,6316,6321,6622,7172,8011)


def critical_ray(cs):
    signature=None
    for n in range(7):
        rec=cs.run(0x6F7C,-140-2*n,-123-2*n,267238+104*n,22,1,n+1,104,31,False)
        costs,mat=cs.measure(rec.word)
        check((costs[5],costs[104])==(7172,260926) and mat==[(9977,9977+6415+104*n)],
              ('critical ray',n))
        if n==0:
            root=rec
            cycles=cs.cycles(rec,1,ordinary=True)
            check([(c.first,c.shift,c.span()) for c in cycles]==[(1,1,2)],'critical cycle')
        if n>=2:
            gaps=cs.locate(rec,root,cycles,mat)
            if signature is not None:check(signature==gaps,'critical-ray gaps')
            signature=gaps
            if n==5:check(n+1-cycles[0].span()>=4,'critical core length')
    print('PASS. The critical ordinary ray has a single growing standard interval.')


def observations(large):
    sys.path.insert(0,str(STRIPS))
    import check_strips as cs
    cs.reference()
    critical_ray(cs)
    W=bytes(map(int,cs.W))
    observer=CounterObserver(W)
    for b,root in sorted(large.items()):
        mask,x,y,e,delay=root
        A=220*b-37653
        n=(A-e)//delay+1
        t=e+n*delay
        pre,tile=direct.simulate(mask,x-2*n,y-2*n,t)
        costs,intervals=observer.measure(pre+tile,t)
        check(costs[0]==b,('replayed fibre',b))
        value=t-sum(max(0,z-R+1) for z in intervals)
        if b==7172:
            # A direct full-string test, in addition to maximal intervals.
            direct.W=W
            check(direct.missing(pre,tile,R-1)==A and direct.missing(pre,tile,R)==A+1,
                  'critical full-word search')
        yield b,mask,x-2*n,y-2*n,n,t,A,max(intervals,default=0),value


def audit(data,do_replay,write):
    counts={int(z['N5']):int(z['ordinary']) for z in rows(data/'counts.csv.gz')}
    levels={b:n for b,n in counts.items() if n}
    check(len(levels)==3158 and min(levels)==199 and max(levels)==8011,'ordinary domain')
    check(sorted(b for b in levels if b>5947)==list(UPPER) and all(levels[b]==1 for b in UPPER),
          'upper ordinary support')
    maximum=max(int(z['max_base_E']) for z in rows(Path('data/shapes.csv.gz')) if z['group']=='4x4')
    check(maximum==320197,'maximum base onset')
    low=json.loads((data/'exact-laws.json').read_text(encoding='ascii'))
    check([low[str(r)]['exact_from'] for r in range(6,11)]==[285,280,299,280,280],
          'short-window exact thresholds')
    seen=set()
    for z in rows(data/'exact-winners.csv'):
        b,r,e=int(z['b']),int(z['r']),int(z['E'])
        check(z['type'] in ('P','V') and e<=max(maximum,220*b-37653),
              ('short-window winner onset',b,r))
        seen.add((b,r))
    check(seen=={(b,r) for r in range(6,11) for b in range(low[str(r)]['exact_from']+1)},
          'short-window coverage')
    large={}
    encountered=set()
    for z in rows(data/'representatives.csv.gz'):
        b,k,d=map(int,(z['N5'],z['k'],z['d5']))
        if k==1 and d==0:
            m,x,y,e,delay=map(int,(z['mask'],z['x'],z['y'],z['E'],z['delay']))
            check(0<delay<=624 and e<=maximum,'ordinary representative')
            encountered.add(b)
            if b>5947:
                check(b not in large,'duplicate upper ray')
                large[b]=(m,x,y,e,delay)
    check(encountered==set(levels) and sorted(large)==list(UPPER),'representative coverage')
    # Any short-window maximizer at a lower infinite fibre has onset <= A.
    # Take the first level strictly above A on an ordinary ray. Its E is
    # <= A+624, hence N_R=E.
    A=max(maximum,220*5947-37653)
    check(A==1270687 and A+624+104<R,'lower fibres')
    name='cutoff-witnesses.csv'
    if do_replay or write:
        certificate=list(observations(large))
        head='N5 mask x y level E target_E longest_match N_R'.split()
        emit(data,name,csvtext([head,*certificate]),write)
    else:
        certificate=[tuple(map(int,z.values())) for z in rows(data/name)]
    check(tuple(z[0] for z in certificate)==UPPER,'witness coverage')
    for b,m,x,y,n,e,target,L,w in certificate:
        m0,x0,y0,e0,d=large[b]
        check((m,x,y,e)==(m0,x0-2*n,y0-2*n,e0+n*d) and target==220*b-37653,
              ('witness level',b))
        check(e-d<=target<w<=e, ('strict win',b))
        if b==7172:
            check(L==6415+104*n and w==target+1==e-(L-R+1),'critical interval')
        else:
            check(L<R and w==e,'large witness saturation')
    # At the critical cost the short and long positive competitors have
    # been excluded by the positive-ray theorem. Every isolated point
    # loses at lengths >=11 already by the finite onset bound.
    b=7172
    check(large[b]==(0x6F7C,-140,-123,267238,104),'critical root')
    coeff=next(z for z in rows(STRIPS/'budget-coefficients.csv') if z['r']=='11')
    target11=int(coeff['dV'])*b+int(coeff['intercept'])
    check(target11==408778>maximum>260926,'medium lengths')
    intercept=267238-6415-1
    root=116*b-14489
    saturated=220*b-37653
    check((intercept,root,saturated)==(260822,817463,1540187),'critical coefficients')
    check(root>intercept and saturated-root<R-1 and saturated-intercept==R-1,
          'sharp endpoint')
    print('PASS. Uniform prefix for exact costs: lengths 6 through',R)
    print('Cost 7172 preserves its common winner through',R-1,'and loses it at',R)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--replay',action='store_true')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    audit(a.data,a.replay,a.write)
