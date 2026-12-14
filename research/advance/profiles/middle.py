"""Budget degree witnesses through length 13. No finite table is imported."""
from ports import W,need,product,factors,replay,trace
from realize import certify
from tiles import P
from collections import Counter
from pathlib import Path
import sys

D='000011000011011000011011'
C='1111000010010000111101000010'
B='010000111101000010'
I='00001100001'
J=W[:61]
L=C[:3]+W[26:]


def model(params,a,b,c=0,f=0,delete=0):
    need(params and min(params)>=16 and min(b, b if not a else a)>=16)
    need(delete in range(4))
    first=D*a+I if a else ''
    w=first+P.join(W*p for p in params)+J
    w+=(C*b if not (c or f) else C*b+B*c+C*16+(B+C)*f+C*16)
    return (w+L)[delete:]


def table():
    results=[(2,-3,3),(-1,-3,1),(4,0,10),(4,0,4),(9,0,10),(4,-2,5),(-1,-4,5),(4,0,5)]
    for i,(z,w,h,g)in enumerate(zip(('D','I','W','P','J','C','L','B'),
                  (D,I,W,P,J,C,L,B),(0,0,1,1,1,0,0,0),(0,1,1,1,0,0,1,0))):
        (x,y,r),_,_=replay(w,(0,0,h))
        v=[p[0]for p,b in trace(w,(0,0,h))]
        need((x,min(v),max(v))==results[i] and r==g)
        print(z,len(w),h,g,x,min(v),max(v))
    for x in product((B,C),repeat=3):
        w=''.join(x)
        replay(w,(0,0,0))
        need(all(w[j:j+9]in W*2 for j in range(len(w)-8)))
    for u,v,w,h in [(D,I,W,0),(W,P,W,1),(W,J,C,1),(C,L,W,0)]:
        text=u*16+v+w*16
        replay(text,(0,0,h))


def obs(w,r):
    s=w+W
    return sum(s[i:i+r]not in factors(W,r)for i in range(len(w)))


def measurements(w):
    e=len(w)-78
    need(w[e-1]!=W[25] and w[e:]==W[26:])
    p=w+W
    a=None;ls=[]
    for i in range(e):
        if p[i:i+21]in factors(W,21):
            if a is None:a=i
        elif a!=None:
            if i-a+20>200:ls.append(i-a+20)
            a=None
    need(a==None)
    return e,ls,[obs(w,r)for r in range(9,15)]


def test(p,a,b,delete):
    y=model(p,a,b,delete=delete)
    e,g,m=measurements(y);n=len(p)
    need(e==(24*a+11 if a else 0)+104*sum(p)+14*(n-1)+64+28*b-delete)
    need(g==[104*v+(7 if i else 0)+(61 if i==n-1 else 14)
            -(delete if not i and not a else 0)for i,v in enumerate(p)])
    need(m[:4]==[n,2*n,3*n,4*n])
    if a:
        need(m[4]==2*a+5*n+2-int(delete==3))
        need(m[5]==4*a+b+6*n+5-max(0,delete-1))
    else:
        need(m[4:]==[5*n,b+6*n+1])
    return len(certify(y,e,4))


def circles():
    # Histograms of the four inserted periodic words.
    seq=(D,C,B,B+C)
    mat=[]
    for w in seq:
        s=w*5
        z=Counter(next(r-1 for r in range(9,60)if s[i:i+r]not in W*2)
                  for i in range(len(w)))
        need(not z.get(8))
        mat.append([z[i]for i in (9,12,13,26)])
    a=mat
    def det(M):
        if len(M)==1:return M[0][0]
        return sum((-1)**i*m*det([l[:i]+l[i+1:]for l in M[1:]])for i,m in enumerate(M[0]))
    need(det(mat)!=0)
    print('minor',mat,'determinant',det(mat))
    for k in range(4):
        args=[20]*4
        def example():
            w=model([21,22],*args)
            e,g,m=measurements(w)
            need(m[0]==2 and g==[2198,2356])
            need(certify(w,e,4))
            return [obs(w,i+1)-obs(w,i)for i in (9,12,13,26)]
        start=example()
        args[k]+=1
        change=example()
        need([b-a for a,b in zip(start,change)]==mat[k])

if __name__=='__main__':
    table()
    for ns in ([16],[17,18],[22,20,18]):
        for a in (0,16,18):
            for r in range(4):test(ns,a,17,r)
    circles()
    print('PASS')
