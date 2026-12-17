"""Least eventual period by explicit separation, independent of density.

We test each prime divisor using ordinary integers. If all one-prime
reductions fail, the submitted period is minimal. If a reduction succeeds,
a separate congruence cover check verifies the resulting upper bound.
"""
from collections import defaultdict
from pathlib import Path
from functools import lru_cache
from math import gcd,lcm
import argparse,sys,random,hashlib
from moduli import D,PARENTS,check,factors,read_table

def clauses(A):
    return tuple(sorted((m,frozenset(a)) for m,a in A.items() if a))

def contains(z,A):
    return any(z%m in v for m,v in A)

def restrict(x,y,A):
    # Return classes in u forbidden by x+y*u in A.
    B=defaultdict(set)
    for d,S in A:
        g=gcd(d,y)
        if d==g:
            if x%d in S:return ((1,frozenset({0})),)
            continue
        q=d//g;inv=pow(y//g,-1,q)
        U=B[q]
        U.update(((v-x)//g*inv)%q for v in S if not (v-x)%g)
        if len(U)==q:return ((1,frozenset({0})),)
    return clauses(B)

@lru_cache(maxsize=4000)
def gap(A):
    # Find an uncovered integer, or prove that every integer is covered.
    if any(len(c)==n for n,c in A):return None
    for i in range(64):
        if not contains(i,A):return i
    # Split modulo the smallest modulus. On every surviving branch
    # this modulus disappears. The other moduli only get smaller.
    d,S=A[0]
    for u in range(d):
        if u in S:continue
        q=gap(restrict(u,d,A))
        if q is not None:return u+d*q
    return None

def free(x,y,A):
    # Fast branch. A short unsuccessful scan never proves coverage.
    if any(y%d==0 and x%d in S for d,S in A):return None
    for n in range(x,x+1024*y,y):
        if not contains(n,A):return n
    t=gap(restrict(x,y,A))
    return None if t is None else x+y*t

def pull(x,y,a,m):
    # x+y*t = a mod m
    g=gcd(y,m)
    if (a-x)%g:return None
    q=m//g
    return ((a-x)//g*pow(y//g,-1,q)%q,q)

class Extension:
    def __init__(self,par,cases):
        self.all=[];self.atoms=set();self.common=1
        for (_,a,p),rows in zip(par,cases,strict=True):
            tab=defaultdict(set)
            for h,d in rows:
                if d:tab[d].add(h%d)
            I=clauses(tab)
            if any(len(S)==d for d,S in I):continue
            f=p*lcm(*(d for d,S in I))
            self.all.append((a,p,I,f))
            self.common=lcm(self.common,f)
            for m in (p,*tab):
                self.atoms.update(q for q,z in factors(m))
        self.primes=sorted(self.atoms)
        self.split=sorted(self.all,key=lambda row:row[3],reverse=True)

    def yes(self,n):
        for a,p,I,f in self.all:
            k,v=divmod(n-a,p)
            if not v:return not contains(k,I)
        return False

    def witness(self,s):
        # An outgoing point n is enough. A translation is injective on
        # the finite residue circle, so there can be no strict inclusion.
        for a,p,I,f in self.split:
            if s%f==0:continue
            if s%p==0:
                b=s//p
                for d,B in I:
                    if b%d==0:continue
                    for v in sorted(B):
                        k=(v-b)%d
                        if k in B:continue
                        t=free(k,d,I)
                        if t is not None:return a+p*t
                continue
            # A shift to a different parent, or to the exterior.
            y=a+s;other=[]
            for z,m,G,f0 in self.all:
                hit=pull(y,p,z,m)
                if hit is not None:other.append((hit,z,m,G))
            parents=defaultdict(set)
            for (k,d),z,m,G in other:parents[d].add(k)
            missing=gap(tuple(sorted(I+clauses(parents),key=lambda item:item[0])))
            if missing is not None:return a+p*missing
            for (k,d),z,m,G in other:
                for q,B in G:
                    for v in sorted(B):
                        hit=pull(y,p,z+m*v,m*q)
                        if hit is None:continue
                        t=free(*hit,I)
                        if t is not None:return a+p*t
        return None

    def least(self):
        cut=self.common
        for q in self.primes:
            while cut%q==0:
                n=self.witness(cut//q)
                if n is not None:
                    check(self.yes(n) and not self.yes(n+cut//q),q,n)
                    break
                cut//=q
        return cut

    def certify(self,P,lines):
        check(0<P and self.common%P==0,'divisibility')
        if P!=self.common:check(self.witness(P) is None,'upper period')
        primes=[p for p in self.primes if P%p==0]
        check(primes==[p for p,n in lines],'prime list')
        z=P
        for p,n in lines:
            check(factors(p)==((p,p),) and self.yes(n) and not self.yes(n+P//p),p,n)
            while z%p==0:z//=p
        check(z==1,'unaccounted prime',z)

def onset(model,par,cases):
    last=7501;count=0
    for (_,a,p),I in zip(par,cases,strict=True):
        end=max([-1]+[h-d for h,d in I])
        for x in range((7501-a)//p+1,end+1):
            n=a+p*x
            missed=x>=0 and not any((x==h) if not d else x>=h and not (x-h)%d for h,d in I)
            if missed!=model.yes(n):last=max(last,n);count+=1
    return last+1,count

def selftest():
    rng=random.Random(845760)
    for _ in range(160):
        n=rng.randrange(2,8)
        par=[(0,(i+1)*n+i,n) for i in range(n) if rng.randrange(3)]
        cases=[[(rng.randrange(21),rng.choice([0,1,2,3,4,5,6,12,14]))
                for _ in range(rng.randrange(1,10))] for _ in par]
        E=Extension(par,cases)
        s=E.least()
        v=[E.yes(i) for i in range(E.common)]
        actual=next(j for j in range(1,len(v)+1) if v[j:]+v[:j]==v)
        check(s==actual,'least',s,actual)
        E.certify(s,[(q,E.witness(s//q)) for q in E.primes if not s%q])
    print('160 direct tests of least period')

def main():
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--table',type=Path,default=D)
    p.add_argument('--parents',type=Path,default=PARENTS)
    p.add_argument('--self-test',action='store_true')
    v=p.add_mutually_exclusive_group()
    v.add_argument('--write',type=Path)
    v.add_argument('--verify',type=Path)
    a=p.parse_args()
    if a.self_test:selftest()
    kind,par,cases=read_table(a.table,a.parents)
    E=Extension(par,cases)
    print(kind,'parent rows',len(par),'candidate digits',len(str(E.common)),flush=True)
    if a.verify:
        data=a.verify.read_text('ascii').splitlines()
        version,z=data[0].split()
        check(version==kind)
        P=int(z);lines=[tuple(map(int,v.split())) for v in data[1:]]
    else:
        P=E.least()
        lines=[(q,E.witness(P//q)) for q in E.primes if P%q==0]
    E.certify(P,lines)
    print('least period of residue extension',P)
    print('digits',len(str(P)),'witnesses',len(lines),'initial multiple / least',E.common//P)
    print('least onset of U, above-7501 discrepancies',*onset(E,par,cases))
    raw=(kind+' '+str(P)+'\n'+''.join(f'{q} {n}\n' for q,n in lines)).encode('ascii')
    if a.write:a.write.write_bytes(raw)
    print('separator sha256',hashlib.sha256(raw).hexdigest())
    if kind!='full':print('PARTIAL. Only the supplied residue table is considered.')
if __name__=='__main__':main()
