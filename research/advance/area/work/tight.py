from allfold import *
def family():
 data=list(map(tuple,json.loads((P/'final.json').read_text())))
 data.append(((opt.Y*2+opt.Q)[:-79],16))
 return data
def info():
 labels=family()
 values=[counts(*e,cap=180)for e in labels]
 return labels,values
def demand(V):
 def pair(k,r):
    scores=[Q(v[r],v[k])for v in V]
    best=max(scores)
    strict=(scores.index(best)==0 and scores.count(best)==1)
    return 1/best,strict
 for r in range(15,180):
   for l,h in [(14,min(r,20)), (21,min(r,105))]:
    if l==21 and r>105:continue
    vals=[pair(k,r)for k in range(l,h+1)]
    for j,(z,strict) in enumerate(vals):
       if j>0 and j<len(vals)-1 and z*2==vals[j-1][0]+vals[j+1][0] and not strict:continue
       if l+j==r:continue
       yield l+j,r,z.denominator,z.numerator,int(strict)
 for k in (14,20):
    yield k,179,1,k-8,2
def calls(F,V,cmds=None):
 tic=perf_counter()
 seq=graph(F,180)
 if not cmds:cmds=list(demand(V))
 print('graph',len(seq),'tests',len(cmds),'strict',sum(a[4]==1 for a in cmds),'time',round(perf_counter()-tic,2),flush=True)
 inp=''.join(' '.join(map(str,x))+'\n' for x in cmds)
 res=subprocess.check_output([str(P/'certfast.exe')],input=inp,text=True,cwd=P)
 (P/'cert-bad.txt').write_text(res)
 more=set();ties=[];bad=[];ex=[]
 for line in res.splitlines():
    a=line.split();k,r,p,q,action=map(int,a[:5]);ids=list(map(int,a[6:]))
    w=''.join(seq[i][0]for i in ids[:-1]);i=ids[-1]
    s=w+(W*16)[i:]
    f=violations(s)
    if f:
       if f&F:raise ValueError("already banned")
       more.update(sorted(f,key=lambda s:(len(s),s))[:2]);bad.append((k,r,a[5]))
    else:
       if a[5]=='tie':ties.append((k,r,w,i))
       else:ex.append((k,r,p,q,action,w,i))
 print('time',round(perf_counter()-tic,2),'bad',len(bad),bad[:8],'ties',len(ties),[(k,r)for k,r,w,i in ties][:5],'ex',len(ex),ex[:1],flush=True)
 return more,ties,ex
if __name__=='__main__':
 labels,V=info()
 F=set((P/'moreall.txt').read_text().split())
 print('fn',len(F),'max',max(map(len,F)),'models',len(V),flush=True)
 more,ties,ex=calls(F,V)
 (P/'ties.json').write_text(json.dumps(ties))
 (P/'new.json').write_text(json.dumps(sorted(more)))

