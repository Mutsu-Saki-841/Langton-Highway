"""Build and check the small extra enumeration for the simultaneous threshold.

All calculations except --exe are Python/stdlib. A fresh run with --exe
rebuilds the upper bounds for lengths 11 through 21. The direct and prefix
cases use all masks with max finite onset >= 190000. Standard-cycle branches
below this cutoff are handled by the analytic bound in SHARP.md.
"""
from collections import Counter
from pathlib import Path
import argparse
import csv
import gzip
import subprocess
import tempfile
from witness import require

DATA=Path(__file__).resolve().parents[1]/'data'
T=190000

def tasks():
    todo=[];extra={};seen=Counter()
    with gzip.open(DATA/'shapes.csv.gz','rt',encoding='ascii') as f:
        for r in csv.DictReader(f):
            if r['group']!='4x4' or int(r['max_base_E'])<T:continue
            m=int(r['mask'],16)
            todo.append((0,m,0,0,int(r['direct'])))
            extra[m]=int(r['extra'])
    require(len(extra)==270,'upper masks')
    axes=Counter()
    with gzip.open(DATA/'branches.csv.gz','rt',encoding='ascii') as f:
        next(f)
        for line in f:
            g,m,x,y,e,s,d,dx,dy,c,A,D,n,L,k=line.rstrip().split(',')
            if g!='4x4':continue
            m=int(m)
            if m not in extra:
                require(int(e)<T,'shape peak')
                continue
            x,y,e,A,k=map(int,(x,y,e,A,k))
            h=-x-y-max(i%4+i//4 for i in range(16) if m>>i&1)
            count=(h-256)//(4*k)
            for j in range(1,count+1):
                todo.append((1,m,x+2*j*k,y+2*j*k,0))
            seen[m]+=count
            if e<T:continue
            require(k==1 and int(D)==0 and A%104==0,'exceptional case')
            axes[A]+=1
            for j in range(10):
                todo.append((2,m,x-2*j,y-2*j,e+j*A))
    require(seen==Counter(extra),'prefix count')
    require(axes=={104:9,312:19,416:2,520:1},'large standard branches')
    return todo

def check_table(where,todo):
    amounts=Counter()
    for kind,m,x,y,N in todo:amounts[kind]+=(N if kind==0 else 1)
    rows={};high=Counter()
    with where.open() as f:
        for raw in csv.DictReader(f):
            k,tests,t,r,z,m,x,y=map(int,raw.values())
            require(k in (0,1,2) and tests==amounts[k] and 0<=t<=tests and 5<=r<=21,'row')
            require((k,r) not in rows and z>=-1 and (z==-1)==(t==0),'empty group')
            rows[k,r]=(z,m,x,y)
            high[r]=max(high[r],z)
    require(len(rows)==51,'coverage')
    with (DATA/'long-law.csv').open() as f:
        for r in csv.DictReader(f):
            n=int(r['r'])
            if 11<=n<=21:
                peak=int(r['N_j9_q0'])+75*int(r['d_G'])
                require(max(190000+9*624,high[n])<peak,('upper bound',n))
                print(f'r={n:2}  tested maximum {high[n]:6}  winning value {peak:6}')
    print('PASS. High-onset candidates and ten starts per exceptional ordinary branch.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path)
    p.add_argument('--threads',type=int,default=4)
    p.add_argument('--save',action='store_true')
    o=p.parse_args()
    todo=tasks()
    print('Task groups',dict(Counter(t[0] for t in todo)),flush=True)
    target=DATA/'peaks.csv'
    if o.exe:
        with tempfile.TemporaryDirectory(prefix='ant-peaks-') as tmp:
            src=Path(tmp)/'cases.csv'
            dest=Path(tmp)/'peaks.csv'
            with src.open('w',encoding='ascii',newline='') as f:
                csv.writer(f,lineterminator='\n').writerows(todo)
            subprocess.run([o.exe.resolve(),str(o.threads),src,dest],check=True)
            check_table(dest,todo)
            if o.save:
                target.write_bytes(dest.read_text(encoding='ascii').encode('ascii'))
            else:
                require(target.read_text()==dest.read_text(),'saved maxima')
    elif o.save:
        p.error('--save requires --exe')
    else:
        check_table(target,todo)

if __name__=='__main__':main()
