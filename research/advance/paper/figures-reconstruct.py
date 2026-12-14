"""Bilingual vector diagrams for entropy and reconstruction."""
import sys
import figures as g
from figures import (INK,TEAL,RUST,BLUE,GOLD,MUTED,GREY,GHOST,PALE,PINK,WHITE,
    HERE,CN,lang,start,text,mark,box,line,path,node,labeled,pdfmetrics)
sys.path.insert(0,str(HERE.parent/'reconstruction'))
import bridges as r
import pack as s
import decks as a


def unfold():
    word='0011110110111100001011000011011110000101001001100100111100111100101101100111100110000110010000100001111'
    enc,info=r.pack(word)
    assert r.unpack(enc,info)==word
    v=[r.F(p)for p in r.path(word)[:-1]]
    u=[r.F(p)for p in r.path(enc)]
    j=v.index(min(v))
    starts=[0]
    for ds,_,_ in info:
        for d in ds:starts.append(u.index(u[starts[-1]]+d+1,starts[-1]+1))
    start('unfold',506,221)
    text(0,208,lang('A   A physical word of length 103','A   一条长度为 103 的可行读数'),9.5,INK,True)
    x=lambda i:24+475*i/(len(v)-1)
    y=lambda k:115+(k+7)*5.15
    for h in (-7,0,5):
        text(16,y(h)-2.5,h,7.7,MUTED,False,'right')
        line(24,y(h),499,y(h),GREY,.55)
    line(x(j),115,x(j),189,GOLD,.9)
    for i,z,c in ((0,j,RUST),(j,len(v)-1,TEAL)):
        path([(x(l),y(v[l]))for l in range(i,z+1)],c,1.44)
    node(x(j),y(v[j]),3.0,INK)
    text(x(j),194,lang('split at the minimum','最低点处切分'),8.1,INK,True,'center')
    text(498,194,lang('height F against read index','纵轴为高度 F，横轴为时间'),7.7,MUTED,False,'right')
    text(0,92,lang('B   Five pieces, one bridge of length 107','B   五段拼成一条长度为 107 的桥'),9.5,INK,True)
    x=lambda i:24+475*i/(len(u)-1)
    y=lambda k:11+2.02*k
    for h in (0,16,33):
        text(16,y(h)-2.5,h,7.7,MUTED,False,'right')
        line(24,y(h),499,y(h),GREY,.55)
    for i,(k,l) in enumerate(zip(starts,starts[1:])):
        c=(RUST,GOLD,TEAL,BLUE,TEAL)[i]
        path([(x(j),y(u[j]))for j in range(k,l+1)],c,1.5)
        line(x(l-1),y(u[l]-1),x(l),y(u[l]),INK,1.8)
        line(x(l),y(u[l])-6.7,x(l),y(u[l])+5.4,INK,.77)
        node(x(l),y(u[l]),2.0,INK)
    text(24,66,lang('Spans    9, 2   /   12, 3, 2','各段跨度    9，2    /    12，3，2'),8.0,INK)
    text(24,54,lang('Final height    28 + 5 = 33','终点高度    28 + 5 = 33'),8.0,INK)
    g.c.save()


def pack():
    start('serpentine',506,186)
    m=11;n=5*22*7+4*60+9
    s0=56;q=7
    (f,d,v,c),alphabet=s.choose(m)
    from random import Random
    rng=Random(100)
    w='';pairs=[];tags=[]
    for i in range(5):
        for j in range(q):
            pair=rng.choice(alphabet)+r.flip(rng.choice(alphabet))
            pairs.append(pair)
            tags.append((len(w),len(w)+2*m,'pair'))
            w+=pair
        if i<4:
            u=s.connector(s0,i%2==0)
            tags.append((len(w),len(w)+len(u),'turn'))
            w+=u
    w+='010101010'
    r.certify(w,102)
    pts=r.path(w)
    text(1,172,lang('A   Five disjoint lanes','A   五条互不相交的行进带'),9.5,INK,True)
    text(309,172,lang('B   One bridge pair','B   一对桥的局部放大'),9.5,INK,True)
    line(292,8,292,179)
    x=lambda a:21+1.115*a
    y=lambda b:25+1.17*b
    for j in range(5):
        box(x(j*s0)-9.6,y(0),19.2,y(98)-y(0),GHOST)
        text(x(j*s0),9,j,7.6,MUTED,False,'center')
    for l,h,kind in tags:
        path([(x(r.D(p)),y(r.F(p)))for p in pts[l:h+1]],TEAL if kind=='pair' else RUST,1.05 if kind=='pair'else .96)
    path([(x(r.D(p)),y(r.F(p)))for p in pts[-10:]],INK,1.7)
    node(x(0),y(0),2.6,INK)
    node(x(r.D(pts[-1])),y(r.F(pts[-1])),2.6,INK)
    pair=pairs[0]
    w0=r.path(pair)
    x=lambda a:360+10.6*a
    y=lambda b:29+8.5*b
    for a1 in range(-3,10):
        for a2 in range(15):
            if (a1-a2)%2==0:mark(x(a1),y(a2),.79,GREY)
    line(x(0),y(0),x(0),y(14),GOLD,.75)
    for l,h,col in [(0,m,TEAL),(m,2*m,BLUE)]:
        path([(x(r.D(p)),y(r.F(p)))for p in w0[l:h+1]],col,1.83)
    for idx in (0,m,2*m):
        p=w0[idx]
        node(x(r.D(p)),y(r.F(p)),2.5,INK)
    text(352,y(0)-2,'0',7.8,MUTED,False,'right')
    text(352,y(14)-2,'14',7.8,MUTED,False,'right')
    text(x(d)+9,y(7)-3,'D = '+str(d),8.0,INK)
    text(310,7,lang('Lateral offsets cancel in each pair.','每对桥的横向位移恰好抵消。'),8.0,MUTED)
    g.c.save()


def stairs():
    start('stairs',506,217)
    for j,c in enumerate((TEAL,RUST)):
        w,b,I=a.stairs(48,j)
        u=w+(r.W+r.W)[b:b+63]
        v=r.path(u)
        z=7.03
        x=lambda i:11+256*j+z*i
        y=lambda i:104+z*i
        text(4+256*j,203,'a = '+str(23+2*j)+'      M = 37      R = 31',9.15,c,True)
        for i in range(0,32,4):line(x(i),y(-6),x(i),y(12),GHOST,.8)
        for r0 in range(-4,13,4):line(x(-1),y(r0),x(32),y(r0),GHOST,.8)
        for l,h,col,width in ((48,len(v)-1,GREY,.86),(0,48,c,1.3)):
            path([(x(i),y(k)) for i,k,u in v[l:h+1]],col,width)
        for i,k in I:box(x(i)-1.48,y(k)-1.48,2.96,2.96,INK)
        node(x(0),y(0),2.35,c)
        node(x(v[48][0]),y(v[48][1]),2.35,c)
        for i,b0 in enumerate(w):
            a0=9+256*j+4.68*i
            if i in (23,24):box(a0-1.9,36,4.5,10,c)
            text(a0+.32,39,b0,6.45,WHITE if i in (23,24) else INK,False,'center')
    line(250,32,250,213)
    box(7,9,5.7,5.7,INK)
    text(18,9,lang('initial black sites','初始黑格'),8.1,MUTED)
    labeled(152,9,lang('before entry','入轨前'),TEAL)
    labeled(270,9,lang('standard tail','标准尾部'),GREY)
    text(498,9,lang('phase 102','相位 102'),8.1,INK,True,'right')
    g.c.save()


if __name__=='__main__':
    for g.OUT in (HERE,CN):
        if g.OUT==CN and 'CN'not in pdfmetrics.getRegisteredFontNames():continue
        for fn in (unfold,pack,stairs):fn()
