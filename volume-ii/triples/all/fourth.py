"""The fourth old black read. No archive, imports from project, or comb search.
This checks only the constructive lower example and the arithmetic constants.
The upper estimate uses the all-three cover and the paper's terminal argument.
"""
def need(b,*why):
    if not b:
        raise ArithmeticError(why)


def trace(seeds,count):
    ink=set(seeds)
    x=y=h=0
    word=bytearray()
    pos=[]
    first={}
    directions=(1j,1,-1j,-1)
    for t in range(count):
        z=x,y
        pos.append(z)
        black=z in ink
        if z in seeds and z not in first:
            need(black)
            first[z]=t
        word.append(int(black))
        ink.symmetric_difference_update([z])
        h=(h+1+2*black)%4
        v=directions[h]
        x+=int(v.real)
        y+=int(v.imag)
    pos.append((x,y))
    return pos,bytes(word),first


def run():
    W=trace(set(),10081)[1][9977:]
    T=506050
    G={(-399,-380),(-378,-389),(-21,38)}
    p,w,first=trace(G,T+12*104)
    need(first=={(-399,-380):29913,(-378,-389):33463,(-21,38):82285})
    need(w[T:]==12*W and p[T]==(-113,25))
    delta=-2,2
    H=lambda z:z[1]-z[0]
    S=lambda z:-sum(z)
    u=p[T:T+104]
    for j in range(1,13):
        need(p[T+104*j]==(p[T][0]-2*j,p[T][1]+2*j))
    old=max(map(H,p[:T]+list(G)))
    need(old==144 and min(map(H,u))==138 and max(map(H,u))==148)
    need(min(map(H,u))+4*11>old)
    need(4*3>max(map(H,u))-min(map(H,u)))
    need(min(map(S,u))==85 and max(map(S,u))==95 and S(delta)==0)
    # The final segment lies on the unshifted side. Its first mismatch
    # with the unique backwards extension survives every insertion.
    E=T-16*104
    need(E==504386 and w[E:]==28*W and (w[E-1],W[-1])==(1,0))
    need(max(map(S,p[E-1:T]))==95)
    need(max(i for i in range(T) if S(p[i])>=218)==491642)
    print("last large D at 491642, suffix from 504385 has D<=95; E=504386+33580n")
    # The two tables record actual unit steps, in time order.
    def cut(b):
        return [(a,c) for a,c in zip(p[:T],p[1:T+1]) if (S(a)<b)!=(S(c)<b)]
    lo,hi=cut(218),cut(310)
    need(len(lo)==484 and hi==[((x-46,y-46),(u-46,v-46)) for (x,y),(u,v) in lo])
    need(sorted(map(S,G))==[-17,767,779])
    L=sum(218<=S(z)<310 for z in p[:T])
    need(L==33580 and L==730*46)
    # Every earlier read has H <= 144, even after inserting copies of
    # this strip. On the infinite suffix only these two phases have S=85.
    phases=[(j,z) for j,z in enumerate(u) if S(z)==85]
    need(phases==[(15,(-113,28)),(29,(-114,29))])
    need(2*115-85>old)
    need(T-52*113+15-730*399==208919)
    print("G0 first three", *first.values(), "T",T, "terminal",p[T], "shift",delta)
    print("cuts",len(lo),len(hi),"volume",L,"old H at most",old,"S=85",phases)
    print("R3=399+46n; odd s>=115; tau4=730 R3+52 s+208919")
    print("uniform radius 399+46n: tau4=520937+35972n")
    for n,s in [(0,115),(0,399),(1,445),(2,913)]:
        r=399+46*n
        z=-s,s-85
        expected=730*r+52*s+208919
        _,_,a=trace({(-r,19-r),(21-r,10-r),(-21,38),z},expected+1)
        need(len(a)==4 and max(a.values())==a[z]==expected,a)
        print("direct check",r,s,z,expected)
    need(762164+103+26*(2098+9) < 971194)
    need(103<26*5)


if __name__=="__main__":
    run()
