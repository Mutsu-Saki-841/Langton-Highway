"""Bilingual vector diagrams for actual pairs of finite seeds and counts."""
import math,sys
import figures as g
from figures import (INK,TEAL,RUST,BLUE,GOLD,MUTED,GREY,GHOST,PALE,PINK,WHITE,
    HERE,CN,lang,start,text,mark,box,line,path,node,labeled,pdfmetrics)
sys.path.insert(0,str(HERE.parent/'link'))
import twins as t
import construction as c
import price
from sevenfold import ten

def twins():
    start('twinboard',506,259)
    a=[(0,1),(1,0)]
    fields=[t.seed(v,2) for v in a]
    common=fields[0]&fields[1]
    assert len(common)==2851
    for i,seed in enumerate(fields):
        left=1+260*i
        x=lambda d:left+16+.6*d
        y=lambda f:127+.304*f
        text(left,244,lang('Code  ','编码  ')+f'({i}, {1-i})',10,INK,True)
        text(left+242,244,lang('3,946 initial cells','3946 个初始黑格'),8.4,MUTED,False,'right')
        line(x(-9),y(0),x(362),y(0),GREY,.65)
        for group,col in ((common,INK),(seed-common,RUST)):
            for u,v in sorted(group):
                d=u+v+15;f=v-u-145
                box(x(d)-.41,y(f)-.4,.82,.8,col)
        node(x(15),y(-145),2.9,TEAL)
        text(left+7,y(0)-2.8,'0',7.3,MUTED,False,'right')
        text(left+2,220,'F',8,INK,True)
        text(left+241,29,'D',8,INK,True,'right')
    line(252.5,25,252.5,251,GREY,.7)
    for x,w,col in ((14,lang('2,851 shared cells','共有的 2851 格'),INK),
                  (188,lang('1,095 specific to each','各自独有的 1095 格'),RUST),
                  (383,lang('initial position','起点'),TEAL)):
        if col==TEAL:mark(x+4,9,3.1,col)
        else:box(x,5,8,8,col)
        text(x+13,5.7,w,8.4,INK)
    g.c.save()

def caps():
    start('caproute',506,264)
    code=(0,)
    x=lambda d:22+1.63*d
    y=lambda f:127+.363*f
    data,o=t.plan(code)
    text(0,249,lang('First the standard lanes, then the return','先铺设标准带，再进入回返周期'),10.3,INK,True)
    text(504,249,lang('22 lanes   /   separation index 0','22 条带，间距参数 0'),8.6,MUTED,False,'right')
    box(x(-3),y(-25),x(208)-x(-3),y(50)-y(-25),PINK)
    for i in range(22):
        a,s,w=data[i]
        d=a+5+2*s
        text(x(d),230,i,7.5,TEAL if i<16 else BLUE,True,'center')
    for tag,a,b,h in t.steps(code,0):
        i=tag[1]
        f,d,k=a
        if tag[0]=='W':
            col=TEAL if i<16 else BLUE
            line(x(d),y(f),x(d),y(b[0]),col,1.08)
            u=y(80)
            v=data[i][1]
            path([(x(d)-2.0,u-v*3.5),(x(d),u),(x(d)+2,u-v*3.5)],col,.95)
        else:
            path([(x(d),y(f)),(x(d),y(h)),(x(b[1]),y(h)),(x(b[1]),y(b[0]))],MUTED,.89)
    f,d,k=t.entry(code)
    node(x(d),y(f),2.9,RUST)
    node(x(15),y(-125),2.7,INK)
    text(x(15)-6,y(-125)-2.7,lang('start','起点'),8.3,INK,True,'right')
    labeled(308,5,lang('return','回返'),RUST,8.4)
    labeled(9,5,lang('targets','目标带'),TEAL,8.4)
    labeled(92,5,lang('auxiliary lanes','辅助带'),BLUE,8.4)
    labeled(232,5,lang('turns','转弯'),MUTED,8.4)
    text(504,5,lang('D right   /   F up','横轴 D，纵轴 F'),8.4,MUTED,False,'right')
    g.c.save()

def lap():
    start('lap',506,205)
    text(0,191,lang('One return on the old bands','旧带上的一次完整回返'),10.2,INK,True)
    text(505,191,lang('Code (1, 0)    /    3,000 steps','编码 (1, 0)，3000 步'),8.6,MUTED,False,'right')
    code=(1,0);data,o=t.plan(code)
    x=lambda d:24+1.86*d
    y=lambda f:90+1.50*f
    for i,(a,s,w) in enumerate(data[:20]):
        box(x(a),27,1.86*10,145,PALE if s==1 else GHOST)
        text(x(a+5),15,'+' if s==1 else '-',9,TEAL if s==1 else MUTED,True,'center')
    for h in (-40,0,40):
        line(x(0),y(h),x(252),y(h),GREY,.55)
        text(17,y(h)-2.6,h,7.7,MUTED,False,'right')
    pts=t.origin(code)
    label=pts
    blocks=[(ten.R1,INK),(ten.B0+ten.B1,RUST),(ten.B0+ten.B1*2,RUST),(ten.L,INK),
            (ten.G0+ten.G1*2+ten.G2,BLUE),(ten.G0+ten.G1+ten.G2,BLUE),(ten.R2,INK)]
    assert ''.join(b for b,c in blocks)==t.cycle(code)
    for w,col in blocks:
        q=c.move(pts,w)
        path([(x(d),y(f)) for f,d,h,r in c.route(pts,w)]+[(x(q[1]),y(q[0]))],col,.6)
        pts=q
    for a,b in [(label,RUST),(pts,TEAL)]:
        node(x(a[1]),y(a[0]),2.5,b)
    text(502,2,'D',8,INK,True,'right')
    text(13,167,'F',8,INK,True,'right')
    text(x(label[1])-5,y(label[0])-8,lang('start','开始'),7.8,RUST,True,'right')
    text(x(48),173,lang('left','左端'),8,MUTED,True,'center')
    text(x(131),173,lang('two variable blocks','两个可变块'),8,MUTED,True,'center')
    text(x(214),173,lang('right','右端'),8,MUTED,True,'center')
    g.c.save()


def limit():
    start('equalcost',506,171)
    text(0,156,lang('An exact price at every scale','逐个给定成本的同一构造'),10.2,INK,True)
    text(505,156,lang('vertical   /   defect count divided by cost','纵轴为缺陷数除以五窗成本'),8.3,MUTED,False,'right')
    x=lambda v:40+v*.575
    y=lambda v:28+v*.076
    for h in (0,500,1000,1348):
        line(40,y(h),500,y(h),GREY,.55)
        text(33,y(h)-2.7,f'{h:,}',8,MUTED,False,'right')
    for t0 in (0,200,400,624,800):
        line(x(t0),25,x(t0),28,MUTED,.5)
        text(x(t0),13,t0,7.8,MUTED,False,'center')
    for s,col in ((80,GOLD),(160,BLUE),(450,TEAL)):
        b=s**3
        path([(x(i),y(price.value(b,max(45,i*s*s))/b)) for i in range(0,801,2)],col,1.34)
    path([(x(i),y(100+2*min(i,624))) for i in (0,624,800)],INK,1.05)
    for i,(j,c1) in enumerate([(80,GOLD),(160,BLUE),(450,TEAL),(0,INK)]):
        labeled(56,y(1275)-13*i,('B = '+format(j**3,',')) if j else lang('limit','极限'),c1,8)
    text(503,0,lang('scaled length   r / B^(2/3)','归一化窗口长度   r / B^(2/3)'),8.2,MUTED,False,'right')
    g.c.save()

if __name__=='__main__':
    for g.OUT in (HERE,CN):
        if g.OUT==CN and 'CN' not in pdfmetrics.getRegisteredFontNames():continue
        twins();caps();lap();limit()
