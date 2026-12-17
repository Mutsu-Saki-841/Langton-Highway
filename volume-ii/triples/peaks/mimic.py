"""Three independently replayable examples of long nonstandard runs.
No dependency on the exhaustive tables.
"""
from lower import seam,W,need
def describe(call):
    stages,w=seam(*call)
    a,b,_,d=call[2:6]
    x=y=u=0;v=1
    directions={}
    key={j+2*n for j,start,n,*_ in stages}
    for i,bit in enumerate(w):
        if i in key:directions[i]=x,y,u,v
        u,v=(-v,u) if bit==49 else (v,-u)
        x+=u;y+=v
    print('Insertion time, period, copies, winding, N5, N9, coordinate, heading, drift per primitive')
    last=0;slope5=slope9=0
    for j,start,n,sign,room,bad,p,bits,_ in stages:
        pos=j+2*n
        need(pos>last);last=pos
        x,y,u,v=directions[pos]
        unit=w[pos:pos+p]
        need(bits==unit*(n//p))
        x0,y0,u0,v0=x,y,u,v
        for bit in unit:
            u,v=(-v,u) if bit==49 else (v,-u)
            x+=u;y+=v
        mult=n//p
        need((u,v)==(u0,v0) and (mult*(x-x0),mult*(y-y0))==(a*d//2*sign,b*d//2*sign))
        def cost(r):
            legal={(W+W)[i:i+r] for i in range(104)}
            loop=unit*((p+r-2)//p+1)
            return sum(loop[t:t+r] not in legal for t in range(p))
        slope5+=mult*cost(5);slope9+=mult*cost(9)
        print(pos,p,mult,sign,cost(5),cost(9),(x0,y0),(u0,v0),(x-x0,y-y0))
        if p in [56,68,72,104,152] and cost(9):
            print('unit',unit.decode())
        need((p==104 and unit in W+W) or cost(9)>0)
    print('per extension, N5',slope5,'N9',slope9)
def spot(t):
    from example import path
    u=b'11110111100001001111001010110010011000011001011110000101111010111100001010101101101000010101100100001010'
    s=[(-8,-6),(-235-10*t,-216-10*t),(-260-10*t,-233-10*t)]
    left=197579+4600*t
    w,_,p,q=path(s,left+104*(t+1),left)
    need(p==(-144-10*t,-131-10*t,1,0) and q==(-134,-121,1,0),t,p,q)
    need(w[left:]==u*(t+1))
    print('independent check of the nonstandard 104',t,left,p,q)
def main():
    describe(([(-8,-6),(-205,-186),(-230,-203)],206274,-1,-1,236,20,4,219549,4704,2624))
    describe(([(-8,-6),(-237,-218),(-218,-209)],205215,-1,-1,302,20,4,217683,4608,2528))
    describe(([(22,-8),(175,159),(159,169)],73013,1,1,91,12,5,80709,2080,1144))
    for t in [0,1,2,10,64]:spot(t)
    print('All three examples passed.')
if __name__=='__main__':main()
