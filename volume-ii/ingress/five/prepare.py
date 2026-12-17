"""Rebuild the four-contact coordinates using all archived third candidates."""
import argparse,gzip,hashlib,os,subprocess,sys,struct
from pathlib import Path
from filter3 import screened,HERE,need


THIRD = [
    (3243, 'e286c41a4523e80f57d146990a9b0f5a3a5e821f35819d9787cd7c9dcbca545d'),
    (110, '438b9bb274185418292babf39770290870a683d507c65e6c108d5840e466cfc2'),
]


def signature(data):
    need(len(data)%28==0)
    return len(data)//28,hashlib.sha256(data).hexdigest()


def inspect(d,data):
    n,_=signature(data)
    for row in struct.iter_unpack('<14h',data):
        # These checks do not rederive the word. They ensure the two
        # pinned sites are never shifted and every mask has its margin.
        pts=[row[0:2],row[2:4],row[10:12],row[12:14]]
        need(len(set(pts))==4 and all(y<0 for x,y in pts[2:]))
        for j in range(2):
            a,m,c=row[4+3*j:7+3*j]
            if j>=d:
                need(a==m==c==0)
                continue
            need(0<abs(a)<=2 and c>=11 and m in (1,2,3))
            for k,(x,y) in enumerate(pts):
                h=(x+(y if abs(a)==1 else -y))*(1 if a>0 else -1)
                need(h>=c+14 if m>>k&1 else h<=c-11)
        if d==2 and row[4]==row[7]:need(row[5]!=row[8] and row[5]&row[8])
    return n


def read_plans():
    with (HERE/'plans.txt').open(encoding='ascii') as f:
        plans=[(int(n),h) for n,h in (s.split() for s in f)]
    need(len(plans)==3 and all(n>0 and len(h)==64 for n,h in plans))
    return plans


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--exe',type=Path,help='path to compiled next')
    ap.add_argument('--audit',action='store_true')
    a=ap.parse_args()
    a.dest.mkdir(exist_ok=True,parents=True)
    if a.exe:
        inputs=screened(160)
        sizes=[]
        for d,(data,pin) in enumerate(zip(inputs,THIRD,strict=True)):
            n,rem=divmod(len(data),20)
            need(not rem and (n,hashlib.sha256(data).hexdigest())==pin)
            sizes.append(n)
            (a.dest/f'third{d}.bin').write_bytes(data)
        done=subprocess.run([str(a.exe.resolve()),str(a.dest.resolve()),'160','172','0',str(max(sizes)),'2'],
                            check=True,stdout=subprocess.PIPE,creationflags=(
                            subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
                            if os.name=='nt' else 0)
        report=done.stdout.decode('ascii')
        print(report,end='')
        groups=report.splitlines()[-1].split()
        need(groups[0]=='groups' and list(map(int,groups[1:3]))==sizes
             and groups[-2:]==['unresolved','0'])
    for d,expected in enumerate(read_plans()):
        path=a.dest/f'd{d}.bin'
        data=(path.with_suffix('.tmp') if a.exe else path).read_bytes()
        sig=signature(data)
        need(sig==expected)
        if a.audit:inspect(d,data)
        print('plans',d,*sig,flush=True)
        if a.exe:path.write_bytes(data)


if __name__=='__main__':main()
