"""Run independent low-priority processes, one per arithmetic progression.
Without --exe audit existing shards. The auxiliary large input can be rebuilt
with plan.py. A shard that hit a guard is never counted as complete.
"""
import os,hashlib,subprocess,sys,time,argparse,re,struct
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter

plans=[
  (2274567,'f2885d5c388e17f7db71d387f0f0f0e4165c1884ff3f159e055c20449f9d682c'),
  (82675,'313a0a713da4f3db2ce8c124d3a9f1bc27713ea4cab5568ec74f23f438ef3628'),
  (506,'fade68f3e55434f8e81a4ed8f7e39493510c163b03e48571a185d9221ce9eea9')]
def need(b,*w):
    if not b: raise ValueError(w)

def points(lines,a,j):
    m=re.fullmatch(r'points (\d+) (\d+) (\d+) rows=(\d+) cases=(\d+) pre=(\d+) work=(\d+) unresolved=(\d+) worst=(\d+) at=(\d+),(\d+),(-?\d+),(-?\d+),(\d+) hash=(\d+)',lines[-1])
    need(m,'output',lines[-1])
    x,n,d,t,c,p,w,u,b,g,i,y,z,e,h=map(int,m.groups())
    need((x,n,d)==(j,a.n,a.parts) and len(range(x,n,d))==t,'shard',j)
    need(g in range(x,n,d) and i+e==b and 0<e<=800000 and 0<b<=w+p,'example',j)
    need(u==len(lines)-1 and t<=c<=p and w<c*800001,'totals',j)
    for line in lines[:-1]:
        v=line.split()
        need(v[0]=='U' and len(v)==10 and int(v[1]) in range(x,n,d),'exception',j,line)
    return Counter(rows=t,finite=c,pre=p,work=w,unresolved=u), (b,g,i,y,z,e),h

def main():
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('kind')
    q.add_argument('folder',type=Path)
    q.add_argument('parts',type=int)
    q.add_argument('--exe',type=Path)
    q.add_argument('--plans',type=Path)
    q.add_argument('--jobs',type=int,default=1)
    q.add_argument('--start',type=int,default=0)
    q.add_argument('--stop',type=int)
    a=q.parse_args()
    if a.stop is None:a.stop=a.parts
    if a.kind=='points':
        d,parse,extra=0,points,[]
    else:
        import shapes
        d,parse,extra=shapes.mode(a.kind)
    a.n,sha=plans[d]
    need(0<=a.start<a.stop<=a.parts<=a.n and a.jobs>0)
    if a.exe:
        parent=a.plans/f'd{d}.bin'
        need(hashlib.sha256(parent.read_bytes()).hexdigest()==sha,'input digest')
        a.folder.mkdir(parents=True,exist_ok=True)
    def verify(j):
        path=a.folder/f'{j:04d}.txt'
        if a.exe and not path.exists():
            temp=path.with_suffix('.partial')
            st=time.monotonic()
            flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
            with temp.open('wb') as s:
                code=subprocess.run([a.exe.resolve(),parent.resolve(),str(j),str(a.n),str(a.parts),*extra],stdout=s,creationflags=flags).returncode
            if code:
                print('FAILED',j,'code',code,flush=True);return None
            ans=parse(temp.read_text(encoding='ascii').splitlines(),a,j)
            temp.replace(path)
            print('checked',j,round(time.monotonic()-st,2),'s','unresolved',ans[0]['unresolved'],flush=True)
            return ans
        return parse(path.read_text(encoding='ascii').splitlines(),a,j)
    with ThreadPoolExecutor(a.jobs) as ex:
        rows=list(ex.map(verify,range(a.start,a.stop)))
    need(None not in rows,'missing shards')
    if len(rows)!=a.parts:print('Partial run.',a.start,a.stop);return
    c=Counter();h=0
    for r,val,x in rows:c.update(r);h+=x
    need(c['rows']==a.n)
    print(a.kind,a.parts,'parts')
    for k in sorted(c):print(k,c[k])
    print('maximum',*max(t[1] for t in rows))
    print('check sum',h%(1<<64))
    if c['unresolved']:print('Unresolved cases require independent certificates.')
    else:print('All shard counts and progressions checked.')
if __name__=='__main__':main()
