"""Exact density of the complement inside disjoint arithmetic progressions.
All fractions use the Chinese remainder theorem, never a sampling estimate.
"""
from functools import lru_cache,reduce
from fractions import Fraction
from collections import defaultdict,Counter
from pathlib import Path
import math,sys,argparse
from minimum import Table,ROOT,REPO,need

@lru_cache(None)
def parts(n):
    a=2;r=[]
    while a*a<=n:
        q=1
        while n%a==0:n//=a;q*=a
        if q>1:r.append((a,q))
        a+=1 if a==2 else 2
    if n!=1:r.append((n,n))
    return tuple(r)
def event(d,a):
    return tuple((p,q,a%q) for p,q in parts(d))
def simplify(events):
    if () in events:return ((),)
    return tuple(sorted(set(events)))
@lru_cache(50000)
def avoid(E):
    if not E:return Fraction(1)
    if not E[0]:return Fraction(0)
    # Disconnected components have coprime moduli. The event of missing
    # every row factors into independent events, one per component.
    counts=Counter()
    groups={}
    for e in E:
        primes={p for p,q,c in e}
        counts.update(primes)
        linked=set.union(primes,*(groups.get(p,set()) for p in primes))
        for p in linked:groups[p]=linked
    components=defaultdict(list)
    for e in E:components[min(groups[e[0][0]])].append(e)
    if len(components)>1:return math.prod(avoid(tuple(x)) for x in components.values())
    # Split only on the lowest digit of one prime, leaving the coprime
    # residues unchanged. On each branch the remaining higher digits are
    # independent of all the other primes.
    pivot=max(counts,key=lambda p:(counts[p],-p))
    branches=defaultdict(list);common=[]
    for e in E:
        for p,q,c in e:
            if p!=pivot:continue
            f=tuple(item for item in e if item[0]!=p)
            if q>p:f=tuple(sorted(f+((p,q//p,c//p),)))
            branches[c%p].append(f)
            break
        else:common.append(e)
    result=(pivot-len(branches))*avoid(tuple(common)) if len(branches)<pivot else Fraction()
    for more in branches.values():
        if () not in more:result+=avoid(simplify(common+more))
    return result/pivot
def recursive(items):
    return avoid(simplify([event(d,a) for d,a in items]))
algorithm='decision' if __name__=='__main__' else 'tables'
def density(items):
    # Keep this file's own audit independent. Downstream programs also
    # need many large complements; reduce the expensive ones by prime
    # digit elimination, falling back to the recursion on wide tables.
    if algorithm=='decision':
        from decision import branch
        try:return branch(items)
        except OverflowError:pass
    if algorithm=='tables' and len(items)>120:
        import moduli
        try:
            return moduli.tensor_sum(items)[0]
        except moduli.Wide:
            pass
    return recursive(items)
def check():
    import random
    rng=random.Random(725323)
    for _ in range(300):
        raw={(d,rng.randrange(d)) for d in rng.choices([2,3,4,5,6,7,8,9,12,14,15,18,20,21,25,27],k=rng.randrange(1,13))}
        L=math.lcm(*(d for d,a in raw))
        good=bytearray(b'\1')*L
        for d,a in raw:good[a::d]=bytes(L//d)
        need(density(raw)==Fraction(sum(good),L),raw)
    print('300 modular complements match direct enumeration',flush=True)
def run(tab,path):
    lines=[];total=Fraction();period=1;above=0;per_group=Counter()
    missing=[];known=[];per_window=defaultdict(Fraction)
    for k,(r,a,p) in enumerate(tab.targets):
        rows=tab.cases[k]
        fixed=[h for h,d,*_ in rows if not d]
        items={(d,h%d) for h,d,*_ in rows if d}
        gaps=density(items);size=math.lcm(*(u for u,v in items))
        total+=gaps/p
        per_window[r]+=gaps/p
        period=math.lcm(period,p*size)
        end=max([-1]+fixed+[h-d for h,d,*_ in rows if h>=d and d>0])
        above=max(above,a+p*end+1,a-p+1)
        if gaps:per_group['positive']+=1
        if fixed:per_group['isolated']+=1
        if any(d and d<=h for h,d,*_ in rows):per_group['delayed']+=1
        if not rows:per_group['empty']+=1
        if any(d==1 for h,d,*_ in rows):per_group['unit']+=1
        data=(k,r,a,p,len(rows),len(items),end+1,size,gaps)
        lines.append(' '.join(map(str,data)))
        if gaps or end>=0:
            # Even if the limiting density vanishes there may be a
            # finite prefix with uncovered terms.
            t=0
            while t<=end or gaps and t<=100000:
                if not any(t==h if not d else t>=h and (t-h)%d==0 for h,d,*_ in rows):
                    missing.append((a+p*t,r,k,t));break
                t+=1
            else:need(not gaps,k,'find a longer first-hole witness')
        if any(h==0 for h,*_ in rows):known.append(k)
        if (k+1)%25==0:print("checked fractions",k+1,flush=True)
    title='FULL' if tab.complete else 'PARTIAL - upper bound on density only'
    if path:
        path.write_text(title+'\nrow r first step rows congruences tail_from index_period missing_fraction\n'+
                        '\n'.join(lines)+'\n',encoding='ascii',newline='\n')
    print(title,dict(per_group),'parents',len(tab.targets),'first hits',len(known))
    print('positive-density widths',sum(x>0 for x in per_window.values()))
    print('first ten absent (n,r,parent,index)',sorted(missing)[:10])
    print('periodic from n',above,'one possible period',period)
    print('density',total,format(float(total),'.16g'))
    print('cache',avoid.cache_info())
    return total
def main():
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--advance',type=Path,default=REPO)
    p.add_argument('--table',type=Path,default=ROOT)
    p.add_argument('--rows',type=Path)
    p.add_argument('--self-test',action='store_true')
    global algorithm
    p.add_argument('--method',choices=('decision','recursive','tables'),default='decision')
    a=p.parse_args()
    algorithm=a.method
    print('method',algorithm,flush=True)
    if a.self_test:check()
    run(Table(a.advance,a.table),a.rows)
if __name__=='__main__':main()
