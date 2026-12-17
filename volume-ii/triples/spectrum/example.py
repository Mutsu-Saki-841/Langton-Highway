"""An independent three-point solution of the old (66,2081845) gap.
No certificates or helper code are read. Only the rule and the proposed
positions and output numbers are inputs.
"""
import hashlib
def path(first,n,until=0):
    ink=set(first)
    x=y=dx=0;dy=1
    hi=[0]*4
    for a,b in ink:
        hi=[max(t,v) for t,v in zip(hi,(a+b,b-a,-a-b,a-b))]
    colors=bytearray()
    for t in range(n):
        if t<until:
            hi[0]=max(hi[0],x+y);hi[1]=max(hi[1],y-x)
            hi[2]=max(hi[2],-x-y);hi[3]=max(hi[3],x-y)
        if t==until:
            start=x,y,dx,dy
        p=x,y
        if p in ink:
            ink.remove(p);dx,dy=-dy,dx;colors.append(49)
        else:
            ink.add(p);dx,dy=dy,-dx;colors.append(48)
        x+=dx;y+=dy
    return bytes(colors),hi,start,(x,y,dx,dy)
def main():
    w=path([],9977+104)[0][9977:]
    # The two-seed maximum is identified by the first-volume theorem.
    # Count its legal starts before entry here, without its histogram.
    legal={(w+w)[j:j+66] for j in range(104)}
    pair,_,_,_=path([(-36,-11),(-2,-58)],267793+104)
    k=(w+w).index(pair[267793:])
    good=sum(pair[t:t+66] in legal for t in range(267793))
    if good!=1764 or pair[267792]==w[k-1]:raise ValueError('pair',k,good)
    print('pair at E=267793, phase',k,'legal before E',good,'N_66',267793-good)
    E=3374233
    sites=[(-4,20),(-8305,8320),(-8293,8330)]
    row,h,(x,y,a,b),(X,Y,A,B)=path(sites,E+12*104,E)
    tail=row[E:]
    k=(w+w).index(tail[:104])
    if tail!=(w[k:]+w[:k])*12 or row[E-1]==w[k-1] or (a,b)!=(A,B):raise ValueError('phase')
    u,v=X-x,Y-y
    if abs(u)!=24 or abs(v)!=24:raise ValueError('displacement')
    i={(1,1):0,(-1,1):1,(-1,-1):2,(1,-1):3}[u//24,v//24]
    low=0;high=0;px=x;py=y
    for bit in tail[:104]:
        z=(px-x)*(u//24)+(py-y)*(v//24)
        low=min(low,z);high=max(high,z)
        a,b=(b,-a) if bit==48 else (-b,a)
        px+=a;py+=b
    # All reads in and after the twelfth period miss the original seeds
    # and all older pre-tail points. Their only potential predecessors
    # lie in an identical fixed number of earlier periods.
    margin=x*(u//24)+y*(v//24)+44+low-h[i]
    if margin<=0 or high-low>=48:raise ValueError('tail margin',margin,high-low)
    count=sum(row[t:t+66] not in legal for t in range(E))
    if count!=2081845:raise ValueError('count',count)
    print('sites',sites)
    print('entry',E,'phase',k,'period',104,'translation',u//12,v//12)
    print('height range',low,high,'twelfth-period clearance',margin)
    print('N_66',count,'read bits',len(row),'SHA-256',hashlib.sha256(row).hexdigest())
if __name__=='__main__':main()
