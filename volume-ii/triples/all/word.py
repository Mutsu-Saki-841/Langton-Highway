"""Independent integer-grid checks for the 104-word facts used in this cover."""
from pathlib import Path
import re
def need(a):
    if not a:raise AssertionError
def step(p,d,b):return (p+(-1j if not b else 1j)*d,(-1j if not b else 1j)*d)
def empty():
    p=0j;d=1j;sites=set();text=''
    for _ in range(9977+17*104):
        b=int(p in sites);text+=str(b)
        sites^={p}
        p,d=step(p,d,b)
    w=text[9977:10081]
    need(text[9977:]==17*w and text[9976]!=w[-1])
    return w
def check():
    w=empty()
    for file in ('common.h','witness.cpp'):
        data=Path(__file__).with_name(file).read_text(encoding='utf8')
        need(re.findall(r'"([01]{104})"',data)==[w])
    need(len({(w+w)[i:i+20] for i in range(104)})==104)
    print('104-word',w)
    back=spread=box=dist=0
    for k in range(104):
        for direction in (1j,1,-1j,-1):
            p=0j;d=direction;first={};path=[]
            u=w[k:]+w[:k]
            for v in u:
                first.setdefault(p,int(v))
                path.append(p);p,d=step(p,d,int(v))
            delta=p
            need(d==direction and abs(p.real)==abs(p.imag)==2)
            if k==0:need(delta==(-2+2j)*direction/1j)
            future={z+delta for z in first if z+delta not in first}
            if k<8:need(len(first)==40 and len(future)==22)
            def height(z):return int((z*delta.conjugate()).real/2)
            hs=list(map(height,path))
            if k==0:need(min(hs)==0 and max(hs)==10)
            if k<8:
                need(max(map(abs,hs))<=12)
                need(all(abs(z.real)<=16 and abs(z.imag)<=16 for z in path))
            box=max(box,max(abs(int(t)) for z in path for t in (z.real,z.imag)))
            dist=max(dist,max(map(abs,hs)))
            back=max(back,-min(hs))
            up=list(map(lambda z:height(z*1j),path))
            spread=max(spread,max(up)-min(up))
            horizon=(max(hs)-min(hs))//4
            need(horizon<=10)
            need(len({(height(z*1j),height(z)%4) for z in first})==22)
            if k>=8:continue
            for z in first:
                j=1
                while z+j*delta in first:j+=1
                need(all(z+l*delta not in first for l in range(j,horizon+1)))
            # With this initial set, after 'horizon' periods every
            # visited site was initially white, up to a bounded overlap.
            ink={z for z in first if first[z]};v=0j;a=direction
            for turn in range(horizon+2):
                for c in u:
                    need(int(c)==(v in ink))
                    ink^={v}
                    v,a=step(v,a,int(c))
                need(v==(turn+1)*delta and a==direction)
    need(back==9 and spread==10)
    print('416 phases and orientations checked for projections. Phases 0..7 in each heading have 40 cells and 22 forward rays.')
    print('back',back,'transverse',spread,'max coordinate',box,'max absolute displacement projection',dist)
if __name__=='__main__':check()
