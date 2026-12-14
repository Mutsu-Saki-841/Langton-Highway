from cegar import *
from foldcfg import install
import cegar
install()
P=P/'fold'
cegar.P=P
from fractions import Fraction as Q
import os
from time import perf_counter
import json
U="0010111100001001000011110100"
def counts(word,i,cap=179):
    s=word+(W*4)[i:] if i>=0 else word*10
    out=[0]*(cap+1)
    for j in range(len(word)):
       l=13;h=cap+1
       while h-l>1:
          m=(l+h)//2
          if s[j:j+m]in opt.GOOD[m]:l=m
          else:h=m
       if h<=cap:out[h]+=1
    for j in range(1,cap+1):out[j]+=out[j-1]
    return out
def gettuples(profiles,sparse):
    cost=[]
    names=list(profiles)
    def score(k,r):
       pair=max(((Q(v[r],v[k]),s) for s,v in profiles.items()),key=lambda x:x[0])
       return pair[0]
    for r in range(16,180):
       if sparse and r>=105 and r%10!=0 and r not in range(170,180):continue
       if not sparse or r<=27 or r%5==0 or r>=105:
         for k in range(15,min(21,r)):cost.append((k,r,score(k,r)))
       if r<=105:
          demand=[(k,1/score(k,r))for k in range(21,r+1)]
          for idx,(k,d)in enumerate(demand[:-1]):
             if 0<idx and 2*d==demand[idx-1][1]+demand[idx+1][1]:continue
             if not sparse or k==21 or r%10==0:cost.append((k,r,1/d))
    return cost
def run_all(limit=20,cap=180):
    F={w for w in (P.parent/'moreall.txt').read_text().split() if len(w)<=240}
    if (P/'moreall.txt').exists():F.update((P/'moreall.txt').read_text().split())
    profiles={}
    def add(w,i):
       z=counts(w,i)
       if not z[15]:return
       if z not in profiles.values():profiles[w,i]=z
    for w,i in [(U,-1),(W*3+W[:14],0)]:add(w,i)
    jf=P/'profiles.json'
    if jf.exists():
       for w,i in json.loads(jf.read_text()):add(w,i)
    for turn in range(limit):
       tic=perf_counter()
       seq=graph(F,cap)
       sparse=len(profiles)<10
       queries=gettuples(profiles,sparse)
       inp=''.join(f'{k} {r} {s.numerator} {s.denominator}\n' for k,r,s in queries)
       args=[str(P/'sharp3.exe')]
       print('graph',len(seq),'profiles',len(profiles),'pairs',len(queries),'time',round(perf_counter()-tic,2),flush=True)
       result=subprocess.check_output(args, input=inp, text=True,cwd=P)
       (P/'shape-out.txt').write_text(result)
       added=set();bad=[];cycles=[];fresh=0
       for line in result.splitlines():
          a=line.split();k,r,p,q=map(int,a[:4]);ids=list(map(int,a[6:]))
          if a[4]=='C':
             w=''.join(seq[i][0]for i in ids)
             s=w*14;i=-1
          else:
             w=''.join(seq[i][0]for i in ids[:-1]);i=ids[-1]
             s=w+(W*16)[i:]
          f=violations(s)
          if f:
             if f&F:raise ValueError("already forbidden")
             bad.append((k,r,p,q));added.update(sorted(f,key=lambda s:(len(s),s))[:2])
          else:
             z=counts(w,i)
             if z[r]*q!=z[k]*p:raise ValueError("incorrect slope")
             if i==-1 and z!=counts(U,-1):cycles.append((k,r,w))
             add(w,i);fresh+=1
       print('turn',turn,'time',round(perf_counter()-tic,2),'bad',len(bad),bad[:10],'+filter',len(added),'fresh',fresh,'cycles',len(cycles),cycles[:1],flush=True)
       F=reduce(F|added)
       (P/'moreall.txt').write_text('\n'.join(sorted(F))+'\n')
       jf.write_text(json.dumps(list(profiles)))
       if not result.strip()and not sparse:
          (P/'claims-in.txt').write_text(inp)
          print("Done!");return
if __name__=='__main__':run_all()



