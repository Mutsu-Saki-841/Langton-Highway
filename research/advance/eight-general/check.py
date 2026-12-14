"""Independent replay of all compressed streams and of the two sharp witnesses.
Python 3.10+, standard library. The finite suffix test also enumerates all
new-black deviations from a mature 104-cycle, up to cost 11.
"""
from collections import defaultdict
import gzip
from pathlib import Path

ROOT=Path(__file__).resolve().parent
# Use the full literal, independently checked against the blank run.
W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110"
P="00001100001101000010000111101000010111100001000010010000101100001100001"
D=W[:14]
V=((0,1),(1,0),(0,-1),(-1,0))
F={(-2,1),(-1,-3),(-1,0),(0,-3),(2,-3)}
B={(3,1),(3,5),(3,6),(3,7),(4,1),(4,2),(4,3),(4,6),(5,1),(5,4),(5,5)}
def check(ok,msg="check failed"):
    if not ok:
        raise ValueError(msg)

def run(black,n):
    black=set(black)
    x=y=h=0
    letters=[]
    for _ in range(n):
        bit=(x,y) in black
        letters.append("1" if bit else "0")
        black.symmetric_difference_update({(x,y)})
        h=(h+1-2*bit)%4
        a,c=V[h]
        x,y=x+a,y+c
    return "".join(letters)

def parse(word):
    x=y=h=0
    board={}
    seed=set()
    visits=[]
    last=-1
    for i,ch in enumerate(word):
        b=int(ch)
        pos=x,y
        if pos in board:
            check(board[pos]==b,("collision",i,pos))
        elif b:
            seed.add(pos)
            last=i
        visits.append(pos)
        board[pos]=1-b
        h=(h+1-2*b)%4
        dx,dy=V[h]
        x,y=x+dx,y+dy
    return (x,y,h),seed,board,visits,last

def phase(k,n):
    return (W*(n//104+2))[k:k+n]

def defects(word,r):
    return sum(word[k:k+r] not in GOOD[r] for k in range(len(word)-r+1))

GOOD={r:{phase(k,r)for k in range(104)}for r in (8,9,20)}

def mature(word,copies,limit):
    """Replay the complete finite candidate. Verify the exact geometric cut."""
    t=len(word)
    check(t>=104*copies and word.endswith(W*copies))
    (x,y,h),seed,board,visits,last=parse(word)
    a,b=V[h]; c,d=V[h-1]
    q=(a+c,b+d)
    check(all((u-x)*q[0]+(v-y)*q[1]<limit for u,v in visits[:t-104*copies]))
    return seed,last

def calibration():
    check(len(W)==len(GOOD[20])==104)
    check(run([],9977+104)[9977:]==W)
    pos,_,_,visits,_=parse(W)
    f=[y-x for x,y in visits]
    check(pos==(-2,2,0)and(min(f),max(f))==(0,10))
    check(parse(D)[0]==(-1,3,0))
    # The three preceding periods determine every earlier read relevant
    # in the next period. Its unvisited sites are all initially white.
    _,_,board,visits,_=parse(W*4)
    check(parse(W*4)[1]==parse(W*3)[1])
    seen={}
    gaps=[]
    for i,z in enumerate(visits):
        if z in seen and i>=3*104:
            gaps.append(i-seen[z])
        seen[z]=i
    # Four copies would not see a longer lag if it came from outside,
    # but no omitted copy reaches f >= 0 in the next copy's frame.
    check(max(gaps)==116)
    check(mature(P+W*7,7,-20)[0]==F)
    check(mature(P+W*6,6,-16)[0]==F)
    check(len(mature(W[64:]+W*7,7,-20)[0])==22)
    check(run(F,71+104*12)==P+W*12)
    for n in range(8):
        word=P+W*n+D+W*7
        seed=F|{(a+2*n,b+2*n-3)for a,b in B}
        check(len(seed)==16 and mature(word,3,0)[0]==seed)
        check(run(seed,len(word))==word)
        check(defects(word,8)==0 and defects(word,9)==4)
        check([i for i in range(len(word)-8) if word[i:i+9] not in GOOD[9]]
              == [41,49,54,77+104*n])
        check(D[-7:]==W[-7:] and D[-8]!=W[-8])
    check(len(P)==71 and P[-1]!=W[-1])
    simple="00"+W*8
    check(simple[:9]=="001011000" and simple[1]==W[-1])
    check(len(mature(simple,7,-20)[0])==13)
    check(defects(simple,8)==0 and defects(simple,9)==1)
    counts=[len(parse(phase(i,104*5))[1]) for i in range(104)]
    check((min(counts),max(counts),sum(counts))==(11,22,1676))
    check(all("00000" not in v for v in GOOD[8]))
    # Record-based grades and independent arbitrary delays.
    before=parse(W*7)[3]
    for q,L in enumerate([162,256,266,360,370,464,474,568],4):
        floor=8-2*q
        k=next(i for i,(x,y) in enumerate(before) if y-x-28>=floor)
        check(k==728-L and k%104==(46 if q%2==0 else 56))
        check(parse((W*7)[:k])[0][2]==0)
        check(before[k][1]-before[k][0]-28==floor)
    inter=P
    for i,n in enumerate([6,9,6,8],1):
        inter+=W*n
        check(len(mature(inter,6,-16)[0])==5+11*(i-1))
        inter+=D
        complete=inter+W*7
        check(len(mature(complete,7,-20)[0])==5+11*i)
        check(defects(complete,9)==3+i and defects(complete,8)==0)
    print("period, 116-step lag, delayed family and record grades checked")

def interventions():
    """All first unseen black deviations. Independent of the C++ searches."""
    (x0,y0,h0),_,raw,_,_=parse(W*7)
    check(h0==0)
    # Four hundred and sixteen steps stay very far from this stride.
    stride=4096
    grid={x-x0+(y-y0)*stride:b for (x,y),b in raw.items()}
    step=(stride,1,-stride,-1)
    gain=(1,-1,-1,1)
    alphabet=[tuple(b for b in range(2) if f"{u:07b}"+str(b) in GOOD[8])
              for u in range(128)]
    # For known sites consult the board. At an unseen site split only if
    # the new-black budget permits the second choice.
    shifts=[[tuple(b for b in row if b==c) for row in alphabet] for c in range(2)]
    x=h=f=0
    tail=int(W[-7:],2)
    branches=[]
    live=[]
    path=bytearray(416)
    minimum=[0]*12
    maxdeath=[0]*12
    maxseen=[0]*12
    def dfs(t,z,k,u,c,g):
        nonlocal deepest,reach,nodes
        nodes+=1
        if g<deepest:
            deepest=g
        if t>reach:
            reach=t
        if t>maxseen[c]:
            maxseen[c]=t
        if g<minimum[c]:
            minimum[c]=g
        if t==416:
            live.append((j,c,bytes(path).decode("ascii")))
            return
        a=grid.get(z)
        choices=(alphabet[u] if c<11 else shifts[0][u]) if a is None else shifts[a][u]
        if t==0:
            check(1 in choices)
            choices=(1,)
        if not choices:
            if t>maxdeath[c]:
                maxdeath[c]=t
            return
        for b in choices:
            grid[z]=1-b
            path[t]=48+b
            q=(k+1-2*b)&3
            dfs(t+1,z+step[q],q,(2*u+b)&127,c+((a is None)and b),g+gain[q])
        if a is None:
            del grid[z]
        else:
            grid[z]=a
    for j,ch in enumerate(W):
        b=int(ch)
        if x not in grid and 1 in alphabet[tail]:
            check(b==0)
            deepest=20
            reach=nodes=0
            dfs(0,x,h,tail,0,f)
            check(deepest>=-20)
            branches.append((j,nodes,reach,deepest))
        check(grid.get(x,0)==b)
        grid[x]=1-b
        h=(h+1-2*b)&3
        x+=step[h]
        f+=gain[h]
        tail=(tail*2+b)&127
    check(live==[(14,11,W*4)])
    check([r[0] for r in branches]==[14,27,32,60,61,62,75])
    check(len(mature(W*7+D+W*4,3,0)[0]-parse(W*7)[1])==11)
    check(min(minimum)>=-16)
    for q in range(4,12):
        check(min(minimum[:q])>=8-2*q)
    check(max(maxseen[:11])==230)
    print("deviation phase / nodes / max length / min f")
    for row in branches:
        print(*row)
    print("unique survivor: 14 11 W^4")
    print("f lower bounds by cost",*minimum)
    print("max visited depth by cost",*maxseen)
    print("max dead length by cost",*maxdeath)

def local_cuts():
    """Rule out two or more crossing exceptions at every candidate cut."""
    def search(length,mark):
        board={}
        nodes=0
        deepest=0
        def follow(x,y,h,w):
            nonlocal nodes,deepest
            t=len(w)
            nodes+=1
            deepest=max(deepest,t)
            check(t<length,("cut counterexample",w))
            pos=x,y
            old=board.get(pos)
            for b in (0,1)if old is None else (old,):
                u=w+str(b)
                if mark and len(u)==15 and u[7:15] in GOOD[8]:
                    continue
                if len(u)>=16:
                    # These are exactly the eight 9-windows crossing the
                    # cut eight steps before the present right endpoint.
                    a=u[-16:]
                    hits=sum(a[k:k+9] not in GOOD[9] and
                             a[k:k+8] in GOOD[8] and a[k+1:k+9] in GOOD[8]
                             for k in range(8))
                    if hits<=1:
                        continue
                board[pos]=1-b
                q=(h+1-2*b)%4
                dx,dy=V[q]
                follow(x+dx,y+dy,q,u)
                if old is None:
                    del board[pos]
                else:
                    board[pos]=old
        follow(0,0,0,"")
        print("cut test",length,"nodes",nodes,"max depth",deepest)
    search(19,True)
    search(24,False)

def horizon_witnesses():
    lines=(ROOT/"horizon.txt").read_text().splitlines()
    check(lines[0]=="cap 116 nodes 31863919238 top 493 closed 9378")
    expect={"dead":251,"finite_N9":17,"entry":174,"infinite_N9":11}
    for row in lines[1:]:
        key,v,t,p,u=row.split()
        v,t,p=map(int,(v,t,p))
        check(len(u)==t and v==expect.pop(key))
        if p<0:
            word=u
        else:
            word=u+phase(p,104*9-p)
            check(0<=p<104 and (not u or u[-1]!=W[p-1]))
            mature(word,3,0)
        _,seed,board,_,last=parse(word)
        check(last<116 and defects(word,8)==0)
        check(run(seed,len(word))==word)
        if key in ("dead","entry"):
            check(v==t)
        if key=="dead":
            check(run(seed,len(word)+1)[-8:] not in GOOD[8])
        if "N9" in key:
            check(defects(word,9)==v)
    check(not expect)
    print("all four horizon witnesses checked")

def decode(row):
    fields=row.split()
    c,t,e,p=map(int,fields[:4])
    u="" if fields[4]=="-" else fields[4]
    check(len(fields)==5 and len(u)==e)
    return c,t,e,p,u

def records():
    with gzip.open(ROOT/"catalogue.txt.gz","rt",encoding="ascii") as f:
        return [decode(line) for line in f]

def delayed(n):
    """Canonical (minimum seed cost, onset, phase, preperiod) key."""
    return 16,78+104*n,97,P+W*n+D[:7]

def catalogue():
    rows=records()
    seen=set()
    late={delayed(n)for n in range(7)}
    stats=defaultdict(list)
    for c,t,e,p,u in rows:
        check(5<=c<=16 and 0<=p<104 and e<=t<=2496)
        check(not u or u[-1]!=W[p-1])
        check((p+t-e)%104==0)
        key=(e,p,u)
        check(key not in seen)
        seen.add(key)
        word=u+phase(p,t-e)
        check(defects(u+phase(p,8),8)==0)
        seed,_=mature(word,7,-20)
        check(len(seed)==c)
        if c==5:
            check(u==P and p==0 and t==799)
        code=(c,e,p,u)
        if code in late:
            late.remove(code)
        else:
            stats[c].append((e,defects(u+phase(p,8),9)))
    check(not late)
    print("catalogue rows",len(rows))
    print("cost / count excluding delayed family / max entry / max N9")
    for c in range(5,17):
        values=stats[c]
        print(c,len(values),max(e for e,b in values),max(b for e,b in values))
    check(sum(len(stats[c])for c in range(5,16))==7318)
    check([len(stats[c]) for c in range(5,17)]==
          [1,4,6,9,17,46,106,231,593,1636,4669,14301])
    check([max(e for e,b in stats[c]) for c in range(5,17)]==
          [71,76,77,78,91,119,127,167,207,228,282,294])
    check([max(b for e,b in stats[c]) for c in range(5,17)]==
          [3,3,4,4,4,5,6,7,11,12,13,14])
    check([min(e for e,b in stats[c] if b>0) for c in range(5,14)]==
          [71,70,59,58,53,24,17,3,1])

if __name__=="__main__":
    calibration()
    local_cuts()
    horizon_witnesses()
    interventions()
    catalogue()
