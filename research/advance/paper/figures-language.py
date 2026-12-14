"""Vector paths for the finite-language paper and the Chinese thesis."""
import sys, math
import figures as g
from figures import (INK,TEAL,RUST,BLUE,GOLD,MUTED,GREY,GHOST,PALE,PINK,WHITE,
    HERE,CN,lang,start,text,mark,box,line,path,node,labeled,pdfmetrics)
sys.path.insert(0,str(HERE.parent/'language'))
from spiral import spiral,run,query,walk,X,Y,first_conflict

def fit(p,l,b,r,t):
    x=list(i for i,j in p);y=list(j for i,j in p)
    sc=min((r-l)/(max(x)-min(x)),(t-b)/(max(y)-min(y)))
    cx=(l+r-sc*(min(x)+max(x)))/2
    cy=(b+t-sc*(min(y)+max(y)))/2
    return lambda x,y:(cx+sc*x,cy+sc*y)
def arrow(x,y,u,v,col=INK,w=1):
    line(x,y,u,v,col,w)
    h=math.atan2(v-y,u-x)
    for a in [h+.46,h-.46]:
        line(u,v,u-4*math.cos(a),v-4*math.sin(a),col,w)

def coils():
    start('spiral',506,202)
    vals=[(1,1,1),(2,1,1),(2,2,1)]
    for j,args in enumerate(vals):
        l=172*j
        text(l,187,['A   '+lang('All three indices equal','三个下标相等'),'B   '+lang('The fourth leg returns','第四段撞上首段'),'C   '+lang('The sixth leg returns','第六段撞上首段')][j],9.35,INK,True)
        s=spiral(*args)
        p=[(x,y)for _,x,y,c in run(s)]
        v=first_conflict(s)
        if v:p=p[:v[1]+1]
        f=fit(p,l+4,25,l+158,172)
        a=16*args[0];b=16*args[1]+8
        h1=28*a
        h2=28*(a+12+b)+89*3
        rr=[0,h1,(h2 if j==1 else 28*(a+12+b+24+16*args[2]+16)+89*5),len(p)-1]
        for h,k,clr in zip(rr,rr[1:],[BLUE,TEAL,RUST if j else TEAL]):
            path([f(x,y)for x,y in p[h:k+1]],clr,.86)
        node(*f(0,0),2.2,INK)
        if v:
            x,y=f(v[2],v[3]);node(x,y,3.15,RUST)
            text(x+6,y+9,'1 / 1' if j==1 else '0 / 0',8.5,RUST,True)
        else:node(*f(*p[-1]),2.2,TEAL)
        text(l+81,4,'(i, j, k) = '+str(args),8.8,MUTED,False,'center')
        if j<2:line(l+166,4,l+166,184,GREY)
    g.c.save()

def reader():
    start('readback',506,216)
    cells=[X,Y,X,X,Y]
    first=''.join(v+X*3 for v in cells)+X
    r=4
    tail=query(4*len(cells)+1,r)
    u=first+tail
    p=[(x,y) for _,x,y,c in run(u)]
    f=fit(p,4,11,174,186)
    text(0,202,lang('A   One route to the chosen letter','A   读取指定字母的路线'),9.45,INK,True)
    size=len(first)
    path([f(x,y)for x,y in p[size:]],TEAL,1)
    path([f(x,y)for x,y in p[:size+1]],BLUE,1.6)
    node(*f(0,0),2.1,INK)
    for i,v in enumerate(cells):
        x,y=f(4*i-1,28*i)
        fill=RUST if i==1 else BLUE
        node(x,y,2.9 if i==1 else 2,fill)
        text(x+8,y-2,'Y' if v==Y else 'X',8,fill,True)
    x,y=f(r-1,7*r)
    text(4,1.5,lang('The query approaches from the left.','查询路径从左侧进入。'),7.6,MUTED)
    line(182,5,182,194,GREY)
    text(198,202,lang('B   Last step at the same relative site','B   同一相对位置的最后一步'),9.45,INK,True)
    for i,v in enumerate([X,Y]):
        l=198+157*i
        text(l,178,'X = PQ' if i==0 else 'Y = QP',9,TEAL if not i else RUST,True)
        f=lambda x,y:(l+66+15*x,51+15*y)
        for x in range(-4,5):line(*f(x,-1),*f(x,7),GHOST,.6)
        for y in range(-1,8):line(*f(-4,y),*f(4,y),GHOST,.6)
        path([f(x,y) for _,x,y,_ in run(v)],BLUE,2.05)
        path([f(x-5,y) for _,x,y,_ in run('0010111100001001000011110100'+'0',3) if x-5>=-4],TEAL,1.05)
        a,b=f(-1,0);node(a,b,3.4,TEAL if not i else RUST)
        text(l,16,lang('First read, 0 allowed','首次访问，可读 0') if not i else lang('Previous 0, needs 1','前次读 0，此次应读 1'),8.2,TEAL if not i else RUST,True)
    g.c.save()

def folded():
    start('fold',506,146)
    for j in range(2):
        l=258*j
        text(l,132,lang('A   One fold','A   一次折返') if j==0 else lang('B   Two folds','B   两次折返'),9.6,INK,True)
        y=102
        if j==0:
            ls=[(23,199),(199,83)]
            heads=['p','q']
            ticks=[(23,'0'),(83,'p − q'),(199,'p')]
        else:
            ls=[(108,222),(222,17),(17,66)]
            heads=['p','q','r']
            ticks=[(17,'p − q'),(66,'p − q + r'),(108,'0'),(222,'p')]
        for t,cap in ticks:
            line(l+t,25,l+t,110,GREY,.85)
            text(l+t,10,cap,8,MUTED,False,'center')
        for i,(x,z) in enumerate(ls):
            clr=(BLUE,RUST,TEAL)[i]
            if i:
                line(l+x,y+29,l+x,y,INK,1.2)
                text(l+x+(8 if i==1 else -8),y+11,'B',8.3,INK,True,'center')
            arrow(l+x,y,l+z,y,clr,1.7)
            text(l+(x+z)/2,y+4,'A × '+heads[i],8.3,clr,True,'center')
            y-=29
        if not j:line(248,3,248,130,GREY)
    g.c.save()

if __name__=='__main__':
    for g.OUT in (HERE,CN):
        if g.OUT==CN and 'CN' not in pdfmetrics.getRegisteredFontNames():continue
        for draw in [coils,reader,folded]:draw()
