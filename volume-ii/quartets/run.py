"""Full four-dimensional scan or structural audit of saved output."""
import sys,os,argparse,subprocess,gzip,time,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter,namedtuple
from plan import need,inputs,raw,ROOT
B=128
TOTAL=13759
Record=namedtuple('Record','parent group item slot rc sites first entry until terminal n9 cuts stats')
def parse(b):
    t,*z=b.split()
    need(t in [b'C',b'P'])
    u=tuple(map(int,z))
    d=3 if t==b'P' else 4
    need(len(u)==8+3*d+40,len(u))
    off=4+3*d
    return Record(d==3,*u[:4],u[4:4+2*d],u[4+2*d:off],*u[off:off+4],
                  tuple(u[i:i+6] for i in range(off+4,off+28,6)),
                  tuple(u[i:i+4] for i in range(off+28,len(u),4)))
def height(a,x,y):
    return (1 if a>0 else -1)*(x+(y if abs(a)==1 else -y))
def classes(w,z):
    x,y=z.sites[-2:]
    for i,(a,m,q,l,_,_) in enumerate(w.cuts):
        h=height(a,x,y)
        if i==z.slot:
            need(l<=h<l+4*q)
            yield a,m+8,q
            if i!=3:yield a,m,q
        elif i!=3:
            need(h<l or h>=l+4*q)
            yield a,m+8*(h>=l+4*q),q
def check(z,patch=False):
    need(z.first==tuple(sorted(set(z.first))) and 0<=z.first[0] and z.first[-1]<z.until)
    need(0<=z.n9<=z.entry<=z.until and z.terminal in (-2,-1,1,2))
    if z.rc:return
    for k,(a,m,q,l,h,count) in enumerate(z.cuts):
        need(a in (-2,-1,1,2) and (1<=q<=512 if patch else q in (1,10)) and l>0 and count>0 and count%2==0)
        for j,(x,y) in enumerate(zip(z.sites[::2],z.sites[1::2])):
            v=height(a,x,y)
            need(v>=l+4*q if m>>j&1 else v<l,z)
        for b,n,p,u,_,_ in z.cuts[:k]:
            if a==b:need(u+4*p<l or l+4*q<u)
        d,g,v,s=z.stats[k]
        need(d>0 and 0<=v<=g<=h and (h-g)%(104*q)==0 and 0<=s<2**64,z)
    need(sum(c[-2] for c in z.cuts)<=z.until)
def read(path):
    return gzip.decompress(path.read_bytes()).splitlines()
def audit(buf,i,plan,fail):
    *data,footer=buf.splitlines()
    s,*v=footer.split();u=tuple(map(int,v))
    need(s==b'end' and u[:3]==(i,TOTAL,B))
    counts=Counter();base=None;exterior=set()
    for line in data:
        z=parse(line);check(z)
        if z.rc:fail.append(line)
        if z.parent:
            if base and not base.rc:need(len(exterior)==22,base.group,len(exterior))
            exterior.clear()
            need(z.item==-1 and z.slot==-1 and z.group==i+counts['parents']*B,z.group)
            q=plan[z.group]
            need(q[3:9]==z.sites and tuple(j for a,m,h,*_ in z.cuts[:3] for j in (a,m,h))==q[9:])
            a,m,h,*_=z.cuts[-1]
            need(m==0 and h==1 and a==z.terminal)
            base=z;no=0;counts['parents']+=1
        else:
            need(z.group==base.group and z.item==no and not base.rc)
            need(z.sites[:6]==base.sites and z.first[:3]==base.first)
            need(0<=z.slot<4 and tuple(classes(base,z))==tuple(c[:3] for c in z.cuts))
            if z.slot==3:exterior.add(z.sites[-2:])
            no+=1;counts['children']+=1;counts['slot'+str(z.slot)]+=1
            counts['mixed']+=any(x[1] for x in z.stats)
        counts['parents_failed' if z.parent else 'children_failed']+=int(z.rc!=0)
        counts['steps']+=z.until
    if base and not base.rc:need(len(exterior)==22)
    need(counts['parents']==len(range(i,TOTAL,B)))
    need(u[3:]==(counts['parents'],counts['children'],len(fail),counts['steps']))
    return counts
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',type=Path,default=ROOT/'records')
    p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int,default=B)
    p.add_argument('--run',type=Path);p.add_argument('--plan',type=Path)
    p.add_argument('--save',type=Path)
    p.add_argument('--jobs',type=int,default=1)
    a=p.parse_args()
    plan=list(inputs())
    if a.run:
        need(a.plan.read_bytes().replace(b'\r\n',b'\n')==raw())
        a.dir.mkdir(parents=True,exist_ok=True)
    def part(i):
        path=a.dir/f'{i:03d}.txt.gz'
        fail=[]
        if a.run and not path.exists():
            t=time.monotonic()
            proc=subprocess.run([a.run.resolve(),a.plan.resolve(),str(i),str(TOTAL),str(B)],check=True,
                  creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name=='nt' else 0,
                  stdout=subprocess.PIPE)
            buf=proc.stdout.replace(b'\r\n',b'\n')
            item=audit(buf,i,plan,fail)
            tmp=path.with_suffix('.partial')
            tmp.write_bytes(gzip.compress(buf,compresslevel=6,mtime=0));tmp.replace(path)
            print(i,round(time.monotonic()-t,1),'s','children',item['children'],'exceptions',
                  item['parents_failed'],item['children_failed'],flush=True)
        else:
            buf=gzip.decompress(path.read_bytes())
            item=audit(buf,i,plan,fail)
        return item,fail,hashlib.sha256(buf).digest()
    total=Counter();failed=[];key=hashlib.sha256()
    with ThreadPoolExecutor(a.jobs) as pool:
        for s,x,b in pool.map(part,range(a.start,a.stop)):
            total.update(s);failed.extend(x);key.update(b)
    print('total',dict(total))
    print('digest',key.hexdigest())
    if a.save:a.save.write_bytes(b''.join(row+b'\n' for row in failed))
    if total['parents']!=TOTAL:print('PARTIAL only.')
    elif failed:print('Additional checks needed.')
    else:print('All four-dimensional families verified.')
if __name__=='__main__':main()
