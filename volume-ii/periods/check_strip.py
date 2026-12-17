"""Independent geometric check. Run with Python 3.10+; only stdlib is used."""
import sys
from collections import Counter
from time import monotonic

# Standard cyclic trace. 0 = right on white, 1 = left on black.
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
STEP = ((0, 1), (1, 0), (0, -1), (-1, 0))
LEGAL = {(W+W)[i:i+j] for i in range(104) for j in range(1, 9)}
def require(test, message):
    if not test:
        raise ArithmeticError(message)

def move(x,y,h,black):
    h = (h + (-1 if black else 1)) % 4
    a,b = STEP[h]
    return x+a, y+b, h

def continuation(ink,pos,level):
    """Unconstrained deterministic ant. No word or boundary shortcut."""
    x,y,h = pos
    black=set(ink)
    path=[]
    turns=[]
    periods=[]
    for j in range(313):
        if j%104==0: periods.append((x,y,h,black.copy()))
        if j==312: break
        require(x+y>=0, ("crossed left seam", j, pos))
        path.append(x+y)
        b = (x,y) in black
        turns.append("1" if b else "0")
        black.symmetric_difference_update([(x,y)])
        x,y,h = move(x,y,h,b)
    word="".join(turns)
    phase=(W+W).find(word[:104])
    require(0<=phase<104 and word==word[:104]*3, ("not three W",word))
    x0,y0,h0,b0=periods[2]
    x1,y1,h1,b1=periods[3]
    require((x1-x0,y1-y0,h1)==(2,2,h0),"wrong stride")
    q=min(path[208:])
    require(q>=level,"did not clear initial seam")
    require({(x+2,y+2) for x,y in b0 if x+y>=q} ==
            {(x,y) for x,y in b1 if x+y>=q+4},"future boards differ")
    return phase

def proof(width,L,eight,cap):
    require(width>=2 and width%2==0 and L>=2, "dimensions")
    # Number the ordinary lattice sites independently in lexicographic order.
    sites=sorted((x,y) for x in range(L+width+1) for y in range(-width,L+1)
                 if 0<=x+y<L and 0<=x-y<=width)
    bits={p:1<<k for k,p in enumerate(sites)}
    require(len(bits)==sum((width//2+1)-(j%2) for j in range(L)), "site count")
    # h is the incoming compass direction. At each interior site precompute
    # both colour alternatives, including the exact crossed edge for each exit.
    moves={}
    for x,y in sites:
        for h in range(4):
            if h%2!=(x-y)%2:continue
            for b in (False,True):
                if b and x-y in (0,width):continue
                u,v,k=move(x,y,h,b)
                moves[(x,y,h),b]=((u,v,k) if 0<=u-v<=width else None)
    poses=sorted({p for p,b in moves}|{p for p in moves.values() if p is not None})
    index={p:k for k,p in enumerate(poses)}
    nodes=[]
    for p in poses:
        x,y,h=p
        if (x,y) in bits:
            flag=bits[x,y]
            white=index.get(moves[p,False],-1)
            black=index.get(moves.get((p,True)), -1)
            nodes.append((flag,white,black))
        else:nodes.append((0,-1,-1))
    starts=[]
    for p in poses:
        x,y,h=p
        a,b=STEP[h]
        if x+y==0 and a+b==1 and 0<=x-a-y+b<=width:
            starts.append(index[p])
    require(len(starts)==width//2, "entry list")
    # For the optional eight-letter hypothesis the finite-language automaton
    # restarts with no memory each time the walker returns through the left.
    trans={}
    states=sorted({""}|{s for s in LEGAL if len(s)<8})
    sid={s:i for i,s in enumerate(states)}
    for s in states:
        trans[sid[s]]=tuple(sid[(s+b)[-7:]] if s+b in LEGAL else -1 for b in "01")
    seen={0}
    queue=[0]
    steps=0
    phases=Counter()
    records=Counter()
    while queue:
        m=queue.pop()
        for entry in starts:
            pos=entry
            board=m
            state=0
            n=0
            while pos>=0:
                flag,w,b=nodes[pos]
                if flag==0:
                    x,y,h=poses[pos]
                    if x+y==-1:
                        if board not in seen:
                            seen.add(board)
                            queue.append(board)
                            require(len(seen)<=cap,"cap")
                    else:
                        require(x+y==L, "unknown exit")
                        ink=[q for q,bit in bits.items() if board&bit]
                        phase=continuation(ink,(x,y,h),L)
                        phases[phase]+=1
                    break
                color=bool(board&flag)
                if eight:
                    state=trans[state][color]
                    if state<0:break
                pos=b if color else w
                board^=flag
                n+=1
                require(n<100000, "depth guard")
            steps+=n
            records[n]+=1
    print("width",width,"length",L,"eight",eight,"sites",len(sites),"entries",len(starts),
          "masks",len(seen),"trials",sum(records.values()),"depth",max(records),
          "right",sum(phases.values()),"phases",sorted(phases.items()))
    return len(seen),sum(records.values()),sum(phases.values())

if __name__=="__main__":
    args=list(map(int,sys.argv[1:])) if len(sys.argv)>1 else [10,16,0,2000000]
    width,L,eight,cap=args
    result=proof(width,L,bool(eight),cap)
    if args[:3]==[10,16,0]:
        require(result==(1492019,7460095,40788), "independent totals disagree")
