"""Check one complete infinite ray, including all 23 residues, in plain Python.
This is a worked example. It reads two files, not the whole proof archive.
"""
from pathlib import Path
from fourth import need,trace
ROOT=Path(__file__).resolve().parent
W=trace(set(),9977+104)[1][9977:]


def verify(j,T,left=0,L=None):
    need(T>=312 and (L is None or L>0))
    x=-205-2*j
    A=(x,x+19)
    B=(x+21,x+10)
    C=(-21,38)
    p,w,f=trace({A,B,C},T+104)
    need(list(f)==[A,B,C] and w[T-312:]==4*W)
    a,b=p[T]
    c,d=p[T+104]
    g,l=c-a,d-b
    need(abs(g)==abs(l)==2)
    H=lambda z:(g*z[0]+l*z[1])//2
    need(min(map(H,p[T:T+104]))==H(p[T]))
    need(max(map(H,p[T:T+104]))==H(p[T])+10)
    # Some bases continue through many observed periods before clearing
    # an older part of the path. Include all of them in the clean-tail test.
    s=T-312
    while s>=104 and w[s-104:s]==W:
        s-=104
    old=max(0,*map(H,(A,B,C)))
    for i in range(s):
        old=max(H(p[i]),old)
    need(H(p[T-104])>old and H(p[T])>=5)
    E=T
    while E and w[E-1]==w[E+103]:
        E-=1
    if L is None:
        print("point",j,T,E)
        return
    D=lambda z:-sum(z)
    need(0<left and D(C)<left and min(D(A),D(B))>=left+92)
    dmin,dmax=min(map(D,p[T:T+104])),max(map(D,p[T:T+104]))
    need((dmin>=left+92 and g+l<=0) or (dmax<left and g+l>=0))
    low=[]; high=[]; count=0
    for i in range(T):
        (x,y),(u,v)=p[i],p[i+1]
        h=-x-y
        k=-u-v
        count+=left<=h<left+92
        if (h<left)!=(k<left):
            low.append((x-46,y-46,u-46,v-46))
        if (h<left+92)!=(k<left+92):
            high.append((x,y,u,v))
    need(count==L and low==high)
    print("band",j,j%23,left,T,E,L,len(low))


def main():
    lines=(ROOT/"inner/0720.txt").read_text(encoding="ascii").splitlines()
    row=[s for s in lines if s.startswith("U ")][12]
    need(row=="U 74448 3221 64 -1 3 -77 -58 -56 -67 -21 38 1")
    body=(ROOT/"deferred/inner-0720.txt").read_text(encoding="ascii").splitlines()
    tree=iter([s.split() for s in body if s.startswith(("B 12 ","L 12 ","P 12 ","X 12 "))])
    print("type j residue lower-D T E volume crossings")
    for j in range(23):
        line=next(tree)
        if j==5:
            need(line==["L","12","0","371730"])
            tag=next(tree)
            need(tag==["P","12","371730"])
            verify(j,int(tag[-1]))
            j+=23
            line=next(tree)
        need(line[0]=="B")
        key,T,dim,order,b,q,L=map(int,line[1:])
        need((key,dim,order,q)==(12,1,-1,23))
        verify(j,T,1-b-4*q,L)
    need(next(tree,None) is None)
    print("All j>=0 covered by 23 progressions and the point j=5.")


if __name__=="__main__":
    main()
