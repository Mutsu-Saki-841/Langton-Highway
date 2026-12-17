"""Exact integer steps and the joint scaling limit from triples/peaks."""
import plates as a
from plates import label,box,dot,line,ink,sea,mist,red,slate,faint,ochre,deep
from diagrams import cream,blue,lightgold
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/"triples"/"peaks"

def rise():
    a.chart("steps",430,244)
    rows=[tuple(map(int,t.split()[:2])) for t in (ROOT/'entry.txt').read_text("ascii").splitlines()]
    assert len(rows)==39 and rows[-1]==(1088,983498)
    assert all(r<s for (r,_),(s,_) in zip(rows,rows[1:]))
    def J(r):
        if r>=1089:return 504386+33580*((r-399)//46)
        return next(v for k,v in reversed(rows) if k<=r)
    assert max((J(r)-730*r,r) for r in range(1,1089))==(631910,178)
    def stairs(x,y,b,c,fun,col,w):
        p=[(x(b),y(fun(b)))]
        for r in range(b+1,c+1):
            if fun(r)!=fun(r-1):
                p.extend([(x(r),y(fun(r-1))),(x(r),y(fun(r)))])
        p.append((x(c),y(fun(c))))
        line(p,col,w)
    x=lambda r:40+377*(r-1)/1199
    y=lambda e:135+e/12100
    label(1,232,'半径每放宽一格，最迟能多等多久',11,ink,"Bold")
    for v in (0,350000,700000,1050000):
        line([(40,y(v)),(417,y(v))],faint,.46)
        label(36,y(v)-2.4,f'{v:,}',7,slate,'N','right')
    for r in [1,178,366,476,750,1043,1200]:
        line([(x(r),132),(x(r),135)],ink,.54)
        label(x(r),123.5,f'{r:,}',7.4,slate,'N','center')
    line([(x(1),y(730+631910)),(x(561),y(730*561+631910))],red,.78,(3,2))
    box(x(1040),y(900000),x(1135)-x(1040),y(1100000)-y(900000),cream)
    stairs(x,y,1,1200,J,sea,1.33)
    dot(x(178),y(761850),2.4,red)
    label(x(178)-3,y(761850)+7,'761,850',8,red,'N','right')
    label(x(178)+4,y(761850)-10,'R = 178',7.4,ink,'N')
    label(x(536),y(730*561+631910)+4,'730R + 631,910',8.2,red,'N')
    label(x(742),y(970254)-10,'970,254',8,sea,'N','center')
    label(24,123.5,'R',8,slate,'Geo','right')

    x=lambda r:40+377*(r-1040)/95
    y=lambda e:20+(e-960000)/710
    def Y(r):return 715594+832*((r-444)//2)
    def G(r):return 504386+33580*((r-399)//46)
    label(1,101,'放大最后一次交替',10,ink,'Bold')
    for v in (970254,983498,1008086):
        line([(40,y(v)),(417,y(v))],faint,.46)
        label(36,y(v)-2.4,f'{v:,}',7,slate,'N','right')
    for r in [1043,1068,1089,1134]:
        line([(x(r),21),(x(r),y(J(r)))],faint,.52,(1,2))
        label(x(r),9,f'{r:,}',7.8,slate,'N','center')
    stairs(x,y,1040,1134,Y,ochre,1)
    stairs(x,y,1043,1134,G,sea,1)
    line([(x(1040),y(970254)),(x(1134),y(970254))],slate,.55,(2,2))
    stairs(x,y,1040,1134,J,ink,2.16)
    for r,col in [(1043,sea),(1068,ochre),(1089,sea)]:
        dot(x(r),y(J(r)),2.38,col,'#ffffff',.44)
    label(x(1054),y(974506)+5,'G',9.5,sea,'Geo','center')
    label(x(1078),y(981000)+7,'D',9.5,ochre,'Geo','center')
    label(x(1110),y(1008086)+4,'G',9.5,sea,'Geo','center')
    label(24,9,'R',8,slate,'Geo','right')
    a.c.save()

def graph():
    a.chart('scaling',430,183)
    x=lambda r:32+277*r/68
    y=lambda h:26+(h-510)*.616
    for h in (522,554,650,710,730):
        line([(32,y(h)),(315,y(h))],faint,.47)
        label(24,y(h)-2.5,h,8,slate,"N","right")
    for t in (0,16,32,52,68):
        line([(x(t),24),(x(t),y(730))],faint,.5,(1,2))
        label(x(t),12,t,8,slate,'N','center')
    label(308,1,'t = r / R',8,slate,'N','right')
    line([(x(0),y(522)),(x(32),y(650))],sea,.87,(4,2))
    line([(x(32),y(650)),(x(52),y(710)),(x(68),y(710))],ochre,.87,(4,2))
    line([(x(0),y(554)),(x(32),y(650))],ochre,1.98)
    line([(x(32),y(650)),(x(52),y(730)),(x(68),y(730))],sea,1.98)
    dot(x(32),y(650),2.9,ink)
    dot(x(52),y(730),2.9,ink)
    label(x(32)-4,y(650)+10,'(32, 650)',8.9,ink,'N','right')
    label(x(52),y(730)+10,'(52, 730)',8.9,ink,'N','center')
    label(2,169,'每格半径的坏窗数',9.1,ink,'Bold')
    for i,(col,txt,b) in enumerate([(ochre,'五环','554 + 3t'),(sea,'六环','522 + 4t'),(sea,'六环','730')]):
        Y=146-48*i
        label(335,Y,txt,9,col,'Bold')
        label(426,Y,('0 – 32','32 – 52','52 以上')[i],8.4,slate,'Hei','right')
        label(335,Y-19,b,12,ink,'N')
        if i<2:line([(335,Y-30),(426,Y-30)],faint,.65)
    a.c.save()

if __name__=="__main__":
    rise()
    graph()
