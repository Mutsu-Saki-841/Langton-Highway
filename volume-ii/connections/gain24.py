"""Replay the axial closures and compare projections with the older Python calculation."""
from pathlib import Path
import argparse,sys,subprocess,os,hashlib
from collections import Counter
HERE=Path(__file__).resolve().parent
RAY=HERE.parent/'verify'/'ray'
sys.path.insert(0,str(RAY))
from run import each,earlier,inspect,read,need


def old():
    for j in range(3):yield from earlier(RAY.parent/'q22',j)


def replay(exe,rows):
    n=Counter()
    sig=hashlib.sha256()
    with subprocess.Popen([exe.resolve()],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
               creationflags=(subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS)
               if os.name=='nt' else 0) as child:
        buf=bytearray()
        for p,h,q,u in rows:
            if h not in (0,2): continue
            n[h,q]+=1
            buf+=f'{p} {h} {q} '.encode('ascii')+(u or b'-')+b'\n'
            if len(buf)>=2**20:
                sig.update(buf)
                child.stdin.write(buf);buf.clear()
        sig.update(buf)
        data=child.communicate(input=bytes(buf))[0].decode('ascii')
        need(child.returncode==0)
    a,_,*lines=data.splitlines()
    need(a.split()==['single',str(sum(n.values()))])
    table={};double={}
    for line in lines:
        if line.startswith('pair '):
            q,c,*v=map(int,line.split()[1:])
            double[q]=(c,*v)
        else:
            h,q,c,*v=map(int,line.split())
            need(len(v)==8 and c==n[h,q] and (h,q) not in table and
                 all(1<=x<=sum(n.values()) for x in v[4:]))
            table[h,q]=(c,*v[:4])
    need(len(table)==len(n))
    print('input records, only straight and reversing',sig.hexdigest())
    print(data.strip())
    return table,double


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('exe',type=Path)
    ap.add_argument('--dir',type=Path,default=RAY/'q24')
    ap.add_argument('--old',action='store_true')
    ap.add_argument('--partial',action='store_true')
    a=ap.parse_args()
    if not a.old and not a.partial:
        files={f'{j:04d}.txt.gz' for j in range(1024)}
        need({f.name for f in a.dir.glob('*.txt.gz')}==files)
        for i in range(1024):inspect(read(a.dir/f'{i:04d}.txt.gz'),24,i,1024)
    t,d=replay(a.exe,old() if a.old else each(a.dir))
    if a.partial:
        print('PARTIAL.');return
    v={}
    for line in (HERE/'arm_gain22.txt').read_text(encoding='ascii').splitlines():
        if line.startswith(('0 ','2 ')):
            h,q,*b=map(int,line.split());v[h,q]=tuple(b)
    need({q:r[0] for q,r in d.items()}=={22:1,24:6})
    for k,y in v.items():
        c,*z=t[k]
        if k==(0,22):
            c+=d[22][0];z=list(map(max,z,d[22][1:]))
        need(y==(c,*z),'older replay',k,y,c,z)
    need(set(v)=={k for k in t if k[1]<=22})
    print('Through 22, the counts and all four gains agree with the Python replay.')
    if not a.old:
        for cap in (23,24):
            turn=[v[1:] for (h,q),v in t.items() if h==2 and q<=cap]
            arm=[v[1:] for (h,q),v in t.items() if q<=cap]+[v[1:] for q,v in d.items() if q<=cap]
            print('cap',cap,'reverse unrestricted',*[max(r[i] for r in turn) for i in (2,3)],
                  'both arm',*[max(r[i] for r in arm) for i in (0,1)])
if __name__=='__main__':main()
