"""Independent Cartesian replay of the terminal straight exits.

The C++ search tabulates on d,f and spends remaining credits. This program
constructs actual cell maps and performs its own small future DFS.
"""
from collections import Counter
from pathlib import Path
import sys
from replay import W, PHASES, GOOD, step, check


def source(x, y, h, span=100):
    a, b, g = 0, 0, h
    for bit in W:
        a, b, g = step(a, b, g, int(bit))
    check(g == h, "orientation")
    return x-span*a, y-span*b, h


def small_tree():
    count = 0
    floor = 0
    depth = 0
    for phase in PHASES:
        x,y,h = source(0, 0, 0)
        base = 100*W + W[:phase]
        board = {}
        for bit in base:
            board[x,y] = 1-int(bit)
            x,y,h = step(x,y,h,int(bit))
        check((x,y) not in board and W[phase] == "0", "first change")
        board[x,y] = 0
        todo = [(*step(x,y,h,1), base[-6:]+"1", 1, 1, board)]
        floor = min(floor, y-x)
        while todo:
            x,y,h,w,c,t,b = todo.pop()
            count += 1
            floor = min(floor,y-x)
            depth = max(depth,t)
            check(t < 200, "unresolved")
            p = x,y
            for v in ((b[p],) if p in b else (0,1)):
                a = w+str(v)
                q = c + (p not in b and v)
                if a in GOOD and q <= 3:
                    todo.append((*step(x,y,h,v), a[1:], q, t+1, b|{p:1-v}))
    check(floor==0, "negative query")
    print("three credits, successor nodes", count, "depth", depth, "min-f incl zero", floor)


def witness(row):
    *values, old, new = row.split()
    q, H, turn, a, g, phase, rem = map(int, values)
    check((a-g)%2==0 and H%2==a%2 and phase in PHASES, "parity")
    check(len(new)>=312 and new.endswith(3*W) and new[0]=="1", "straight suffix")
    painted = {}
    highest = -10**9
    for first, initial, body in ((True, ((a-g)//2,(a+g)//2,H), old+100*W),
                                 (False, (0, 0, 0), W[:phase]+new)):
        x,y,h = source(*initial)
        seq = 100*W+body
        paid = 0
        for i, ch in enumerate(seq):
            if i >= 7:
                check(seq[i-7:i+1] in GOOD, ("illegal",i))
            if i==10400:
                check((x,y,h)==initial, "source")
            if first and i==10400+len(old):
                check(h==(H+turn)%4, "old output")
            if first or i < len(seq)-312:
                highest = max(highest,y-x)
            bit = int(ch)
            p = x,y
            if p not in painted and i>=10400+(0 if first else phase):
                paid += bit
            check(painted.get(p,bit)==bit, ("repeated colour",p,i))
            painted[p] = 1-bit
            x,y,h = step(x,y,h,bit)
        if first:
            check(paid==q, "first charge")
        else:
            check(h==0 and y-x>highest, "clear straight")
            check(0<=rem<=3 and rem+q+paid==22, "second charge")
    return q, rem, phase, len(new)


if __name__ == "__main__":
    small_tree()
    rows = Path(sys.argv[1] if len(sys.argv)>1 else "straight22.txt").read_text(encoding="ascii").splitlines()
    check(len(rows)==len(set(rows))==18,"witnesses")
    print("charge, residual, phase, length", sorted(Counter(map(witness,rows)).items()))
