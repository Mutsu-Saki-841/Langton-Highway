"""Least period of the eventual set of targets requiring four sites.
Works with arbitrary progression starts. Compares translations of residue
sets by exact densities. The denominator bound skips expensive shifts.
"""
from functools import lru_cache
from pathlib import Path
from math import gcd,lcm
from collections import Counter
from fractions import Fraction as F
import argparse,sys
from minimum import Table,ROOT,REPO,need
from density import density,parts
# Write residues as (modulus,residue), in contrast to the archive.
def pull(a,p,v,m):
    """t such that a+p*t == v mod m, or None."""
    g=gcd(m,p)
    if (v-a)%g:return None
    q=m//g
    return q,(v-a)//g*pow(p//g,-1,q)%q
def shifted(a,p,delta,rows):
    # Pull back each parent and each forbidden class under a+p*t+delta.
    parents=set();blocked=set()
    for v,m,I,s in rows:
        hit=pull(a+delta,p,v,m)
        if hit is None:continue
        parents.add(hit)
        for q,h in I:
            z=pull(a+delta,p,v+h*m,q*m)
            if z:blocked.add(z)
    return parents,blocked
def trial(delta,rows):
    # Inject a set into itself by translation mod the known period.
    # Containment is enough because the residue space is finite.
    used=0
    for a,p,I,s in rows:
        if not delta%(s*p):continue
        used+=1
        parents,blocked=shifted(a,p,delta,rows)
        if (1,0) not in parents:
            if not parents or density(I|parents):return False,(a,p,"parent")
        if not blocked<=I and density(I|blocked)!=density(I):
            return False,(a,p,"covered")
    return True,used
def indicator(rows,n):
    for a,p,I,s in rows:
        q,t=divmod(n-a,p)
        if not t:return not any(q%d==h for d,h in I)
    return False
def test(tab):
    rows=[];total=F();L=1
    for k,(r,a,p) in enumerate(tab.targets):
        I={(d,h%d) for h,d,*_ in tab.cases[k] if d}
        q=density(I)
        if q:
            period=lcm(*(d for d,h in I))
            total+=q/p;L=lcm(L,p*period)
            rows.append((a,p,I,period))
    print('positive parents',len(rows),'period multiple',L)
    D=total.denominator;need(L%D==0)
    ratio=L//D
    print('quotient by reduced density denominator',ratio)
    # All factors arise in the parent steps or the output index steps;
    # never attempt to factor the enormous denominator itself.
    primes={z for a,p,I,s in rows for z,j in parts(p)}
    for a,p,I,s in rows:
        for d in {d for d,h in I}:primes.update(z for z,v in parts(d))
    layers=0
    for prime in sorted(primes):
        while not ratio%prime:
            ok,flag=trial(L//prime,rows)
            print('try',prime,ok,flag)
            if not ok:break
            L//=prime;ratio//=prime;layers+=1
    need(L==D*ratio)
    for p in primes:
        while not ratio%p:ratio//=p
    need(ratio==1)
    print('removed factors',layers,'least period',L)
    print('digits',len(str(L)),'distinct primes',sum(not L%p for p in primes))
    # For n>7501, outside the residual parents U(n)=3. Until the
    # final delayed or sporadic term compare the residue extension.
    two=list(map(int,(tab.source/'prescribe'/'two.txt').read_bytes().split()))
    need(len(two)==3354 and max(two)==7501)
    last=7501;diff=[]
    for k,(r,a,p) in enumerate(tab.targets):
        end=max([-1]+[h-d for h,d,*_ in tab.cases[k]])
        # t<0 is not part of this parent in the forward problem.
        for t in range((7501-a)//p+1,end+1):
            n=a+p*t
            if indicator(rows,n)!=(t>=0 and tab.search(k,t) is None):
                diff.append((n,r,t));last=max(last,n)
    print('finite discrepancies above 7501',len(diff),'last',sorted(diff)[-5:])
    print('least onset U',last+1)
    return L,total,rows,last
def validate():
    import random
    rng=random.Random(1411)
    for i in range(120):
        p=rng.randrange(1,6)
        rows=[];size=1
        for a in range(p):
            t=rng.randrange(1,4)
            for b in range(t):
                I={(u,rng.randrange(u)) for u in rng.choices([1,2,3,4,6,8],k=rng.randrange(4))}
                if not density(I):continue
                m=lcm(*(j for j,h in I))
                rows.append((a+b*p,p*t,I,m));size=lcm(size,m*p*t)
        s=[indicator(rows,h) for h in range(size)]
        for l in {1,size,rng.randrange(1,size+1),size//2,size//3}:
            need(trial(l,rows)[0]==(s==s[l:]+s[:l]),rows,l)
    print("120 direct tests of translation invariance")
if __name__=='__main__':
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--advance',type=Path,default=REPO)
    parser.add_argument('--table',type=Path,default=ROOT)
    parser.add_argument('--self-test',action='store_true')
    a=parser.parse_args()
    if a.self_test:validate()
    tab=Table(a.advance,a.table);tab.source=a.advance
    if not tab.complete:print("PARTIAL input. Arithmetic experiment, not a minimum claim.")
    test(tab)
