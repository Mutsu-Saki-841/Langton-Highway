"""Bilingual vector examples for the black-population results."""
import sys, math
import figures as g
from figures import (INK,TEAL,RUST,BLUE,GOLD,MUTED,GREY,GHOST,PALE,PINK,WHITE,
    HERE,CN,lang,start,text,mark,box,line,path,node,labeled)
sys.path.insert(0,str(HERE.parent/'balance'))
from middle import P,U,T,J,I,V,N
from verify import C,W,physical
from turns import X,Y

def route(v,rot=True):
    x=y=0
    h,k=0,1
    q={};bad=None;pts=[]
    for i,a in enumerate(v):
        if (x,y) in q and q[x,y][0]==a and bad is None:
            bad=(q[x,y][1],i)
        q[x,y]=(a,i)
        pts.append((x-y,x+y) if rot else (x,y))
        h,k=(k,-h) if a=='0' else (-k,h)
        x+=h;y+=k
    pts.append((x-y,x+y) if rot else (x,y))
    return pts,bad

def fit(pts,l,b,r,t):
    xs,ys=zip(*pts)
    sc=min((r-l)/(max(xs)-min(xs)),(t-b)/(max(ys)-min(ys)))
    cx=(l+r-sc*(min(xs)+max(xs)))/2
    cy=(b+t-sc*(min(ys)+max(ys)))/2
    return [(cx+sc*x,cy+sc*y)for x,y in pts]

def coil():
    start('corners',506,188)
    series=[[(W*(10+10*j),C)for j in range(7)],
            [(U*(10+10*j),T)for j in range(7)],
            [(J,I*(20+20*j))for j in range(7)]]
    for j,row in enumerate(series):
        l=172*j
        text(l,176,['A   k = 9, 10, 11, 12','B   k = 14','C   k = 15'][j],9.7,INK,True)
        word=''.join(a+b for a,b in row)
        ps,bad=route(word,j<2)
        assert bad is None
        p=fit(ps,l+6,24,l+155,162)
        x=0
        for a,b in row:
            for u,col in zip([a,b],[TEAL,RUST]if j<2 else [RUST,TEAL]):
                n=x+len(u)
                path(p[x:n+1],col,.68 if col==TEAL else 1.1)
                x=n
        node(*p[0],2.15,INK)
        node(*p[-1],2.15,RUST)
        text(l+80,5,['D = 227 m','D = 653 m',lang('D = 16 N(15) + m + 224','D = 16 N(15) + m + 224')][j],8.55,MUTED,False,'center')
        if j<2:line(l+166,21,l+166,165,GREY)
    g.c.save()

def half():
    start('turns',506,238)
    demos=[([U*9,P,U*9],lang('A    A single reversal','A    一次掉头')),
           ([P,U*10,P,U*10,P],lang('B    Two distant visits conflict','B    相隔很远的两次访问发生冲突')),
           ([X,U*3,Y],lang('C    A sharp physical record','C    取等的真实记录'))]
    for i,(row,title)in enumerate(demos):
        l=172*i
        text(l,224,title,9.05,INK,True)
        w=''.join(row)
        pts,bad=route(w)
        assert (bad is None)==(i!=1)
        if bad:pts=pts[:bad[1]+1]
        p=fit(pts,l+4,50,l+155,209)
        n=0
        for s in row:
            q=n+len(s)
            if n>=len(p)-1:break
            col=TEAL if s.startswith(U) else BLUE
            if bad and n+len(s)>=len(p)-1:col=RUST
            path(p[n:q+1],col,.71 if col==TEAL else .91)
            n=q
        if not bad:
            node(*p[0],2.35,INK);node(*p[-1],2.35,TEAL)
        else:
            node(*p[bad[0]],3.5,RUST)
            assert p[bad[0]]==p[-1]
        desc=[lang('Two disjoint straight runs','两条直段不相交'),
            lang('The same site reads 0 twice','同一位置连续两次读到 0'),
            lang('809 steps on one board','同一棋盘上的 809 步')][i]
        text(l+80,28,desc,8.2,MUTED,False,'center')
        text(l+80,12,['D = 1322      N(15) = 82',
            't = '+str(bad[0])+' ,  '+str(bad[1]) if bad else '',
            'D = 2921      N(15) = 160'][i],8.1,INK,True,'center')
        if i<2:line(l+166,42,l+166,208,GREY)
    g.c.save()

def law():
    start('penalties',506,174)
    for i,k in enumerate([13,14,15]):
        l=172*i
        text(l,162,'k = '+str(k),10.1,INK,True)
        pts=V[k]
        a0=[121/6,653/37,661/41][i];a1=[80,32,17.7][i]
        b0=pts[0][1];b1=round(max(y-a0*x for x,y in pts))+3
        x=lambda a:l+32+(a-a0)/(a1-a0)*122
        y=lambda b:35+(b-b0)/(b1-b0)*107
        for b in [b0,(b0+b1)//2,b1]:
            line(x(a0),y(b),x(a1),y(b),GREY,.56)
            text(x(a0)-5,y(b)-3,str(int(b)),7.8,MUTED,False,'right')
        bends=sorted([a0]+[(q-t)/(p-s) for (s,t),(p,q)in zip(pts,pts[1:])]+[a1])
        law=lambda a:max(t-s*a for s,t in pts)
        path([(x(a),y(law(a)))for a in bends],TEAL,1.75)
        for aa in bends[:-1]:
            node(x(aa),y(law(aa)),2.05,RUST)
        for aa in (bends if i<2 else [a0,(50/3),122/7]):
            tx={121/6:'121/6',653/37:'653/37',661/41:'661/41',108/5:'108/5',142/7:'142/7',152/7:'152/7',122/7:'122/7',50/3:'50/3'}
            if i==0 and aa==108/5:continue
            if i==1 and aa==142/7:continue
            if aa==a1:continue
            line(x(aa),y(b0),x(aa),y(b0)-3.3,INK,.55)
            text(x(aa)+(-3 if i==0 and aa==a0 else (3 if i==0 and aa==29 else 0)),y(b0)-13,tx.get(aa,format(aa,'.4g')),7.3,INK,False,'center')
        text(l+92,3,lang('penalty a','斜率 a'),8,MUTED,False,'center')
        if i<2:line(l+166,10,l+166,143,GREY)
    g.c.save()

if __name__=='__main__':
    for g.OUT in [HERE,CN]:
        coil();half();law()
