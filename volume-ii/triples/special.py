"""Independent Cartesian certificate for the one mixed cone.
All arrays are zero-based. Coordinates d=-x-y, e=x-y are only for the proof.
python -B triples/special.py
"""
from collections import Counter
from pathlib import Path
from hashlib import sha256
W = bytes(int(c) for c in
    "10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110")
MOVE = ((0,1),(1,0),(0,-1),(-1,0))

def check(test,*why):
    if not test:
        raise RuntimeError(why)

def legal(k):
    u=W*(1+(k+102)//104)
    return {u[i:i+k] for i in range(104)}

def loss(a,k=9,cyclic=False):
    s=legal(k)
    if cyclic:
        a=a+a[:k-1]
    return sum(a[i:i+k] not in s for i in range(len(a)-k+1))

def simulate(z,T):
    """No tail shortcut. p[t]=(d,e) before reading, h[t] is incoming."""
    start=set(z)
    black=set(z)
    x=y=i=0
    hit=[]
    p=[]; h=[]; b=bytearray()
    for t in range(T+1):
        p.append((-x-y,x-y)); h.append(i)
        if t==T:break
        if (x,y) in start:
            check((x,y)==z[len(hit)],'order',t)
            start.remove((x,y))
            hit.append(t)
        if (x,y) in black:
            b.append(1);black.remove((x,y));i=(i-1)%4
        else:
            b.append(0);black.add((x,y));i=(i+1)%4
        u,v=MOVE[i]
        x+=u;y+=v
    check(not start,'unhit')
    return p,h,bytes(b),hit

def permanent(z,p,h,b):
    """Verify the last complete phase-0 cycles, then match backwards."""
    n=b.rfind(W)+104
    check(n>=3*104 and b[n-312:n]==W*3,'run')
    v=tuple(x-y for x,y in zip(p[n],p[n-104]))
    check(v in ((4,0),(-4,0),(0,4),(0,-4)) and h[n]==h[n-104])
    def axis(q):
        return (v[0]*q[0]+v[1]*q[1])//4
    r=n-312
    fp=[axis(q)-axis(p[r]) for q in p[r:r+104]]
    check(min(fp)==0 and max(fp)==10 and axis(p[n-104])>max(
        max(axis(q) for q in p[:r]),max(axis((-x-y,x-y)) for x,y in z)))
    k=n
    while k and b[k-1]==W[103-(n-k)%104]:
        k-=1
    check(b[n:]==(W*2)[:len(b)-n] and n-k>=312)
    return k,n,v

def points(u,v,w):
    return [(-591-2*(u+v),-564-2*(u+v)),
            (-1124-2*(u+v+w),-1103-2*(u+v+w)),
            (-280-2*u,-297-2*u)]

def case(u,early=False):
    z=points(u-40,-56,-166) if early else points(u,0,0)
    p,h,b,hit=simulate(z,350000)
    E,n,v=permanent(z,p,h,b)
    check(v[0]==0,'tail')
    if early:
        check(hit==[29765+104*u,46339+104*u,143355+312*u])
        bands=[(200,40),(590,4),(963,4)]
    else:
        check(hit==[39749+104*u,73587+104*u,202011+312*u])
        bands=[(266,40),(864,4),(1689,4)]
    blocks=[]
    wave=(167037+2752 if early else 235357)+416*u
    R=b[wave:wave+2752]
    for m,(lo,width) in enumerate(bands):
        hi=lo+width
        check([(-x-y)>=hi for x,y in z]==[[1,1,1],[1,1,0],[0,1,0]][m])
        check(all(-x-y<lo or -x-y>=hi for x,y in z))
        inside=[j for j,(d,e) in enumerate(p[:n]) if lo<=d<hi]
        check(all(not lo<=d<hi for d,e in p[n-104:n]))
        last=0
        while True:
            i=next((i for i in inside if i>=last),None)
            if i is None: break
            if m==0 and i>=wave:
                B=R; count=6 if early else 8; j=wave
            else:
                B=W*(width//4);count=6 if m==0 else 10
                # choose a phase-0 start, leaving three whole units on either side
                j=b.find(W,i-(count//2)*len(B),i-(count//2)*len(B)+208)
            end=j+count*len(B)
            check(0<=j<=i<end<E and b[j:end]==B*count,'block',i,j)
            check(all(t<j or t>=end for t in hit))
            d=p[j+len(B)][0]-p[j][0]
            check(abs(d)==width and p[j+len(B)][1]==p[j][1] and h[j+len(B)]==h[j])
            amp=max(abs(q[0]-p[j][0]) for q in p[j:j+len(B)])
            check(min(p[j][0],p[end][0])+amp<lo and
                  max(p[j][0],p[end][0])-amp>=hi,'padding',m,i,j,p[j],p[end],amp)
            for k,(l,a) in enumerate(bands):
                if m!=k:
                    check(max(q[0] for q in p[j:end+1])<l or min(q[0] for q in p[j:end+1])>=l+a)
            blocks.append((j,end,m,d,len(B),amp))
            last=end
    blocks.sort()
    check(all(t[1]<=s[0] for t,s in zip(blocks,blocks[1:])))
    check([(m,int(d>0)) for j,e,m,d,q,a in blocks]==
          [(0,1),(1,1),(2,1),(2,0),(1,0),(0,0),(0,1),(0,0),(0,1)])
    check([sum(e<=t for j,e,m,d,q,a in blocks) for t in hit]==[2,3,7])
    check(Counter((m,d,q) for j,e,m,d,q,a in blocks)==
          {(0,40,1040):2,(0,-40,1040):2,(0,40,2752):1,
           (1,4,104):1,(1,-4,104):1,(2,4,104):1,(2,-4,104):1})
    return R, (u,E,loss(b),v[1]//4,n,*[r[0] for r in blocks])

def main():
    check(len(W)==104 and len(legal(20))==104)
    rows=[]
    root=None
    for u in range(10):
        R,row=case(u)
        if root is None:root=R
        check(root==R)
        rows.append(row)
    text="u E N9 e_sign last " + " ".join(f"start{i}" for i in range(9))+"\n"
    text+="".join(" ".join(map(str,row))+"\n" for row in rows)
    text+="wave sha256(bits as bytes) "+sha256(root).hexdigest()+"\n"
    text+="k loss\n"+"".join(f"{k} {loss(root,k,True)}\n" for k in range(5,22))
    small=[]
    for u in range(10):
        R,row=case(u,True)
        check(root==R)
        check(row[1]+4*6912+222*208==rows[u][1])
        check(row[2]+4*1096==rows[u][2] and row[3]==rows[u][3])
        small.append(row)
    print(text,end='')
    f=Path(__file__).with_name('early.txt')
    new=text.splitlines()[0]+'\n'+"".join(" ".join(map(str,row))+"\n" for row in small)
    print(new,end='')
    if f.exists():
        check(f.read_text(encoding='ascii')==new)
    else:
        f.write_text(new,encoding='ascii',newline='\n')
    f=Path(__file__).with_name('special.txt')
    if f.exists():
        check(f.read_text(encoding='ascii')==text)
    else:
        f.write_text(text,encoding='ascii',newline='\n')

if __name__=='__main__':main()
