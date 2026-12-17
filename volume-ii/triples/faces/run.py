"""Lower-dimensional census. Every shard checks a full arithmetic progression."""
import os,sys,re,hashlib,argparse,subprocess,time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

P=512
N=330397
SHA="4a7c1bd7da7ff7f7a796689302bb80ba0700c9ab36ca99bed554c516ee788a28"
pattern=re.compile(r"done (\d+) (\d+) (\d+) (\d+) (\d+) parents=(\d+) corners=(\d+) pilots_missed=(\d+) children=(\d+) split=(\d+) exterior=(\d+) missed_a=(\d+) missed_b=(\d+) longest=(\d+) at=(\d+),(\d+) steps=(\d+) hash=(\d+)")

def check(b,*why):
    if not b:raise ValueError(why)

def read(j,path):
    lines=path.read_text(encoding="ascii").splitlines()
    m=pattern.fullmatch(lines[-1]) if lines else None
    check(m,path,"termination")
    a=list(map(int,m.groups()))
    check(a[:7]==[j,N,P,128,1,len(range(j,N,P)),int(j<506)],path,"indices")
    c=Counter()
    seen=set()
    for line in lines[:-1]:
        t,*v=line.split()
        v=list(map(int,v))
        check(t in ('P','C') and v[0] in range(j,N,P),path,"indices",line)
        k=v[0],v[1] if t=='C' else -1
        check(k not in seen,"repeated",k);seen.add(k)
        if t=='P':
            check(len(v)==12 and v[1]!=0,path,line)
            c['P']+=1
        else:
            check(len(v)==18 and v[3]!=0 and (v[2]==-1)==(v[0]<506),path,line)
            c[int(v[0]>=506)]+=1
    check((c['P'],c[0],c[1])==(a[7],a[11],a[12]),path,"exceptions")
    check(a[10]==22*(a[5]-a[6]-sum(s.startswith('P ') and int(s.split()[1])>=506 for s in lines[:-1])),path,"exterior")
    check(a[8]>=a[9]+a[10] and a[14] in range(j,N,P) and a[13]>0 and a[16]>0,path,"other")
    return a

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--run',type=Path)
    p.add_argument('--plan',type=Path)
    p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int,default=P)
    opt=p.parse_args()
    check(0<=opt.start<opt.stop<=P and opt.jobs>0,'range')
    if opt.run:
        check(opt.plan and hashlib.sha256(opt.plan.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==SHA,'plan mismatch')
        opt.folder.mkdir(exist_ok=True,parents=True)
    def one(j):
        out=opt.folder/f'{j:03}.txt'
        if opt.run and not out.exists():
            t=time.monotonic()
            f=out.with_suffix(".partial")
            flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
            with f.open("wb") as stream:
                status=subprocess.run([opt.run.resolve(),opt.plan.resolve(),str(j),str(N),str(P),"128"],stdout=stream,creationflags=flags)
            if status.returncode!=0:
                print(f'UNRESOLVED shard {j}',flush=True)
                return None
            row=read(j,f)
            f.replace(out)
            print(f'checked {j} in {time.monotonic()-t:.2f}s, {row[8]} cases, exceptions {row[7]+row[11]+row[12]}',flush=True)
            return row
        return read(j,out)
    with ThreadPoolExecutor(opt.jobs) as ex:
        rows=list(ex.map(one,range(opt.start,opt.stop)))
    check(None not in rows,"incomplete regions")
    if len(rows)<P:
        print("partial run only",opt.start,opt.stop);return
    for i,k in enumerate(["parents","two moving","unverified pairs","children","split","exterior",
                          "bulk exceptions","edge exceptions"],5):
        print(k,sum(a[i] for a in rows))
    print("off-strip",sum(a[8]-a[9]-a[10] for a in rows))
    print("longest E at",max(tuple(a[13:16]) for a in rows))
    print("steps",sum(a[16] for a in rows))

if __name__=='__main__':main()
