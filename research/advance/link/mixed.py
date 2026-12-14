"""Audit the arbitrary-code construction and its all-window identities.

Run with --replay PATH to include actual motion from Cartesian black sets.
Only the Python standard library is needed.
"""
import argparse
from math import comb
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import twins as t
from construction import W,need,move,lane_pose
from law import runs45,windows,cyclic

def codes(k,H):
    if not k:
        yield (H,)
        return
    for h in range(H+1):
        for b in codes(k-1,H-h):yield (h,)+b


def combinatorics(code):
    k,H,d,q,N,P=t.param(code)
    rows,o=t.plan(code)
    pre=[sum(code[:j]) for j in range(k+1)]
    I=[1,3,4]+[7+3*j+pre[j]+s for j,h in enumerate(code)for s in range(1+h)]+[11+d,12+d]
    need(sum(I)==31+2*d+7*(q+1)+q*(q+1)//2+k*(k+1)+2*P)
    T=16+d
    order=[]
    for i in list(range(T-2))+[T-1,T-2]:
        order.append(i)
        if i in I:order.append(N-1-I.index(i))
    need(o==order)
    pad=t.padding(o,P)
    need(sum(pad.values())==40*P)
    need(max(pad.values())<=4*d+4*min(k,H)+2)
    pairs={1:[],-1:[]}
    A=B=U=S=J=0
    for i,j in zip(o,o[1:]):
        a,s,_=rows[i];aa=rows[j][0]
        A+=abs(j-i);B+=abs(aa-a)
        rho=lane_pose(rows[i],0)[0]+lane_pose(rows[j],0)[0]
        sig=s*(1 if i<j else -1)
        S+=sig;U+=s*rho
        height=36+4*abs(j-i)+pad.get((i,j),0)
        J+=10+2*height+abs(aa-a)-4*sig-s*rho
        pairs[s].append((min(i,j),max(i,j),height))
    need(A==4*k*k+8*k*H+2*H*H+51*k+35*H+150-4*P)
    need(B==12*A+40*(q+6) and S==2*q-1 and U==4+2*(q%2))
    need(J==t.constants(k,H,0)[1])
    for s in pairs:
        stack=[]
        for l,r,h in sorted(pairs[s]):
            while stack and stack[-1][0]<l:stack.pop()
            if stack:need(stack[-1][0]>r and stack[-1][1]>=h+8)
            stack.append((r,h))
    need((2,N-1,36+4*(N-3))in pairs[1])
    return J


def check(code,deep):
    k,H,d,q,N,P=t.param(code)
    J=combinatorics(code)
    w=t.cycle(code)
    need(len(w)==2512+388*k+100*H)
    need(2*w.count('0')-len(w)==84-8*k)
    need(not t.certify(t.profile(code),t.origin(code),w,12))
    need(move(t.entry(code),W[:15]+'1')==t.origin(code))
    need(move(t.origin(code),t.leave(code))==(38,-2,0))
    need(t.leave(code)[-3:]=='010')
    need([cyclic(w,r)for r in (5,6)]==[55+7*k+H,264+50*k+10*H])
    if deep:
        for n in (0,1):
            s=W*2+W[:15]+'1'+w*n+t.leave(code)+W*2
            need(runs45(s)==[(0,223),(len(s)-210,len(s))])
            for r in range(5,46):
                base=t.z.endscore(0,0,r)
                y=base+k*(t.z.endscore(1,0,r,t.z.seven)-base)+H*(t.z.endscore(1,0,r)-base)
                need(windows(s,r)==y+n*cyclic(w,r))
                need(t.exact(k,H,1,r)-t.exact(k,H,0,r)==cyclic(w,r))
    return w


def direct(code,n,exe,file):
    k,H,d,q,N,P=t.param(code)
    M,R,E,N5,N6=t.closed(k,H,n)
    _,J,T,last,p=t.constants(k,H,n)
    need(t.exact(k,H,n,10)==J+259+59*k+15*H+(1370+248*k+65*H)*n)
    field=t.seed(code,n)
    need(len(field)==M and max(max(abs(x),abs(y))for x,y in field)==R)
    f0=-125-4*d-4*min(k,H)
    fixed={point for point in field if point[1]-point[0]+f0<0}
    moved={(x+12*n,y-12*n)for x,y in field-fixed}
    need(fixed and moved and not fixed.intersection(moved))
    need(fixed|moved==t.seed(code,0))
    need([t.exact(k,H,n,r)for r in (5,6,T+16,T+17)]==[N5,N6,E-N+2,E])
    if exe:
        file.write_text(''.join('%d %d\n'%x for x in sorted(field)),encoding='ascii',newline='\n')
        out=subprocess.check_output([exe,str(file),str(E),str(N5),str(N6)],text=True).splitlines()
        need(out[-1]=='PASS')
        need([int(x) for x in out[2].split()[2:]]==[t.exact(k,H,n,i)for i in range(1,46)])
        need(out[3]==f'lengths >=45 {last+17}x1 {T+14}x1 {T+16}x{N-2}')
    return E+104


def main(exe):
    count=boards=steps=0
    with TemporaryDirectory()as folder:
        for s in range(8):
            for k in range(s+1):
                H=s-k
                words=set()
                for code in codes(k,H):
                    w=check(code,s<=5)
                    need(w not in words)
                    words.add(w)
                    count+=1
                    if s<=5 or (s==7 and code.index(max(code))==k and max(code)==H):
                        for n in range(3):
                            steps+=direct(code,n,exe,Path(folder)/'cells.txt')
                            boards+=1
                need(len(words)==comb(k+H,k))
            print('k+H up to',s,'codes',count,'fields',boards,flush=True)
    with TemporaryDirectory()as folder:
      for code in [(4,3,5),(0,)*12+(41,),(2,5,1,9,3,0,5,0,1),(7,)*12,(0,)*15+(140,)]:
        check(code,True)
        steps+=direct(code,1,exe,Path(folder)/'cells.txt')
        boards+=1
    print('additional codes 5')
    print('boards',boards,'predicted step total',steps,'independent C++ replay',bool(exe))
    print('PASS')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--replay',type=Path)
    a=p.parse_args()
    main(str(a.replay.resolve())if a.replay else None)

