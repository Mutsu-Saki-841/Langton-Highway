"""Local and direct verifications for sparse.py, including the million-step pair."""
from collections import Counter
from math import factorial,prod
from pathlib import Path
from random import Random
import argparse
from sparse import W,J,C,need,Spiral,step,simulate,good,uv,offsets,matches,bad,hull,frame,add,xy,lengths,arms,sample


def checklocal():
    need(len(W)==104 and len(good(20))==104)
    for w,end,ext,dum,g in (
        (W,(4,0,0),None,(0,10,-3,7),13),
        (C,(11,5,3),(14,88),(0,17,-5,11),31),
        (J,(4,0,0),(89,11),(0,10,-3,11),1)):
        p,_,_=simulate(w)
        u=tuple(map(uv,p[:-1]))
        need(uv(p[-1])+(p[-1][2],)==end)
        need(tuple(x(z)for z in zip(*u)for x in (min,max))==dum)
        need(len(offsets(w))==g)
        word=W*8+w+W*8
        _,pts,_=simulate(word)
        need(len(pts)==(13 if w==W else 13+g))
        if ext:
            left,right=ext
            need(matches(word)==list(range(832+left-44))+list(range(832+len(w)-right,len(word)-44)))
        need(bad(w,6)==0)
    need(offsets(J)==((7,7),))
    print('local words, poses, supports, matching intervals PASS')


def deck(s,k):
    need(len(s)>=k)
    count=Counter()
    a=0
    mask=(1<<k)-1
    for i,b in enumerate(s):
        a=((a<<1)&mask)|(b=='1')
        if i>=k-1:count[a]+=1
    # All shorter internal counts follow by extension and the suffix.
    return count,s[len(s)-k+1:]


def run(z):
    field=z.sites()
    a=set(field)
    p=(0,0,0)
    data=bytearray()
    tape=z.trace()
    need(len(tape)==z.e+88)
    need(tape[z.e:]==W[-88:] and tape[z.e-1]!=W[15])
    for t,letter in enumerate(tape):
        x=p[:2];b=x in a
        need(b==(letter=='1'),(t,p,letter))
        if b:a.remove(x)
        else:a.add(x)
        field.discard(x)
        p=step(p,b)
    start=set(a);w=p
    visits=[]
    for j,b in enumerate(W):
        x=p[:2]
        need((x in a)==(b=='1'))
        a.symmetric_difference_update({x});field.discard(x)
        visits.append(x)
        p=step(p,b)
    need(not field)
    dx,dy=p[0]-w[0],p[1]-w[1]
    need(abs(dx)==abs(dy)==2 and p[2]==w[2])
    # Compare both finite backgrounds on every forward translate.
    # The projected coordinate strictly increases on a translation.
    top=max(x*dx+y*dy for x,y in a|start)
    for x,y in visits:
        while x*dx+y*dy<=top:
            need(((x,y)in start)==((x+dx,y+dy)in a))
            x+=dx;y+=dy
    # Every finite match of length >=45 is recovered by one linear pass.
    factors={(W*2)[j:j+45]for j in range(104)}
    acc=0;values=[];i=0
    for i in range(z.e):
        if tape[i:i+45]in factors:acc+=1
        elif acc:values.append(acc+44);acc=0
    need(not acc and values==list(z.segments()))
    need(z.count(45)==z.e-sum(s-44 for s in values))
    need(z.count(6)==0 and all(tape[i:i+6]in good(6) for i in range(z.e)))
    return tape


def million(how=0):
    v,t=lengths(10**6,1000,24)
    q=(0,)*14+(10,22,23,24,25,26,27,28,29,29)
    need(sum(q)==t==243)
    marks=[]
    h=Random(how)
    for n,x in zip(v,q):
        if not x:
            marks.append(())
            continue
        gaps=list(range(10,9+x))
        if how==1:gaps.reverse()
        elif how:h.shuffle(gaps)
        sites=[20]
        for d in gaps:sites.append(sites[-1]+1+d)
        need(n-1-sites[-1]>=20)
        marks.append(tuple(sites))
    return Spiral(v,tuple(marks)),prod(factorial(x-1)for x in q if x)


def stable(z):
    a=Spiral(z.lengths,((),)*len(z.lengths)).sites()
    init=hull(a)
    o=(0,0)
    for i,n in enumerate(z.lengths):
        a.update(xy(*add(o,frame(i,(4*j+7,7)))) for j in range(20,n-20))
        o=add(o,frame(i,(4*n+11,5)))
    need(hull(a)==init)
    return init


def tuple_test():
    # Four gaps. Changing the order preserves adjacent-pair counts.
    for a,b in [((11,13,11,15,11),(11,15,11,13,11))]:
        def w(x):
            return W*50+J+''.join(W*d+J for d in x)+W*50
        need(Counter(zip(a,a[1:]))==Counter(zip(b,b[1:])))
        need(w(a)!=w(b)and deck(w(a),3300)==deck(w(b),3300))
        need(deck(w(a),5000)!=deck(w(b),5000))
    print('two-gap frequencies and 3300-letter deck PASS')


def main(save=None):
    checklocal()
    tuple_test()
    for j in (3,10,19):
        lens=tuple(35+32*i+(i>3) for i in range(j))
        z=Spiral(lens,tuple((9,n-12)for n in lens))
        words=run(z)
        for r in (5,6,10,14,20,44,45):
            need(sum(words[i:i+r]not in good(r)for i in range(z.e))==z.count(r))
    print('direct small boards PASS')
    need(24 in arms(10**6,1000))
    a,size=million()
    need(a.e==10**6 and a.m==1000)
    fixed=stable(a)
    radius=max(max(abs(x),abs(y))for x,y in fixed)
    need(radius==1545)
    print('E M phase R',a.e,a.m,16,radius)
    print('arm lengths in slots',*a.lengths)
    print('counts N5..10',*[a.count(r)for r in range(5,11)])
    print('convex hull',*fixed)
    print('number at least',size,flush=True)
    z0=None
    for idx in (0,1,453):
        v,_=million(idx)
        need(hull(v.sites())==fixed and sorted(v.segments())==sorted(a.segments()))
        data=run(v)
        z=deck(data[:v.e],2048)
        if idx:
            need(a.sites()!=v.sites()and z0==z)
        else:z0=z
        if save: v.save(save/('million-'+str(idx)+'.txt'))
        print('order',idx,'distinct 2048-factors',len(z[0]),'complete pass',flush=True)
    print('PASS')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    if a.save:a.save.mkdir(exist_ok=True)
    main(a.save)

