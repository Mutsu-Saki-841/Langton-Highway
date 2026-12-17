"""Direct computation for one straight insertion and the five-black start."""
from replay import check,step,W,GOOD
from collections import Counter

P="00001100001101000010000111101000010111100001000010010000101100001100001"
D=W[:14]
GOOD21={(W+W)[p:p+21] for p in range(104)}

def audit(label,word):
    x=y=h=0
    board={}
    visits=[]
    raw=Counter()
    for t,z in enumerate(word):
        b=int(z)
        if t>=7:
            check(word[t-7:t+1] in GOOD,"eight")
        if t>=20 and word[t-20:t+1] not in GOOD21:
            raw[t]+=1
        check(board.get((x,y),b)==b,"physical")
        board[x,y]=1-b
        visits.append((x,y))
        x,y,h=step(x,y,h,b)
    starts={}
    c=peak=0
    for p,z in zip(reversed(visits),reversed(word)):
        c+=int(z)-starts.get(p,0)
        starts[p]=int(z)
        peak=max(peak,c)
    intervals=[]
    for at in raw:
        if not intervals or intervals[-1][1]+1!=at:
            intervals.append([at,at])
        else:
            intervals[-1][1]=at
    print(label,"end",x,y,h,"initial",c,"peak",peak,"defects",len(raw),intervals)
    return c,peak,len(raw)

if __name__=="__main__":
    audit("D",D)
    unique=audit("W^8 D W^8",8*W+D+8*W)
    check(unique[1:]==(33,13),"straight")
    p=audit("P W^8",P+8*W)
    check(p==(5,22,63),"seed")
    u=audit("P W^8 D W^8",P+8*W+D+8*W)
    check(u[0]==16 and u[2]==13+p[2],"family")
    check(audit("P W^8 D W^8 D W^8",P+8*W+D+8*W+D+8*W)==(27,44,89),"two")
