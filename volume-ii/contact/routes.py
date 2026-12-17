"""Compile rectilinear turns, crossing earlier W strips when necessary.
A step of the design grid represents K full periods of W, up to a bounded
change at each junction. Use --example comb for multiple crossed strips.
The final ray is infinite. All black sites are specified before step zero.
"""
import argparse,contextlib,io
from collections import Counter
from functools import lru_cache
from itertools import product
from fractions import Fraction as F
from junction import (W,D,B,PAD,offset,crossing,plus,times,sub,rot,advance,
                      phase,center,trace,need,norm)
import monotone

uv=((1,0),(0,1),(-1,0),(0,-1))
examples={
    'single':[(5,0),(5,4),(1,4),(1,-2)],
    'comb':[(5,0),(5,4),(1,4),(1,-2),(3,-2),(3,6),(7,6),(7,2),(-2,2),(-2,8)],
}

@lru_cache(None)
def data():
    with contextlib.redirect_stdout(io.StringIO()):
        f,g=monotone.words()
    turns={h:[i for i,(w,a) in g.items() if a==h] for h in [-1,0,1]}
    end={i:trace(w)[0] for i,(w,h) in g.items()}
    H={k:crossing(*k) for k in offset}
    return f,g,turns,end,H

def phase_bounds(show=True):
    f,g,turns,end,H=data()
    for h,keys in sorted(turns.items()):
        co=Counter(phase(end[i][:2]) for i in keys)
        need(max(co.values())<=(3 if h else 6))
        if show:print('turn',h,'phase counts',sorted(co.items()))
    need(phase(end[28][:2])!=(0,0))
    # On the even sublattice a half turn fixes each residue. Thus any
    # three selected turns of the same sign, from alternating axis types,
    # have the following absolute largest atom. Extra fixed shifts translate it.
    for h in (1,-1):
        cells=Counter()
        for p in product(turns[h],repeat=3):
            a=(0,0)
            for j,i in enumerate(p):
                a=plus(a,rot(end[i][:2],j*h))
            cells[phase(a)]+=1
        need(F(max(cells.values()),cells.total())<=F(39,125))
        if show:print('same turn',h,sorted(cells.values()))
    for i in range(2):
        for j in (0,2):need(phase(rot((i,i+j),2))==(i,j))

def skeleton(v):
    p=[(0,0)]+v
    dr=[];length=[];levels=[set(),set()]
    for j,(a,b) in enumerate(zip(p,p[1:])):
        h=j%2
        need(a[1-h]==b[1-h] and b[h]!=a[h] and a[1-h] not in levels[h],'axial or collinear',j)
        levels[h].add(a[1-h])
        dr.append(h if b[h]>a[h] else h+2);length.append(abs(b[h]-a[h]))
    need(dr[0]==0)
    # Extend the last leg well beyond every other endpoint.
    h=(len(v)-1)%2
    length[-1]+=2*max(norm(z) for z in p)+4
    p[-1]=plus(p[-2],times(length[-1],uv[dr[-1]]))
    hits=[[] for _ in dr]
    for j in range(len(v)):
        for i in range(j-3,-1,-2):
            h=j%2
            x=(p[i][h]-p[j][h])*uv[dr[j]][h]
            y=(p[j][1-h]-p[i][1-h])*uv[dr[i]][1-h]
            if 0<=x<=length[j] and 0<=y<=length[i]:
                need(0<x<length[j] and 0<y<length[i],'not transverse')
                hits[j].append((x,i,y))
        hits[j].sort()
        need(len(hits[j])==len(set(t[0] for t in hits[j])))
    return dr,length,hits

def compile_road(vertices,K,show=False,forced=None):
    d,T,X=skeleton(vertices)
    f,g,turns,end,H=data()
    x,y,a=trace(f)[0]
    start=a;p=(x,y)
    road=[];chunks=[f];seeds={};now=len(f);history=[]
    def older(item):
        x,i,y=item
        choices=[(q,h) for lo,hi,q,h in road[i] if lo<=K*y<hi]
        need(len(choices)==1,'old fragment',item)
        return choices[0]
    def put(i):
        nonlocal a,p,now
        u=g[i][0]
        xx,yy,_=trace(u[:i])[0]
        top=plus(p,rot((xx,yy),a))
        need(top not in seeds)
        seeds[top]=now+i
        chunks.append(u);now+=len(u)
        x,y,h=end[i]
        p=plus(p,rot((x,y),a));a=(a+h)%4
    for j in range(len(d)):
        pos=0;parts=[];road.append(parts)
        def period(n):
            nonlocal p,now,pos
            need(n>PAD,'use larger K',j,n)
            parts.append((pos,pos+n,p,a))
            pos+=n;now+=104*n;chunks.append(n*W)
            p=plus(p,rot(times(n,D),a))
        if j:
            h=1 if (d[j]-d[j-1])%4==1 else -1
            choices=turns[h] if not forced else [forced[j-1]]
            for i in choices:
                need(i in turns[h])
                r=plus(p,rot(end[i][:2],a))
                if not X[j] or center(r,(a+h)%4,*older(X[j][0]))[2][1:]!=(1,3):
                    put(i);break
            else:raise ValueError('first junction not cleared')
        need((a-start)%4==d[j])
        for l,item in enumerate(X[j]):
            q,h=older(item)
            n,m,key=center(p,a,q,h)
            if key[1:]==(1,3):
                need(l>0)
                period(n//2)
                put(28)
                n,m,key=center(p,a,q,h)
            need(key[1:]!=(1,3) and abs(pos+n-item[0]*K)<K//4,'alignment',key,n)
            x0,i0,y0=item
            lo,hi,_,_=next(z for z in road[i0] if z[0]<=K*y0<z[1])
            need(PAD<m<hi-lo-PAD and abs(lo+m-y0*K)<K//4,'wake margin',lo,m,hi)
            period(n-B)
            anchor=plus(p,rot(times(B,D),a))
            word,out,delta=H[key];need(delta==0)
            p=plus(anchor,rot(out,a))
            history.append((j,item[1],key,anchor))
            chunks.append(word);now+=len(word);pos+=B
        period(T[j]*K-pos)
    need(len(seeds)<=len(d)-1+sum(max(0,len(z)-1) for z in X))
    if show:
        print('blacks',len(seeds),'crossings',len(history),'at design scale',K)
        for e in history:print('leg, old, class, anchor',e)
        print('sites in contact order',list(seeds))
    return chunks,seeds,history,p,a

def replay(road,show=True):
    chunks,seeds,history,end,h=road
    board=set(seeds);left=set(seeds);p=(0,0);a=n=0
    def height(z):
        x,y=rot(z,-h);return y-x
    highest=max([height(z) for z in seeds]+[0])
    # A finite Cartesian replay from the origin, without any write except
    # flipping the current site. Keep the last three full periods separate.
    need(len(chunks[-1])>312)
    for j,word in enumerate(chunks):
        for i,c in enumerate(word):
            if p in left:
                need(seeds[p]==n,'early contact',p,n);left.remove(p)
            if j<len(chunks)-1 or i<len(word)-312:highest=max(highest,height(p))
            bit=int(p in board)
            need(bit==int(c),'mismatch',n,p)
            board.symmetric_difference_update((p,))
            p,a=advance(p,a,bit);n+=1
    need(not left and a==h and p==end)
    need(highest<height(p)-4,'need more final periods')
    if show:print('steps checked',n,'end',p,'heading',h,'earlier height',highest,'last cycle begins',height(p)-4)
    return n
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--example',choices=examples,default='single')
    ap.add_argument('--scale',type=int,default=900)
    args=ap.parse_args()
    phase_bounds()
    replay(compile_road(examples[args.example],args.scale,True))
    print('OK')
