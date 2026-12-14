"""Small exact checks for STANDARD.md. Python 3.10+, standard library.

Pass --prepare to expand the square branch table into scratch/branches.csv
for check_ordinary.cpp. The default needs no external census data.
"""
from __future__ import annotations
import argparse
from collections import Counter
import gzip
import hashlib
import re
from pathlib import Path
import check_strips as cs

require=cs.require
DATA=cs.HERE.parents[1]/'data'/'branches.csv.gz'
SHA='405f4370ba74d37288f61fea85c1bc27d71896f839e3bbb8a32a6cf79991c3c1'
HEADER=b'mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k'
EXPECTED={(1,1):1723802,(1,2):16414,(2,2):50254,(2,3):34612,
          (3,3):7201,(3,4):234,(4,4):410,(5,5):14,(6,6):1}

def prepare(source:Path,output:Path):
    digest=hashlib.sha256()
    ct=Counter()
    skip=0
    output.parent.mkdir(parents=True,exist_ok=True)
    with gzip.open(source,'rb') as f,output.open('wb') as g:
        require(next(f).strip()==b'group,'+HEADER,"header")
        g.write(HEADER+b'\n')
        for line in f:
            if not line.startswith(b'4x4,'):
                continue
            payload=line[4:].rstrip(b'\r\n')+b'\n'
            digest.update(payload)
            g.write(payload)
            s=payload.split(b',')
            if int(s[10]):
                skip+=1
                continue
            delay,mass,k=map(int,(s[9],s[12],s[13]))
            require(k==1 and delay%104==mass%104==0,"type")
            ct[delay//104,mass//104]+=1
    require(skip==27 and ct==EXPECTED,("composition",ct,skip))
    require(digest.hexdigest()==SHA,"input order or data changed")
    print(f'PASS. Expanded {ct.total()+skip:,} square branches with verified content digest.')

def standard_path(d):
    h=x=y=0
    offsets=[]
    for b in cs.W:
        offsets.append(h)
        d=(d+1-2*int(b))%4
        dx,dy=cs.MOTION[d]
        x+=dx
        y+=dy
        h=-x-y
    return d,h,x,y,offsets

def geometry():
    for d in range(4):
        end,h,x,y,_=standard_path(d)
        require(end==d and abs(x)==abs(y)==2,"heading")
        require(h==(0,-4,0,4)[d],"drift")
    _,_,_,_,H=standard_path(3)
    require(min(H)==0 and max(H)==10,"height range")
    rows=[]
    for s in range(4):
        # Last negative event and first event at or above height 4M.
        # Use floor division, also for negative integers.
        i=1+max(t+104*((-1-s-a)//4) for t,a in enumerate(H))
        def j(M):return min(t-104*((s+a-4*M)//4) for t,a in enumerate(H))
        def y(t):return 4*(t//104)+H[t%104]+s
        for M in range(3,9):
            e=j(M)
            require(e==j(3)+104*(M-3),"through length")
            require([y(t) for t in (i-1,i,e-1,e)]==[-1,0,4*M-1,4*M],"endpoints")
            require(all(0<=y(t)<4*M for t in range(i,e)),"in-strip order")
            word=''.join(cs.W[t%104] for t in range(i,e))
            nxt=''.join(cs.W[t%104] for t in range(i,j(M+1)))
            mid=len(word)//2
            require(mid>=29 and nxt==word[:mid]+
                    ''.join(cs.W[t%104] for t in range(i+mid,i+mid+104))+word[mid:],
                    "interior insertion")
        rows.append((s,i,j(3),j(3)-i))
        if s==2:
            require(j(2)==-48<i,"two copies")
    require(rows==[(0,0,150,150),(1,-1,149,150),(2,-2,56,58),(3,-83,55,138)],"table")
    print("PASS. (s, i, j3, length) =",rows)

def all_lengths(w):
    starts=[]
    E=len(w)-104
    last=None
    for i in range(E+1):
        ph=cs.phase20.get(w[i:i+20])
        if last is not None and ph!=(last+1)%104:
            starts.append((u,i+19))
        if ph is not None and (last is None or ph!=(last+1)%104):
            u=i
        last=ph
    require(u==E and last is not None,"permanent interval")
    return starts

def check_example():
    # An actual early root for which the centered-match shortcut need not
    # succeed. Four ordinary replays independently verify its early laws.
    records=[]
    for n in range(4):
        E=80260+208*n
        rec=cs.run(0x3C16,-153-2*n,-135-2*n,E)
        N,large=cs.measure(rec.word)
        runs=all_lengths(rec.word)
        lens=[v-u for u,v in runs]
        require([(u,v) for u,v in runs if v-u>=104]==large,"independent run list")
        require([v-u for u,v in large]==[7132+104*n,4429+104*n],"growing lengths")
        if not n:
            base=N
            initial=lens
            records=[i for i,v in enumerate(lens) if v>=104]
        require(N==base and lens==[a+104*n*(i in records) for i,a in enumerate(initial)],
                "early profiles")
    print('PASS. Four replays of ordinary root 0x3C16, including both growing intervals.')

def check_minima():
    summary=(cs.HERE/'ordinary-run.txt').read_text(encoding='ascii')
    rows=re.findall(r'^p=(\d+) minimum=(\d+) count=(\d+) witness=(\d+),(-?\d+),(-?\d+),(\d+)$',
                    summary,re.M)
    require(len(rows)==6,"minimum table")
    for expected,row in enumerate(rows,1):
        p,L,ties,m,x,y,e=map(int,row)
        require(p==expected and L>=352 and ties>0,"minimum type")
        for n in (0,1):
            E=e+104*p*n
            w=cs.run(m,x-2*n,y-2*n,E).word
            N,_=cs.measure(w)
            lens=[b-a for a,b in all_lengths(w)]
            def score(r):
                return E-sum(max(0,ell-r+1) for ell in lens)
            if n==0:
                base=N
                prev=lens
                before=[score(r) for r in (L,L+1,L+2)]
            else:
                require(N==base and len(prev)==len(lens),"invariant")
                delta=[a-b for a,b in zip(lens,prev)]
                growing=[b for b,d in zip(prev,delta) if d]
                require(set(delta)<={0,104} and len(growing)==p and min(growing)==L,"minimum")
                diffs=[score(r)-b for r,b in zip((L,L+1,L+2),before)]
                require(diffs==[0,0,growing.count(L)],"sharpness")
        print(f'PASS. p={p}: 0x{m:04X}, base ({x},{y}), first increasing length {L+2}.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prepare',action='store_true')
    p.add_argument('--source',type=Path,default=DATA)
    p.add_argument('--output',type=Path,default=cs.HERE/'scratch/branches.csv')
    args=p.parse_args()
    cs.reference()
    require(all(f'{v:04b}' in cs.W+cs.W for v in range(16)),"shorter factors")
    geometry()
    check_example()
    check_minima()
    if args.prepare:
        prepare(args.source,args.output)

if __name__=='__main__':
    main()

