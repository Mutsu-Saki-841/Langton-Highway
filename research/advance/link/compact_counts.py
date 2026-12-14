"""All-window counts on the short-ended two-patch family in COMPACT.md."""
from __future__ import annotations
from construction import W,need
from law import compact_turn,windows,runs45,cyclic
import compact as c
from pathlib import Path
from functools import cache
from tempfile import TemporaryDirectory
import argparse,subprocess

@cache
def gate(h,r):
    return windows(W+c.ENTRY+c.last(h)+W,r)

@cache
def step(h,r):
    if r>=45:return 920+100*h
    if r<5:return 0
    t=cyclic(c.cycle(1),r)
    return t+(h-1)*(cyclic(c.cycle(2),r)-t)

def exact(h,n,r):
    need(h>=1 and n>=0 and r>=1)
    e=h%2
    if r<5:return 0
    if r>=45:
        _,E,_,_=c.closed(h,n)
        T=26*(64+2*h+2*e+16*n)
        last=26*(40+2*h-2*e+16*n)
        return E-max(0,T+15-r)-(2*h+3)*max(0,T+17-r)-max(0,last+18-r)
    size=28*h*h+104*h+210+2*e
    val=0
    for sign in (-1,1):
        q=(2*h+4+sign*(2*h-6))//2
        a=compact_turn(sign)
        val+=q*windows(W+a+W,r)
        size-=q*len(a)
    need(size>=0 and size%2==0)
    val+=size//2 if r==5 else size
    return val+gate(1,r)+(h-1)*(gate(2,r)-gate(1,r))+n*step(h,r)

def analyze():
    for h in (1,2,3,4,11,12,23,32):
        for n in (0,1,2):
            M,E,f,v=c.closed(h,n);T=26*(64+2*h+2*(h%2)+16*n)
            data=W*2+c.ENTRY+c.cycle(h)*n+c.last(h)+W*2
            need(runs45(data)==[(0,223),(len(data)-210,len(data))])
            need((exact(h,n,5),exact(h,n,6),exact(h,n,T+17))==(f,v,E))
            need(exact(h,n,10)==28*h*h+119*h+329+2*(h%2)+(447+65*h)*n)
            lanes,turns=c.design(h,n)
            need(26*abs(lanes[-1][0][0]-lanes[-1][1][0])==26*(40+2*h-2*(h%2)+16*n))
            for r in range(5,46):
                need(cyclic(c.cycle(h),r)==step(h,r))
                need(windows(data,r)==gate(1,r)+(h-1)*(gate(2,r)-gate(1,r))+n*step(h,r))
                actual=sum(windows(W+compact_turn(sign,U,V,Y)+W,r)
                           for _,_,U,V,Y,sign in turns)+windows(data,r)
                need(actual==exact(h,n,r))
    print('PASS local words and splices through length 45')

def run(h,n,exe,path):
    cells=c.seed(h,n);M,E,b,t=c.closed(h,n);need(len(cells)==M)
    path.write_text(''.join('%d %d\n'%a for a in sorted(cells)),encoding='ascii',newline='\n')
    out=subprocess.check_output([exe,str(path),str(E),str(b),str(t)],text=True).splitlines()
    need(out[-1]=='PASS' and list(map(int,out[2].split()[2:]))==[exact(h,n,r) for r in range(1,46)])
    T=26*(64+2*h+2*(h%2)+16*n);last=26*(40+2*h-2*(h%2)+16*n)
    need(out[3]==f'lengths >=45 {last+17}x1 {T+14}x1 {T+16}x{2*h+3}')
    print('h',h,'n',n,'M',M,'R',max(max(abs(i),abs(j))for i,j in cells))
    print(*out,sep='\n',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--replay',type=Path)
    a=p.parse_args()
    analyze()
    if a.replay:
        with TemporaryDirectory() as tmp:
            for h,n in ((1,0),(12,6140),(23,24612),(23,24613),(32,3921)):
                run(h,n,str(a.replay.resolve()),Path(tmp)/'board.txt')
