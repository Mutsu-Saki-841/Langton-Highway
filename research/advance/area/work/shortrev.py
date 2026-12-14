from short import *
from collections import deque
from functools import lru_cache
def graph(k=10,c=93,limit=2):
    def allowed(s):
        x=y=h=0
        for b in s:
            if (x,y)==(0,-1):return ('0'if b=='1'else'1')
            h=(h+1-2*int(b))%4
            dx,dy=DIRECTIONS[h];x+=dx;y+=dy
        return '01'
    S=[(W*3)[p:p+c]for p in range(104)]
    ids={s:i for i,s in enumerate(S)}
    edges=[]
    for s in S:
        out=[]
        for b in allowed(s):
            v=(b+s)[:c]
            n=0
            for i in range(k,len(v)+1):
                if v[i-k:i]not in F[k]:
                    n+=1
                    if n==limit:
                        v=v[:i];break
            if v not in ids:ids[v]=len(S);S.append(v)
            out.append(ids[v])
        edges.append(out)
    print("V",len(S),sum(map(len,edges)),flush=True)
    return S,edges
def solve(S,edges,k=10,r=12,p=5,q=1):
    n=len(S); cost=[q*int(v[:r]not in F[r])-p*int(v[:k]not in F[k])for v in S]
    labels=[None]*n;labels[:104]=[0]*104
    todo=deque(range(104));inside=set(todo)
    def make(j):
        bits=[]
        while j[1]is not None:
            bits.append(S[j[0]][0]);j=j[1]
        w=''.join(bits);i=j[0];z=W[i:]+W[:i];s=w+z
        v=[sum(s[t:t+l]not in F[l] for t in range(len(w)))for l in (10,11,12)]
        print(v,w,i,'physical',replay(w+z*12)is not None)
    paths=[None]*n
    for i in range(104):paths[i]=(i,None)
    tied=False
    while todo:
        i=todo.popleft();inside.remove(i)
        for j in edges[i]:
            a=labels[i]+cost[j]
            if labels[j]is None or a>labels[j]:
                labels[j]=a;paths[j]=(j,paths[i])
                if a>0:print("failure",end=" ");make(paths[j]);return False
                if a==0 and cost[j]>0 and not tied:
                    print("tie",end=" ");make(paths[j]);tied=True
                if j not in inside:todo.append(j);inside.add(j)
    print("ok",k,r,p,q,max(labels[j] for j in range(n)if cost[j]>0))
    return True
if __name__=='__main__':
 S,E=graph();solve(S,E);solve(S,E,11,12,4);solve(S,E,10,11,2)
