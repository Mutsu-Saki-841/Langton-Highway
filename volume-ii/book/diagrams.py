"""Geometric diagrams. All sizes are in printer's points. Use plates.py fonts."""
import math
import plates as a
from plates import line, box, dot, cross, label, sea, mist, ink, faint, red, slate, ochre
from pathlib import Path
cream="#FFF1D6"
blue="#E3EAF1"
paper="#FFFFFF"
lightgold="#D3983E"


def arrow(x,y,X,Y,col=sea,w=.85,r=4):
    u,v=X-x,Y-y
    d=math.hypot(u,v)
    u*=r/d;v*=r/d
    line([(x,y),(X,Y)],col,w)
    line([(X-u-.53*v,Y-v+.53*u),(X,Y),(X-u+.53*v,Y-v-.53*u)],col,w)


def split():
    a.chart("split",430,178)
    for i in (0,1):
        y=142-93*i
        n=1+4*i
        x=94
        w=41
        box(x,y-11,w*n,22,cream)
        label(1,y+21,"展开前" if not i else "多插入四份",10,ink,"Bold")
        label(1,y-3,"n = 0" if not i else "n = 4",10,slate,"Geo")
        arrow(68,y,x+w*n+98,y,ink,.7)
        label(x+w*n+100,y-2,"s",9,ink,"Geo")
        for j in range(n+1):
            v=x+j*w
            line([(v,y-12),(v,y+12)],ochre,.63)
            if j<n:
                pos=v+17
                dot(pos,y,3,red if (j==i) else paper,red,.8)
        label(x+17+i*w,y+15,"Z",10,red,"Geo","center")
        label(x,y-23,"c",9,slate,"Geo","center")
        label(x+w*n,y-23,"c + "+str(4*n),9,slate,"Geo","center")
        for j,name in enumerate(("P","Q")):
            pos=x+w*n+28+39*j
            dot(pos,y,3,ink)
            label(pos,y+15,name,10,ink,"Geo","center")
    arrow(112,125,152,77,red)
    for dx in (28,67):arrow(135+dx,125,135+164+dx,77,sea)
    label(280,116,"两颗初黑同时外移",9.3,sea,"Hei")
    label(115,93,"多出一个副本号",8.8,red,"Hei","right")
    arrow(94,15,135,15,red)
    arrow(135,15,258,15,sea)
    label(114,2,"i = 1",9,red,"Geo","center")
    label(196,2,"j = 3",9,sea,"Geo","center")
    label(425,5,"i + j = 4",10,slate,"Geo","right")
    a.c.save()


def join():
    a.chart("join",430,160)
    x=69
    for k,y in [(1,112),(2,30)]:
        label(1,y+9,"插入前" if k==1 else "插入后",10,ink,"Bold")
        z=x
        for name,w,col,txt in [("低侧",87,mist,sea)]+[("空带",71,cream,ochre)]*k+[("高侧",87,blue,ink)]:
            box(z,y,w,26,col)
            label(z+w*.5,y+9,name,10,txt,"Hei","center")
            z+=w
        for j in range(k+1):
            xx=x+87+71*j
            line([(xx,y-3),(xx,y+29)],slate,.7)
            label(xx,y+35 if k==1 else y-15,["b","c","c + 4q"][j],10,ink,"Geo","center")
    for start,end,col in ((110,110,sea),(191,191,ochre),(191,262,ochre),(270,341,ink)):
        arrow(start,107,end,61,col,.97)
    label(114,82,"原位",9,sea,"Hei")
    label(320,92,"平移",9,slate,"Hei")
    line([(156,6),(298,6)],lightgold,.72)
    label(310,4,"两份各走 L 步",8.7,ochre,"Hei")
    a.c.save()


def residue():
    a.chart("residue",430,134)
    label(0,121,"按模 23 拆开的射线",10,ink,"Bold")
    label(429,121,"每一列是一条余类",8.6,slate,"Hei","right")
    for i in range(23):
        x=39+i*17.1
        label(x,103,str(i),8,red if i==5 else slate,"N","center")
        line([(x,94),(x,46)],ochre if i==5 else faint,.7)
        for k in range(3):
            y=88-k*20
            val=i+k*23
            if val==5:
                box(x-6,y-5.2,12,11,red)
                label(x,y-2.6,"5",8.2,paper,"N","center")
            else:
                if k==0 or val==28:
                    dot(x,y,6.46,sea)
                else:
                    dot(x,y,6.37,mist)
                label(x,y-2.6,val,8.1,paper if (not k or val==28) else sea,"N","center")
        arrow(x,38,x,30,slate,.53,2)
    label(2,103,"余数",8.2,ink,"Hei")
    for k in range(3):
        label(2,85-20*k,["0 起","23 起","46 起"][k],8.2,ink,"Hei")
    dot(5,8,3.7,sea)
    label(14,5,"首个整带证书",8.7,ink,"Hei")
    dot(135,8,3.7,mist,sea,.52)
    label(144,5,"由同一证书覆盖",8.7,ink,"Hei")
    box(287,4,7,7,red)
    label(301,5,"单独走完的一个点",8.7,ink,"Hei")
    a.c.save()


def profile():
    import plates
    from cover_check import run as trace, need
    from reportlab.lib.colors import HexColor
    grey,blue,gold=slate,sea,ochre
    pin=lambda x,y,col,r: dot(x,y,r,col)
    g=[(-399,-380),(-378,-389),(-21,38)]
    T=506050
    pos,_,first=trace(set(g),T)
    need([first[z]for z in g]==[29913,33463,82285])
    pts=[(-x-y,-x+y) for x,y in pos]
    D,H=zip(*pts)
    plates.chart('three-orbit',430,304)
    c=plates.c
    x=lambda d: 56+.412*d
    y=lambda h: 203+.412*h
    label(2,291,'甲　对角坐标中的三格轨迹',10,ink,'Bold')
    label(428,291,'D = -x - y      H = -x + y',9,grey,'Geo','right')
    box(x(218),y(-110),x(310)-x(218),y(160)-y(-110),cream)
    for d in [218,310]:
        line([(x(d),y(-110)),(x(d),y(160))],gold,.62)
        label(x(d),y(-110)-10,str(d),8,gold,'Sans','center')
    label(x(264),y(160)-11,'复制带',8,gold,'Bold','center')
    for h in [-80,0,80]:
        line([(x(-68),y(h)),(x(856),y(h))],faint,.45)
        label(x(-68)-5,y(h)-2.7,str(h),8,grey,'Sans','right')
    for d in [0,500,800]:
        line([(x(d),y(-110)),(x(d),y(-110)-3)],grey,.45)
        label(x(d),y(-110)-10,str(d),8,grey,'Sans','center')
    line([(x(-68),y(-110)),(x(856),y(-110))],grey,.46)
    label(x(856)+8,y(-110)-3,'D',10,grey,'Geo')
    label(x(-68)-8,y(160)-1,'H',10,grey,'Geo')
    # One mark per physical site. Adjacent projection levels have opposite parity.
    path=c.beginPath()
    for d,h in sorted(set(pts)):
        path.rect(x(d)-.242,y(h)-.242,.484,.484)
    c.setFillColor(HexColor(ink));c.drawPath(path,stroke=0,fill=1)
    for tag,idx,off,ty in [('P',29913,20,34),('Q',33463,29,-23),('Z',82285,-4,27)]:
        d,h=pts[idx];u,v=x(d),y(h)
        line([(u,v),(u+off,v+ty)],red,.78)
        pin(u,v,red,2.7)
        label(u+off,v+ty+(3 if ty>0 else -10),tag,10,red,'Geo','center')
    u,v=x(0),y(0)
    line([(u,v),(u-20,v-32)],grey,.7)
    pin(u,v,ink,2.2)
    label(u-21,v-41,'起点',8,grey,'Hei','center')
    line([(x(d),y(h)) for d,h in pts[504386:]],blue,.66)
    arrow(x(92),y(147),x(92),y(180),blue,1)
    label(x(92)+6,y(178),'标准尾',8.4,blue,'Bold')
    label(2,125,'乙　同一条轨迹的往返',10,ink,'Bold')
    label(428,125,'506 050 步',9,grey,'Hei','right')
    u=lambda i:31+382*i/T
    v=lambda d:24+.095*d
    box(u(0),v(218),u(T)-u(0),v(310)-v(218),cream)
    for d in (0,400,800):
        line([(u(0),v(d)),(u(T),v(d))],faint,.48)
        label(u(0)-5,v(d)-2.7,str(d),8,grey,'Sans','right')
    label(u(0)-9,111,'D',10,grey,'Geo')
    for d in [218,310]:
        line([(u(0),v(d)),(u(T),v(d))],gold,.46)
    # The vertical range in each bin is exact, the line joins successive bins.
    poly=[]
    for j in range(1880):
        a,b=j*T//1880,(j+1)*T//1880
        low,high=min(D[a:b]),max(D[a:b])
        poly.extend([(u(a),v(low)),(u(a),v(high))] if D[a]<D[b] else [(u(a),v(high)),(u(a),v(low))])
    line(poly,blue,.45)
    for tag,t in zip('PQZ',[first[z]for z in g]):
        pin(u(t),v(D[t]),red,2.4)
        x0,y0=u(t),v(D[t])
        if tag=='Z':
            line([(x0,y0),(x0+10,13.5)],red,.65);label(x0+13,10.5,tag,9,red,'Geo')
        else:
            a=-7 if tag=='P' else 8
            line([(x0,y0),(x0+a,105)],red,.62);label(x0+a,107,tag,9,red,'Geo','center')
    for t,tag in [(0,'0'),(200000,'200,000'),(300000,'300,000'),(400000,'400,000'),(T,'506,050')]:
        label(u(t),3,tag,8,grey,'Sans','center')
    label(u(142000),3,'时间',8.6,grey,'Hei','center')
    c.save()


if __name__=="__main__":
    profile()
    split()
    join()
    residue()
