"""Extra one-cell delays on the long transverse W runs of fittings.py."""
from pathlib import Path
from collections import Counter
from tempfile import TemporaryDirectory
import argparse
import subprocess
import sys
from fittings import (W,L,Q,R,Turn,layout,costs,post,Etime,radius,switch_word,
                      seed,raw,cartesian,price,need,trace,windows,around)
from fast import full,runs
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reconstruction'))
from sparse import J
from sparsecheck import deck
from law import good,runs45

def positions(h):
    return range((h+1)//2,h-1)

def changed(h,n,t,tag,want=False):
    """tag[j] counts ordinary W copies before the marked copy in YY(j)."""
    state,o=raw(h,n,t)
    a,b=layout(h,n,t)
    words=[L] if want else []
    for i,(x,y)in enumerate(a):
        if want:words.append(W*(abs(y[0]-x[0])//4))
        if i==len(b):break
        z=b[i]
        if z.kind=='YY'and z.j<0 and -z.j-1 in tag:
            j=-z.j-1
            r=tag[j]
            need(j in positions(h)and h<=r<=2*h and min(r,z.copies-1-r)>=8)
            need(z.src[2]==1 and z.copies==11+6*j)
            f,d,_=z.src
            p=(f+4,d-12-4*r)
            need(p not in state)
            state.add(p)
            if want:
                u,mid,v=z.parts()
                words.append(u+W*r+J+W*(z.copies-r-1)+v)
        elif want:words.append(z.word())
    if want:words.append(post(h,n))
    need(len(state)==costs(h,n,t)[0]+len(tag))
    return {cartesian(v,o)for v in state},''.join(words)

def lengths(h,n,tag):
    s=Counter(runs(h,n))
    for j,p in tag.items():
        m=11+6*j
        old=104*m+151
        s[old]-=1
        need(s[old]>=0)
        s[104*p+193]+=1
        s[104*(m-1-p)+58]+=1
    return +s

def exact(h,n,t,tag,r):
    if r<45:return full(h,n,t,r)+len(tag)*windows(W+J+W,r)
    return Etime(h,n)+32*len(tag)-sum(c*max(0,z+1-r)for z,c in lengths(h,n,tag).items())

def pair(h):
    need(h>=12)
    # For lengths l,l+6,l+12, the left and right distances separately
    # have the same two multisets under this three-position change.
    a,b={},{}
    for j in positions(h):a[j]=b[j]=h
    v=(h+1)//2
    a[v+1]=h+12;a[v+2]=h+6
    b[v]=h+6;b[v+2]=h+12
    return a,b

def main(exe,out):
    need(len(J)==136 and around(J)=={(7,-7)})
    need(runs45(W*3+J+W*3)==[(0,312+89),(312+125,624+136)])
    for h in (12,13,23,38):
        u,v=pair(h)
        for n,t in ((0,0),(3,h+2),(22,3*h+2)):
            e=Etime(h,n)+32*len(u)
            m,b,s,g=costs(h,n,t)
            need(lengths(h,n,u)==lengths(h,n,v))
            fields=[]
            for tag in (u,v):
                cells,w=changed(h,n,t,tag,h==12 and n==0)
                need(len(cells)==m+len(tag)and max(max(abs(x),abs(y))for x,y in cells)==radius(h,n))
                need(seed(h,n,t)<cells)
                fields.append(cells)
                if w:
                    need(len(w)==e+2)
                    d=deck(w[:e],104*h)
                    if tag==u:base=d
                    else:need(base==d)
                if exe:
                    out.write_text(''.join('%d %d\n'%x for x in sorted(cells)),encoding='ascii',newline='\n')
                    ans=subprocess.check_output([exe,str(out),str(e),str(b),str(s)],text=True).splitlines()
                    need(ans[-1]=='PASS')
                    need([int(x)for x in ans[2].split()[2:]]==[exact(h,n,t,tag,r)for r in range(1,46)])
                    need(ans[3]=='lengths >=45 '+' '.join(str(k)+'x'+str(q)for k,q in sorted(lengths(h,n,tag).items())))
            need(fields[0]!=fields[1])
            print('pair at',h,n,t,'E M N5',e,m+len(u),b,'deck',104*h if h==12 and n==0 else 'analytic',flush=True)
    print('independent C++',bool(exe))
    print('PASS')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--replay',type=Path)
    a=p.parse_args()
    with TemporaryDirectory()as d:
        main(str(a.replay.resolve())if a.replay else None,Path(d)/'board.txt')

