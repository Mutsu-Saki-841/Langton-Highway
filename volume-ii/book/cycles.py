"""Two readings of 104 steps, and the two affine examples in part II."""
import plates as a
from plates import label,box,dot,line,ink,sea,mist,red,slate,faint,ochre,deep
from diagrams import arrow,cream,blue,lightgold
from cover_check import run,need


def path(word,h):
    x=y=0
    pts=[(0,0)]
    for bit in word:
        h=(h+1+2*bit)%4
        u,v=((0,1),(1,0),(0,-1),(-1,0))[h]
        x+=u;y+=v
        pts.append((x,y))
    return pts,h


def short():
    U="11110111100001001111001010110010011000011001011110000101111010111100001010101101101000010101100100001010"
    p,w,_=run(set(),10081)
    W=w[9977:]
    p2,w2,_=run({(-8,-6),(-235,-216),(-260,-233)},197579+104)
    need(w2[-104:]==bytes(map(int,U)))
    need(p2[-105:][0]==(-144,-131)and p2[-1]==(-134,-121))
    h=[(0,1),(1,0),(0,-1),(-1,0)].index((p[9977][0]-p[9976][0],p[9977][1]-p[9976][1]))
    v,h1=path(W,h)
    need(h==h1 and v[-1]==(-2,-2))
    a.chart('two-periods',430,177)
    for k,(txt,d,pos,col,ds) in enumerate([(W,h,v,sea,2),(w2[-104:],1,path(w2[-104:],1)[0],red,10)]):
        left=k*220;w=208
        box(left,0,w,177,'#F2F6F5' if k==0 else '#FAF4EA')
        label(left+8,160,('标准词' if not k else '暂态词'),10,col,'Bold')
        label(left+w-7,160,('(-2, -2)' if not k else '(10, 10)'),10,col,'N','right')
        scale=6.3
        X,Y=zip(*pos)
        A=left+104-scale*(min(X)+max(X))/2;B=95-scale*(min(Y)+max(Y))/2
        u=lambda x:A+x*scale
        t=lambda y:B+y*scale
        for x in range(min(X)-1,max(X)+2):
            for y in range(min(Y)-1,max(Y)+2):dot(u(x),t(y),.51,'#C9CCC7')
        line([(u(x),t(y))for x,y in pos],col,1.58)
        x,y=pos[-1]
        dot(u(0),t(0),2.48,'#FFFFFF',ink,1.05)
        dot(u(x),t(y),2.48,ink)
        for i,b in enumerate(txt):
            box(left+8+(i%52)*3.7,19-(i//52)*7.3,3.18,6,ink if b else '#CFD8D7')
        label(left+8,2,'104',7.3,slate,'N')
        label(left+25,2,'步',7.0,slate,'Hei')
    a.c.save()


def lengths():
    a.chart("lengths",430,148)
    scale=310/33580
    for i,(label1,e,gold,r,q) in enumerate((('A',32660,3,13844,11640),('G',33580,4,16780,7232))):
        y=102-57*i
        label(1,y+8,label1,14,ink,'Geo')
        label(1,y-5,'五环' if i==0 else '六环',8.4,slate,'Hei')
        x=43
        for k in range(gold):
            box(x,y,2392*scale-.63,20,mist)
            label(x+1196*scale,y+7,'104',7.2,sea,'N','center')
            x+=2392*scale
        mark=x
        for n,c in [(r,sea),(q,'#225264')]:
            box(x,y,n*scale-.63,20,c)
            label(x+n*scale/2,y+6.8,format(n,','),9.2,'#FFFFFF','N','center')
            x+=n*scale
        label(427,y+6,format(e,','),10,ink,'N','right')
        label(mark-3,y-11,format(2392*gold,','),8.7,sea,'N','right')
        label(mark+4,y-11,format(r+q,','),8.7,red,'N','left')
        line([(mark,y-13),(mark,y+22)],ochre,.65)
    label(1,136,'每次把两颗黑格移远 46 格',10,ink,'Bold')
    label(427,136,'多走的步数',8.6,slate,'Hei','right')
    box(44,6,9,9,mist)
    label(58,6,'标准环，每环 2,392 步',8.7,slate,'Hei')
    box(193,6,9,9,sea)
    box(202,6,9,9,'#225264')
    label(217,6,'两个非标准环，段长按步数成比例',8.7,slate,'Hei')
    a.c.save()


if __name__=='__main__':
    short()
    lengths()
