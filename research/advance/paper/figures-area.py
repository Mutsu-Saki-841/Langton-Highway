"""Packing tile and the recorded t=2 square sweep. Regeneration needs ReportLab."""
import sys
import figures as g
from figures import (HERE,CN,lang,start,line,box,node,text,labeled,mark,
                     INK,MUTED,TEAL,RUST,BLUE,GREY,GHOST,PALE,WHITE,HexColor)
sys.path.insert(0,str(HERE.parent/'area'))
import construct as a
from collections import defaultdict


def diagram():
    start('square-area',506,246)
    text(0,231,lang('A   Four longitudinal slices','A   四个连续的纵向截面'),10.3,INK,True)
    text(291,231,lang('B   A complete sweep, t = 2','B   一次完整扫过，t = 2'),10.3,INK,True)
    line(277,3,277,239,GREY,.65)
    by=defaultdict(list)
    for i,((d,f),bit) in enumerate(a.track(a.W)):
        by[d,f%4].append((i-104*(f//4),bit))
    assert len(by)==22 and all(sorted(seq)[0][1]==0 for seq in by.values())
    x=lambda d: 32+(d+7)*16.4
    y=lambda f: 76+32*f
    box(x(-7)-8,y(0)-15,x(3)-x(-7)+16,y(3)-y(0)+30,PALE)
    box(x(4)-8,y(0)-15,16,y(3)-y(0)+30,GHOST)
    text(0,196,'f',8.2,MUTED,True)
    text(241,196,lang('reads','读数'),8.3,MUTED,True,'center')
    for d in range(-7,5):
        text(x(d),48,d,7.8,MUTED,False,'center')
    text(221,48,'d',8.1,MUTED,True)
    for f in range(4):
        text(2,y(f)-3,str(f),8.8,MUTED)
        total=0
        for d in range(-7,5):
            if (d-f)%2: continue
            cnt=len(by.get((d,f),[]))
            total+=cnt
            mark(x(d),y(f),7.1,TEAL if cnt else GREY)
            if not cnt%2:mark(x(d),y(f),6.1,WHITE)
            text(x(d),y(f)-2.5,str(cnt),7.3,WHITE if cnt%2 else INK,True,'center')
        text(242,y(f)-3,str(total),9.1,INK,True,'center')
    text(3,26,lang('Filled sites end black. The numbers count reads.','实心点表示最后留下黑色，点中数字为读取次数。'),8.1,MUTED)
    text(3,7,lang('24 sites   /   104 reads','24 个格点，共读 104 次'),9.7,TEAL,True)
    pairs,sites,z=a.summary(2)
    assert z['mass']==197 and z['E']==32589
    word=''.join(a.W*n+u.word for n,u in pairs)[:z['E']]
    points={a.xy(df) for df,bit in a.track(word)}
    x=lambda w:395+w
    y=lambda w:124+w
    g.c.setFillColor(HexColor(GHOST))
    g.c.rect(x(-96)-.5,y(-96)-.5,193,193,stroke=0,fill=1)
    g.c.setFillColor(HexColor(TEAL))
    p=g.c.beginPath()
    for i,j in sorted(points):p.rect(x(i)-.51,y(j)-.51,1.02,1.02)
    g.c.drawPath(p,fill=1,stroke=0)
    for i,j in sorted(sites):box(x(i)-.78,y(j)-.78,1.56,1.56,RUST)
    node(x(0),y(0),2.3,INK)
    labeled(294,7,lang('read before entry','入轨前读到的格'),TEAL,8.1)
    labeled(404,7,lang('initially black','初始黑格'),RUST,8.1)
    g.c.save()


if __name__=='__main__':
    for g.OUT in (CN,):diagram()
