"""Rebuild the passage, insertion and two-board illustrations."""
import sys
from pathlib import Path
from collections import Counter
from math import log10
import figures as g
from figures import (HERE,CN,lang,start,line,box,node,text,labeled,path,mark,
 INK,MUTED,TEAL,RUST,BLUE,GOLD,GHOST,GREY,PINK,PALE,WHITE)
U=HERE.parent/'prescribe'
sys.path[:0]=[str(U),str(U/'triple'),str(U/'cascade-cross'/'alt')]
from alt_query import bank
from two_seeds import straight,expand
from ribbons import replay,read
from supplements import witness
from compact import lines,GAPS
from exact import solve

def six():
    row=bank()[470]
    s=row.row;seeds=list(zip(s[:6:2],s[1:6:2]))
    e=s[6]
    start('sixpass',506,207)
    text(0,193,lang('Six passages from a three-site input','三枚初始黑格产生的六次穿越'),10.2,INK,True)
    text(505,193,'q = 0   /   E = '+str(e),8.4,MUTED,False,'right')
    w,pos,d,h,drift,first=replay(seeds,e)
    x=lambda t:35+465*t/e
    y=lambda h:30+131*(h+70)/1310
    box(35,y(s[8]),465,y(s[8]+s[9])-y(s[8]),PALE)
    for m in (0,227,371,700,1100):
        line(35,y(m),500,y(m),GREY,.46)
        text(29,y(m)-2.7,m,7.3,MUTED,False,'right')
    for t in (0,50000,100000,150000,200000,250000,e):
        line(x(t),24,x(t),28,MUTED,.52)
        text(x(t),13,t,7.4,MUTED,False,'right'if t==e else 'center')
    text(28,169,lang('Height','高度'),7.9,INK,True,'right')
    text(270,0,lang('Elapsed steps','经过步数'),8,INK,True,'center')
    for i,(a,b,P,l)in enumerate(zip(s[12::4],s[13::4],s[14::4],s[15::4])):
        lo=0 if not i else s[13+4*(i-1)]
        col={104:TEAL,1780:RUST,2324:BLUE,5212:GOLD}[l]
        for c,v,u in [(MUTED,lo,a),(col,a,b)]+([(MUTED,b,e)] if i==5 else []):
            # Record extrema in order, rather than regularly subsampling.
            points=[]
            for k in range(v,u,175):
                vals=[(int(z.imag-z.real),k+j)for j,z in enumerate(pos[k:min(u,k+175)])]
                for f,t in sorted([min(vals),max(vals)],key=lambda a:a[1]):
                    points.append((x(t),y(f)))
            if points:path(points,c,.57 if c==MUTED else 1.2)
        line(x(a),169,x(b),169,col,1.3)
        text(x((a+b)/2),174,str(l),8.6,col,True,'center')
    for u in seeds:
        t=first[complex(*u)]
        node(x(t),y(u[1]-u[0]),2.5,INK)
    g.c.save()

def parents():
    z=sorted(lines(GAPS),key=lambda row:row[1])
    start('leftover',506,188)
    text(0,173,lang('The first term of each parent progression','各条待补数列的首项'),10.2,INK,True)
    for j,(k,c)in enumerate([('closed',TEAL),('open',RUST)]):
        x=302+j*106
        mark(x,176,2.47,c)
        text(x+6,173,lang('covered'if j==0 else 'unresolved','已有三格解'if j==0 else '三或四格'),8.2,INK)
    x=lambda t:35+465*t/1450
    y=lambda t:30+120*log10(t/300000)/log10(6000000/300000)
    for t in (400000,750000,1500000,3000000,6000000):
        line(35,y(t),500,y(t),GREY,.51)
        text(29,y(t)-2.6,f'{t/1000000:g}M',7.4,MUTED,False,'right')
    for r in (0,200,400,600,800,1000,1200,1400):
        text(x(r),15,r,7.7,MUTED,False,'center')
        line(x(r),26,x(r),156,GREY,.4)
    for c in (RUST,TEAL):
        for r,a,p in z:
            if (witness(r,a)is None)==(c==RUST):mark(x(r),y(a),1.92,c)
    text(269,2,lang('Window width','窗口长度'),8.5,INK,True,'center')
    g.c.save()

def boards():
    n=24
    start('chooseboard',506,168)
    text(0,153,lang('One target, two boards','同一目标，预备两张棋盘'),10.4,INK,True)
    text(505,153,lang('Target   24','目标数 24'),8.7,MUTED,False,'right')
    line(201,5,201,143,GREY,.65)
    for j,(pts,col)in enumerate([(solve(n)[0],BLUE),(expand(straight(n)),TEAL)]):
        X=[x for x,y in pts]+[0];Y=[y for x,y in pts]+[0]
        a,b,u,v=min(X)-1,max(X)+1,min(Y)-1,max(Y)+1
        sz=min(128/(b-a+1),112/(v-u+1),18)
        mid=61 if not j else 286
        x=lambda i:mid+sz*(i-(a+b)/2)
        y=lambda i:67+sz*(i-(u+v)/2)
        for i in range(a,b+1):
            for p in range(u,v+1):
                box(x(i)-.395*sz,y(p)-.395*sz,.79*sz,.79*sz,col if (i,p) in pts else GHOST)
        node(x(0),y(0),2.2,RUST)
        x0=120 if not j else 364
        text(x0,101,lang('Width 5' if not j else 'Every width from 6','只负责五位'if not j else '包办六位及以上'),9.4,col,True)
        text(x0,79,lang(str(len(pts))+(' site'if len(pts)==1 else ' sites'),str(len(pts))+' 个黑格'),9.1,INK,True)
        text(x0,60,'E = '+str(solve(n)[1]if not j else n),8.7,MUTED)
        if not j:text(x0,40,str(tuple(pts[0])),8,MUTED)
        else:
            text(x0,40,lang('11 on the diagonal','斜线上 11 格'),8.2,MUTED)
            text(x0,26,lang('14 on the tail','尾部另有 14 格'),8.2,MUTED)
    g.c.save()

def four():
    start('fourrules',506,181)
    text(0,165,lang('A single record on both sides of the breakpoint','同一条带记录的两种计数方式'),10.1,INK,True)
    text(505,165,lang('Row 66    /    q = 110','第 66 行，q = 110'),8.6,MUTED,False,'right')
    a=read()[66]
    q=110
    e=a.E+220*q;stop=a.L+1+104*q
    assert (e,stop)==(48291,17904)
    x=lambda r:47+450*r/27000
    y=lambda v:28+116*(v-28000)/22000
    for v in (30000,35000,40000,45000,50000):
        line(47,y(v),497,y(v),GREY,.47)
        text(41,y(v)-2.7,v,7.2,MUTED,False,'right')
    for r in (0,5000,10000,15000,20000,25000):
        line(x(r),24,x(r),143,GREY,.45);text(x(r),13,r,7.2,MUTED,False,'center')
    line(x(stop),28,x(stop),y(e),INK,.65)
    line(x(3147),y(e-stop+3147),x(stop),y(e),BLUE,1.95)
    line(x(stop),y(e),x(27000),y(e),TEAL,1.95)
    node(x(stop),y(e),3.2,INK)
    text(x(stop)-5,y(e)+7,'(17904, 48291)',8.5,INK,True,'right')
    text(111,107,'N = 30387 + r',8.5,BLUE,True)
    text(402,104,'N = 48291',8.5,TEAL,True)
    node(x(17887),y(48274),1.9,RUST)
    text(267,0,lang('Window width','窗口长度'),8.2,MUTED,True,'center')
    g.c.save()

if __name__=='__main__':
    for g.OUT in (HERE,CN):six();parents();boards();four()
