"""Figures for the counting paper. All charted values come from the verified tables."""
from pathlib import Path
import sys
import figures as g
from figures import (HERE,CN,lang,start,text,line,box,node,mark,path,labeled,
    INK,MUTED,TEAL,BLUE,RUST,GOLD,GREY,WHITE,GHOST,PALE,PINK)
sys.path.insert(0,str(HERE.parent/'prescribe'/'pairs'))
from scale import count,slope,gap,tables
from scale_masks import patterns
from switches import table,PERIOD,FIRST
def changes():
    start('scale-change',506,191)
    text(0,177,lang('Change in the number of attainable totals','窗长加一时，可达总数的种数如何变化'),10.4,INK,True)
    text(505,177,lang('Leading term, per 6240','首项系数乘 6240'),8.3,MUTED,False,'right')
    x=lambda j:33+468*(j+.5)/208
    y=lambda v:94.5+v*.218
    for v in (-250,-125,0,125,250):
        line(32,y(v),503,y(v),GREY,.42)
        text(27,y(v)-2.6,str(v),7.4,MUTED,False,'right')
    values=[int(6240*(slope(j+1)-slope(j)))for j in range(208)]
    for j,v in enumerate(values):
        if v:box(x(j)-.9,min(y(v),y(0)),1.8,abs(v)*.218,TEAL if v>0 else RUST)
        else:mark(x(j),y(0),1.3,GOLD)
    line(32,y(0),503,y(0),INK,.55)
    for j in (0,26,52,78,104,130,156,182,207):
        text(x(j),15,str(j),7.3,MUTED,False,'center')
    for j,a in ((97,5),(150,-11)):
        node(x(j),y(values[j]),2.6,INK)
        text(x(j),y(values[j])+a,'+'+str(values[j])if j==97 else str(values[j]),8.2,INK,True,'center')
    text(268,1,lang('Residue of the current width modulo 208','当前窗长除以 208 的余数'),8.5,INK,True,'center')
    g.c.save()

def masks():
    p=patterns()
    start('scale-classes',506,226)
    text(0,211,lang('One target residue across 208 width classes','固定目标的余数，逐次改变窗长'),10.4,INK,True)
    for x,t,c in [(310,lang('two suffice','两格可达'),TEAL),(411,lang('three needed','需要三格'),RUST)]:
        box(x,211,8.5,8.5,c);text(x+13,211,t,8.2,INK)
    for k,j in enumerate([2,3]):
        y=166-84*k
        text(0,y+24,lang('From '+str(j)+'r to '+str(j+1)+'r','第 '+str(j)+' 层内部'),8.65,INK,True)
        text(504,y+24,lang('Target modulo 6240','目标除以 6240 的余数'),8.1,MUTED,False,'right')
        for a,i in enumerate([305,569,6020]):
            ypos=y-a*17
            text(33,ypos+2.7,i,8.2,INK,True,'right')
            for r in range(208):
                v=(p[r][j]>>i)&1
                box(41+r*2.222,ypos,2.03,12,TEAL if v else RUST)
    for j in (0,26,52,78,104,130,156,182,207):
        text(42+2.222*j,19,str(j),7.5,MUTED,False,'right'if j==207 else 'center')
    text(273,2,lang('Width modulo 208','窗长除以 208 的余数'),8.6,INK,True,'center')
    g.c.save()
def switches():
    start('scale-switch',506,192)
    text(0,177,lang('How many times can the minimum change?','最少黑格数随窗长改变多少次'),10.4,INK,True)
    text(505,177,lang('One point per target class','每个点代表一个目标余类'),8.3,MUTED,False,'right')
    x=lambda j:42+455*(j+.5)/6240
    y=lambda v:28+128*v/650
    for v in [0,160,320,480,640]:
        text(35,y(v)-2.7,v,7.7,MUTED,False,'right');line(40,y(v),501,y(v),GREY,.55)
    for i,_,a,b,c,z,d,dt,dz,dd in table():
        mark(x(i),y(dt),.78,TEAL if dt<150 else BLUE)
    for j in (0,1040,2080,3120,4160,5200,6239):
        text(x(j),14,str(j),7.4,MUTED,False,'right'if j==6239 else 'center')
    text(270,1,lang('Target modulo 6240','目标除以 6240 的余数'),8.5,INK,True,'center')
    text(50,94,lang('Change in the number of switches as the target increases by 6240','目标增加 6240 时，最少格数变化次数的增量'),8.2,MUTED)
    g.c.save()
def firstgap():
    start('scale-gap',506,162)
    text(0,148,lang('The first missing total from 955 on','从 955 起的第一个不可达目标'),10.4,INK,True)
    text(505,148,lang('Offset from twice the width','减去两倍窗长后的差'),8.3,MUTED,False,'right')
    x=lambda j:42+456*j/3120
    y=lambda v:29+99*(v-79000)/7800
    for v in (79244,81000,82700,84500,86321):
        line(41,y(v),501,y(v),GREY,.54)
        text(36,y(v)-2.6,str(v),7.3,MUTED,False,'right')
    for i in range(3120):
        t=tables()[i][-1]
        mark(x(i),y(t),1.65 if t in (79244,86321)else .88,RUST if t in (79244,86321)else TEAL)
    for i in (0,520,1040,1560,2080,2600,3119):
        text(x(i),14,str(i),7.4,MUTED,False,'right'if i==3119 else 'center')
    text(271,1,lang('Width modulo 3120','窗长除以 3120 的余数'),8.4,INK,True,'center')
    g.c.save()
if __name__=='__main__':
    for g.OUT in (HERE,CN):changes();masks();switches();firstgap()

