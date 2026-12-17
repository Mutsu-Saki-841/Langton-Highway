"""Audit the recursion identities for each dimensional slice."""
import re
from collections import Counter
from work import need

def audit(lines,a,j):
    for line in lines:
        if line.startswith("F "):
            row=list(map(int,line.split()[1:]))
            need(len(row)==12 and row[0] in range(j,a.n,a.parts) and 0<abs(row[2])<=2 and 0<row[3]<8 and row[10]>0 and row[11]%104,'nonstandard',j,line)
    lines=[line for line in lines if not line.startswith("F ")]
    m=re.fullmatch(r'surface (\d+) (\d+) (\d+) (\d+) rows=(\d+) near=(\d+) slab=(\d+) outer=(\d+) pre=(\d+) work=(\d+) sims=(\d+) reuse=(\d+) unresolved=(\d+) worst=(\d+) at=(\d+),(\d+),(-?\d+),(-?\d+),(-?\d+),(-?\d+),(-?\d+),(-?\d+) hash=(\d+)',lines[-1])
    need(m,lines[-1])
    d,y,n,k,t,z,r,o,p,w,g,f,u,b,l,i,*v=map(int,m.groups())
    need((d,y,n,k)==(1+int(a.kind=='spaces'),j,a.n,a.parts) and len(range(y,n,k))==t,'shard',j)
    need(l in range(y,n,k) and 0<b<=800000 and w<=g*800000,'work',j)
    need(u==len(lines)-6 and o==22*t,'totals',j)
    need(lines[-2].startswith('exposure '),'slope')
    vol,eg,ei=map(int,lines[-2].split()[1:])
    need(0<vol<=b and eg in range(y,n,k) and ei>=0,'volume',j)
    counters=Counter(rows=t,near=z,slab=r,outer=o,pre=p,work=w,sims=g,reuse=f,unresolved=u)
    q=[0]*4
    for line in lines[:-6]:
        tag,*row=line.split()
        need(tag=='U',line)
        a1,a2,why,m,*arr=map(int,row)
        need(a1 in range(y,n,k) and why in (1,2) and m in (1,2,3) and a2>=0,line)
        need(len(arr)==6+2*m and all(1<=abs(x)<=2 for x in arr[6::2]) and all(1<=x<=7 for x in arr[7::2]),line)
        q[m]+=1
    total=[];leaves=[];edges=[]
    for a0,s in enumerate(lines[-6:-2]):
        tag,*row=s.split()
        e,h,h1,h2,h3=map(int,row)
        need(tag=='dim' and e==a0 and h3==q[e] and (e==0 or h2+h3==h),s)
        total.append(h);edges.append(h1);leaves.append(h2)
        counters[f'closed_dim_{e}']=h2
    need(total[0]==edges[0]==q[0]==0 and leaves[0]==edges[1] and total[1]==edges[2],j)
    need(total[2]==edges[3]+(z if d==2 else r+o) and total[3]==(r+o if d==2 else 0),j)
    need(g+f==sum(total)+sum(edges) and f==sum(edges[2:]),j)
    return counters,(b,l,i,*v[:-1]),v[-1]
