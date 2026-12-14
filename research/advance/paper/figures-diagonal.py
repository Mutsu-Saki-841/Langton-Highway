"""Bilingual plots of exact splice and cost cutoffs."""
import sys, math
import figures as g
from figures import (HERE,CN,lang,start,line,box,node,text,labeled,path,mark,
 INK,MUTED,TEAL,RUST,BLUE,GOLD,GHOST,GREY,PINK,PALE,WHITE)
P=HERE.parent/'prescribe'
sys.path.insert(0,str(P/'pairs'))
from last import threshold,tradeoffs
W=g.W.decode('ascii')if isinstance(g.W,bytes)else g.W
assert len(W)==104

def switches():
    start('lastgood',506,181)
    text(0,165,lang('The left and right phases disagree twice','两种相位在重合段两端各错开一位'),10.4,INK,True)
    text(505,165,lang('Unbounded branch   /   14 to 0','可无限延长的一支，14 转 0'),8.5,MUTED,False,'right')
    X=lambda j:292+16.0*j
    Y=lambda t:116-28*t
    for i,(h,c)in enumerate([(14,BLUE),(0,TEAL)]):
        text(53,Y(i)-3.2,lang('Left','左相位')if not i else lang('Right','右相位'),9,c,True,'right')
        for j in range(-14,13):
            e=0 if i==0 and j<0 or i==1 and j>=-7 else 1
            bg=PINK if j in (-8,0) else PALE if -7<=j<0 else GHOST if not e else WHITE
            box(X(j)-7.1,Y(i)-9.3,14.2,19.2,bg)
            text(X(j),Y(i)-3.1,W[(h+j)%104],9.3,c if not e else MUTED,not e,'center')
    for j,h,t in [(-8,'E − 1',0),(0,'T',0)]:
        text(X(j),139,h,8,RUST,True,'center')
        for y in (Y(0),Y(1)):node(X(j),y-11.8,1.7,RUST)
    line(X(-7),134,X(-1),134,TEAL,.72)
    text(X(-4),138,lang('7 equal bits','连续 7 位相同'),8.3,TEAL,True,'center')
    line(0,64,505,64,GREY,.6)
    x=lambda t:20+t*7.6
    for t in range(60):
        col=TEAL if t>=52 else RUST if t>=1 else BLUE
        box(x(t),33,6.7,10,col)
    text(x(0),16,'0',8,BLUE,True,'center')
    text((x(1)+x(51))/2,16,lang('51 bad starts','51 个缺陷起点'),8.6,RUST,True,'center')
    text(x(52),16,'52',8,TEAL,True,'center')
    text(x(59),16,'59',8,TEAL,True,'center')
    text(x(1),49,lang('At width 59, only start 0 is good before entry','窗口 59，入轨前只有起点 0 合格'),8.6,INK,True)
    text(x(52)+2,49,lang('Entry','入轨'),8.8,TEAL,True,'center')
    line(x(60),38,x(62),38,TEAL,.75)
    path([(x(62)-4,41),(x(62),38),(x(62)-4,35)],TEAL,.85)
    g.c.save()

def prices():
    start('lastprice',506,192)
    text(0,177,lang('Width of permanent price equality','此后两种最少格数始终相等的起始窗长'),10.2,INK,True)
    for i,(c,t)in enumerate([(RUST,lang('one site','一格')),(TEAL,lang('two sites','两格'))]):
        mark(342+82*i,180,2.4,c);text(349+82*i,177,t,8.3,INK)
    x=lambda t:38+(t-106225)*461/100
    y=lambda k:28+130*k/100000
    for k in (0,20000,40000,60000,80000,100000):
        line(36,y(k),504,y(k),GREY,.45)
        text(29,y(k)-2.7,str(k//1000)+'k'if k else '0',7.3,MUTED,False,'right')
    for t in range(106225,106326,20):
        line(x(t),y(0),x(t),y(100000),GREY,.48)
        text(x(t),14,str(t),7,MUTED,False,'right'if t==106325 else 'center')
    for n in range(106225,106326):
        m,Q=threshold(n)
        mark(x(n),y(Q),2.08,RUST if m==1 else TEAL)
    for n,dx,dy in [(106258,-18,14),(106259,20,-25),(106301,-16,15)]:
        m,Q=threshold(n)
        xa,ya=x(n),y(Q)
        node(xa,ya,2.8,RUST if m==1 else TEAL)
        line(xa,ya+(-3 if dy<0 else 3),xa+dx,ya+dy,INK,.65)
        text(xa+dx+(3 if dx>0 else -3),ya+dy-2.4,f'{n} / {Q}',8.5,INK,True,
             'left'if dx>0 else 'right')
    text(250,1,lang('Target   n','目标数 n'),8,INK,True,'center')
    g.c.save()

def floors():
    start('lastfloor',506,168)
    text(0,154,lang('The ten finite jumps of the width floor','所需最低窗长的十个有限跃升点'),10.4,INK,True)
    text(505,154,lang('Evenly spaced breaks   /   log heights','横轴断点等距，纵轴取对数'),8.1,MUTED,False,'right')
    vs=[];q=5
    for d,h,p,n,r in tradeoffs():
        if q!=h:
            vs.append((d,h));q=h
    assert len(vs)==10
    for j,(d,h)in enumerate(vs+[(10012,0)]):
        x=22+44.4*j
        y=38+93*math.log(max(5,h)/5)/math.log(610/5)
        if j==10:y=123
        if h:
            col=TEAL if j<8 else BLUE
            box(x-14,38,28,y-38,col)
            text(x,y+4,str(h),8.9,col,True,'center')
        else:
            for a in range(38,119,6):line(x,a,x,a+3,RUST,1)
            text(x,123,lang('none','不存在'),8.6,RUST,True,'center')
        text(x,22,str(d).replace('-','−'),8.3,MUTED,False,'center')
    line(2,37,496,37,GREY,.5)
    text(502,35,'5',7.4,MUTED,False,'right')
    text(250,3,lang('Allowed excess of the target over the width','允许目标数高出窗长的最大差值'),8.5,INK,True,'center')
    g.c.save()

if __name__=='__main__':
    for g.OUT in (HERE,CN):switches();prices();floors()
