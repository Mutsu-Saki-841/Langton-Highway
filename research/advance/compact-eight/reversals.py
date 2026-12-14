"""Band geometry and up to four remaining first black sites after a reversal."""
from collections import defaultdict

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
STEP = ((0,1),(1,0),(0,-1),(-1,0))
GOOD = {(W+W)[j:j+8] for j in range(104)}


def check(ok):
    if not ok:
        raise ArithmeticError("reversal check failed")


def move(x,y,h,b):
    h=(h+1-2*b)%4
    dx,dy=STEP[h]
    return x+dx,y+dy,h


def incoming_wake():
    x=y=h=0
    classes=defaultdict(list)
    height=[]
    for j,s in enumerate(W):
        # Same longitudinal class as (d-a,a), a=y mod 2.
        d,a=x+y,y%2
        k=(a-y)//2
        classes[d,a].append((j+104*k,int(s)))
        height.append(y-x)
        check(0<=y-x<=10)
        x,y,h=move(x,y,h,int(s))
    check((x,y,h)==(-2,2,0))
    check(set(classes)=={(d,p) for d in range(-7,4) for p in (0,1)})
    final={}
    for key,entries in classes.items():
        entries.sort()
        check(all(b==j%2 for j,(time,b) in enumerate(entries)))
        final[key]=1-entries[-1][1]
    rows=[final[d,0]+2*final[d,1] for d in range(-7,4)]
    check(rows[0]==rows[-1]==3)
    print("Incoming wake", "".join(map(str,rows)))
    past=max(height)-4
    records=[]
    for j,f in enumerate(height):
        if f>past:
            records.append(j)
            past=f
    check(records==[45,46,55,56])
    print("Strict forward records",records)
    return final


def outgoing_history():
    board={}
    x,y,h=14,-14,0
    for s in 7*W:
        b=int(s)
        check(board.get((x,y),b)==b and -7<=x+y<=3)
        board[x,y]=1-b
        x,y,h=move(x,y,h,b)
    check((x,y,h)==(0,0,0))
    return board


def test_imports(wake, offset, parity):
    """Meet a first change on the outgoing ray, then spend up to four imports."""
    board=outgoing_history()
    x=y=h=0
    depths=[]
    lower,upper,nodes=100,-100,0
    for phase,s in enumerate(W):
        suffix=(W[-7:]+W[:phase])[-7:]
        check(board.get((x,y),0)==int(s))
        if (x,y) not in board and suffix+"1" in GOOD:
            check(s=="0")
            seen=board.copy()
            longest=0

            def search(u,v,k,n,c,code):
                nonlocal lower,upper,nodes,longest
                nodes+=1
                lower=min(lower,v-u)
                upper=max(upper,v-u)
                longest=max(longest,n)
                check(n<400 and v-u>=-20)
                # Either the latest local flip, or the old incoming wake, or
                # a site which has never been visited at any earlier time.
                old=seen.get((u,v))
                colour=old if old is not None else wake.get((offset-u-v,(parity-v)%2))
                if not n:
                    check(colour is None)
                    options=(1,)
                elif colour is not None:
                    options=(colour,)
                else:
                    options=(0,1) if c<4 else (0,)
                for bit in options:
                    if code+str(bit) not in GOOD:
                        continue
                    seen[u,v]=1-bit
                    search(*move(u,v,k,bit),n+1,c+int(colour is None and bit==1),
                           code[1:]+str(bit))
                    if old is None:
                        del seen[u,v]
                    else:
                        seen[u,v]=old

            search(x,y,h,0,0,suffix)
            depths.append((phase,longest))
        board[x,y]=1-int(s)
        x,y,h=move(x,y,h,int(s))
    check((x,y,h)==(-2,2,0))
    check([p for p,n in depths]==[14,27,32,60,61,62,75])
    maximum=max(n for p,n in depths)
    check(maximum<=107 and lower>=-2 and upper<=18)
    print("offset",offset,"parity",parity,"maximum",maximum,
          "longitudinal range",lower,upper,"nodes",nodes)
    return nodes


if __name__=="__main__":
    colouring=incoming_wake()
    total=sum(test_imports(colouring,d,b) for d in range(-16,-28,-2) for b in (0,1))
    print("Total nodes",total)

