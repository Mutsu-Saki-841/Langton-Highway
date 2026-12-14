"""Replay the alternative-wave proof rows and verify the exact density reduction.

By default, recompute the arithmetic tables. For physical replay use
    python -B prove.py --check ./verify --expanded
after compiling verify.cpp as C++17. No network or external libraries.
"""
import argparse
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
from math import gcd,lcm,prod
from pathlib import Path
import subprocess

from alt_query import HERE, RESIDUAL, bank, check, expand, locate, remaining, witness

GAPS = HERE.parent.parent/'triple'/'gaps.txt'


def numbers(line):
    return tuple(map(int,line.split()))


def encode(rows):
    return ''.join(' '.join(map(str,row))+'\n' for row in rows).encode('ascii')


def read_goals():
    goals = tuple(map(numbers,GAPS.read_bytes().splitlines()))
    check(len(goals)==297 and all(46<=r<=1412 and a>0 and p>0 for r,a,p in goals),
          'parent progressions')
    for (_,a,p),(_,b,q) in combinations(goals,2):
        check((a-b)%gcd(p,q)!=0,'overlap between parents')
    return goals


def expected_lengths(v,q):
    L = Counter(v.lengths)
    for x in v.X:
        L[x-1] -= 1
        L[x-1+v.cycle*q] += 1
    # For a cyclic word with unique phases from length 20 onward,
    # the number of starts with exact matching prefix l equals the
    # number of maximal runs with length at least l.
    h = dict(v.extra)
    for l in range(46,265):
        k = h.get(l,0)-h.get(l+1,0)
        check(k>=0,'cyclic counts',l)
        L[l] += q*k
    check(min(L.values(),default=0)>=0,'negative multiplicity')
    return tuple(sorted(L.elements()))


def replay(executable,hits):
    raw = encode(expand(bank()[i].row,q) for i,q in hits)
    run = subprocess.run([str(Path(executable).resolve())],input=raw,capture_output=True)
    check(run.returncode==0,'replay',run.stderr.decode(errors='replace'))
    for j,((i,q),line) in enumerate(zip(hits,run.stdout.splitlines(),strict=True)):
        y = numbers(line)
        v = bank()[i]
        check(y[:4]==(j,v.row[6]+q*v.delay,v.row[10],v.full),'profile',i,q)
        j0 = 5+y[4]
        check(y[5:j0]==expected_lengths(v,q),'length multiset',i,q)
        check(y[j0]==len(v.extra) and y[j0+1:]==tuple(t for z in v.extra for t in z),
              'cyclic lengths',i,q)
    print('physical replay passed',len(hits),'rows')


def complement(banned):
    """Exact fraction of k with k mod h not in banned[h] for all h."""
    todo = set(banned)
    fraction = Fraction(1)
    while todo:
        stack = [todo.pop()]
        component = []
        while stack:
            h = stack.pop()
            component.append(h)
            adjacent = {d for d in todo if gcd(d,h)>1}
            stack.extend(adjacent)
            todo -= adjacent
        D = lcm(*(gcd(a,b) for a,b in combinations(component,2)))
        independent = []
        choices = []
        for h in sorted(component):
            d = gcd(D,h)
            u = h//d
            counts = [u]*d
            for x in banned[h]:
                check(0<=x<h,'residue')
                counts[x%d] -= 1
            check(min(counts)>=0,'residue cardinality')
            independent.append(u)
            choices.append(counts)
        check(prod(independent)==lcm(*independent),'conditional CRT')
        total = 0
        for i in range(D):
            count = 1
            for vec in choices:
                count *= vec[i%len(vec)]
            total += count
        fraction *= Fraction(total,D*prod(independent))
    return fraction


def reduction(r,a,p):
    """Rows in k meeting a+b*q (here denoted A+b*q) from a single root."""
    classes = {}
    rates = set()
    for i,v in enumerate(bank()):
        # Recover base price from all lengths independently of cost().
        A = v.row[6]-sum(max(0,l+1-r) for l in v.lengths)
        b = v.full-sum(k for l,k in v.extra if l>=r)
        check(A==v.cost(r) and b>0 and v.cost(r,1)==A+b,'affine pricing')
        g = gcd(p,b)
        if (A-a)%g:
            continue
        check(gcd(b,29)==1,'shared factor with 116',r,a,p,i,b)
        rates.add(b)
        h = b//g
        x = ((A-a)//g*pow(p//g,-1,h))%h
        q,t = divmod(a+p*x-A,b)
        check(t==0,'CRT')
        if q<0:
            q += p//g
            x += h
        check(q>=0 and a+p*x==v.cost(r,q) and p*h==b*(p//g),'residue price')
        key = (x%h,h)
        classes[key] = min(classes.get(key,(x,q,i)),(x,q,i))
    banned = defaultdict(set)
    for (u,h),(x,q,i) in classes.items():
        check(x==u,'delayed first hit',r,a,p,x,h)
        banned[h].add(u)
        check(locate(r,a+p*x) is not None,'first covered term')
        check(locate(r,a+p*(x+h*10**24)) is not None,'large covered term')
    return classes,rates,banned


def analyze(write=False,output=None):
    goals = read_goals()
    table = []
    rate_set = set()
    first_hits = []
    uncovered = []
    pieces = []
    for r,a,p in goals:
        cells,rates,banned = reduction(r,a,p)
        rate_set.update(rates)
        u = complement(banned)
        check(0<u<1,'no reduction or full coverage',r,a,p)
        table.append((r,a,p,len(cells),u.numerator,u.denominator))
        for (x,h),(_,q,i) in sorted(cells.items()):
            pieces.append((r,a,p,x,h,i,q))
        hit = witness(r,a)
        check(bool(hit)==any(x==0 for x,h in cells),'first term')
        if hit is not None:
            first_hits.append((r,a))
        z = 0
        while any(z%h in S for h,S in banned.items()):
            z += 1
        check(locate(r,a+p*z) is None,'first gap')
        uncovered.append((a+p*z,r))
    if write:
        RESIDUAL.write_bytes(encode(table))
    if output:
        Path(output).write_bytes(encode(pieces))
    check(RESIDUAL.read_bytes().replace(b'\r\n',b'\n')==encode(table),'residual table')
    base = sum(Fraction(1,p) for r,a,p in goals)
    result = sum(f/p for (r,a,p),f in remaining().items())
    check(base==Fraction(1128667,13004160240),'initial density')
    print('roots',len(bank()),'base entries',min(v.row[6] for v in bank()),
          max(v.row[6] for v in bank()))
    print('orders',sorted(Counter(tuple(p for p in v.row[15::4] if p!=104)
                                  for v in bank()).items()))
    print('effective slopes',len(rate_set),sorted(rate_set))
    print('parents',len(goals),'progressions',len(pieces),'first hits',len(first_hits))
    print('relative residual range',float(min(remaining().values())),float(max(remaining().values())))
    print('baseline',base,'residual',result)
    print('residual decimal',float(result),'relative reduction',float(1-result/base))
    print('first remaining (n,r)',min(uncovered))
    print('first new solution',witness(297,381637))
    check(len(bank())==1264 and len(pieces)==34742 and len(first_hits)==38,'counts')
    check(len(rate_set)==44 and min(uncovered)==(381969,463),'summary')
    check(witness(297,381637)['entry']==541561,'example')
    # Exercise query branches beyond the common affine range as well.
    for i,v in enumerate(bank()):
        for r in (46,264,265,1412,1+max(v.X,default=1412),10**14):
            for q in (0,1,10**20):
                n = v.cost(r,q)
                check(v.invert(r,n)==q,'large window inversion',i,r,q)
    print('PASS')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',metavar='EXE',help='C++17 executable for full physical replay')
    parser.add_argument('--expanded',action='store_true',help='also replay all q=1 and the example q=7')
    parser.add_argument('--write',action='store_true',help='rebuild residual.txt')
    parser.add_argument('--parts',help='optional output path for r a p x h i q')
    args = parser.parse_args()
    if args.check:
        replay(args.check,[(i,0) for i in range(len(bank()))])
        if args.expanded:
            ex = witness(297,381637)
            replay(args.check,[(i,1) for i in range(len(bank()))]+[(ex['root'],ex['q'])])
    else:
        check(not args.expanded,'--expanded requires --check')
    analyze(args.write,args.parts)
