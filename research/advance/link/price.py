"""Exact N5=b by an open entrance to the two-patch family.
The default generates and verifies only integer statistics, even at large b.
"""
import twins as t
from construction import W,route,need
from law import windows,cyclic
from sevenfold import ten
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,argparse

def cube(b):
    v=0
    for i in reversed(range((b.bit_length()+2)//3)):
        if (v+(1<<i))**3<=b:v+=1<<i
    need(v**3<=b<(v+1)**3)
    return v

def select(b,h=None):
    if h is None:h=cube(b)
    need(h>=0)
    a=t.closed(0,h,0)[3]
    n,g=divmod(b-a,55+h)
    need(n>=0,'price below the root: choose a smaller H')
    return h,n,g+1

def value(b,r,h=None):
    H,n,l=select(b,h)
    if r<5:return 0
    if r==5:return b
    T=t.constants(0,H,n)[2]
    return t.exact(0,H,n,r)+2*l-max(0,T+17-r)+max(0,T+15-r)

def stats(b,h=None):
    H,n,l=select(b,h)
    m,r,e,u,v=t.closed(0,H,n)
    need(u+l-1==b)
    return m+l,r+l,e+2*l

def shape(b,h=None):
    H,n,l=select(b,h)
    core=t.seed((H,),n)
    return {(x-l,y+l) for x,y in core}|{(-j,j) for j in range(l)}

def run(exe,path,b,h=None):
    H,n,l=select(b,h)
    m,r,e=stats(b,H)
    field=shape(b,H)
    need(m==len(field) and r==max(max(abs(x),abs(y))for x,y in field))
    path.write_text(''.join('%d %d\n'%x for x in sorted(field)),encoding='ascii',newline='\n')
    lines=subprocess.check_output([exe,str(path),str(e),str(b),str(value(b,6,H))],text=True).splitlines()
    need(lines[-1]=='PASS')
    need([int(x) for x in lines[2].split()[2:]]==[value(b,j,H) for j in range(1,46)])
    N,J,T,last,p=t.constants(0,H,n)
    need(lines[3]==f'lengths >=45 {last+17}x1 {T+16}x{N-1}')
    need(value(b,T+17,H)==e and value(b,T+16,H)==e-(N-1))
    print('PASS',b,'H n l',H,n,l,'M R E',m,r,e,'N6 N10',value(b,6,H),value(b,10,H),flush=True)

def test(exe):
    for l in range(1,27):
        for r in range(5,46):
            need(windows('10'*l+W[:r-1],r)==(l-1)*(1 if r==5 else 2))
    for H in (1,2,10,15,22,23,35,107):
        for n in range(4):
            need(t.exact(0,H,n,10)==40*H**2+911*H+5221-2*(H%2)+(1370+65*H)*n)
    with TemporaryDirectory()as tmp:
        for b,h in ((2276,0),(2277,0),(2290,0),(15111,15),(42875,None),(100000,None),
                      (123456,None),(500000,None)):
            if exe:run(exe,Path(tmp)/'board.txt',b,h)
    for b in (10**12+789,10**24-1,10**48):
        H,n,l=select(b)
        M,R,E=stats(b)
        print('b',b,'H',H,'N6',value(b,6),'N10',value(b,10),'E',E)
        need(value(b,5)==b and value(b,10)>47*b+258 and value(b,E+20)==E)
    print('PASS')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('b',nargs='?',type=int)
    p.add_argument('r',nargs='*',type=int)
    p.add_argument('--h',type=int)
    p.add_argument('--save',type=Path)
    p.add_argument('--replay',type=Path)
    a=p.parse_args()
    if a.b is None:test(str(a.replay.resolve()) if a.replay else None)
    else:
        if a.b<0 or any(r<=0 for r in a.r):p.error('negative price or nonpositive length')
        print('b',a.b,'H n l',*select(a.b,a.h),'M R E',*stats(a.b,a.h))
        for r in a.r or [6,10]:print('N_'+str(r),value(a.b,r,a.h))
        if a.save:
            a.save.write_text(''.join('%d %d\n'%x for x in sorted(shape(a.b,a.h))),encoding='ascii',newline='\n')
