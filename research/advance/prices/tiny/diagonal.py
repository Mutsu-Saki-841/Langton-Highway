"""Sharp anomaly boundary and the minimum-mass diagonals. See DIAGONAL.md."""
from __future__ import annotations
import argparse
from collections import Counter
import json
import sys
from tiny_check import (HERE, PERIOD, P, TURNS, K, candidate, check, confirm,
                        language, minimum, prices, standard, trace)


def edge(r):
    return max(0,r-(12 if r<59 else 8))


def cut(a,b,R,post=3*P):
    """Left length R with next phase a, followed by right phase b."""
    return standard((a-R)%P,R)+standard(b,post)


def word_seed(bits):
    """First-black set of a prescribed path, or None on a repeated-color clash."""
    x=y=d=0
    seen={}
    cells=[]
    for c in bits:
        z=(x,y)
        if z in seen:
            if seen[z]==c:return None
        elif c==49:cells.append(z)
        seen[z]=c
        d=(d+1-2*(c-48))%4
        u,v=TURNS[d]
        x+=u
        y+=v
    return tuple(cells)


def switches(ell):
    """The two phases agree for exactly ell letters before their mismatch."""
    for a in range(P):
        for b in range(P):
            if PERIOD[a]==PERIOD[b]:continue
            if PERIOD[(a-ell-1)%P]==PERIOD[(b-ell-1)%P]:continue
            if standard((a-ell)%P,ell)==standard((b-ell)%P,ell):
                yield a,b


def pair_bound():
    check(P==104 and len(language(20))==104)
    counts={}
    for ell in range(7,20):
        rows=list(switches(ell))
        if rows:counts[ell]=len(rows)
        for a,b in rows:
            if ell>=12:
                check(word_seed(cut(a,b,ell+1,81)) is None,'large overlap',a,b)
            if ell>=8:
                check(word_seed(cut(a,b,59,81)) is None,'large overlap at 59',a,b)
    check(counts=={7:52,8:2,10:6,11:8,12:2,19:2},counts)
    print('Maximal overlaps and ordered phase counts',counts)

    # At N_r = edge(r), all windows in the left word are good.
    # Classify their 13-letter subwindows before passing to an arbitrary r.
    for ell,r,expected in [(11,13,[(12,27),(20,11)]),(7,59,[(14,0),(50,32)])]:
        pairs=[(a,b) for a,b in switches(ell) if word_seed(cut(a,b,r,81)) is not None]
        check(pairs==expected,'pair sieve',r,pairs)
        print('Surviving phases at width',r,pairs)
    for a,b,hi in [(12,27,58),(20,11,19)]:
        for R in range(13,hi+1):
            left=cut(a,b,R,0)
            allowed=[]
            for h in (b'0',b'1'):
                if h+left[:12] in language(13) and word_seed(h+cut(a,b,R,81)) is not None:
                    allowed.append(h+left)
            check(allowed==([cut(a,b,R+1,0)] if R<hi else []),
                  'predecessor',a,b,R,allowed)
    check(word_seed(cut(50,32,64,81)) is None,'late cutoff')


def realization(a,b,R,ell):
    bits=cut(a,b,R)
    cells=word_seed(bits)
    check(cells is not None,'first-visit clash',a,b,R)
    path=trace(cells,len(bits))
    check(path[0]==bits)
    e,p=R-ell,(b-ell)%P
    d=confirm(cells,path,e,p)
    return cells,e,p,d,path


def long_seed(R):
    """For C(14,0,R), translate just the first-black sites on the right."""
    check(R>=59)
    q=max(0,R//P-3)
    base=R-P*q
    cells,e,p,(dx,dy),path=realization(14,0,base,7)
    check(e==base-7 and p==97)
    left=set(path[1][:base])
    shifted=tuple((x,y) if (x,y) in left else (x+dx*q,y+dy*q) for x,y in cells)
    check(len(shifted)==len(set(shifted)))
    return shifted


def example(r):
    """An explicit finite anomaly with E = edge(r)+1 and N_r = edge(r)."""
    if type(r)!=int or r<=0:raise ValueError('require a positive width')
    if r<59:
        cells,e,p,_,path=realization(12,27,max(12,r),11)
        check(prices(path[0],e,p)[r]==edge(r))
    else:
        cells,e,p=long_seed(r),r-7,97
    return dict(r=r,n=edge(r),entry=e,phase=p,mass=len(cells),sites=list(cells))


def threshold(n):
    return 1+sorted((n+8,58,n+12))[1]


def target(n):
    """Sharp target example, N_r=n, E=n+1, r one below the universal cutoff."""
    if type(n)!=int or n<0:raise ValueError('require a nonnegative target')
    r=threshold(n)-1
    if n<=46 or n>=51:return example(r)
    bits=b'0'*(n-47)+b'1'+cut(12,27,r)
    cells=word_seed(bits)
    check(cells is not None)
    path=trace(cells,len(bits))
    check(path[0]==bits)
    e,p=n+1,16
    confirm(cells,path,e,p)
    check(prices(path[0],e,p)[r]==n)
    return dict(r=r,n=n,entry=e,phase=p,mass=len(cells),sites=list(cells))


def finite_ends():
    for a,b,lo,hi,ell in [(12,27,12,58,11),(20,11,13,19,11),(50,32,59,63,7)]:
        masses=[]
        for R in range(lo,hi+1):
            cells,e,p,_,path=realization(a,b,R,ell)
            masses.append(len(cells))
            row=prices(path[0],e,p)
            for r in range(lo,R+1):check(row[r]==edge(r),'anomaly',a,b,r,R)
            if R==12:check(all(v==0 for v in row[:13]))
        print('Left and right phases',a,b,'lengths',lo,hi,'masses',masses)


    for n in range(46,52):
        w=target(n)
        check(w['n']==n and w['entry']==n+1 and w['r']==threshold(n)-1)
        print('Transition n,r,E,mass',n,w['r'],w['entry'],w['mass'])


def infinite_end():
    # Six consecutive blocks validate all repeated visits, by their coordinate ranges.
    a,b=14,0
    cells,e,p,d,path=realization(a,b,3*P,7)
    check(d==(-2,2))
    _,places,faces=path
    for i in range(6):
        pos=i*P
        x,y=places[pos]
        check(faces[pos]==0 and places[pos+P]==(x-2,y+2))
        fp=places[pos:pos+P]
        values=[(v-y)-(u-x) for u,v in fp]
        check((min(values),max(values))==((-4,6) if i<3 else (0,10)))
        new=set(fp)-set(places[:pos])
        if i in (2,5):check(not set(cells)&new)
    counts={}
    for R in range(59,4*P):
        cells,e,p,d,path=realization(a,b,R,7)
        check(counts.setdefault(R%P,len(cells))==len(cells))
        if R<=K:check(prices(path[0],e,p)[R]==edge(R))
    check(len(counts)==P and set(counts.values())==set(range(22,34)))
    residues=sorted(k for k,v in counts.items() if v==22)
    check(residues==[10,81])
    for R in range(4*P,5*P):
        check(long_seed(R)==realization(14,0,R,7)[0],'compressed seed',R)
    for q in (7,10**100):
        for R in (10+q*P,81+q*P):check(len(long_seed(R))==22)
    print('Compressed long seeds checked for all residues.')
    print('Long branch mass range',min(counts.values()),max(counts.values()),
          'minimum at residues',residues)


def scan(m,at,width):
    """Stop on the first good width-window with start at most at."""
    mask=(1<<width)-1
    good={int(s,2) for s in language(width)}
    board={}
    seed=[]
    hits={}
    nodes=0

    def dfs(x,y,d,t,tape):
        nonlocal nodes
        nodes+=1
        if t>=width and tape in good:
            check(tuple(seed) not in hits)
            hits[tuple(seed)]=t-width
            return
        if t>=at+width:return
        place=(x,y)
        old=board.get(place)
        choices=(old,) if old is not None else ((1,0) if len(seed)<m else (0,))
        for b in choices:
            new=b and old is None
            if new:seed.append(place)
            board[place]=1-b
            h=(d+1-2*b)%4
            u,v=TURNS[h]
            dfs(x+u,y+v,h,t+1,(2*tape+b)&mask)
            if new:seed.pop()
        if old is None:del board[place]
        else:board[place]=old

    dfs(0,0,0,0,0)
    print('Search m,width,last start,nodes,hits',m,width,at,nodes,len(hits))
    return hits


def prefix_only():
    check(not scan(3,119,100),'pure prefix test')
    s=((-1,0),(-2,1),(2,-3))
    v=trace(s,182+P)
    check(v[0][79:79+99] in language(99),'prefix boundary')
    e,p=candidate(v[0])
    check(e==182)
    confirm(s,v,e,p)
    print('Width 99 occurs at 79 for',s,'entry',e)


def sparse():
    # Even the weaker 20-letter overlap bound gives s <= 175.
    # Include the counterexample just outside the result, at n=212, r=56.
    hits=scan(2,175,56)
    check(len(hits)==8)
    tight=[]
    for s,t in sorted(hits.items(),key=lambda z:z[1]):
        check(len(s)==2)
        path=trace(s,4400)
        e,p=candidate(path[0])
        confirm(s,path,e,p)
        costs=prices(path[0],e,p)
        check(costs[K]==e)
        longest=next(r-1 for r,v in enumerate(costs) if v==e)
        for r in range(56,K+1):
            if e==costs[r]:continue
            for n in (e,costs[r]):
                if n>=211:
                    check(n-r>=156,'sparse mismatch',n,r,s)
                    if n-r==156:tight.append((s,n,r,e,costs[r]))
        print('Hit',s,'start',t,'E',e,'phase',p,'longest pre-entry match',longest)
    check(tight==[(((0,1),(1,1)),212,56,276,212)],tight)
    print('Sharp sparse exception',tight)

    # Import precisely the reference data required from the entry spectrum.
    folder=HERE.parent.parent/'spectrum'
    ref={}
    for line in (folder/'table.txt').read_text(encoding='ascii').splitlines():
        n,m,_=map(int,line.split())
        if n<211:check(m==minimum(n+20,n),'small lambda',n)
        if 211<=n<=954:ref[n]=m
    check(set(ref)==set(range(211,955)) and ref[212]==3)
    check(Counter(ref.values())=={1:16,2:578,3:150})
    targets={n for n,m in ref.items() if m==3}
    margins=[]
    for line in (folder/'a3.txt').read_text(encoding='ascii').splitlines():
        if line.startswith('#'):continue
        n,m,total,*v=map(int,line.split())
        if n not in targets:continue
        check(m==3 and total>0 and len(v)==6)
        s=tuple(zip(v[::2],v[1::2]))
        check(len(set(s))==3)
        path=trace(s,n+P)
        e,p=candidate(path[0])
        check(e==n)
        confirm(s,path,e,p)
        h=n-155
        bits=path[0][:e]+standard(p,h)
        valid=language(h)
        check(all(bits[i:i+h] not in valid for i in range(n)),n,'three-cell entry')
        margins.append(n)
        targets.remove(n)
    check(not targets,targets)
    print('Three-cell reference entries checked at width n-155',len(margins))


def envelope():
    diffs=[]
    for n in range(211):
        base=minimum(n+20,n)
        check(base==minimum(n+21,n))
        for r in range(5,n+20):
            if minimum(r,n)!=base:diffs.append((n-r,n,r,minimum(r,n),base))
    check(len(diffs)==5253)
    steps=[]
    height=5
    for delta in sorted({a for a,*_ in diffs}):
        d,n,r,m,z=max((row for row in diffs if row[0]==delta),key=lambda t:t[2])
        if r>=height:
            height=r+1
            steps.append((d,height,n,r,m,z))
    check([row[:2] for row in steps]==
          [(-11,14),(-10,17),(-9,20),(-7,39),(18,40),(67,56),(68,57),(82,99)])
    print('Small price discrepancies',len(diffs))
    for row in steps:print('Step D,h,n,r,mu,lambda',*row)


def main():
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--target',type=int,help='a counterexample one below the sharp target threshold')
    g.add_argument('--example',type=int,help='show a finite example with E=N_r+1 and least anomalous N_r')
    p.add_argument('--prefix',action='store_true',help='include the optional pure three-cell prefix proof')
    p.add_argument('--local',action='store_true',help='only verify the sharp anomaly boundary')
    args=p.parse_args()
    if args.target is not None:
        print(json.dumps(target(args.target)))
        return
    if args.example is not None:
        print(json.dumps(example(args.example)))
        return
    pair_bound()
    finite_ends()
    infinite_end()
    if not args.local:
        sparse()
        envelope()
    if args.prefix:prefix_only()
    print('PASS.')


if __name__=='__main__':main()
