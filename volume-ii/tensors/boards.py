"""Real initial boards for spatial set disjointness. No postselection.
Run without options to check all input pairs through s=4; give --bits A B
to inspect an individual instance. The two strings are in outbound order.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import argparse
import check as c

Z,J,W=c.Z,c.J,c.W
F=lambda z:7*z[0]-z[1]
H=(-1,2)
DUMMY=(4,0)
B0={(0,1),(0,2),(0,3),(0,5),(1,0),(1,3),(1,4)}
B1={(-1,-1),(-1,0),(0,0),(0,1),(0,5),(1,4)}
RETURN=lambda z:(-2-z[0],4-z[1])
def loc(i,z,rev=False):
    x,y=RETURN(z) if rev else z
    return i+x,7*i+y

def seeds(w):
    return {z for z,t in c.trace(w)[1].items() if t[0][1]=='1'}

def board(a,b,ballast=True):
    s=len(a);n=s+2
    c.need(len(b)==s and s>0 and set(a+b)<=set('01'))
    fixed={loc(n,z) for z in seeds(J)}
    fixed.update(loc(i,H) for i in range(1,s+1))
    for i in (0,n-1):
        for rev in (False,True):
            fixed.update(loc(i,z,rev) for z in B0)
    sides=[]
    for rev,bits in enumerate((a,b)):
        part=set()
        for i,bit in enumerate(bits,1):
            local=B0 if bit=='0' else (B1|({DUMMY} if ballast else set()))
            part.update(loc(i,z,rev) for z in local)
        c.need(all((F(z)<-9 if rev else F(z)>-9) for z in part))
        c.need(not fixed&part)
        sides.append(part)
    return fixed,*sides

def nominal(a,b):
    return c.encode('0'+a+'0')+J+c.encode('0'+b[::-1]+'0')

def play(dark,T):
    # No turn word, collision locations or messages as inputs.
    x=y=0;dx,dy=0,1
    out=[];pts=[]
    dark=dark.copy()
    for _ in range(T):
        pts.append((x,y))
        if (x,y) in dark:
            out.append('1');dx,dy=-dy,dx
        else:
            out.append('0');dx,dy=dy,-dx
        dark.symmetric_difference_update({(x,y)})
        x+=dx;y+=dy
    return ''.join(out),pts,(x,y,dx,dy),dark

def check_one(a,b,ballast=True):
    s=len(a);n=s+2;T=92*n+498
    fixed,left,right=board(a,b,ballast)
    dark=fixed|left|right
    m=15*s+97 if ballast else 15*s+97-(a+b).count('1')
    c.need(len(dark)==m and len(fixed)==s+97)
    planned=nominal(a,b)
    c.need(c.legal(planned,9) and len(planned)==T)
    w,pts,end,after=play(dark,T)
    bad=[i for i in range(T-8) if w[i:i+9] not in c.K[9]]
    hits=[i for i,(u,v) in enumerate(zip(a,b),1) if u==v=='1']
    if hits:
        i=max(hits);t=T-29-46*i
        c.need(w[:t]==planned[:t] and w[t]=='0' and planned[t]=='1')
        c.need(pts[t]==loc(i,H)==pts[46*i+17])
        c.need(bad and bad[0]==t-8 and w[t-8:t+1]=='001000010')
    else:
        c.need(not bad and planned==w and end==(-3,-3,0,-1))
        c.need(len(after)==m+16*n+90)
        if not ballast and all(x!=y for x,y in zip(a,b)):
            c.need(dark<=set(pts))
    # The bits genuinely reside on the common boundary at one fixed time.
    split=46*n
    w0,_,p0,state=play(dark,split)
    c.need(p0==(n,7*n,0,1))
    c.need(w0==c.encode('0'+a+'0'))
    c.need(all((loc(i,H) in state)==(x=='0') for i,x in enumerate(a,1)))
    return m,T,None if not bad else bad[0],end

def check_geometry():
    t=[c.trace(w)[1] for w in Z]
    c.need(seeds(Z[0])==B0 and seeds(Z[1])==B1|{H,(0,-1)})
    c.need(len(seeds(J))==69)
    c.need(min(map(F,B0|B1|{DUMMY}))==-7)
    c.need(max(map(F,{RETURN(x) for x in B0|B1|{DUMMY}}))==-11)
    c.need(F(H)==-9 and RETURN(H)==H)
    for j in (0,1):
        c.need(all(F(z)>=-9 for z in t[j]) and (H in t[j])==bool(j))
        for i in (0,1):
            overlap=set(t[i])&{loc(1,z) for z in t[j]}
            c.need(overlap==({(1,6),(2,6)} if j else set()))
            c.need(all(t[i][z][0][1]=='0' for z in overlap))
    F0=set(t[0]);G=set(c.trace(J)[1])
    c.need(not (G&{loc(-1,z,r) for z in F0 for r in (0,1)}))
    allsites=set(t[0])|set(t[1])
    both=allsites|set(map(RETURN,allsites))
    for u in (DUMMY,RETURN(DUMMY)):
        c.need(not any(u in c.move(both,j) for j in (-1,0,1)))
    c.need(Z[1][9:18]=='001000011' and '001000010' not in c.K[9])
    print('Block seeds, adjacent first readings, separator, fixed guards and error word OK.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bits',nargs=2)
    p.add_argument('--plain',action='store_true',help='drop the unused equalizing black sites')
    a=p.parse_args()
    check_geometry()
    if a.bits:
        u,v=a.bits
        print('black cells, steps, first bad start (0-based), end pose',check_one(u,v,not a.plain))
        return
    for s in range(1,5):
        count=Counter()
        for i,j in product(range(1<<s),repeat=2):
            u=f'{i:0{s}b}';v=f'{j:0{s}b}'
            m,N,first,_=check_one(u,v)
            count[first is None]+=1
            if i^j==(1<<s)-1:
                m2,_,_,_=check_one(u,v,False)
                c.need(m2==14*s+97)
        c.need(count[True]==3**s and count[False]==4**s-3**s)
        print('bits',s,'black',m,'steps',N,'clean',count[True],'bad',count[False])
    print('OK')

if __name__=='__main__':
    main()
