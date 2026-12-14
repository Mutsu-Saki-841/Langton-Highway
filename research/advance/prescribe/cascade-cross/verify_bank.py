"""Verify the bank, witness API, and coverage. Optional full source proof.

No flags: compact arithmetic and all missing first classes.
--cascadecheck C: physically replay the 5,701 selected roots and the 12 extra points.
Also pass --wavecheck W --residues R for the full two-bank projection.
Add --full --greedy G to replay all 116,104 sources and the deterministic selection.
"""
from argparse import ArgumentParser
from bisect import bisect_left
from hashlib import sha256
from itertools import accumulate
from math import gcd
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

import archive as store
import cascade_query as query
from cascade_api import rates, need, verify, UP, score

HERE=store.HERE
SINGLE=HERE.parent/'wave-cross'/'roots.txt.gz'
SELECTED_SHA='76b14d5c7f9d67a5740c68ceafbb140152f01e577aeba6122231591071b1ba08'
SCORE_SHA='7fe4a6be6f92363f2a8107d3b3e249eb986db72dde259e17ec286aeda1ec0352'
FIRST_SHA='d74e1fb9478490c7b6f7b3240fd155444134eabba4ecbef800aaf1f764c7933d'


def run(exe,*args):
    out=subprocess.run([str(Path(exe).resolve()),*map(str,args)],check=True,
                       stdout=subprocess.PIPE).stdout
    return store.lines(out.splitlines())


def arithmetic():
    need(store.digest(store.read(query.BANK))==SELECTED_SHA and
         store.digest(store.read(store.TODO))==store.TODO_SHA,'compact archive hashes')
    need(rates()==query.RATES,'wave costs')
    roots=query.bank()
    checks=0
    for p in roots:
        for q in (0,1,10**30):
            for r in (46,65,66,67,1412,p.X[-1]+1872*q,p.X[0]+1872*q+1,10**20):
                n=p.cost(r,q)
                if r>=66:
                    expected=(p.row[6]+q*sum(p.row[12::3])
                              -sum(max(0,l+1-r) for l in p.fixed)
                              -sum(max(0,x+1872*q-r) for x in p.X))
                    need(n==expected,('price',p.source,q,r))
                need(p.invert(r,n)==q,('inversion',p.source,q,r))
                checks+=1
    pinned=[]
    for r,n in store.SPECIAL:
        w=query.witness(r,n)
        need(w is not None and w['entry']>=n and
             len(set(w['sites']))==w['mass']==3,('pinned query',r,n))
        print('pinned',r,n,'root',w['root'],'q',w['q'],'E',w['entry'],'phase',w['phase'])
        pinned.append(w)
    print('queries',checks,'all-affine through',query._affine_limit())
    return pinned


def crt():
    """Solve each intersection from the second side by a modular inverse."""
    todo=sorted(store.integers(store.read(store.TODO)))
    need(len(todo)==len(set(todo))==313 and len({r for r,_ in todo})==300,
         'first holes')
    missing=[]
    holes=[]
    hits=0
    signature=sha256()
    for r,a in todo:
        step=query.RATES[min(r,66)]
        values=query._classes(r)
        g=gcd(step,1780)
        mod=1780//g
        inverse=pow(step//g,-1,mod)
        for e in range(a%g,step,g):
            v=values[e]
            if v is None:
                missing.append((r,a,step,e))
                continue
            n,i=v
            q=((a-n)//g*inverse)%mod
            first=n+q*step
            need(first%1780==a and first%step==e and first-mod*step<n and
                 query.bank()[i].cost(r,q)==first,'minimal CRT price')
            signature.update(f'{r} {a} {e} {first}\n'.encode('ascii'))
            hits+=1
            for target in range(first-mod*step,119165,-mod*step):
                holes.append((r,target))
    expected=list(store.integers(store.read(HERE/'gaps.txt')))
    finite=list(store.integers(store.read(HERE/'finite.txt')))
    first_absent=set(todo)
    need(sorted(missing)==expected and len(missing)==419 and hits==601186,'infinite gaps')
    need(sorted(holes)==[v for v in finite if (v[0],v[1]%1780) in first_absent]
         and len(holes)==51,'missing first finite exceptions')
    need(all(query.witness(*v) is None for v in finite) and len(finite)==87,
         'listed finite exceptions')
    print('CRT progressions',hits,'absent',len(missing),'finite on absent first classes',
          len(holes),'signature',signature.hexdigest())
    return signature.hexdigest()


def full_minima(full_raw,result):
    """Recompute the progression signatures by direct lengths and forward CRT steps."""
    todo=sorted(store.integers(store.read(store.TODO)))
    widths=sorted({r for r,_ in todo})
    need(widths[0]==46 and widths[1]==66,'first deficient widths')
    late=[(r,r-66,[10**9]*7664) for r in widths[1:]]
    entries={r:table for r,_,table in late}
    short=entries[46]=[10**9]*7626
    for v,w in zip(store.integers(full_raw),store.integers(result),strict=True):
        c=w[50]
        e=c%7626
        if c<short[e]:
            short[e]=c
        n=w[70]
        k=v[9]-2
        fixed=w[72:]
        pref=tuple(accumulate((x-65 for x in fixed),initial=0))
        for r,gap,table in late:
            a=bisect_left(fixed,r)
            cost=n+(k+len(fixed)-a)*gap+pref[a]
            e=cost%7664
            if cost<table[e]:
                table[e]=cost
    sig=sha256()
    for r,a in todo:
        t=entries[r]
        b=len(t)
        L=1780*b//gcd(1780,b)
        active=[]
        for n in range(a,L,1780):
            e=n%b
            if t[e]<10**9:
                first=n+((t[e]-n+L-1)//L)*L
                active.append((e,first))
        for e,n in sorted(active):
            sig.update(f'{r} {a} {e} {n}\n'.encode('ascii'))
    print('full first CRT prices',sig.hexdigest())
    return sig.hexdigest()


def certificate(args,d):
    bank=query.bank()
    small=d/'selected.dat'
    output=d/'selected.out'
    small.write_bytes(store.ascii_rows(p.row for p in bank))
    got=run(args.cascadecheck,small,UP,args.jobs)
    need(store.digest(got)==SCORE_SHA,'selected score digest')
    output.write_bytes(got)
    for i,(v,raw) in enumerate(zip(bank,store.integers(got),strict=True)):
        p=score(i,v.row,raw)
        need((p.phase,p.prices,p.lengths)==(v.phase,v.prices,v.fixed),
             ('selected physical mismatch',i))
    return small,output


def projection(args,d,small,output,signature):
    orig=d/'single.dat'
    previous=d/'single.out'
    orig.write_bytes(store.read(SINGLE))
    previous.write_bytes(run(args.wavecheck,orig,UP,args.jobs))
    need(store.digest(previous.read_bytes())==FIRST_SHA,'first bank digest')
    observed=store.project(run(args.residues,orig,previous,small,output))
    if not args.full:
        return
    full_raw=store.read(store.ROOTS)
    store.old_rows(full_raw)
    joined=d/'full.dat'
    costs=d/'full.out'
    joined.write_bytes(full_raw)
    result=run(args.cascadecheck,joined,UP,args.jobs)
    costs.write_bytes(result)
    need(store.digest(result)==store.OUTPUT_SHA,'full digest')
    before=store.project(run(args.residues,orig,previous,joined,costs),True)
    need(before==observed,'coverage changed')
    need(full_minima(full_raw,result)==signature,'joint minima differ')
    ids=list(map(int,run(args.greedy,orig,previous,joined,costs,store.TODO).splitlines()))
    need(ids==[p.source for p in query.bank()],'different greedy selection')
    store.package(full_raw,result,ids,output.read_bytes())


def main():
    ap=ArgumentParser(description=__doc__)
    for key in ('cascadecheck','wavecheck','residues','greedy'):
        ap.add_argument('--'+key,type=Path)
    ap.add_argument('--jobs',type=int,default=1)
    ap.add_argument('--full',action='store_true')
    args=ap.parse_args()
    if bool(args.wavecheck)!=bool(args.residues) or (args.wavecheck and not args.cascadecheck):
        ap.error('projection needs --cascadecheck --wavecheck --residues')
    if bool(args.greedy)!=args.full or (args.full and not args.wavecheck):
        ap.error('--full and --greedy are used together with all projection options')
    pinned=arithmetic()
    signature=crt()
    if args.cascadecheck:
        with TemporaryDirectory() as td:
            d=Path(td)
            sm,out=certificate(args,d)
            expanded=verify(args.cascadecheck,[w['certificate'] for w in pinned],args.jobs)
            for w,p in zip(pinned,expanded,strict=True):
                need(p.N(w['r'])==w['n'] and p.entry()==w['entry'] and p.phase==w['phase']
                     and p.R()==w['radius'],'expanded query replay')
            print('physically verified',len(pinned),'pinned expansions')
            if args.wavecheck:
                projection(args,d,sm,out,signature)
    print('OK')


if __name__=='__main__':
    main()
