"""Strict separation of local and global penalties for k=15.

Prove the geometric obstruction independently, then intersect the
finite-word graph with a recognizer that excludes these separated turns.
"""
from collections import deque
from functools import lru_cache
from middle import P,U,check,physical,deficit,network,certify,N,F,A

X='1111011110100001011001111001100001100101101101011000011011001111001100001100101101101011000011011011110110111101101111011011110110111101101111011001111001100001100101101101011000011011001111001100001100101101101'
Y='0110000110100001011110000100100001111010000100001111010000101100111100110000110010110110101100001101100111100110000110010110110101111011011110110111101101111011011110110011110011000011001011011010110000110110011110011000011001011011010110000110110011110011000011001011011010110111101111'
left=(P[84:],X[41:])
right=(P[:171],Y[:193])
LOW=F(693,43)


def conflict(outward,back):
    # The central word U^10 P U^10 has a variable U^j P U^j inserted
    # between its two outer runs. Test a conflict outside the projection
    # of the whole variable core, including all of P.
    dx,dy=0,1
    x=y=0
    seen={}
    for i,a in enumerate(outward+U*10+P+U*10+back):
        if i==len(outward):ox,oy=x,y;check((dx,dy)==(0,1))
        if (x,y) in seen:
            j,b=seen[x,y]
            if a==b and j<len(outward)+1040 and i>=len(outward)+1290:
                u=x-ox-y+oy
                if u<38:return (j,i,u,a)
        seen[x,y]=(i,a)
        dx,dy=(dy,-dx)if a=='0'else(-dy,dx)
        x+=dx;y+=dy
    raise ValueError('no persistent conflict')


def geometry():
    check(physical(U)==((-4,0,0,1),((-8,2),(-9,1))))
    check(physical(P)==((-18,-20,0,-1),((-27,2),(-24,4))))
    check(tuple(map(len,left))==(166,170))
    check(tuple(map(len,right))==(171,193))
    for l in left:
        for r in right+(U,):check(not physical(l+P+r))
        for i in range(1,10):check(not physical(l+U*i+P+U*i))
        print('left',len(l),conflict(l,''))
    for r in right:
        for i in range(10):check(not physical(U*(i+1)+P+U*i+r))
        print('right',len(r),conflict(U,r))
    w=X+U*3+Y
    check(len(w)==809 and physical(w) and N(w,15)==160 and deficit(w)==2921)
    print('witness length',len(w),'N15',N(w,15),'D',deficit(w))
    check(2921-160*A[15]==1599-78*A[15])


@lru_cache(None)
def step(active,bit,trigger):
    """active = possible matches after L or after L U* P.
    Keep every current match. The suffix marks start a new match.
    """
    result=set()
    if trigger:result.add((1,''))
    for stage,partial in active:
        s=partial+bit
        if stage==2 and s in right:return None
        if s==U:result.add((stage,''))
        if stage==1 and s==P:result.add((2,''))
        goals=(U,P) if stage==1 else (U,)+right
        if any(len(s)<len(v) and v.startswith(s) for v in goals):
            result.add((stage,s))
    return frozenset(result)


def product():
    graph,roots,marks=network(15,left)
    start={(x,frozenset()):v for x,v in roots.items()}
    idx={t:i for i,t in enumerate(start)}
    q=deque(idx);out=[]
    while q:
        x,active=q.popleft()
        check(idx[x,active]==len(out))
        row=[]
        for y,d,c in graph[x]:
            nxt=step(active,'1' if d==29 else '0',y in marks)
            if nxt is None:continue
            t=(y,nxt)
            if t not in idx:
                idx[t]=len(idx)
                q.append(t)
            row.append((idx[t],d,c))
        out.append(row)
    print('intersection',len(out),'states',sum(map(len,out)),'edges')
    return out,{idx[t]:v for t,v in start.items()}


if __name__=='__main__':
    geometry()
    net=product()
    certify(15,net,LOW,points=((160,2921),))
    print('PASS')

