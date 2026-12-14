"""Strict fresh-record tests, independent of the large catalogues."""
from check import W,V,GOOD,phase,parse,mature,run,check,defects

A="0000111101"


def viable(word):
    # The immediate predecessor was flipped to white.
    try:
        seed=parse(word)[1]
    except ValueError:
        return False
    return all(x+y<0 and (x,y)!=(0,-1) for x,y in seed)


def outgoing():
    for n,hits in [(62,[19,45,55,88]),(93,[45,55])]:
        check([i for i in range(104) if viable(phase(i,n))]==hits)
    for i,last in [(45,71),(55,81)]:
        w=W[i:]+W*7
        check(viable(w))
        (x,y,h),_,_,positions,_=parse(w)
        check(h==1 and x+y>=0)
        mature(w,3,0)
        first={}
        for j,z in enumerate(positions):
            first.setdefault(z,j)
        check(max(k for z,k in first.items() if sum(z)<0)==last)
    seed=parse(phase(88,92))[1]
    check((-1,-1)not in seed and (0,-1)not in seed)
    w=run(seed,93)
    check(w[:92]==phase(88,92) and w!=phase(88,93))
    check(sum(parse(w[:92])[0][:2])==0 and w[-1]=="0")
    print("unconditional record threshold 93; phase 88 shows sharpness")


def branch(x,y,h,board,word,avoid,trap):
    # Avoid one prescribed bit at the root only. States deeper in the
    # tree have no restriction except physical and eight-letter legality.
    root=len(word)
    nodes=deepest=hits=0
    base=x-y
    floor=10
    def dfs(x,y,h,u):
        nonlocal nodes,deepest,hits,floor
        nodes+=1
        deepest=max(deepest,len(u))
        floor=min(floor,x-y-base)
        check(len(u)<300,"unresolved branch")
        if trap and h==1 and x+y==-3 and u.endswith(A*4):
            trail=parse(u)[3][:-40]
            if max([1]+[a-b for a,b in trail])<x-y-5:
                hits+=1
                return
        z=x,y
        old=board.get(z)
        for b in (old,) if old is not None else ((0,) if x+y>=0 else (0,1)):
            if len(u)==root and b==avoid:
                continue
            if u[-7:]+str(b)not in GOOD[8]:
                continue
            board[z]=1-b
            g=(h+1-2*b)%4
            dx,dy=V[g]
            dfs(x+dx,y+dy,g,u+str(b))
            if old is None:
                del board[z]
            else:
                board[z]=old
    dfs(x,y,h,word)
    return nodes,deepest,hits,floor


def trap_test():
    # Four copies, starting in the east-facing frame x+y=-3.
    x,y,h=0,-3,1
    board={}
    words=""
    for i,ch in enumerate(A*5):
        b=int(ch)
        if i>=40:
            count,t,hits,lo=branch(x,y,h,board,words,b,False)
            check(lo+x-y-11>=-5 and t-i<=66)
            if count>1:
                print("A deviation",i-40,"nodes",count,"length",t-i,"floor",lo+x-y-11)
        check(board.get((x,y),b)==b and x+y<0)
        board[x,y]=1-b
        words+=ch
        h=(h+1-2*b)%4
        dx,dy=V[h]
        x,y=x+dx,y+dy
        if i==39:
            check((x,y,h)==(4,-7,1))
    check((x,y,h)==(5,-8,1))
    check(defects(A*5,8)==0)


def conditional():
    for i in [19,45,55,88]:
        for k in range(62,93):
            w=phase(i,k)
            if not viable(w):
                break
            alt=w+str(1-int(W[(i+k)%104]))
            if not viable(alt) or defects(alt,8):
                continue
            (x,y,h),_,board,_,_=parse(alt)
            board.setdefault((0,-1),0)
            n,depth,hits,_=branch(x,y,h,board,alt,None,True)
            print("phase",i,"first difference",k,"nodes",n,"depth",depth,"A traps",hits)
    u=("000011110100001000011110100001011001111001100001100101101100001101"
       "0000100100001000011110100001111010000100100001011000011011000011")
    w=u+W[19:]+W*6
    seed,_=mature(w,3,0)
    check(viable(w) and (-1,-1)in seed and not defects("01"+w,8))
    check(w[:59]==phase(45,59) and w[59]!=phase(45,60)[-1])
    check(run(seed,len(w))==w)
    print("eight-legal threshold at most 62 and at least 60")


if __name__=="__main__":
    outgoing()
    trap_test()
    conditional()
