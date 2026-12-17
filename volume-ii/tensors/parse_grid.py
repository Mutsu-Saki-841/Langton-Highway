"""Rebuild just the two finite graphs needed in GRID.md.
Independent traversal with the same words and transition conventions as
Langton-Highway/research/advance/language/ten.py (see GRID.md for credit).
"""
from check import U, W, A, B, STEPS, factors, trace, failures, need
from grid import T
from collections import Counter
import sys
sys.setrecursionlimit(12000)

def graph(k):
    out={}
    board={}
    good=factors(k)
    def walk(w,x,y,h):
        if len(w)==150:
            out.setdefault(w[:-1],set()).add(w[1:])
            out.setdefault(w[1:],set())
            return
        last=board.get((x,y))
        for c in ('01' if last is None else str(1-last)):
            if len(w)>=k-1 and w[1-k:]+c not in good:
                continue
            board[x,y]=int(c)
            j=(h+1-2*int(c))%4
            dx,dy=STEPS[j]
            walk(w+c,x+dx,y+dy,j)
        if last is None: board.pop((x,y),None)
        else: board[x,y]=last
    walk('',0,0,0)
    return out

def cycles(out):
    # Tarjan, retaining the nontrivial and loop components only.
    number={};low={};stack=[];active=set();cc=[]
    def visit(x):
        number[x]=low[x]=len(number)
        stack.append(x)
        active.add(x)
        for y in out[x]:
            if y not in number:
                visit(y)
                low[x]=min(low[x],low[y])
            elif y in active:
                low[x]=min(low[x],number[y])
        if number[x]==low[x]:
            here=set()
            while True:
                v=stack.pop()
                here.add(v)
                active.remove(v)
                if v==x:break
            if len(here)>1 or x in out[x]:cc.append(here)
    for x in out:
        if x not in number:visit(x)
    return sorted(cc,key=len)

def simple(out,G,word):
    period=word*(2+150//len(word))
    for i in range(len(word)):
        x=period[i:i+149]
        need(x in G and out[x]&G=={period[i+1:i+150]})

def folded(out,G):
    phase={}
    stack=[(min(x for x in G if len(out[x]&G)>1),0)]
    need(A=='1'+B[75:] and B[0]=='0')
    while stack:
        x,i=stack.pop()
        if x in phase:
            need(phase[x]==i)
            continue
        phase[x]=i
        for y in out[x]&G:
            if y[-1]==B[i]:
                stack.append((y,(i+1)%102))
            else:
                need(i==0 and y[-1]=='1')
                stack.append((y,75))
    need(phase.keys()==G)
    return phase

def local(pt,pose):
    x,y=pt
    a,b,h=pose
    x-=a;y-=b
    for _ in range(h):x,y=-y,x
    return x,y

def check_w_to_h(z,link):
    # A partial final B, or a partial final A, is charged to the bounded suffix.
    if link.endswith(B):link=link[:-102]
    need(link.endswith(A))
    while link.endswith(A):link=link[:-28]
    need(link=='11')
    v=z+link
    for p in range(1,7):
        u=v+A*p+B+A*p
        need(failures(u))
    vp=trace(v)[0]
    pt,= [z for z in trace(v)[1] if local(z,vp)==(1,1)]
    need(trace(v)[1][pt][-1]==(len(v)-94,'0'))
    need((pt,len(v)-94,len(u)-76) in failures(u))

def fold_visits():
    need(trace(A)[1][-2,0]==[(4,'0')])
    need(trace(A)[1][-2,-4][0]==(20,'0'))
    need(trace(B)[1][3,11][0]==(94,'0'))
    need(trace(B)[1][0,2]==[(32,'0')])
    need(trace(B)[1][1,9][0]==(82,'0'))
    need(trace(A)[1][0,-2][0]==(8,'0'))
    need(all(y<4 for x,y in trace(B)[1] if x==-2))

def check(k):
    out=graph(k)
    cc=cycles(out)
    summary=(len(out),sum(map(len,out.values())),[len(G) for G in cc])
    print('k',k,'vertices, edges, cyclic component sizes',summary)
    if k==13:
        need(summary==(732,735,[28,104]))
        simple(out,cc[0],U)
        simple(out,cc[1],W)
        return
    need(summary==(6501,6605,[24,104,366]))
    simple(out,cc[0],T)
    simple(out,cc[1],W)
    phase=folded(out,cc[2])
    which={v:i for i,G in enumerate(cc) for v in G}
    q=Counter()
    def travel(x,v,w):
        if v not in which:
            for y in out[v]: travel(x,y,w+y[-1])
            return
        i,j=which[x],which[v]
        need(i<j)
        q[i,j]+=1
        if i==1 and j==2:
            m=phase[v]
            check_w_to_h(x,w+(B[m:] if m else ''))
    for x in which:
        for y in out[x]-cc[which[x]]:
            travel(x,y,y[-1])
    need(q=={(0,1):2,(0,2):12,(1,2):4})
    print('links T-W, T-H, W-H:',q[0,1],q[0,2],q[1,2])

if __name__=='__main__':
    fold_visits()
    check(10)
    check(13)
    print('OK')
