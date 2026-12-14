"""Independent checks of the six-cycle competitor and the crossing margins.

Run 'python check_six.py' for the local replay and inequality checks.
Add '--census PATH_TO_DATA' to reaggregate the original census tables.
The latter verifies aggregate arithmetic only, not the underlying exclusions.
"""
import argparse
import csv
import gzip
from pathlib import Path

import check_strips as cs

B0=3823
E0=(320197,267238,180936,303350,248584,195472,174156)
L=(1887,3078,3792,4949,4951,6415)
MARGIN5=(823811,801425,945754,46503,33152,11531)
COUNT=(57856,1740216,84866,7435,410,14,1)
RINGS=((1,1,2),(22,-1,3),(55,1,2),(86,-1,2),(105,1,2),(126,-1,3))
require=cs.require

def replay():
    cs.reference()
    signature=None
    for n in range(8):
        e=174156+624*n
        rec=cs.run(0x597F,-140-2*n,-123-2*n,e,80,1,n+1,624,158)
        counts,mat=cs.measure(rec.word)
        require((counts[5],counts[10],counts[104])==(3823,78877,149701),"six-cycle counts")
        require(sorted(b-a for a,b in mat)==[104]+[s+104*n for s in L],"long matches")
        if n==0:
            root=rec
            rings=cs.cycles(rec,1,ordinary=True)
            require(tuple((a.first,a.shift,a.span()) for a in rings)==RINGS,"spans")
        if n>=3:
            sig=cs.locate(rec,root,rings,[(a,b) for a,b in mat if b-a>104])
            if signature is not None:
                require(sig==signature,"fixed gaps")
            signature=sig
            if n==6:
                require(min(n+1-a.span() for a in rings)>=4,"interior turns")
    require(E0[6]-sum(s+1 for s in L)==149078,"intercept")
    print('PASS. 0x597F: eight replays, six lifted cycles, growing matches and one of length 104.')

def margins():
    # S=116B+r-14489, T=149078+6r.  The crossing r=t5/5 separates
    # a decreasing difference S-U_p and an increasing difference T-U_p
    # for every remaining branch type U_p with 1<=p<=5.
    t5=116*B0-163567
    require(t5==279901 and 5*105<t5<5*(104*B0-23164),"crossing order")
    require(116<5*104,"crossing precedes saturation")
    for p,U in enumerate(E0[:6]):
        z=5*(149078-U-p*1456)+(6-p)*t5
        require(z==MARGIN5[p] and z>0,("margin",p,z))
        # For p=0 the worst point is r=104, not the crossing.
        if p==0:
            require(116*B0+104-14489>U,"finite cases")
        print(f'p={p}: five times the margin at the crossing = {z}')
    print('PASS. Strict exclusion of the finite and remaining ordinary competitors at r>=104.')

def bounds(data):
    count=[0]*7
    onset=[0]*7
    with gzip.open(data/'shapes.csv.gz','rt',encoding='ascii') as f:
        for row in csv.DictReader(f):
            if row['group']=='4x4':
                count[0]+=1
                onset[0]=max(onset[0],int(row['max_base_E']))
    with gzip.open(data/'branches.csv.gz','rt',encoding='ascii') as f:
        for row in csv.DictReader(f):
            if row['group']!='4x4' or int(row['extra']):
                continue
            inc=int(row['delay'])
            p=inc//104
            require(1<=p<=6 and 104*p==inc and int(row['k'])==1,"ordinary type")
            count[p]+=1
            onset[p]=max(onset[p],int(row['E']))
            if p==6:
                identity=tuple(int(row[a]) for a in ['mask','bx','by','c','all','cross'])
                require(identity==(0x597F,-140,-123,80,624,158),"six-cycle identity")
    require(tuple(count)==COUNT and tuple(onset)==E0,("ordinary roots",count,onset))
    print('PASS. Aggregate census bounds and the unique six-cycle root.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--census',type=Path)
    args=p.parse_args()
    if args.census is not None:
        bounds(args.census)
    replay()
    margins()

