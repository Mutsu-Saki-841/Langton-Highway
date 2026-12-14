"""Diagonal supplement, radius at least 146 and window at least 6966.

With no position arguments, verify the finite rim from the short catalogues.
Use --tail to regenerate the static residuals by actual ant replay.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from functools import cache
import gzip
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import side
import ray_rebuild
from remote import HERE,HOME,CEILING,check,menu,prefix

sys.path.insert(0,str(HOME.parent/'tools'))
import placement

RIM=146
R=side.R0
W=side.START
TAIL=HERE/'rim-tail.csv'
TABLE=HERE/'rim-budget.csv.gz'


@cache
def fixed(g):
    groups=defaultdict(list)
    if g==0:
        with gzip.open(HOME/'budget/data/onset-bins.csv.gz','rt',encoding='ascii') as h:
            for role,b,e,m,x,y in csv.reader(h):
                if role=='E':groups[int(b)].append((int(e),int(m),int(x),int(y),0))
    else:
        with gzip.open(HOME/'extension/data/extra_finalists.csv.gz','rt',encoding='ascii') as h:
            for row in csv.reader(h):
                m,x,y,e,p,b,*_=map(int,row)
                groups[b].append((e,m,x,y,p))
    return groups


def lower(u):
    """Feasible scores for R=146, r=6966, hence lower bounds throughout."""
    score=[0]*(CEILING+1)
    for g in range(u+1):
        for c in menu.ceiling_group(not g)[20]:
            if c.rho<=RIM:score[c.f]=max(score[c.f],c.score(W,c.end(RIM,W)))
    for g in menu.positive():
        for n in range(1+(RIM-max(-g.x,-g.y))//(2*g.k)):
            b=g.raw[0]+g.inc[0]*n
            score[b]=max(score[b],g.score(W,n))
    prefix(score)
    check(score[199]>9977,'inactive')
    return score


@cache
def radius(g,b,floor):
    """A necessary radius to attain E>=floor in the exact-fee static layer."""
    rows=menu.exact_rows(('square','extra')[g],b)
    curves=(menu.Curve.parse(v) for kind,v in rows if kind=='C' and not v[5])
    return min((c.rho for c in curves if c.base>=floor),default=None)


def candidates():
    offers=[set(),set()]
    thresholds=[{},{}]
    gates={}
    for u in range(2):
        score=lower(u)
        for g in range(u+1):
            for b,records in fixed(g).items():
                floor=score[b]
                top=max(records)[0]
                if top<=floor:
                    if top==floor:
                        offers[u].update((b,e,m,x,y) for e,m,x,y,p in records if not p and e==top)
                    continue
                rho=radius(g,b,floor)
                if rho is None:continue
                thresholds[u][g,b]=floor
                a,h=gates.get((g,b),(rho,floor))
                gates[g,b]=(min(a,rho),min(h,floor))
    return offers,thresholds,[(g,b,*v) for (g,b),v in sorted(gates.items())]


def compile_cpp(driver,tmp,name):
    exe=tmp/(name+'.exe' if sys.platform=='win32' else name)
    subprocess.run([*driver,'-O3','-std=c++17',str(HERE/(name+'.cpp')),'-o',str(exe)],check=True)
    return str(exe)


def verify_tail(driver,tmp,gates):
    path=tmp/'gates.txt'
    with path.open('x',encoding='ascii') as out:
        for row in gates:print(*row,file=out)
    ray_rebuild.extract(tmp)
    prog=compile_cpp(driver,tmp,'rim_tail')
    dst=tmp/'tail.csv'
    subprocess.run([prog,str(tmp),str(path),str(dst)],cwd=HOME.parent,check=True)
    check(dst.read_text(encoding='ascii')==TAIL.read_text(encoding='ascii'),'static rows')


@cache
def bend(b,e,m,x,y):
    name,mask=menu.meta(m)
    state=placement.query(mask,x,y,width=int(name.split('x')[0]),lengths=[W,W+1])
    check(state['active'] and (state['N5'],state['E'])==(b,e),'replay',m,x,y)
    v=state['N'+str(W)]
    if e==v:return ()
    check(v<e and state['N'+str(W+1)]==v+1,'multiple losses',m,x,y)
    return (W+e-v,)


def profiles(tmp,offers,thresholds):
    rays=side.load(rim=True)
    with TAIL.open(encoding='ascii') as h:
        tail=[tuple(map(int,row)) for row in csv.reader(h)]
    check(len(set(tail))==len(tail)==14,'tail length')
    for u in range(2):
        picks=offers[u]
        for b,e,m,x,y in tail:
            h=thresholds[u].get((int(m>=65536),b))
            if h is not None and e>=h:picks.add((b,e,m,x,y))
        losses=[]
        with (tmp/f'profiles{u}.txt').open('x',encoding='ascii') as out:
            for b,m,x,y,c,p,*d in rays:
                if u or m<65536:
                    check(p>0 and d[:p]==sorted(d[:p]) and max(d[p:],default=0)<=W,'ray')
                    print(1,b,max(-x,-y),c,0,0,0,p,*d[:p],file=out)
            for g in menu.positive():
                check(max(g.fixed,default=0)<W,'fixed losses')
                print(2,g.raw[0],max(-g.x,-g.y),g.e,g.inc[0],g.delay,g.k,
                      len(g.mobile),*(l+1 for l in g.mobile),file=out)
            for p in sorted(picks):
                b,e,m,x,y=p
                d=bend(*p)
                losses.extend(d)
                print(3,b,max(abs(x),abs(y)),e,0,0,0,len(d),*d,file=out)
        print('Union' if u else 'Square','static',len(picks),'bends',sorted(losses),flush=True)


def guide(path):
    rays=side.load()
    with path.open('x',encoding='ascii') as h:
        for u in range(2):
            part=[t for t in rays if u or t[1]<65536]
            for e in (0,1):
                rad=R+e
                bands=list(side.menu_bands(part,u,e))
                for z in range(side.MIN,side.STOP):
                    if z<1590:top,where=side.peak(bands,rad,z,u)
                    else:top,where=side.plateau(rad,52*rad-z,u)
                    check(where[-1][1]<=1398,'unexpected guide interval')
                    print(u,e,z,top,len(where),*(v for row in where for v in row),file=h)


def compress(path):
    groups=defaultdict(list)
    with path.open(encoding='ascii') as h:
        for row in csv.reader(h):
            u,r,z,a,b=map(int,row)
            check(z<side.SWITCHES[u,r%2][1],'changed budget cutoff',u,r,z,a,b)
            groups[u,r,a,b].append(z)
    data=[]
    for (u,r,a,b),values in groups.items():
        check(values==sorted(set(values)),'duplicate')
        for _,g in groupby(enumerate(values),key=lambda w:w[1]-w[0]):
            arc=[z for i,z in g]
            data.append((u,r,min(arc),max(arc),a,b))
    return sorted(data)


def load():
    with gzip.open(TABLE,'rt',encoding='ascii') as h:
        return [tuple(map(int,row)) for row in csv.reader(h)]


def answer(rad,r,union=False):
    check(rad>=RIM and r>=W,'outside diagonal rim')
    z=52*rad-r
    if rad>=R or z>=side.STOP:return side.answer(rad,r,union)
    e=rad%2
    common=side.answer(R+e,52*(R+e)-z,union)
    check(common['budget_intervals'][-1][1]<=1398,'unexpected high reference')
    for u,s,l,h,a,b in load():
        if u==union and s==rad and l<=max(side.MIN,z)<=h:
            common['budget_intervals'].append([a,b])
    common.update(R=rad,r=r,budget_intervals=side.merge(common['budget_intervals']))
    return common


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('R',type=int,nargs='?')
    p.add_argument('r',type=int,nargs='?')
    p.add_argument('--union',action='store_true')
    p.add_argument('--tmp-root',type=Path)
    p.add_argument('--tail',action='store_true',help='replay the high-radius fixed cases')
    p.add_argument('--new',type=Path,help='write a fresh compressed table')
    cmd=p.add_mutually_exclusive_group()
    cmd.add_argument('--compiler',default='c++',help='GNU-compatible C++ compiler')
    cmd.add_argument('--zig',help='Zig executable for zig c++')
    args=p.parse_args()
    if args.R is not None:
        if args.r is None or args.new or args.tail:p.error('Use R r without --new or --tail.')
        print(json.dumps(answer(args.R,args.r,args.union),indent=2))
        return
    if args.union:p.error('--union is only for queries.')
    driver=[args.zig,'c++'] if args.zig else [args.compiler]
    with tempfile.TemporaryDirectory(prefix='ant-rim-',dir=args.tmp_root) as tmp:
        path=Path(tmp).resolve()
        offers,thresholds,gates=candidates()
        print('Group, fee, radius floor, score floor',gates,flush=True)
        if args.tail:verify_tail(driver,path,gates)
        profiles(path,offers,thresholds)
        guide(path/'guide.txt')
        subprocess.run([compile_cpp(driver,path,'rim_sweep')],cwd=path,check=True)
        data=compress(path/'extra.csv')
        if args.new:
            with args.new.open('xb') as f,gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as h:
                for row in data:h.write((','.join(map(str,row))+'\n').encode('ascii'))
        else:check(data==load(),'additional intervals')
        print('PASS.',len(data),'compressed rows.')


if __name__=='__main__':main()
