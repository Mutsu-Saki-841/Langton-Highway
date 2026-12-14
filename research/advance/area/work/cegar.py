from pathlib import Path
import sys,subprocess,time,array
from functools import lru_cache
from collections import Counter
sys.path.insert(0,'advance/area');sys.path.insert(0,'advance/sharp')
from construct import W,track,play
import optimal as opt
P=Path(__file__).resolve().parent
def graph(forbidden,cap):
    opt.L=cap
    proper={w[i:] for w in forbidden for i in range(1,len(w)+1)}
    finals=set(forbidden)
    @lru_cache(None)
    def prepend(b,known):
        new=b+known
        if new in finals:return None
        while new not in proper:
            new=new[:-1]
            if new in finals:return None
        return new
    opt.finite_filters=lambda:prepend
    e,_,s=opt.graph(include_history=True)
    def match(x):
      a,b=13,cap+1
      while b-a>1:
        k=(a+b)//2
        if x[:k]in opt.GOOD[k]:a=k
        else:b=k
      return a
    data=array.array('i',[len(s)])
    for path,seq in zip(e,s):data.extend([match(seq),len(path),*path])
    (P/'sharp-graph.bin').write_bytes(data.tobytes())
    return s
def violations(w):
    seen={}
    res=set()
    for i,(xy,b)in enumerate(track(w)):
        if xy in seen:
            z,b0=seen[xy]
            if b==b0:res.add(w[z:i+1])
        seen[xy]=(i,b)
    return res
def reduce(F):
    out=[]
    for w in sorted(F,key=lambda w:(len(w),w)):
        if not any(x in w for x in out):out.append(w)
    return set(out)
def run(k,rs,cap,fn):
    F=set(Path('advance/sharp/forbidden.txt').read_text().split())
    if fn.exists():F.update(fn.read_text().split())
    for it in range(60):
        tic=time.process_time()
        seq=graph(F,cap);t0=time.process_time()-tic
        cmd=[str(P/'sharp2.exe'),str(k),'0','0','3',*map(str,rs)]
        result=subprocess.check_output(cmd,cwd=P,text=True)
        (P/f'out-{k}.txt').write_text(result)
        added=set();bad=[];sample={}
        for row in result.splitlines():
            a=row.split()
            if int(a[5])==0:continue
            n,j,p,q=map(int,a[:4]);ids=list(map(int,a[6:]))
            if a[4]=='C':
                w=''.join(seq[i][0]for i in ids)
                s=w*16
            else:
                w=''.join(seq[i][0]for i in ids[:-1])
                s=w+(W*12)[ids[-1]:]
            f=violations(s)
            if f:
                bad.append(j)
                if f&F:raise ValueError((s,f&F))
                added.update(sorted(f,key=lambda a:(len(a),a))[:2])
            sample[j]=(p,q,a[4],bool(f))
        print(it,len(F),len(seq),round(t0,2),round(time.process_time()-tic,2),'failed',bad,'+filters',len(added),'ratio',sample.get(rs[-1]),flush=True)
        if not added:
            for r,v in sample.items():print(r,*v)
            break
        F=reduce(F|added)
        fn.write_text('\n'.join(sorted(F))+'\n')
if __name__=='__main__':
    k=int(sys.argv[1]);cap=int(sys.argv[2])
    rs=list(map(int,sys.argv[3:])) if len(sys.argv)>3 else list(range(k+1,cap+1))
    run(k,rs,cap,P/'more.txt')

