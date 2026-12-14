"""Independent blocker enumeration for the unrestricted two-cell test problem."""
from __future__ import annotations

from collections import Counter, defaultdict
from functools import reduce
from itertools import product
from math import prod

from atlas import END, ALL, ORIG, check, members


def originals(filename):
    return [tuple(map(int,t.split())) for t in (ORIG/filename).read_bytes().splitlines()]


def failures(two,n):
    return tuple(r for r in range(5,END+1) if not ((two[r]>>n)&1))


def minimal_failures(two):
    yes=reduce(int.__and__,two[5:])
    remaining=ALL^yes
    basis={}
    while remaining:
        # Find a lexicographically maximal success signature among what
        # remains. Its complementary failure set is then inclusion-minimal.
        candidates=remaining
        for col in two[5:]:
            better=candidates&col
            if better:
                candidates=better
        n=next(members(candidates))
        row=failures(two,n)
        check(row)
        basis[row]=n
        # Every price missed at all these positions has this obstruction
        # as a subset. It can no longer improve the basis.
        eliminated=ALL
        for r in row:
            eliminated&=ALL^two[r]
        check(candidates&~eliminated==0)
        remaining &= ~eliminated
    return yes,basis


def shortest(two,yes,basis):
    forced={row[0] for row in basis if len(row)==1}
    check(5 in forced and 95 in forced and len(forced)==42)
    check(failures(two,2951)==(5,) and failures(two,2258)==(95,))
    exclusive=(906,1022,1039,1046,1058,1094,1126,1225)
    blocks=[failures(two,n) for n in exclusive]
    check(all(q in basis for q in blocks))
    union=forced.union(*blocks)
    check(len(union)==len(forced)+sum(map(len,blocks)))
    check(prod(map(len,blocks))==1152)
    sols=[]
    for rest in product(*blocks):
        q=tuple(sorted(forced.union(rest)))
        if reduce(int.__and__,(two[r] for r in q))==yes:
            sols.append(q)
    check(len(sols)==20 and set(sols)==set(originals('short-lists.txt')))
    check(Counter(map(max,sols))=={95:2,97:12,101:6})
    common=set.intersection(*map(set,sols))
    print('Singleton prices:',len(forced),'disjoint extra rows:',exclusive)
    print('Options evaluated:',prod(map(len,blocks)),'minimum length count:',len(sols[0]),
          'solutions:',len(sols),'largest tests:',dict(sorted(Counter(map(max,sols)).items())))
    print('Present in every shortest list:',*sorted(common))
    return set(sols)


def reduced(two,basis):
    # Columns are grouped solely by their incidence on the minimal failures.
    masks=defaultdict(list)
    rows=sorted(basis)
    for r in range(5,END+1):
        mask=sum(1<<j for j,t in enumerate(rows) if r in t)
        if mask:
            masks[mask].append(r)
    cols=list(masks)
    lengths=[masks[c] for c in cols]
    clauses=[sum(1<<j for j,c in enumerate(cols) if c>>i&1) for i in range(len(rows))]
    check(all(clauses) and len(cols)==75)
    ray=next(j for j,g in enumerate(lengths) if END in g)
    other=[tuple(t) for t in lengths]
    other[ray]+=tuple(range(END+1,1528))
    check(other==originals('columns.txt'),'class comparison')
    return cols,clauses,lengths,ray


def minimal_transversals(cols,clauses):
    """Branch on an uncovered row, forbidding skipped earlier choices.

    Keep the currently private constraints of every chosen column. If one
    of these lists vanishes, all completions are redundant at this column.
    """
    goal=(1<<len(clauses))-1
    count=0
    found=set()
    def search(chosen,available,covered,priv):
        nonlocal count
        count+=1
        if covered==goal:
            check(chosen not in found and all(priv))
            found.add(chosen)
            return
        options=available
        k=len(cols)+1
        for i in members(goal^covered):
            t=clauses[i]&available
            if not t:
                return
            if t.bit_count()<k:
                options=t
                k=t.bit_count()
                if k==1:
                    break
        for j in members(options):
            bit=1<<j
            available ^= bit
            c=cols[j]
            new=tuple(p&~c for p in priv)
            if all(new):
                search(chosen|bit,available,covered|c,new+(c&~covered,))
    search(0,(1<<len(cols))-1,0,())
    print('Independent hitting-set search nodes:',count)
    return found


def counts(patterns,lengths,ray,sols):
    intercept=Counter()
    slope=Counter()
    prior=Counter()
    raypatterns=Counter()
    shortest=set()
    canon=set()
    for mask in patterns:
        ids=list(members(mask))
        size=len(ids)
        prior[size]+=prod(sum(r<END-1 for r in lengths[j]) for j in ids)
        q=prod(len(lengths[j]) for j in ids if j!=ray)
        if ray in ids:
            slope[size]+=q
            raypatterns[size]+=1
            q*=len(lengths[ray])-1
        intercept[size]+=q
        canon.add(tuple(lengths[j][0] for j in ids))
        if size==50:
            check(ray not in ids)
            shortest.update(tuple(sorted(q)) for q in product(*(lengths[j] for j in ids)))
    check(shortest==sols and len(canon)==len(patterns)==6374)
    check(canon==set(originals('transversals.txt')))
    old={k:a+(1527-(END-1))*slope[k] for k,a in intercept.items()}
    check(old=={50:20,51:64651,52:417435,53:980512,54:1018475,55:806896,56:108160})
    print('Inclusion-minimal patterns:',len(canon),'tail patterns:',dict(sorted(raypatterns.items())))
    print('Exact counts with maximum <=R, R>=609. Columns: size, constant at 609, slope, count at 1527.')
    for k in sorted(intercept):
        print(k,intercept[k],slope[k],old[k])
    print('Total at 609',sum(intercept.values()),'slope',sum(slope.values()))
    check(sum(prior.values())==1157461 and sum(intercept.values())-sum(prior.values())==1522)
    print('Total at 608',sum(prior.values()),'increment at 609',sum(intercept.values())-sum(prior.values()))
    dist=Counter(len(t) for t in patterns_as_sets(patterns,lengths,95))
    print('Maximum <=95, all inclusion-minimal:',dict(sorted(dist.items())))


def patterns_as_sets(patterns,lengths,cut):
    for mask in patterns:
        options=[[r for r in lengths[j] if r<=cut] for j in members(mask)]
        yield from product(*options)


def verify(two,one):
    yes,basis=minimal_failures(two)
    check(len(basis)==59)
    check(yes==reduce(int.__and__,two[5:126]))
    check(list(members(yes))==list(originals('two.txt')[0]))
    print('Common prices:',yes.bit_count(),'range',next(members(yes)),yes.bit_length()-1)
    print('Unrestricted inclusion-minimal price obstructions:',len(basis))
    for v in originals('necessary.txt'):
        n,*cols=v
        check(failures(two,n)==tuple(cols) and tuple(cols) in basis)
    essential={failures(two,n) for n in (786,954,1506)}
    check(set(basis)=={v[1:] for v in originals('necessary.txt')}|essential)
    # Necessary in every exact two-cell screen. Since 5 already bounds
    # one-cell prices by 2850, emptiness here is an unrestricted statement.
    check([failures(two,n) for n in (2951,394,433)]==[(5,),(21,),(22,)])
    check(not one[5]&one[21]&one[22])
    print('Every two-cell screen also works at masses 0 and 1, via 5, 21, 22.')
    sols=shortest(two,yes,basis)
    cols,clauses,lengths,ray=reduced(two,basis)
    patterns=minimal_transversals(cols,clauses)
    counts(patterns,lengths,ray,sols)
    return {row[0] for row in basis if len(row)==1}
