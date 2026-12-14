"""Open entrance and indistinguishable separating families.

A lead is a finite word on an arbitrary first-read board. It finishes
facing east with every prior site strictly below its terminal F=x+y.
After an alternating stem, insert the mixed two-patch construction.
Everything is rotated back to a north-facing start.
"""
from __future__ import annotations
from pathlib import Path
import sys,subprocess,argparse,tempfile
from collections import Counter,defaultdict
from itertools import permutations,product
import twins as t
from construction import W,need,route,move,cartesian,replay
from law import good,windows,runs45
from mixed import combinatorics
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reconstruction'))
import bridges

def pieces(m,s):
    need(m>=1 and s and set(s)<={'0','1'})
    return tuple(u for a in s for u in ((m,m+4,m) if a=='0' else (m+2,m,m+2)))+(6*m,)

def turns(code):
    k,H,d,q,N,P=t.param(code)
    blocked=next_i=7+3*k+sum(code[:-1])
    # Constant short turns are identical, long variable ones are all
    # stretches of the same sign and have a fixed sum of lengths.
    data,order=t.plan(code)
    top=128;low=-128-4*d-4*min(k,H)
    stable=Counter()
    vari=[]
    ex=t.padding(order,P)
    for i,j in zip(order,order[1:]):
        a,s,_=data[i];b=data[j][0]
        sigma=s*(1 if i<j else -1)
        C=36+4*abs(j-i)+ex.get((i,j),0)
        U=C-1-s*t.lane_pose(data[i],0)[0]
        V=abs(a-b)-4*sigma
        Y=C-s*t.lane_pose(data[j],0)[0]
        if max(i,j)>=16+d and 7<=min(i,j)<blocked:
            need(sigma==1)
            vari.append((U,V,Y))
        else:stable[(sigma,U,V,Y)]+=1
    return stable,vari

def one_code(m,bits):
    code=pieces(m,bits)
    k,H,d,q,N,P=t.param(code)
    U,V=turns(code)
    need(min(min(z) for z in V)>=46*m+2)
    J=combinatorics(code)
    need(J==sum(a+b+c+11 for a,b,c in V)+sum((a+b+c+11)*n for (_,a,b,c),n in U.items()))
    return (k,H,P,U,len(V),sum(sum(z) for z in V))

def deck(s,k):
    return Counter(s[i:i+k] for i in range(len(s)-k+1)),s[:k-1],s[-k+1:] if k>1 else ''

def allcodes():
    trials=0
    for h in range(1,7):
        for m in (1,2,3,8,17):
            v=one_code(m,'0'*h)
            for z in product('01',repeat=h):
                need(one_code(m,''.join(z))==v)
                trials+=1
    print('balanced codes and long turns',trials,flush=True)
    raw=0
    for m,bits in [(1,'0'),(2,'0'),(1,'00'),(3,'00')]:
        for n in (0,2):
            a=t.build(pieces(m,bits),n)
            u=a.word[:a.E];base=deck(u,46*m)
            for z in product('01',repeat=len(bits)):
                if ''.join(z)==bits:continue
                q=t.build(pieces(m,''.join(z)),n)
                v=q.word[:q.E]
                need(u!=v and len(u)==len(v) and deck(v,46*m)==base)
                raw+=1
    print('direct equality of entire decks at lengths 46, 92, 138',raw,flush=True)

def stem(code):
    k,H,d,q,N,P=t.param(code)
    # All future reads are at F >= low - max(C) - 1.
    cap=36+4*(N-1)+4*d+4*min(k,H)+2
    return '10'*((cap+10)//2)

def attach(code,n,lead):
    z=1-len(lead)%2
    path,field,_=bridges.simulate(lead,z)
    x,y,h=path[-1]
    need(h==1 and all(bridges.F(w)<x+y for w in path[:-1]),'expected an F bridge')
    tail=t.seed(code,n)
    s=stem(code)
    for df,dd,_,b in route((0,0,1),s):
        if b:field.add((x+(df+dd)//2,y+(df-dd)//2))
    end=(x+len(s)//2,y+len(s)//2)
    for v,w in tail:
        u=(end[0]+w,end[1]-v)
        need(u not in field,'a black cell was used twice')
        field.add(u)
    return {(-j,i)for i,j in field}if z==1 else field

def profile_of_lead(lead,s):
    # All varying long matches start in the lead and end before six
    # bits of the stem can be seen.
    a=lead+s[:19]
    short=tuple(windows(a[:len(lead)+r-1],r)for r in range(5,20))
    phase={(W+W)[j:j+20]:j for j in range(104)}
    out=Counter();l=0;old=None
    for i in range(len(lead)):
        j=phase.get(a[i:i+20])
        if l and (old+1)%104!=j:out[l+19]+=1;l=0
        if j is not None:l+=1
        old=j
    need(l==0)
    return short,out

def case(code,n,word,exe,scratch):
    z=1-len(word)%2
    s=stem(code)
    p=word+s
    field=attach(code,n,word)
    rec=t.build(code,n)
    # Also reconstruct every initial color from the actually specified word.
    v,cells,_=bridges.simulate(p+rec.word,z)
    if z:cells={(-y,x) for x,y in cells}
    need(cells==field)
    K=len(code)-1;H=sum(code)
    E=rec.E+len(p)
    e=[t.exact(K,H,n,r)+windows(p+W[:r-1],r) for r in (5,6)]
    if exe:
        scratch.write_text(''.join(f'{x} {y}\n' for x,y in sorted(field)),encoding='ascii',newline='\n')
        out=subprocess.check_output([exe,str(scratch),str(E),*map(str,e)],text=True).splitlines()
        need(out[-1]=='PASS')
    return len(cells),max(max(abs(x),abs(y))for x,y in cells),E,e,profile_of_lead(word,s)

def tags(k):
    a,b='10','01'
    p=k//2+3
    ab=(b+b+a+b,b+a+a+b)
    for i in range(4):
        for x,y in permutations(ab):
            yield a*(p+i)+x+a*p+y+a*(p+3-i)

def sample(exe):
    ntrials=0;total=0
    with tempfile.TemporaryDirectory() as d:
        for extra in ('','0'):
            words=[extra+q for q in tags(24)]
            need(len(set(words))==8)
            need(all(deck(w,24)==deck(words[0],24)for w in words))
            for n in (0,1,4):
                base=None
                for w in words:
                    result=case((0,),n,w,exe,Path(d)/'field.txt')
                    if base is not None:need(result==base)
                    base=result
                    ntrials+=1;total+=result[2]+104
                print('lead',len(w),'n',n,'M R E N5 N6',*base[:4],flush=True)
    print('boards',ntrials,'replay steps',total,'independent C++',bool(exe))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--replay',type=Path)
    p.add_argument('--skip-codes',action='store_true')
    a=p.parse_args()
    if not a.skip_codes:allcodes()
    sample(str(a.replay.resolve())if a.replay else None)
    print('PASS')
