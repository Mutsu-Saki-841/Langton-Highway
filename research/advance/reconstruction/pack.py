"""Pack many independent bridge choices inside a small square."""
from collections import defaultdict
from math import isqrt
from pathlib import Path
from random import Random
from bridges import W,need,words,certify,path,F,D,flip,simulate
from decks import radius
import argparse

def choose(m):
    need(m>0 and m%2==1)
    pool=defaultdict(list)
    for w in words(m):
        p,I,S=simulate(w)
        a=F(p[-1])
        if min(map(F,p))<0 or max(map(F,p[:-1]))>=a:continue
        pool[a,D(p[-1]),len(S),len(I)].append(w)
    key=max(pool,key=lambda t:len(pool[t]))
    return key,pool[key]


def connector(s,up):
    need(s%2==0 and s>=8)
    return ('0100'+'10'*(s//2-1)+'01') if up else ('01'+'10'*(s//2)+'11')


def verify_connectors():
    for s in (8,10,12,20,24,32,56,98,202,504):
        for r in (0,1):
            w=connector(s,r==0);h=2*r
            p,I,S=simulate(w,h)
            need(len(S)==len(w)==s+4 and len(I)==s//2+1+2*r)
            need((F(p[-1]),D(p[-1]),p[-1][2])==(0,s,2-h))
            need(all(1<=F(u)*(1-2*r)<=3 for u in p[1:-1]))
            need(all(-1<=D(u)<=s+1 for u in p))


def design(e,m):
    need(e>=16*m+5 and m%2==1)
    s=4*m+12
    t=(isqrt(e//m)-1)//2*2+1
    q=(e-5-(s+4)*(t-1))//(2*t*m)
    tail=e-(s+4)*(t-1)-2*t*m*q
    need(q>0 and 5<=tail<5+2*t*m)
    return s,t,q,tail


def run(e,m,group,seed,nature=False):
    s,t,q,L=design(e,m)
    key,pool=group
    f,d,r,c=key
    H=2*q*f
    rng=Random(seed)
    blocks=[]
    for j in range(t):
        for i in range(q):
            blocks.extend((rng.choice(pool),flip(rng.choice(pool))))
        if j+1<t:blocks.append(connector(s,j%2==0))
    lead=''.join(blocks)
    w=lead+('01'*L)[:L]
    phase=21 if e%2==0 else 102
    need(len(w)==e and w[-1]!=W[phase-1])
    field=certify(w,phase)
    v,I,history=simulate(lead)
    need((F(v[-1]),D(v[-1]),v[-1][2])==(H,s*(t-1),0))
    need(len(history)==2*r*t*q+(s+4)*(t-1))
    need(len(field)==q*t*r+(s+4)*(t-1)//2+L//2+14)
    need(len(field)<=e//2+14)
    need(min(map(F,v))>=-2 and max(map(F,v))<=H+3)
    need(min(map(D,v))>=-2*m and max(map(D,v))<=(t-1)*s+2*m)
    need(2*radius(field)<=H+L+12+(t-1)*s+2*m+12)
    if nature:
        print('m',m,'B class',key,'alphabet',len(pool),'pairs per lane',q,
              'lanes',t,'E',e,'phase',phase,'mass',len(field),'radius',radius(field))
    return w,phase,field


def check():
    verify_connectors()
    for m in (5,7,11,13,15,17):
        group=choose(m)
        for i in range(5):
            a=run(7014+i,m,group,1901+i,i==0)
            b=run(7014+i,m,group,1198+i,i==1)
            if len(group[1])>1:need(a[0]!=b[0])
    print('PASS')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--case',nargs=3,type=int,metavar=('E','M','S'),help='entry, odd bridge length, choice seed')
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    if a.case:
        e,m,u=a.case
        w,b,F0=run(e,m,choose(m),u,True)
        if a.save:a.save.write_text(''.join('%d %d\n'%t for t in sorted(F0)),encoding='ascii',newline='\n')
    else:check()

