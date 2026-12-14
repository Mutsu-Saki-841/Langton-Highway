"""Bilingual diagrams of actual two-patch turn and scaling data."""
import math,sys
import figures as g
from figures import (HERE,CN,lang,start,line,box,node,text,labeled,path,mark,
 INK,MUTED,TEAL,RUST,BLUE,GOLD,GHOST,GREY,PINK,PALE,WHITE,pdfmetrics)
sys.path.insert(0,str(HERE.parent/'link'))
import fittings as p
import fast
from construction import W,route,move

def rows():
    start('twocaps',506,258)
    h=4;n=4
    a,b=p.layout(h,n)
    x=lambda d:129+2.59*d
    y=lambda f:108+.242*f
    text(0,244,lang('Thirty-six new black sites per added crossing pair','每增加一组往返多用 36 个初始黑格'),10.3,INK,True)
    text(505,244,'h = 4   /   n = 4   /   t = 0',8.3,MUTED,False,'right')
    box(x(-39),y(-13),x(134)-x(-39),y(94)-y(-13),PALE)
    for i,(src,dst)in enumerate(a):
        f,d,k=src
        s=2-k
        col=BLUE if d<0 else TEAL
        line(x(d),y(f),x(d),y(dst[0]),col,1.23)
        arrow=y(33)
        path([(x(d)-2.6,arrow-3.5*s),(x(d),arrow),(x(d)+2.6,arrow-3.5*s)],col,1)
        if i==len(b):continue
        z=b[i]
        pts=list(route(z.src,z.word()))
        path([(x(d1),y(f1))for f1,d1,_,_ in pts]+[(x(z.dst[1]),y(z.dst[0]))],INK,.68)
        for f1,d1 in p.local_sites(z):mark(x(d1),y(f1),.77,RUST)
    field,root=p.raw(h,n)
    for f,d in sorted(field):mark(x(d),y(f),.77,RUST)
    node(x(21),y(a[0][0][0]),2.6,INK)
    text(x(21),y(a[0][0][0])+5,lang('start','起点'),8,INK,True,'center')
    text(x(114),y(57),lang('return','回返'),8,INK,True,'center')
    text(2,210,'F',8,INK,True)
    text(504,92,'D',8,INK,True,'right')
    for u,t,c in ((8,lang('old lane','目标带'),TEAL),(121,lang('auxiliary','辅助带'),BLUE),(224,lang('turn','转向段'),INK)):
        labeled(u,5,t,c,8.4)
    mark(339,8,2.6,RUST);text(348,5,lang('initial black site','初始黑格'),8.4,INK)
    g.c.save()

def gates():
    start('switch11',506,179)
    for z,w in enumerate((p.Q,p.R)):
        a=z*261
        name='Q' if z==0 else 'R'
        text(a+1,165,name+'    '+w[59:70],10.2,INK,True)
        text(a+241,165,lang('site present' if z==0 else 'site removed','保留黑格'if z==0 else'去掉黑格'),8.5,MUTED,False,'right')
        pts=list(route((0,0,1),w))[59:71]
        # ordinary Cartesian unit coordinates with origin at the decision
        coords=[((f+d)//2-5,(f-d)//2-6)for f,d,k,b in pts]
        x=lambda i:a+125+i*34
        y=lambda j:94+j*34
        for i in range(-2,3):line(x(i),y(-2)-2,x(i),y(1)+12,GREY,.66)
        for j in range(-2,2):line(x(-2)-4,y(j),x(2)+4,y(j),GREY,.66)
        colors=(RUST,BLUE,TEAL)
        segs=((0,4),(4,8),(8,11))
        for t,(i,j)in enumerate(segs):
            for q in range(i,j):
                u,v=coords[q];l,r=coords[q+1]
                dx=-(r-v)*1.6;dy=(l-u)*1.6
                dx*=1+t*.9;dy*=1+t*.9
                s0=(x(u)+dx,y(v)+dy);s1=(x(l)+dx,y(r)+dy)
                line(*s0,*s1,colors[t],1.63)
                c,d=(s0[0]+s1[0])/2,(s0[1]+s1[1])/2
                path([(c-4*(l-u)-1.4*dx/(1+t*.9),d-4*(r-v)-1.4*dy/(1+t*.9)),(c,d),(c-4*(l-u)+1.4*dx/(1+t*.9),d-4*(r-v)+1.4*dy/(1+t*.9))],colors[t],1)
        node(x(0),y(0),4.5,INK)
        if z:mark(x(0),y(0),3,WHITE)
        u,v=coords[-1];node(x(u),y(v),2.8,TEAL)
    line(252,23,252,171,GREY,.7)
    for x,s,c in ((42,lang('steps 1 to 4','第 1 至 4 步'),RUST),(195,lang('steps 5 to 8','第 5 至 8 步'),BLUE),(350,lang('steps 9 to 11','第 9 至 11 步'),TEAL)):
        labeled(x,5,s,c,8.5)
    g.c.save()

def G(x):
    def integral(a,b):
        v=max(0,min(1,(x-a)/b))
        return a*v+.5*b*v*v+(1-v)*x
    return 100+2*(integral(676,3328)+integral(0,624))

def limiting():
    start('turnlimit',506,183)
    x=lambda t:38+t/10
    y=lambda v:26+v*.0207
    text(0,168,lang('A profile at exact five-window cost','固定五阶缺陷后的剖面'),10.4,INK,True)
    text(505,168,lang('vertical   defects divided by cost','纵轴为缺陷数与五窗成本的比值'),8.4,MUTED,False,'right')
    for v in (0,1800,3600,5404):
        line(x(0),y(v),x(4600),y(v),GREY)
        text(30,y(v)-2.6,format(v,','),7.9,MUTED,False,'right')
    for i in (0,624,1500,2500,3500,4004,4600):
        line(x(i),23,x(i),26,MUTED,.7)
        text(x(i),11,format(i,','),7.6,MUTED,False,'center')
    for j,(h,col)in enumerate([(8,GOLD),(12,BLUE),(48,TEAL),(0,INK)]):
        if h:
            b=h*h;n,t=p.price(h,b)
            y0=lambda i:fast.full(h,n,t,max(45,i*h))/b
            v='b = '+format(b,',')
        else:y0=G;v=lang('limit','极限')
        path([(x(i),y(y0(i)))for i in range(0,4601,10)],col,1.2)
        labeled(55,141-13*j,v,col,8.3)
    text(344,36,lang('horizontal   r divided by the square root of b','横轴为 r 除以 b 的平方根'),8.3,MUTED,False,'center')
    g.c.save()

if __name__=='__main__':
    for g.OUT in (HERE,CN):
        if g.OUT==CN and 'CN' not in pdfmetrics.getRegisteredFontNames():continue
        rows();gates();limiting()

