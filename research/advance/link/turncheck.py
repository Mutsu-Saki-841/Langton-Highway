"""Local certificates and whole Cartesian replays for fittings and fast."""
import argparse,sys,subprocess,tempfile
from itertools import product
from pathlib import Path
from collections import Counter
from construction import W,route,move,cartesian,need
import fittings as p
from fittings import A,Z,P,Q,R,L,X,around,fresh,windows
import fast
from law import good,runs45

def primitive():
    need(len(good(20))==104)
    for w,d,hits in [
        (A, (4,-16,3), (13,3,8,25,89,104,-2,10,-19,3)),
        (Z, (0,8,3),   (14,0,2,22,15,88,-6,4,-3,15)),
        (P, (9,-9,0),  (9,0,1,7,75,104,0,12,-15,3)),
        (Q, (11,-5,0), (9,0,1,16,47,104,0,14,-11,3)),
        (R, (11,-5,0), (8,1,4,22,47,104,0,14,-11,3))]:
        u=W*4+w+W*4
        need(move((0,0,1),w)==d)
        need(len(fresh((-16,0,1),u))==13+hits[0])
        pts=list(route((0,0,1),w))
        a,b,c,e=hits[-4:]
        need(all(a<=f<=b and c<=s<=e for f,s,k,i in pts))
        need(len(around(w))==hits[0] and
             tuple(windows(u,r)for r in(5,6,10))==hits[1:4])
        need(runs45(u)==[(0,416+hits[4]),(416+len(w)-hits[5],len(u))])
    need(around(R)<around(Q) and around(Q)-around(R)=={(11,-1)})
    need(max(f+d for f,d in around(P))==4)
    need(all(max(f+d for f,d in around(w))==10 for w in (Q,R)))
    need(Q[:59]==R[:59] and Q[70:]==R[70:])
    need(move((0,0,1),Q[:70])==move((0,0,1),R[:70]))
    for w in (Q,R):
        need(all(w[i:i+20]not in good(20)for i in range(40,70)))
    need([windows(R,j)-windows(Q,j)for j in range(5,21)]==
        [1,3,5,7,6,6,7,8,7,6,5,4,3,2,1,0])
    print('five local turns, matching lengths and the one-cell change OK')
    need(len(L)==142 and move((0,2,1),L)==(0,0,3))
    need(all(-6<=f<=4 and -3<=d<=7 for f,d,_,_ in route((0,2,1),L)))
    need(len(fresh((0,2,1),L+W*4))==3)
    need([windows(L+W,j) for j in (5,6,10)]==[3,6,33])
    need(runs45(L+W*4)==[(142,142+416)])
    need(len(X)==54 and move((0,0,0),X)==(6,-12,0))
    seen=set()
    for f,d,_,b in route((0,0,0),X):
        need(-1<=f<=9 and -11<=d<=0)
        old=0 if d==-11 else int(p.c.NEG[d+10])>>(((f-d)//2)%2)&1
        need(b==old^int((f,d)in seen))
        seen.symmetric_difference_update({(f,d)})
    print('inlet and six-level crossing through one auxiliary lane OK')


def endings():
    for u,v in product((Q,R),repeat=2):
        for w in (u+W*3+v,P+W*5+v,u+W*11+v,P+W*13+v):
            a=u if w.startswith(u) else P
            need(len(around(w))==len(around(a))+len(around(v)))
            for r in range(5,46):
                need(windows(W+w+W,r)==windows(W+a+W,r)+windows(W+v+W,r))
    # Check the overlap-free factorization used by the generator, including
    # the shortest horizontal distance handled by separated elbows.
    for h in (1,2,3,4,6):
        for hits in product('01',repeat=2):
            a,t=p.layout(h,0,(''.join(hits)*(2*h+2))[:3*h+2])
            for z in t:
                f,d,k=z.src;s=2-k
                need(move(z.src,z.word())==z.dst)
                need(p.local_sites(z)=={(f+s*x,d+s*y)for x,y in around(z.word())})
        for n in (0,1,2):
            w=W*2+p.post(h,n)+W*2
            need(w[-211]!=W[-3] and w[-210:]==W[-2:]+W*2)
            need(runs45(w)==[(0,223),(len(w)-210,len(w))])
            for r in range(5,46):
                g=fast.post(1,r)if h==1 else fast.post(2,r)+(h-2)*(fast.post(3,r)-fast.post(2,r))
                need(windows(w,r)==g+n*fast.step(h,r))
    print('horizontal splices, entry, exit and all short counts OK')


def arithmetic():
    for h in list(range(1,80))+[105,222,301,1000]:
        for n in (0,1,119):
            lanes,turns=p.layout(h,n)
            K=2*h+5
            need(sum(z.length()for z in turns)==624*h*h+1330*h+810)
            need(sum(abs(x[0]-y[0])for x,y in lanes)==148*h*h+364*h+592+4*h*(h%2)+(32*h+80)*n)
            need(p.duration(h,n)==p.Etime(h,n))
            for j,(x,y)in enumerate(lanes):
                a=(0 if j==0 else 88 if turns[j-1].kind=='Z' else 104)
                b=(15 if j==K-1 else {'A':89,'Z':15,'YY':47,'PY':75}[turns[j].kind])
                need(fast.arm(h,n,j+1)==a+b+26*abs(x[0]-y[0]))
            for r in (45,46,100,172,799,1200,5678,23544,10**19):
                f=p.Etime(h,n)-sum(max(0,z+1-r) for z in fast.runs(h,n))
                need(fast.full(h,n,0,r)==f)
            need(fast.full(h,n,0,45)==fast.short(h,n,0,45))
    for h,n,t in [(12,148,9),(23,288,31),(10**60,10**59,10**60)]:
        need([fast.full(h,n,t,r)for r in (5,6,10)]==list(fast.numbers(h,n,t)[1:]))
        need(fast.full(h,n,t,fast.p.Etime(h,n))==fast.p.Etime(h,n))
    for h,r,e in [(12,6,4502),(23,10,11925)]:
        need(p.extremes(h,r)==e)
        print('h',h,'r',r,'all b from',5*h+2,'strict from',e,'mass through',34*h+92)
    print('all-window formula and integer thresholds OK')


def cells(h,n,bits):
    m=p.costs(h,n,bits)[0]
    data,root=p.raw(h,n,bits)
    need(len(data)==m and len(p.seed(h,n,bits))==m)
    need(max(abs(f-root[0])+abs(d-root[1]) for f,d in data)==2*p.radius(h,n))
    lo={(f,d)for f,d in data if f<0}
    hi={(f-16*n,d)for f,d in data if f>=0}
    need(lo and hi and not(hi&lo)and (hi|lo)==p.raw(h,0,bits)[0])
    base=p.raw(h,n,0)[0]
    need(data<=base and len(base-data)==p.switch_word(h,bits).count('1'))
    return {cartesian(x,root)for x in data}


def output(exe,path,h,n,bits,log=False):
    t=p.switch_word(h,bits).count('1')
    m,b,s,v=p.costs(h,n,t)
    e=p.Etime(h,n)
    board=cells(h,n,bits)
    path.write_text(''.join('%d %d\n'%z for z in sorted(board)),encoding='ascii',newline='\n')
    q=subprocess.check_output([exe,str(path),str(e),str(b),str(s)],text=True).splitlines()
    need(q[-1]=='PASS')
    need([int(x)for x in q[2].split()[2:]]==[fast.full(h,n,t,i)for i in range(1,46)])
    d=Counter(fast.runs(h,n))
    need(q[3]=='lengths >=45 '+ ' '.join(str(k)+'x'+str(d[k])for k in sorted(d)))
    if log:
        print('h n t',h,n,t,'M R E',m,p.radius(h,n),e,'N5 N6 N10',b,s,v,
              'excess',s-7*b-33,v-47*b-258,'PASS',flush=True)
    return e+104


def main(exe):
    primitive()
    endings()
    arithmetic()
    bills=0;count=0
    with tempfile.TemporaryDirectory()as d:
        path=Path(d)/'cells.txt'
        for h in (1,2,3,4,7,12,23,32):
            for bits in (0,3*h+2,('01'*(2*h+1))[:3*h+2]):
                if h<=3:
                    w=p.trace(h,1,bits)
                    field,o=p.raw(h,1,bits)
                    need(len(w)==p.Etime(h,1)+2 and field==fresh(o,w+W*6))
                for n in (0,1):
                    if exe:bills+=output(exe,path,h,n,bits)
                    else:cells(h,n,bits)
                    count+=1
        for h in range(1,16):
            u=p.raw(h,0,0)[0]
            for j in range(3*h+2):
                a=u-p.raw(h,0,'0'*j+'1'+'0'*(3*h+1-j))[0]
                need(len(a)==1)
            need(len(u-p.raw(h,0,3*h+2)[0])==3*h+2)
        for h,r in ((12,6),(23,10)):
            k=p.extremes(h,r)
            for b in (5*h+2,k-1,k):
                n,t=p.price(h,b)
                if exe:bills+=output(exe,path,h,n,t,True)
                count+=1
        for h in (12,23):
            for t in range(2*h-15,3*h+3):
                n=1+(3*t)%5
                if exe:bills+=output(exe,path,h,n,('0'*(3*h+2-t)+'1'*t))
                count+=1
    print('cases',count,'independent C++',bool(exe),'steps',bills)
    print('PASS')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--replay',type=Path)
    v=a.parse_args()
    main(str(v.replay.resolve())if v.replay else None)

