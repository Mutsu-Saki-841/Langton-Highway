"""Smallest uniform test sets for exact reachability using at most two black cells."""
from pathlib import Path
import gzip,struct,argparse
from functools import cache
from collections import Counter
from finite import lines,pointers,LOW
from ribbons import ROOT,START,check
from exact import records
FILE=ROOT.parent/'prices/possible.txt.gz'

def load():
    # Bit m means the value is possible with essential mass m.
    data=gzip.decompress(FILE.read_bytes()).splitlines()
    check(len(data)==7502 and all(len(t)==121 and set(t)<=set(b'01234567')for t in data))
    return data

def core(rows):
    """Retain one price for each inclusion-minimal failing set."""
    d={}
    for n,t in rows.items():
        if t and not any(s<=t for s in d):
            for p in [s for s in d if s>t]:del d[p]
            d[t]=n
    return d

def solutions(menu):
    @cache
    def all_best(rows):
        if not rows:return {frozenset()}
        out=set();size=10**3
        for r in rows[0]:
            rest=all_best(tuple(t for t in rows if r not in t))
            q=1+len(next(iter(rest)))
            if q>size:continue
            if q<size:out.clear();size=q
            out.update(t|{r}for t in rest)
        return out
    order=tuple(sorted(menu,key=lambda s:(len(s),sorted(s))))
    return all_best(order)

def one_cell(d):
    from three import replay,profile
    st=[{i for i,t in enumerate(d) if t[r-5]&3} for r in range(5,126)]
    # A one-cell late list. Only positive examples are needed here.
    stable={int(z[0]) for z in map(bytes.split,lines())
            if z[3]==b'1' and int(z[2])<=125}
    pool={}
    for t in (ROOT.parent/'pair/census.txt').read_text(encoding='ascii').splitlines():
        if t.startswith('P '):
            _,j,h,x,y,e,*_=t.split()
            if int(e)<len(d):pool[int(e)]=(int(x),int(y))
    cases=[]
    for v in st:
        for e in sorted(v&pool.keys()-stable):
            if len(v&stable)>=6:break
            w=replay([pool[e]],e)[0]
            if all(j-i<=125 for i,j in profile(w)[1]):
                stable.add(e)
                cases.append((e,*pool[e]))
        check(len(v&stable)>=6)
    low=[(j+5,i+5,sorted(s&t)) for i,s in enumerate(st)
         for j,t in enumerate(st[:i]) if len(s&t)<6]
    check(low==[(5,50,[310,406,442,566,945]),(5,96,[310,406,442,481,945])])
    from itertools import combinations
    def absent(k,m):
        return [t for t in combinations(range(5,m+1),k)
                if not set.intersection(*(st[i-5] for i in t))]
    # All candidate failures are either lower-bounded by a witness
    # in the table or include 5, which caps n by 2850.
    check(absent(3,13)==[(5,11,13)])
    check(absent(4,10)==[(5,7,9,10),(5,8,9,10)])
    check(absent(5,9)==[(5,6,7,8,9)])
    check([len(set.intersection(*st[:k]))for k in range(1,6)]==[569,251,58,11,0])
    print('one-cell optimal (size,max) = (3,13), (4,10), (5,9)')
    print('one-cell pair minimum 5, equality only',low)
    print('extra one-cell stable witnesses',cases)

def compact_bad(d,necessary,bad):
    # We use 1527 as the entire last interval r>=1527.
    other={n for n,t in bad.items()if t and not any(s<=t for s in necessary)}
    check(other=={786,954,1506},other)
    menu=dict(necessary)
    far=(FILE.parent/'distant.txt').read_bytes().splitlines()
    check({int(t.split()[0]) for t in far}==other and len(far)==3)
    for row in far:
        a,p=row.split()
        n=int(a)
        check(len(p)==1402 and set(p)==set(b'01'))
        check(len(set(p[n+21-126:]))==1)
        t=bad[n]|{i+126 for i,x in enumerate(p) if x==48}
        menu[t]=n
        print('extra test',n,'successful at r>=126 through 1527',p.count(b"1"),'end',chr(p[-1]))
    check(len(menu)==59 and not any(s<t for s in menu for t in menu))
    return menu

def transversals(rows):
    # Identify lengths with identical columns on all the obstruction rows.
    keys=list(rows)
    columns={}
    for r in range(5,1528):
        kind=frozenset(i for i,t in enumerate(keys)if r in t)
        if kind:columns.setdefault(kind,[]).append(r)
    sets=[frozenset(c[0]for k,c in columns.items()if i in k)for i in range(len(keys))]
    trans={frozenset()}
    # For a new uncovered row each previous transversal must acquire
    # an element. A transversal is minimal iff every member owns a
    # private row. If it was not minimal before, shrink first.
    forced=set().union(*(t for t in sets if len(t)==1))
    seen=[]
    for row in sorted(sets,key=lambda t:(len(t),sorted(t))):
        if row&forced:continue
        candidates=set()
        for s in trans:
            if s&row:candidates.add(s)
            else:
                active=set(row)
                for j in s:
                    private=[t for t in seen if j in t and len(t&s)==1]
                    check(private)
                    active.difference_update(frozenset.intersection(*private))
                candidates.update(s|{r}for r in active)
        seen.append(row)
        trans=candidates
    trans={t|forced for t in trans}
    return trans,{t[0]:t for t in columns.values()}

def scan():
    d=load()
    for r in range(5,11):
        a=records(r)
        for b,row in enumerate(d):
            check(bool((row[r-5]-48)&2)==(b in a[1]) and bool((row[r-5]-48)&4)==(b in a[2]))
    one_cell(d)
    check(not any(all(x&3 for x in row[:6])for row in d))
    bad={n:frozenset(i+5 for i,p in enumerate(row)if p==48)for n,row in enumerate(d)}
    yes={n for n,t in bad.items()if not t}
    print('first and last passing 5..125',min(yes),max(yes),'number',len(yes))
    check(min(yes)>=LOW)
    # Positive half. Every length from 11 onward is backed by a
    # replayed seed, with the final row valid simultaneously for all
    # r>=201. This includes prices without any prescribed entry.
    masses=bytearray(int(row.split()[3])for row in lines())
    longest=[int(row.split()[2])for row in lines()]
    for r in range(11,START+1):
        v=pointers(r)
        for b in yes:
            check(masses[struct.unpack_from('<I',v,4*(b-LOW))[0]]<=2,('missing witness',r,b))
    hi=pointers(START)
    limited={}
    for b in range(LOW,len(d)):
        q=struct.unpack_from('<I',hi,4*(b-LOW))[0]
        if longest[q]<=125 and masses[q]<=2 and bad[b]:limited[b]=bad[b]
    necessary=core(limited)
    small=solutions(necessary)
    check(all(5 in s for s in small))
    # Every minimum list restricted by these necessary rows actually
    # stays in [5,125]. Above 7501 the required length five fails.
    check(max(map(max,small))<=125)
    sharp={s for s in small if all(not t or s&t for t in bad.values())}
    check(sharp)
    print('restricted witnesses',len(limited),'irredundant',len(necessary),'singletons',sum(len(t)==1 for t in necessary))
    print('minimum size',len(next(iter(small))),'passing necessary rows',len(small),'passing all',len(sharp))
    print('largest length distribution',sorted(Counter(max(s)for s in sharp).items()))
    print('no shorter maximum than',max(min(t)for t in bad.values()if t))
    print('finite length bound from n=2258',sorted(bad[2258]))
    print('jointly compulsory in shortest lists',*sorted(frozenset.intersection(*sharp)))
    allrows=compact_bad(d,necessary,bad)
    trans,classes=transversals(allrows)
    from math import prod
    exact=Counter()
    for v in trans:
        exact[len(v)]+=prod(len(classes[r])for r in v)
    print('classes',len(classes),'minimal patterns',len(trans))
    print('size distribution, every r>=1527 represented by 1527',sorted(exact.items()))
    print('using ray length symbol',sorted(Counter(len(t)for t in trans if any(1527 in classes[r] for r in t)).items()))
    check(min(exact)==len(next(iter(sharp))) and exact[min(exact)]==len(sharp))
    out=[' '.join(map(str,sorted(t)))for t in sorted(sharp,key=lambda s:(max(s),sorted(s)))]
    witness=[' '.join(map(str,[n,*sorted(t)]))for t,n in sorted(necessary.items(),key=lambda p:p[1])]
    columns=[' '.join(map(str,a))for k,a in sorted(classes.items())]
    masks=[' '.join(map(str,sorted(a)))for a in sorted(trans,key=lambda s:(len(s),sorted(s)))]
    return {'columns.txt':columns,'transversals.txt':masks,'short-lists.txt':out, 'necessary.txt':witness,'two.txt':[' '.join(map(str,sorted(yes)))]}

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--write',action='store_true')
    p=a.parse_args()
    for name,seq in scan().items():
        file=ROOT/name
        s='\n'.join(seq)+'\n'
        if p.write:file.write_text(s,encoding='ascii',newline='\n')
        check(s==file.read_text(encoding='ascii'),name)
    print('PASS')
