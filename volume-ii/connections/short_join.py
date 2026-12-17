"""Local test at the next departure following q=15,11,15.

Use phase zero of the candidate next departure as origin, north. The earlier
q=11 insertion is at a phase-zero point of transverse coordinate -14, south.
Coordinates here are x+y transverse and y-x longitudinal.
"""
from collections import Counter
from replay import check, W, GOOD, PHASES, step
from residual import alternatives


def old_join(g):
    check(g%2==0 and abs(g)<=84,"parity")
    a,b=(-14-g)//2,(-14+g)//2
    k=64
    x,y,h=a-2*k,b+2*k,2
    board={}
    for j,ch in enumerate(k*W+W[:14]+k*W):
        if j==104*k:
            check((x,y,h)==(a,b,2),"old boundary")
        if j==104*k+14:
            check((x,y,h)==(a+1,b-3,2),"old exit")
        bit=int(ch)
        check(board.get((x,y),bit)==bit,"old join")
        board[x,y]=1-bit
        x,y,h=step(x,y,h,bit)
    return board


def probe(g,phase,start,code,known,old,budget):
    # Latest fixed incoming reads replace the distant wake wherever the two
    # meet. Incompatibilities earlier than the tested time are simply ignored.
    x,y,h=start
    check((x,y) not in known and (x,y) not in old,"first change is fresh")
    todo=[(*step(x,y,h,1),code[1:]+'1',{(x,y):0},1,1)]
    lo=hi=y-x
    nodes=1
    depth=0
    while todo:
        x,y,h,code,overlay,n,c=todo.pop()
        nodes+=1
        lo=min(lo,y-x)
        hi=max(hi,y-x)
        depth=max(depth,n)
        check(n<400 and -20<=y-x<=40,('guard',g,phase,n,lo,hi))
        expected=overlay.get((x,y),known.get((x,y),old.get((x,y))))
        for b in [0,1]:
            if expected is not None and expected!=b:
                continue
            next_cost=c+(expected is None and b==1)
            if next_cost<=budget and code+str(b) in GOOD:
                todo.append((*step(x,y,h,b),code[1:]+str(b),overlay|{(x,y):1-b},n+1,next_cost))
    return depth,lo,hi,nodes


def verify(budget):
    branches=list(alternatives())
    check([p for p,*_ in branches]==PHASES,'branches')
    tables={}
    count=0
    for g in range(-84,85,2):
        board=old_join(g)
        tables[g]=[probe(g,*branch,board,budget) for branch in branches]
        count+=1
    check(tables[-84]==tables[-80] and tables[-82]==tables[-78] and
          tables[84]==tables[80] and tables[82]==tables[78],"periodic ends")
    v=[entry for rows in tables.values() for entry in rows]
    print("allowance",budget,"offsets",count,"phases",len(branches),
          "nodes",sum(r[3] for r in v),"max depth",max(r[0] for r in v),
          "longitude",min(r[1] for r in v),max(r[2] for r in v))
    for j,p in enumerate(PHASES):
        print(p,sorted(Counter(rows[j][0] for rows in tables.values()).items()))


if __name__=="__main__":
    verify(1)
