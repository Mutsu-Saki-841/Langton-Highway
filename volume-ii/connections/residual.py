"""Check residual perturbations against the old incoming wake after a reversal.

The original check allowed four imports. Budgets 20 and 21 leave five and six.
This implementation uses an explicit stack with a separate overlay per branch.
"""
from collections import defaultdict
import argparse
from replay import W, GOOD, PHASES, step, check


def class_colours():
    # Translate every representative to y=0 or 1 by a whole number of periods.
    records=defaultdict(list)
    x=y=h=0
    levels=[]
    for i,ch in enumerate(W):
        d=x+y
        levels.append(y-x)
        a=y%2
        records[d,a].append((i+104*((a-y)//2),int(ch)))
        x,y,h=step(x,y,h,int(ch))
    check(set(records)=={(d,p) for d in range(-7,4) for p in range(2)},'all classes')
    wake={}
    for key,hits in records.items():
        bits=[b for i,b in sorted(hits)]
        check(bits==[i%2 for i in range(len(bits))],'alternation')
        wake[key]=1-bits[-1]
    masks=''.join(str(wake[d,0]+2*wake[d,1]) for d in range(-7,4))
    check(masks=="32201121123",'wake')
    print('Row masks',masks)
    records=[]
    top=max(levels)-4
    for p,f in enumerate(levels):
        if f>top:
            records.append(p)
            top=f
    check(records==[45,46,55,56] and set(records).isdisjoint(PHASES),'strict records')
    print("Strict records",records)
    return wake


def alternatives():
    board={}
    x,y,h=14,-14,0
    for j,c in enumerate(7*W+W):
        b=int(c)
        check(board.get((x,y),b)==b,'outgoing history')
        if j>=728:
            check(board.get((x,y),0)==b,'free standard prediction')
            code=(8*W)[j-7:j]
            if (x,y) not in board and code+'1' in GOOD:
                check(b==0,'first change')
                yield j-728,(x,y,h),code,board.copy()
        board[x,y]=1-b
        x,y,h=step(x,y,h,b)


def test(offset,parity,allowance,choices,wake):
    nodes=depth=0
    low,high=1000,-1000
    for phase,p,code,known in choices:
        x,y,h=p
        check((x,y) not in known and (offset-x-y,(parity-y)%2) not in wake,'overlap')
        # The first site is charged and forced black. History is updated at
        # each child by taking a new map of changes, independent of the C tree.
        todo=[(*step(x,y,h,1),code[1:]+'1',{(x,y):0},1,1)]
        nodes+=1
        low=min(low,y-x)
        high=max(high,y-x)
        while todo:
            x,y,h,code,local,n,c=todo.pop()
            nodes+=1
            low=min(low,y-x)
            high=max(high,y-x)
            depth=max(depth,n)
            check(n<400 and y-x>=-20,'depth or clearance')
            colour=local.get((x,y),known.get((x,y),wake.get((offset-x-y,(parity-y)%2))))
            for b in [0,1]:
                if colour is not None and b!=colour:
                    continue
                new=c+(colour is None and b==1)
                if new<=allowance and code+str(b) in GOOD:
                    todo.append((*step(x,y,h,b),code[1:]+str(b),local|{(x,y):1-b},n+1,new))
    print(offset,parity,depth,low,high,nodes)
    return nodes


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--cap",type=int,choices=[20,21],default=20)
    cap=parser.parse_args().cap
    choices=list(alternatives())
    check([p for p,*_ in choices]==PHASES,'all phases')
    wake=class_colours()
    print('Offset parity max-length min-f max-f nodes')
    offsets=list(range(-16,-2*cap+12,-2))
    if cap==21:
        # Positive shift +14 has old intercept +10. It actually uses all
        # 21 imports at closure, but the relaxation still closes with six.
        offsets.append(10)
    print('Total',sum(test(d,b,cap-15,choices,wake) for d in offsets for b in (0,1)))
