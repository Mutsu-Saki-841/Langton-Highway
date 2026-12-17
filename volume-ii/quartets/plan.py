"""Four-parameter family inputs derived from the three-dimensional census.
Only the seed positions and outward directions matter.
"""
import hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
HASH='d2b8212920155f0a985423e1dcdc2abee5c93c5c2ccf488c9c6c35af244a7b12'
def need(x,*y):
    if not x:raise ValueError(y)
def inputs():
    data=(ROOT.parent/'triples'/'table.txt').read_bytes().replace(b'\r\n',b'\n')
    need(hashlib.sha256(data).hexdigest()==HASH)
    for s in data.splitlines():
        if not s.startswith(b'C '):continue
        g,j,_,rc,*x=map(int,s[2:].split())
        need((rc!=0)==((g,j)==(107,53)))
        # In the wave case the first coordinate grows in tens. We retain
        # all ten residue classes, independently shifting the other axes.
        q=10 if rc else 1
        for b in range(q):
            z=x[:6];a=x[6:15]
            gaps=[]
            for i in range(3):
                u,m=a[3*i:3*i+2]
                gaps.extend([u,m,q if i==0 else 1])
                travel=128 if not rc or i!=0 else 140+b
                dx=2*travel*(1 if u>0 else -1)
                for r in range(3):
                    if m>>r&1:
                        z[2*r]+=dx;z[2*r+1]+=dx*(1 if abs(u)==1 else -1)
            yield (g,j,b,*z,*gaps)
def raw():
    rows=list(inputs())
    need(len(rows)==13759)
    return ''.join(' '.join(map(str,r))+'\n' for r in rows).encode('ascii')
if __name__=='__main__':
    data=raw()
    print(data.count(b'\n'),'triple bases',hashlib.sha256(data).hexdigest())
    if len(sys.argv)>1:Path(sys.argv[1]).write_bytes(data)
