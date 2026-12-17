"""Count a complement of residue classes by eliminating prime digits.

For a prime p at its current largest exponent a, multiply the tables
whose modulus contains p**a, then trace out that single digit. This
eliminates it in one step and leaves the other factors unchanged.

No call to the recursive congruence counter in density.py. A size
guard only bounds intermediate tables, never the arithmetic.
"""
import argparse,gzip,hashlib,math,operator,sys,random
from pathlib import Path
from fractions import Fraction
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import cycle
D=Path(__file__).resolve().parent
PARENTS=D.parents[2]/'research/advance/prescribe/triple/gaps.txt'
PLAIN='552e57bf1013e2af58f6f91e6e9f489eaca307ad1e988798696bf145fe6c1e3c'
def check(x,*why):
    if not x:raise ValueError(why)
class Wide(ArithmeticError):
    pass
@lru_cache(None)
def factors(d):
    if d<=0:raise ValueError(d)
    p=2;result=[]
    while p*p<=d:
        m=1
        while d%p==0:
            m*=p;d//=p
        if m!=1:result.append((p,m))
        p=3 if p==2 else p+2
    if d!=1:result.append((d,d))
    return tuple(result)

@lru_cache(2000)
def plan(moduli,cap):
    alive=set(moduli)-{1}
    steps=[]
    while alive:
        high={}
        for n in alive:
            for p,q in factors(n):high[p]=max(high.get(p,1),q)
        price,p,selected=min(
            (math.lcm(*v),p,tuple(sorted(v)))
            for p,q in high.items() for v in [[n for n in alive if n%q==0]]
        )
        if price>cap:raise Wide(price)
        steps.append((price,p,selected))
        alive.difference_update(selected)
        if price!=p:alive.add(price//p)
    return tuple(steps)

def tensor_sum(items,cap=5_000_000):
    groups=defaultdict(set)
    for d,a in items:
        if d<=0:raise ValueError(d)
        if d>cap:raise Wide(d)
        groups[d].add(a%d)
    if any(len(s)==d for d,s in groups.items()):return Fraction(),0,0
    schedule=plan(tuple(sorted(groups)),cap)
    tables={}
    for d,s in groups.items():
        w=[1]*d
        for i in s:w[i]=0
        tables[d]=w
    num=1;den=1;work=0;peak=0
    for cost,p,active in schedule:
        # Merge only those factors depending on the current digit.
        t=tables.pop(active[-1])
        full=t*(cost//len(t)) if len(t)!=cost else t
        for n in active[:-1]:
            full=list(map(operator.mul,full,cycle(tables.pop(n))))
        r=cost//p
        den*=p;work+=cost;peak=max(peak,cost)
        if r==1:
            num*=sum(full)
            del full
            continue
        if p<=7:
            tab=full[:r]
            for j in range(1,p):
                tab=list(map(operator.add,tab,full[j*r:(j+1)*r]))
        else:tab=[sum(full[i::r]) for i in range(r)]
        del full
        if r in tables:tab=list(map(operator.mul,tab,tables.pop(r)))
        tables[r]=tab
    check(not tables and den==math.lcm(*groups) and 0<=num<=den,'domain')
    return Fraction(num,den),work,peak

def read_table(where,parents=PARENTS):
    raw=parents.read_bytes().replace(b'\r\n',b'\n')
    check(hashlib.sha256(raw).hexdigest()==PLAIN,'parent SHA-256')
    par=[tuple(map(int,x.split())) for x in raw.splitlines()]
    check(len(par)==297)
    for i,(r,a,p) in enumerate(par):
        check(r>=5 and a>=381637 and p>0)
        check(all((a-b)%math.gcd(p,q) for _,b,q in par[:i]),'overlap',i)
    cases=[[] for _ in par]
    with gzip.open(where/'sites.txt.gz','rt',encoding='ascii') as f:
        kind,sha=next(f).split()
        check(kind in ('full','partial') and sha==PLAIN)
        for line in f:
            k,h,d,rest=line.split(' ',3)
            k=int(k);h=int(h);d=int(d)
            check(0<=k<len(par) and h>=0 and d>=0 and len(rest.split())==14)
            cases[k].append((h,d))
    return kind,par,cases

def validate():
    rng=random.Random(20261216)
    for j in range(400):
        m=rng.choice([2,8,256,756,1080,1440,4200,9009,9240,32760])
        ds=[n for n in range(1,m+1) if m%n==0]
        li=[(d,rng.randrange(d)) for d in rng.choices(ds[1:] if j%17 else ds,k=rng.randrange(39))]
        if j%5==0:li.extend(li[:5])
        exact,t,p=tensor_sum(li)
        s=bytearray(b'\1')*m
        for d,a in li:s[a::d]=bytes(m//d)
        check(exact==Fraction(sum(s),m),'test',j,exact)
    print('400 residue tables verified directly',flush=True)

def run(a):
    grade,par,cases=read_table(a.table,a.parents)
    compare=None
    if a.compare is not None:
        z=a.compare.read_text(encoding='ascii').splitlines()
        check(z[0].split()[0]==grade.upper() and len(z)==len(par)+2)
        compare=[v.split() for v in z[2:]]
    allq=Fraction(0);work=peak=0;lastgood=0
    spans=Counter()
    for k,((r,x,p),rows) in enumerate(zip(par,cases,strict=True)):
        items={(d,h%d) for h,d in rows if d}
        val,n,top=tensor_sum(items)
        if val:spans[r]+=val/p
        work+=n;peak=max(peak,top);allq+=val/p
        if compare:
            row=compare[k]
            check(list(map(int,row[:6]))==[k,r,x,p,len(rows),len(items)] and
                  Fraction(row[-1])==val and int(row[-2])==math.lcm(*(d for d,h in items)),
                  'published fraction',k)
            lastgood+=1
    print(grade,'rows',len(par),'individually compared',lastgood,
          'positive widths',len(spans),'work',work,'largest table',peak)
    print('sum',allq)
    print('decimal',format(float(allq),'.16g'),
          'sha256 of reduced fraction',hashlib.sha256(str(allq).encode('ascii')).hexdigest())
    if grade=='partial':print('PARTIAL. The complement is an upper bound only.')

if __name__=='__main__':
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--table',type=Path,default=D)
    p.add_argument('--parents',type=Path,default=PARENTS)
    p.add_argument('--compare',type=Path)
    p.add_argument('--self-test',action='store_true')
    a=p.parse_args()
    if a.self_test:validate()
    run(a)
