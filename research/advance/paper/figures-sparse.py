"""Bilingual vector plots based on the actual million-step example."""
import sys,math
import figures as g
from figures import (HERE,CN,lang,start,line,box,node,text,labeled,path,mark,
 INK,MUTED,TEAL,RUST,BLUE,GOLD,GHOST,GREY,PINK,PALE,WHITE,pdfmetrics)
sys.path.insert(0,str(HERE.parent/'reconstruction'))
from sparsecheck import million
from sparse import Spiral,frame,add,uv,offsets,W,J,C

def spirals():
    start('million',506,271)
    row0=minute=[]
    for k in range(2):
        x0=1+k*260
        z,_=million(k)
        text(x0,256,lang(('Increasing gaps','Decreasing gaps')[k],('间隔递增','间隔递减')[k]),10.4,INK,True)
        text(x0+242,256,lang('1,000 sites','1000 格'),8.6,MUTED,False,'right')
        o=(0,0)
        arms=[]
        for i,n in enumerate(z.lengths):
            q=add(o,frame(i,(4*n+11,5)))
            arms.append((o,q,i))
            o=q
        pts=set(uv(v)for v in z.sites())
        fixed=set(uv(v)for v in Spiral(z.lengths,((),)*len(z.lengths)).sites())
        u0=min(u for u,v in pts)
        v0=min(v for u,v in pts)
        mul=208/max(max(u-u0,v-v0)for u,v in pts)
        def pos(p):return (x0+16+mul*(p[0]-u0),32+mul*(p[1]-v0))
        for a,b,i in arms:line(*pos(a),*pos(b),GREY if i>=14 else TEAL,.84)
        for p in sorted(fixed):mark(*pos(p),.79,INK)
        for p in sorted(pts-fixed):mark(*pos(p),1.16,RUST)
        mark(*pos((0,0)),1.65,TEAL)
    line(252,22,252,266,GREY,.7)
    for x,c,t in ((10,INK,lang('757 fixed sites','757 格固定黑格')),(166,RUST,lang('243 movable sites','243 格可变黑格')),(357,TEAL,lang('14 inner arms','内侧 14 段'))):
        mark(x+3,8,2.8,c);text(x+13,5,t,8.3,INK)
    g.c.save()

def gap():
    start('gaporders',506,157)
    text(0,142,lang('Three neighboring changes','三个相邻的改动'),10.2,INK,True)
    text(505,142,lang('time in letters','时间按读数位计'),8.5,MUTED,False,'right')
    x=lambda v:8+.141*v
    def change(j):box(x(j),65,136*.141,24,RUST);text(x(j+68),74,'J',8.4,WHITE,True,'center')
    for i in (0,1040,2100,3000):
        line(x(i),55,x(i),60,GREY,.6)
        text(x(i),44,f'{i:,}',8.2,MUTED,False,'center' if i else 'left')
    box(x(0),65,x(3390)-x(0),24,PALE)
    text(x(690),74,'10 W',8,TEAL,True,'center')
    text(x(1918),74,'11 W',8,TEAL,True,'center')
    text(x(2970),74,'W',8,TEAL,True,'center')
    for i in [30,1206,2486]:change(i)
    def interval(a,b,y,col,label):
        line(x(a),y,x(b),y,col,1.5)
        for i in (a,b):line(x(i),y-4,x(i),y+4,col,1.5)
        text(.5*(x(a)+x(b)),y+6,label,8.1,col,True,'center')
    interval(146,146+2048,111,BLUE,lang('2,048 letters','2048 位'))
    interval(165,2487,19,MUTED,lang('At least 2,322 letters to meet all three','同时接触三段至少要 2322 位'))
    g.c.save()

def phase():
    start('sparsecurve',506,168)
    text(1,154,lang('Where word frequencies change the leading term','词频信息改变对数主项的位置'),10.1,INK,True)
    text(504,154,lang('asymptotic ratio','渐近比值'),8.3,MUTED,False,'right')
    x=lambda k:32+k*55
    y=lambda v:24+v*110
    for j in (0,.25,.5,.75,1):
        line(32,y(j),x(8),y(j),GREY,.55)
        text(25,y(j)-2.9,f'{j:.2f}',7.8,MUTED,False,'right')
    for i in range(9):
        line(x(i),21,x(i),24,MUTED,.65)
        text(x(i),9,i,7.8,MUTED,False,'center')
    for d,col in ((3,GOLD),(2,BLUE),(1,TEAL)):
        p=[(x(j/80),y(min(1,(d+1)*80/j))) for j in range(1,641)]
        path([(x(0),y(1))]+p,col,1.6)
        node(x(d+1),y(1),2.25,col)
        text(502,y((d+1)/8)-2.7,'d = '+str(d),7.9,col,True,'right')
    text(124,28,lang('horizontal   k m / e','横轴为 k m / e'),8.3,MUTED,False,'center')
    g.c.save()

if __name__=='__main__':
    for g.OUT in (HERE,CN):
        if g.OUT==CN and 'CN' not in pdfmetrics.getRegisteredFontNames():continue
        spirals();gap();phase()

