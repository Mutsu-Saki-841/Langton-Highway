"""Cycle histogram spans of the nine-letter graph."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'local'))
import bounded as d,locality as l
from ports import W,replay,need
import math
from collections import Counter,defaultdict
from functools import lru_cache
from fractions import Fraction

def graph(k=9):
    out,rev=d.digraph(set(d.physical_words(k,150)))
    return out,rev
DIM=51
BASE=9
def diff(a,b):return tuple(x-y for x,y in zip(a,b))
def pivot(row):return next((j for j,x in enumerate(row)if x),len(row))
def rank(rows,vals=False):
    m={};ids=[]
    for j,v in enumerate(rows):
        u=list(v)
        while True:
            p=pivot(u)
            if p==len(v):break
            if p not in m:
                m[p]=u
                ids.append(j)
                break
            c=m[p]
            u=[a*c[p]-b*u[p]for a,b in zip(u,c)]
            mg=math.gcd(*u)
            if mg>1:u=[x//mg for x in u]
    if vals:return ids,sorted(m)
    return len(m)
def best(word):
    return next(i-1 for i in range(9,150)if word[:i]not in W*3)
def unit(x):
    return tuple(int(i==x)for i in range(BASE,BASE+DIM))
def circ(w):
    s=(w*(150//len(w)+3))
    c=Counter(best(s[i:i+149])for i in range(len(w)))
    return tuple(c[i]for i in range(BASE,BASE+DIM))
def span(out,G):
    start=min(G)
    todo=[start]
    dist={start:(0,)*DIM}
    rows=set()
    lengths={}
    for v in todo:
        a=list(dist[v])
        a[best(v)-BASE]+=1
        for u in sorted(out[v]):
            if u not in G:continue
            if u not in dist:
                dist[u]=tuple(a);todo.append(u)
            else:rows.add(diff(a,dist[u]))
    return sorted(rows)
def compute():
    a,b=graph(9)
    C=sorted((g for g in d.components(a,b)if len(g)>1),key=len)
    print('cycles',list(map(len,C)),flush=True)
    H=C[2]
    rows=span(a,H)
    need([len(g)for g in C]==[24,104,34712])
    need(C[0]==l.factors(l.T,149) and C[1]==l.factors(l.W,149))
    need(all(v not in a[v]for v in a))
    need(all(len([u for u in a[v]if u in g])==1 for g in C[:2] for v in g))
    need((min(map(best,H)),max(map(best,H)))==(9,59))
    need(rank(rows)==9)
    print('rank alone',len(rows),rank(rows,True),flush=True)
    t=circ(l.T)
    print('rank with T',rank(rows+[t],True),flush=True)
    need(rank(rows+[t])==10)
    for x in rank(rows,True)[0]:
        u=rows[x]
        print(x,sum(u),[(i+9,a)for i,a in enumerate(u)if a])
    return a,b,C
if __name__=='__main__':
    compute()
    print('PASS')
