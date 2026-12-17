"""Decoders for full arithmetic progressions of parametric children."""
from collections import Counter
import re
from work import need

def mode(s):
    if s in ('outer','inner'):
        d=int(s=='inner')
        return d,inspect,[str(d)]
    if s in ('planes','spaces'):
        from multi import audit
        d=1+int(s=='spaces')
        return d,audit,[str(d)]
    raise ValueError(s)

def inspect(lines,a,j):
    for line in lines:
        if line.startswith("F "):
            row=list(map(int,line.split()[1:]))
            need(len(row)==12 and row[0] in range(j,a.n,a.parts) and 0<abs(row[2])<=2 and 0<row[3]<8 and row[10]>0 and row[11]%104,'nonstandard',j,line)
    lines=[line for line in lines if not line.startswith("F ")]
    m=re.fullmatch(r'sweep (\d+) (\d+) (\d+) (\d+) rows=(\d+) near=(\d+) roots=(\d+) cases=(\d+) pre=(\d+) work=(\d+) tests=(\d+) closed=(\d+) unresolved=(\d+) worst=(\d+) at=(\d+),(\d+),(-?\d+),(-?\d+),(\d+) hash=(\d+)',lines[-1])
    need(m,lines[-1])
    d,y,n,k,t,z,r,c,p,w,g,f,u,b,l,i,x,q,e,h=map(int,m.groups())
    need((d,y,n,k)==(int(a.kind=='inner'),j,a.n,a.parts) and len(range(y,n,k))==t,'shard',j)
    need(l in range(y,n,k) and i+e==b and 0<e<=800000 and 0<b<=w+p,'example',j)
    need((r<=z if d else r==22*t) and f+u==r and r<=c<=r*65 and f<=g<=c and w<c*800001,'totals',j)
    need(u==len(lines)-3 and lines[-2].startswith('hist ') and lines[-3].startswith('exposure '),'rows',j)
    vol,eg,ei,mt=map(int,lines[-3].split()[1:])
    need(0<vol<=mt<6000000 and eg in range(y,n,k) and ei>=0,'volume',j)
    hist=list(map(int,lines[-2].split()[1:]))
    need(len(hist)==65 and sum(hist)==f and min(hist)>=0 and
         all(not a for i,a in enumerate(hist) if i not in [0,1,3,6,10,15,21,30,42,64]),j)
    seen=set();visits=sum((i+1)*a for i,a in enumerate(hist))
    for line in lines[:-3]:
        tag,*v=line.split()
        need(tag=='U' and len(v)==12,line)
        l0,i0,m0,b0,mask,*z0=map(int,v)
        need(l0 in range(y,n,k) and (l0,i0) not in seen and m0 in range(65)
             and 0<=i0<(z if d else 22),'index')
        need(not z0[-1] or m0==64,'a finite test is handed over only at the last degree')
        need((mask&3!=0 if d else mask==4) and 0<mask<8 and 1<=abs(b0)<=2 and z0[-1] in (0,1),'exception')
        seen.add((l0,i0));visits+=m0+1
    need(visits==c,'all samples',j)
    ctr=Counter(rows=t,near=z,roots=r,cases=c,pre=p,work=w,tests=g,closed=f,unresolved=u)
    for i,v in enumerate(hist):
        if v:ctr[f'start_{i:02d}']+=v
    return ctr,(b,l,i,x,q,e),h
