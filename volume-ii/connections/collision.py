"""First contact of a mature RL ant with an older transverse band.

The first pass is completely specified inside the L1-ball of radius 10 unless
a newly read initial black site is charged. Then allow *arbitrary* colours
outside the ball for another 21 steps. The enumeration only needs lower bounds.
"""
from itertools import product
from replay import W, step, check
from residual import class_colours

LEGAL={k:{(W+W)[j:j+k] for j in range(104)} for k in (8,9,21)}


def approach(phase):
    # Five earlier cycles suffice to see every previous read in the ball.
    x,y,h=10,-10,0
    trail=[]
    for c in 5*W+W[:phase]:
        trail.append((x,y,int(c)))
        x,y,h=step(x,y,h,int(c))
    check(y-x in (8,10) and h==0,"strict even record")
    previous={}
    for a,b,c in trail:
        if abs(a-x)+abs(b-y)<=10:
            check(b-a<y-x and previous.get((a,b),0)==c,"history")
            previous[a,b]=1-c
    return (x,y,h),previous


def collision(wake,phase,orientation,parity):
    (x,y,h),incoming=approach(phase)
    board={}
    for i in range(-10,11):
        for j in range(-10,11):
            if abs(i)+abs(j)>10:
                continue
            a,b=x+i,y+j
            g=j-i
            row=-7+g if orientation==1 else 3-g
            if g>=0:
                board[a,b]=wake[row,(a+parity)%2]
            else:
                board[a,b]=incoming.get((a,b),0)
    check(len(board)==221 and board[x,y]==1,"complete ball")
    u,v=x,y
    history=W[phase-20:phase]
    count={8:0,9:0,21:0}
    while (u,v) in board:
        c=board[u,v]
        board[u,v]=1-c
        word=history+str(c)
        for k in count:
            count[k]+=word[-k:] not in LEGAL[k]
        check(word not in LEGAL[21] and count[21]<200,"all sites until exit are defects")
        history=word[-20:]
        u,v,h=step(u,v,h,c)
    check(count[8]>=12 and count[9]>=13 and count[21]>=27,"interior counts")
    # No new location can occur for the next 21 reads. Outside the ball every
    # previously unknown site is free to choose either colour the first time.
    # For exact minima run each search with the admissible upper bound 22.
    def minimum(k):
        best=22
        nodes=0
        def walk(a,b,h,window,n,cost):
            nonlocal nodes,best
            nodes+=1
            if cost>=best:
                return
            if n==21:
                best=cost
                return
            old=board.get((a,b))
            for c in (0,1):
                if old is not None and c!=old:
                    continue
                board[a,b]=1-c
                z=window+str(c)
                walk(*step(a,b,h,c),z[1:],n+1,cost+(z not in LEGAL[k]))
            if old is None:
                del board[a,b]
            else:
                board[a,b]=old
        walk(u,v,h,history[1-k:],0,0)
        check(best<=21,"extension")
        return best,nodes
    b8,n8=minimum(8)
    b9,n9=minimum(9)
    b21,n21=minimum(21)
    check(count[8]+b8>=16 and count[9]+b9>=18 and count[21]+b21>=44,"charge")
    return (count[21],count[8],count[9],b8,b9,b21,count[8]+b8,count[9]+b9,count[21]+b21,n8+n9+n21)


def actual():
    # The 59-letter turn is W[:32] + the 27-letter bridge at phase 32
    # in the small q<=14 table. Keep the example self-contained.
    body='10110000110110000110000110100001111010000111101000010010000'
    intended=W*70+body+W*40+body+W*33+body+W*70
    x=y=h=0
    board={}
    initial=set()
    word=''
    past=[]
    hit=None
    for j,s in enumerate(intended):
        if j>=105 and hit is not None and j-hit>=105:
            break
        default=int(s) if hit is None else 0
        value=board.get((x,y),default)
        if hit is None and value!=int(s):
            hit=j
            check((x,y) in board and value==1,"actual collision")
            gap=min(abs(a-x)+abs(b-y) for a,b in [(0,0)]+past)
            check(gap>21,"new place")
        if (x,y) not in board and value:
            initial.add((x,y))
        word+=str(value)
        if j>=20 and word[-21:] not in LEGAL[21]:
            past.append((x,y))
        board[x,y]=1-value
        x,y,h=step(x,y,h,value)
    check(hit is not None,"collision present")
    x=y=h=0
    grid=initial.copy()
    for bit in word:
        check(int(bit)==int((x,y) in grid),"independent seed replay")
        grid.symmetric_difference_update([(x,y)])
        x,y,h=step(x,y,h,int(bit))
    return len(initial),hit,gap,word[hit-7:hit+1]


if __name__=="__main__":
    wake=class_colours()
    print("phase side parity | exit N8 N9 | extra8 extra9 extra21 | total8 total9 total21 | nodes")
    for key in product((46,56),(-1,1),range(2)):
        print(*key,*collision(wake,*key))
    print("Actual seed size, hit time, distance to previous centres, 8-gram",*actual())
