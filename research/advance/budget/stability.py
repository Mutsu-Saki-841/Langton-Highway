"""Sharp eventual runner-up identities and margins under an N5 budget.

Uses exact-cost caps on singletons after excluding the target at that same
cost, plus the primary co-winner file for all earlier costs and ordinary
rays.  Positive rays are optimized by their last feasible level.
"""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
from frontier import read, require, expected, HERE
from onsets import emit, csvtext


# A record (score, multiplicity, first mask/x/y), or None.
# Multiplicity -1 denotes infinitely many optimizers.
def better(a,b):
    if a is None:return b
    if b is None:return a
    if a[0]!=b[0]:return max(a,b)
    return (a[0], -1 if min(a[1],b[1])<0 else a[1]+b[1], min(a[2],b[2]))


def runner(r,b):
    return (0x1437,437-2*b,463-2*b) if r<=8 else expected(b-1)


def solve(data):
    rows=read(data)
    growth=[z for z in rows if z.kind() in 'VG']
    target,=[z for z in growth if z.mask==0x453A]
    y,=[z for z in growth if z.mask==0x1437]
    require(y[:3]==runner(6,290) and y.b==290,'runner root')
    with (data/'alternates.csv').open('r',encoding='ascii',newline='') as f:
        it=csv.reader(f)
        next(it)
        alt={}
        for line in it:
            n,r,v,count,m,x,z=map(int,line)
            require((n,r) not in alt and count>0 and (m,x,z)!=expected(n),'alternate competitor')
            alt[n,r]=(v,count,(m,x,z))
    require(len(alt)==285*5,'alternate rows')
    certificate=json.loads((data/'thresholds.json').read_text(encoding='ascii'))
    report={}
    cells=[('r','B','best','second','gap','second_multiplicity','mask','x','y')]
    for r in range(6,11):
        primary=certificate[str(r)]
        start=primary['first_permanent_unique']
        slope,C=primary['slope'],primary['constant']
        gap=min(slope,C-(y.score(r)-slope*y.b))
        require((y.score(r)-slope*y.b==C-gap)==(r<=8),'runner identity')
        for z in growth:
            require(z.inc[r-5]<=slope*z.inc[0],'invalid growth slope')
            if z!=target and (r>8 or z!=y):
                require(z.score(r)-slope*z.b<C-gap,'positive runner competitor')
        require(gap==[3,15,11,36,47][r-6],'gap')
        fixed={}
        other={}
        direct={}
        for z in rows:
            if z.kind() not in 'POI':continue
            v=(z.score(r),1 if z.kind()=='P' else -1,z[:3])
            fixed[z.b]=better(fixed.get(z.b),v)
            if z.kind()!='P':
                other[z.b]=better(other.get(z.b),v)
            elif z[:3]!=expected(z.b):
                direct[z.b]=better(direct.get(z.b),v)
        # When X_b is not a sole exact-b winner the alternate bound is
        # determined by the original reduction. Otherwise the fresh run
        # supplies the missing runner-up cap and its multiplicity.
        for b in range(285):
            a=alt[b,r]
            d=direct.get(b)
            require(d is None or d[0]<=a[0],'wrong alternate cap')
            if d and d[0]==a[0]:
                # A retained row might only have placed for a different
                # length, so it need not contain every tie at this level.
                require(d[1]<=a[1] and d[2]>=a[2],'alternate tie')
            if fixed[b][0]==a[0] and fixed[b][1]>0:
                require(d==a,'alternate ties at the primary cap')
            if fixed[b][0]>a[0] and b not in other:
                require(fixed[b][1:]==(1,expected(b)),'alternate left out a winner')
            require(fixed[b][0]>=a[0],'alternate exceeds primary cap')
        safe=max(y.b,target.b+1,(max(q[0] for q in fixed.values())-C+gap)//slope+1)
        prefix=None
        equal=unique=start
        smallest=None
        sweep={}
        for b in range(safe+1):
            if b>=start:
                q=better(prefix,better(alt[b,r],other.get(b)) if b<285 else fixed.get(b))
                for z in growth:
                    t=(b-z.b)//z.inc[0]-int(z==target)
                    if t>=0:
                        u=z.shifted(t)
                        q=better(q,(u.score(r),1,u[:3]))
                value=slope*b+C
                require(q and q[0]<value,'runner cap disproves uniqueness')
                row=(r,b,value,q[0],value-q[0],q[1],*q[2])
                sweep[b]=row
                if smallest is None or row[4]<smallest[4]:smallest=row
                if row[4]!=gap:equal=b+1
                if row[4]!=gap or q[1]!=1 or q[2]!=runner(r,b):unique=b+1
            prefix=better(prefix,fixed.get(b))
        require(start<=equal<=unique<=safe,'runner tail')
        for b in range(start,unique+1):cells.append(sweep[b])
        report[r]=dict(best_from=start,second_value_from=equal,second_unique_from=unique,
            tail_margin=gap,second_intercept=C-gap,second_slope=slope,
            first_permanent_row=sweep[unique],
            previous_row=sweep.get(unique-1),
            smallest_margin_row=smallest)
        print('r',r,'runner gap',gap,'value/identity from',equal,unique,
              'minimum gap after winner stabilizes',smallest[4],'at',smallest[1])
    return cells,dict(row_fields=list(cells[0]),lengths=report)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    cells,report=solve(a.data)
    emit(a.data,'stability.csv',csvtext(cells),a.write)
    emit(a.data,'stability.json',json.dumps(report,sort_keys=True,indent=2)+'\n',a.write)


if __name__=='__main__':
    main()
