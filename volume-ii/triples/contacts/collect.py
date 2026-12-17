"""Recover the radii of all two- and three-contact cones, in a single worker.

With --exe, generate absent pieces. Without --exe, check and summarize.
"""
from pathlib import Path
import argparse,gzip,hashlib,os,sys,subprocess,time
from collections import Counter
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'all'))
from work import need,plans
parts=(48,4,1)

def extract(d,i,path,exe,folder):
    n,sha=plans[d];step=parts[d]
    want=(d,i,n,step,len(range(i,n,step)))
    tag='input '+sha
    if not path.exists() and exe:
        f=folder/f'd{d}.bin'
        result=subprocess.run([exe.resolve(),f,*map(str,want[:4])],
                capture_output=True,text=True,creationflags=(0x4000 if os.name=='nt' else 0))
        need(result.returncode==0,'radii failed',d,i,result.stderr)
        data=[tag]+result.stdout.splitlines()
    else:data=gzip.decompress(path.read_bytes()).decode('ascii').splitlines()
    need(data[0]==tag and data[-1].startswith('end '))
    *start,T=map(int,data[-1].split()[1:])
    need(tuple(start)==want and T>0,'wrong progression',d,i)
    expected=Counter();seen=Counter()
    for line in data[1:-1]:
        if line.startswith('count '):
            m,k,count=map(int,line.split()[1:])
            need((m,k) not in expected and m in (2,3) and 0<=k<=m)
            expected[m,k]=count
            continue
        need(not expected,'data after counts',d,i)
        m,k,*v,q=map(int,line.split())
        need(q>0 and m in (2,3) and (k==d or (m==3 and k==d+1)))
        need(len(v)==(1 if k==0 else 2 if k==1 else 6))
        need(all(0<=u<1050 for u in v))
        if k==1:need(v[0]>=v[1])
        if k>1:need((v[0]|v[2]|v[4])==2**k-1 and v[::2]==sorted(v[::2]))
        seen[m,k]+=q
    need(len(expected)==7 and seen==expected and seen[2,d]==want[-1] and
         seen[3,d+1]>=22*want[-1],d,i,seen,expected)
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        tmp=path.with_suffix('.new')
        tmp.write_bytes(gzip.compress(('\n'.join(data)+'\n').encode('ascii'),compresslevel=6,mtime=0))
        tmp.replace(path)
    return seen,T
def run(a):
    for d in (2,1,0):
        total=Counter();work=0
        if a.exe:need(hashlib.sha256((a.plans/f'd{d}.bin').read_bytes()).hexdigest()==plans[d][1])
        for i in range(parts[d]):
            name=a.out/f'{d}-{i:02d}.txt.gz'
            stamp=time.monotonic()
            seen,T=extract(d,i,name,a.exe,a.plans)
            total.update(seen);work+=T
            if a.verbose:print(d,i,'%.2f s'%(time.monotonic()-stamp),T,flush=True)
        need(total[2,d]==plans[d][0])
        print('dim',d,'parent steps',work,'counts',sorted(total.items()),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plans',type=Path)
    p.add_argument('--exe',type=Path)
    p.add_argument('--out',type=Path,default=D/'parts')
    p.add_argument('--verbose',action='store_true')
    a=p.parse_args()
    if a.exe and not a.plans:p.error('--exe needs --plans')
    run(a)
