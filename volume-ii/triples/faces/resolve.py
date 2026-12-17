"""Resolve all two-parameter exceptions by uncoupled parallel-box replacements.
Regions not included when starting values are raised have at most one parameter.
"""
from collections import Counter
from pathlib import Path
from math import gcd
import sys,subprocess,os,argparse,hashlib
import run

def need(a,*why):
    if not a:raise RuntimeError(why)

def exceptions(directory,partial=False):
    out={}
    for j in range(run.P):
        p=directory/f'{j:03d}.txt'
        if not p.exists() and partial:continue
        run.read(j,p)
        for s in p.read_text(encoding="ascii").splitlines()[:-1]:
            x=s.split()
            need(x[0]=='C','unresolved pilot',s)
            v=tuple(map(int,x[1:]))
            need(v[:2] not in out,'repeated row')
            if abs(v[-6])!=abs(v[-3]):continue  # see orthogonal.py
            out[v[:2]]=s
    return dict(sorted(out.items()))

def generate(row,exe,dest,stats):
    # q_i denote the old spacing in units of one ordinary insertion.
    def search(u,v,x,y,level):
        need(level<=8,'missing common period',u,v,x,y,row)
        for k in [0,64,192,384]:
            uu=u+(-(-k//x))*x
            vv=v+(-(-k//y))*y
            cmd=f'{uu} {vv} {x} {y} 384 {row}'
            exe.stdin.write(cmd+'\n')
            exe.stdin.flush()
            answer=exe.stdout.readline()
            need(answer,'certificate process failed',cmd)
            r=list(map(int,answer.split()))
            need(len(r)==18 and r[:6]==list(map(int,row.split()[1:3]))+[uu,vv,x,y],'row mismatch')
            if not r[8] or not r[13]:continue
            ax=check_box(r[8:13]);ay=check_box(r[13:18])
            a=ax//gcd(ax,x)
            b=ay//gcd(ay,y)
            stats[(ax,ay)]+=1
            print(*r,file=dest)
            for i in range(a):
                for j in range(b):
                    if i or j:
                        search(uu+i*x,vv+j*y,x*a,y*b,level+1)
            return
        raise RuntimeError(('box search incomplete',u,v,x,y,row))
    search(0,0,1,1,0)

def check_box(box):
    a,b,c,m,n=box
    need(0<a<b<c and (c-b)%4==0 and m>0 and n>0,'box',box)
    return (c-b)//4

def validate(lines,row,proc,stats):
    # Separate tree decoder. Check offsets and divisibility before reading
    # geometric witnesses. No stochastic or finite-grid coverage test.
    g,id0=map(int,row.split()[1:3])
    todo=[(0,0,1,1)]
    while todo:
        u,v,x,y=todo.pop()
        s=next(lines)
        r=list(map(int,s.split()))
        need(len(r)==18 and r[:2]==[g,id0] and r[4:6]==[x,y],r,row)
        U,V=r[2:4]
        need(U>=u and V>=v and (U-u)%x==(V-v)%y==0 and r[6]>=0,r)
        if proc:
            proc.stdin.write(f"{U} {V} {x} {y} 384 {row}\n");proc.stdin.flush()
            need(proc.stdout.readline().strip()==s.strip(),'replay failed',r)
        ax=check_box(r[8:13]);ay=check_box(r[13:18])
        stats[(ax,ay)]+=1
        a=ax//gcd(ax,x);b=ay//gcd(ay,y)
        for q in reversed(range(1,a*b)):
            i,j=divmod(q,b)
            todo.append((U+i*x,V+j*y,x*a,y*b))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('table',type=Path)
    p.add_argument('--boxes',type=Path)
    p.add_argument('--generate',action='store_true')
    p.add_argument('--partial',action='store_true')
    a=p.parse_args()
    rows=exceptions(a.directory,a.partial)
    print("partial" if a.partial else "complete","parallel exceptions",len(rows),flush=True)
    need(not a.generate or a.boxes,'--boxes required to generate')
    k=Counter()
    proc=None
    if a.boxes:
        flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
        proc=subprocess.Popen([a.boxes.resolve()],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                              text=True,encoding='ascii',creationflags=flags)
    try:
        if a.generate:
            with a.table.open("w",encoding="ascii",newline="\n") as f:
                for r in rows.values():generate(r,proc,f,k)
            k=Counter()
        text=a.table.read_text(encoding='ascii')
        it=iter(text.splitlines())
        for r in rows.values():
            validate(it,r,None if a.generate else proc,k)
        need(next(it,None)==None,'unused records')
    finally:
        if proc:
            proc.stdin.close()
            proc.stdout.close()
            need(proc.wait()==0,'child process error')
    print("boxes",sum(k.values()),"periods",sorted(k.items()))
    print('sha256 LF',hashlib.sha256(text.encode('ascii')).hexdigest())
    if not a.boxes:print("Checked residue coverage only, no geometric replay.")
if __name__=='__main__':main()
