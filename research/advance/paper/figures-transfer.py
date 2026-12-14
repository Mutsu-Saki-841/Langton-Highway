"""Vector diagrams for transfer between the two catalogues."""
import math
import figures as g
from figures import (INK,TEAL,RUST,BLUE,GOLD,MUTED,GREY,GHOST,PALE,PINK,WHITE,
    HERE,CN,lang,start,text,mark,box,line,path,node,labeled,pdfmetrics)

def observe():
    start('invisible',506,134)
    for left,ms,x,y,pos,title,desc in [
        (1,(0xfff,0xeff),3,-2,8,lang('A   A visible change','A   蚂蚁访问了改变的格子'),
            lang('Cost 8   /   606 to 610 at length ten','五窗计数 8，十窗计数从 606 增至 610')),
        (267,(0xa31,0xab1),-72,-34,7,lang('B   A change the ant misses','B   蚂蚁始终没有访问改变的格子'),
            lang('Cost 5109   /   identical infinite readings','五窗计数 5109，整条无穷读数相同'))]:
        text(left,121,title,10,INK,True)
        text(left,104,lang('Anchor ','锚点 ')+f'({x}, {y})',8.7,MUTED)
        step=15.1
        for i,m in enumerate(ms):
            b=75-i*23
            text(left,b+3.8,f'{m:04X}',9.3,INK,True)
            for j in range(12):
                X=left+43+j*step
                fill=INK if (m>>j)&1 else GHOST
                if j==pos:fill=RUST if (m>>j)&1 else PINK
                box(X,b,step-1.6,step-1.6,fill)
        text(left+43+step*(pos+.5)-.8,34,f'({x+pos}, {y})',8.4,RUST,True,'center')
        text(left,9,desc,8.7,TEAL,True)
    line(248,5,248,126)
    g.c.save()

def transfer():
    start('transfer',506,184)
    text(1,171,lang('A   Cost at most B','A   五窗成本不超过 B'),9.8,INK,True)
    text(278,171,lang('B   Cost exactly b','B   五窗成本恰为 b'),9.8,INK,True)
    for left,pts,labels,lim in (
        (4,[(65,136),(123,106),(178,72),(230,43)],[(2702,8179),(8087,1504),(8315,75),(8630,11)],258),
        (277,[(351,116),(434,26)],[(5732,14699),(8256,0)],503)):
        base=26
        val=left+24
        for i,((x,y),(b,r)) in enumerate(zip(pts,labels)):
            end=pts[i+1][0] if i+1<len(pts) else lim
            box(x,y,end-x,151-y,PALE)
            line(val,y,x,y,GREY,.5)
            line(x,base,x,y,GREY,.5)
            if r:text(val-4,y-2.8,r,8.1,INK,False,'right')
            text(x,11,b,8.1,INK,False,'center')
        line(val,base,lim,base,INK,.85)
        line(val,base,val,153,INK,.85)
        text(val-4,base-3,'0',8.1,INK,False,'right')
        text(val-4,151,'R',8.3,INK,True,'right')
        text(lim-1,11,'B' if left==4 else 'b',8.4,INK,True,'right')
        arm=[(pts[0][0],151)]
        for i,(x,y) in enumerate(pts):
            arm.extend([(x,y),(pts[i+1][0] if i+1<len(pts) else lim,y)])
        path(arm,TEAL,1.6)
        for x,y in pts:node(x,y,2.9,TEAL)
        for (x,y),(xx,yy) in zip(pts,pts[1:]):
            node(xx-6.6,y-6.6,2.7,RUST)
    text(364,138,lang('Same winners','全部最优摆放相同'),8.8,TEAL,True)
    text(342,47,lang('Counterexample','存在反例'),8.2,RUST,True)
    line(404,53,426,107,RUST,.65)
    g.c.save()

def decode():
    import csv
    start('loss',506,132)
    bad=set(range(104*5110-47114,937172,104))|{11}
    with (HERE.parent/'extension/data/failures.csv').open() as file:
        rd=csv.reader(file);next(rd)
        for row in rd:
            b,l,h,d,t=map(int,row)
            bad.update(range(l,min(937172,h+1 if h else 937172),d))
    assert len(bad)==157618
    text(1,119,lang('Failures of recovery without the onset','未知入轨时刻时不能确定单点或整条射线的长度占比'),9.8,INK,True)
    text(504,119,lang('cost at least 5110','五窗成本不低于 5110'),8.3,MUTED,False,'right')
    x=lambda u:34+u*.000481
    y=lambda v:22+v*158
    for v in (0,.2,.4):
        line(34,y(v),x(937172),y(v),GREY,.55)
        text(27,y(v)-2.7,('%d'%round(v*100))+'%',7.9,MUTED,False,'right')
    for i in range(47):
        l=max(6,20000*i);r=min(937172,20000*(i+1))
        f=sum(x in bad for x in range(l,r))/(r-l)
        if f:box(x(l)+.4,22,x(r)-x(l)-.8,max(.75,158*f),TEAL)
    for t in (6,200000,400000,600000,800000,937171):
        text(x(t),6,f'{t:,}',7.65,MUTED,False,'center')
    text(x(410000),93,lang('highest bin   39.275%','最高一组为 39.275%'),8.2,TEAL,True,'center')
    text(492,84,lang('100% after 937,171','超过 937171 后全部失效'),8.1,RUST,True,'right')
    line(x(937172),22,x(937172),79,RUST,.85)
    g.c.save()

if __name__=='__main__':
    for g.OUT in (HERE,CN):
        if g.OUT==CN and 'CN' not in pdfmetrics.getRegisteredFontNames():continue
        observe()
        transfer()
        decode()
