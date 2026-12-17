"""Review both closed frontiers and verify the equality example."""
from pathlib import Path
from collections import Counter
F=Path(__file__).resolve().parent
def need(q):
    if not q:raise ValueError('mismatch')
def read(name):
    data=(F/name).read_text(encoding='ascii').splitlines()
    need(len(data)==9 and data[-1]=='closed 9/1 guard 13')
    d=tuple(map(int,data[-2].split()[1:]))
    need(d==(0,6,12,16,20,22,24,25,23,23,18,20,21))
    out=[]
    for k,row in enumerate(data[:-2],2):
        h,*f=row.split()
        need(int(h)==k and len(f)%2==0)
        tab=dict(zip(f[::2],map(int,f[1::2]),strict=True))
        out.append(tuple(tab[x] for x in ('states','returns','nodes','reached','digest')))
    return out,d

def witness():
    moves=((0,1),(1,0),(0,-1),(-1,0))
    state={}
    rows=[0,0,2,-4,-4,-2,-2,-4,-2,-2,-2,-2,-2]
    y0=0
    for i,y in enumerate(rows):
        t=x=0;h=1
        y0=y
        while 0<=x<7:
            b=state.get((x,y),False)
            h=(h+1-2*int(b))%4
            state[x,y]=not b
            dx,dy=moves[h]
            x+=dx;y+=dy;t+=1
            need(t<1000)
        need(x==(-1 if i+1<len(rows) else 7))
        print('entry',y0,'exit',x,y,'steps',t,'distinct',len(state))
    need(y==-1)
    c=Counter(i for i,j in state)
    need([c[x] for x in range(7)]==[8,7,7,5,5,3,3])
    need(len(state)==9*7-25)
    print('tight for free re-entry',len(state))

if __name__=='__main__':
    a,d=read('front.txt')
    need((a,d)==read('front_check.txt'))
    print('states, returns, nodes',*(sum(t[i] for t in a) for i in range(3)))
    print('deficit table',*d)
    witness()
    print('OK')
