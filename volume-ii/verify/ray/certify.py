"""Verify archived words without using the search executable.
The .cpp checker scans every suffix and its initial cost; the independent
one-seal series through q=22 is also required to match coefficient by coefficient.
"""
from pathlib import Path
import subprocess,sys,os,hashlib,argparse
from itertools import product
from collections import Counter
from run import W,ROOT,each,earlier,need

def oldwords():
    for i in range(3):yield from earlier(ROOT.parent/'q22',i)
def burst(p,u):
    w=W[-20:]+W[:p]+u.decode()
    b=len(w)
    while b and w[b-1]==W[(b-1-len(w))%104]:b-=1
    need(b>0)
    return b-20
def double(labels):
    rows=Counter()
    for (p,h,q,u),(v,t,r,w) in product(labels,repeat=2):
        if q+r>24:continue
        need(h in (0,3) and t in (0,3))
        rows[q+r,4200+p+len(u)+728+burst(v,w)]+=1
    need(Counter(dict((i,sum(a for (q,b),a in rows.items() if q==i)) for i in [22,24]))=={22:1,24:20})
    need(rows[22,4949]==1)
    return rows
def evaluate(a,ss):
    labels=[];n=0
    cache=bytearray()
    seen=set()
    # Only two aligned waves need explicit combination. Seals are unique
    # by first different bit, full word and the earliest-seal test in C++.
    with subprocess.Popen([a.exe.resolve()],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
             creationflags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0) as child:
        for p,h,q,u in ss:
            n+=1
            if q<=13:labels.append((p,h,q,u))
            need(u.count(48)+u.count(49)==len(u))
            sig=hashlib.sha256(bytes([p])+u).digest()
            need(sig not in seen,'duplicate')
            seen.add(sig)
            cache.extend(f'{p} {h} {q} '.encode()+(u or b'-')+b'\n')
            if len(cache)>1000000:
                child.stdin.write(cache);cache.clear()
        out=child.communicate(input=bytes(cache))[0].replace(b'\r\n',b'\n').decode('ascii')
        need(child.returncode==0)
    need(out.startswith('leaves '+str(n)+'\n'))
    pre,table=out.split('q,E0,multiplicity\n')
    body=[tuple(map(int,x.split(','))) for x in table.splitlines()]
    need(sum(a for q,e,a in body)==n)
    if not a.partial:
        rows='q,E0,multiplicity\n'+''.join(f'{q},{e},{m}\n' for q,e,m in body if q<=22)
        need(rows==(ROOT.parent/'E-series.csv').read_text(encoding='ascii'))
        need(len(labels)==11)
    cases=double(labels) if len(labels)==11 else {}
    hs=pre.split('interval ')[0]
    print(hs,end='')
    exceptions=[s for s in pre.splitlines() if s.startswith('exception')]
    print("exceptions",len(exceptions))
    print("one-seal coefficients",len(body),'total',n)
    print("two-seal coefficients",len(cases),'total',sum(cases.values()))
    for m in (44,45,46):
        for t in (10000,10**6):
            z=1+sum(a*(1+(t-e)//104) for q,e,a in body if q+22<=m and t>=e)
            z+=sum(a*((t-e)//104+1)*((t-e)//104+2)//2 for (q,e),a in cases.items() if q+22<=m and t>=e)
            print('M',m,'E<=',t,'words',z)
    for key,val in [('seal.txt',hs+''.join(t+'\n' for t in exceptions)),
            ('segments.txt',''.join(t[9:]+'\n' for t in pre.splitlines() if t.startswith('interval '))),
            ('series.csv','parameters,q,E0,multiplicity\n'+''.join(f'1,{q},{e},{m}\n' for q,e,m in body)
                       +''.join(f'2,{q},{e},{m}\n' for (q,e),m in sorted(cases.items())))]:
        b=val.encode('ascii')
        print(key,hashlib.sha256(b).hexdigest())
        if a.make:
            a.out.mkdir(exist_ok=True,parents=True)
            (a.out/key).write_bytes(b)
        else:need((a.out/key).read_text(encoding='ascii')==val,key)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('exe',type=Path)
    p.add_argument('--old',action='store_true')
    p.add_argument('--partial',action='store_true')
    p.add_argument('--dir',type=Path,default=ROOT/'q24')
    p.add_argument('--make',action='store_true')
    p.add_argument('--out',type=Path,default=ROOT)
    a=p.parse_args()
    if a.old or a.partial:
        need(a.out.resolve()!=ROOT.resolve())
        print('Diagnostic subset.' if a.partial else 'Through q=22 only.')
    else:
        from run import inspect,read
        for i in range(1024):inspect(read(a.dir/f'{i:04d}.txt.gz'),24,i,1024)
    evaluate(a,oldwords() if a.old else each(a.dir))
if __name__=='__main__':main()
