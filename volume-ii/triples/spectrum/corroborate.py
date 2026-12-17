"""Compare the exact triple table with the first-stage positive witnesses.
All old progression residues are verified, including an independent check
of their published union measure. Also exercise the public query.
"""
from fractions import Fraction
from math import gcd,lcm
from collections import Counter
from pathlib import Path
import argparse,math,sys
import density
from minimum import Inverse,ROOT,REPO,need
def previous(source,r,a,p):
    yield from ((k,29) for k in source.reductions(r,a,p))
    if (r,a,p) in (source.late_query.closed()|source.west_query.closed()):
        yield 0,1
        return
    for step,table in source.alt_query.classes(r).items():
        g=gcd(step,p)
        m=step//g
        for z,(base,idx) in table.items():
            if (z-a)%g:continue
            t=(base-a)//g*pow(p//g,-1,m)%m
            if a+p*t<base:t+=m*((base-a-p*t-1)//(p*m)+1)
            need(a+p*t>=base and (a+p*t-base)%step==0)
            yield t,m
def covers(rows,k):
    return any(k==a if not d else k>=a and (k-a)%d==0 for a,d in rows)
def measure(rows):
    return density.density({(d,a%d) for a,d in rows if d})
def agreement(model):
    s=model.old.supplements
    C=Counter();records=[];oldgap=Fraction(0);allgap=Fraction(0);newgap=Fraction(0)
    begin=[];miss=[]
    for k,row in enumerate(model.table.targets):
        r,a,p=row
        old=set(previous(s,r,a,p))
        h=model.table.cases[k]
        current={(a,d) for a,d,j,*_ in h}
        v=measure(old)
        current_q=measure(current)
        both=measure(old|current)
        oldgap+=v/p;allgap+=both/p;newgap+=current_q/p
        C['old residue rows']+=len(old)
        C['old delayed']+=sum(bool(b>=d) for b,d in old)
        if v and not both:C['newly closed']+=1
        if not v:C['old closed']+=1
        if not both:C['union closed']+=1
        # If the new rows miss an old progression, the periodic tails
        # differ in density, or a delayed onset creates a finite hole.
        end=max([-1]+[u-d for u,d in current if d])
        if current_q!=both or any(covers(old,x) and not covers(current,x) for x in range(1+end)):
            miss.append(k)
        v0=covers(old,0);v1=covers(current,0)
        first=s.witness(r,a)
        need(v0==(first is not None),row)
        C['both first' if v0 and v1 else 'old first only' if v0 else
          'new first only' if v1 else 'neither first']+=1
        if v1 and not v0:begin.append((a,r,k))
        for x in {0,1,2,29,1000031}:
            need(covers(old,x)==bool(s.witness(r,a+p*x)),r,a,p,x)
    path=model.old.ROOT/'triple'/'combined.txt'
    exact=next(line.split()[1] for line in path.read_text().splitlines() if line.startswith('density '))
    need(Fraction(exact)==oldgap)
    need(C['old closed']==35 and C['both first']+C['old first only']==101)
    print('old vs new',dict(C))
    print('first additional witnesses (n,r,row)',sorted(begin)[:8])
    print('uncovered parents from old table',len(miss),miss[:18])
    for t,b in zip(('old','current','intersection of gaps'),(oldgap,newgap,allgap)):
        print(t,b,format(float(b),'.15g'))
    if model.table.complete:
        need(not miss and allgap==newgap)
        print('all old witnesses implied by the new table')
    else:print('PARTIAL. Positive solutions only.')
def probes(model):
    C=Counter()
    for k,(r,a,p) in enumerate(model.table.targets):
        h=model.table.cases[k]
        # Include a large index so that a finite-only approximation or
        # a machine-integer overflow would be visible.
        x=10**165+43
        batch={0, 11, x}
        if h:
            b,d=h[0][:2]
            batch.update([b,b+d,b+x*d])
        for i in sorted(batch):
            n=a+p*i
            ans=model.construct(r,n)
            g=model.uniform(n)
            need(ans['r']==r and ans['n']==n and ans['mass']==len(ans['sites']))
            if model.table.complete:
                need(ans['minimum_proved'] and g['lower']==g['upper']==ans['mass'])
            if model.table.search(k,i) is not None:
                need(ans['mass']==g['lower']==g['upper']==3 and ans['minimum_proved'])
            C[ans['mass'],bool(ans['minimum_proved'])]+=1
    inside=[]
    for r,n in [(5,0),(5,11),(10,12021),(39,78),(297,381637),(46,1000000),
                (104,415901),(109,10**120),(10**100+1,10**100+156)]:
        owner=model.table.parent(n)
        if owner and owner[1]==r:inside.append((r,n,owner[0]))
        z=model.construct(r,n)
        need(z['minimum_proved'] and z['mass']==len(z['sites']))
    need(inside==[(297,381637,11)],inside)
    print('query counts',sorted(C.items()),'outside table',9-len(inside),'known inside',inside)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--advance',type=Path,default=REPO)
    p.add_argument('--table',type=Path,default=ROOT)
    p.add_argument('--queries',action='store_true')
    a=p.parse_args()
    model=Inverse(a.advance,a.table)
    agreement(model)
    if a.queries:probes(model)
if __name__=='__main__':main()
