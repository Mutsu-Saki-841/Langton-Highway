"""The two remaining ways that a third fresh site leaves two free parameters."""
from pathlib import Path
import sys,csv,gzip,io,hashlib
from collections import Counter
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root))
import parents

def rays(d):
    rows=(d/'parents.csv').read_bytes().replace(b'\r\n',b'\n')
    children=gzip.decompress((d/"children.csv.gz").read_bytes()).replace(b"\r\n",b"\n")
    parents.require(hashlib.sha256(rows).hexdigest()=="4ee2c0f1ca0a534c6d75e75bdb4562a4addda876a977662b7f00e40d9ce39be0")
    parents.require(hashlib.sha256(children).hexdigest()=="c883c9110e916669dd0fcd0dc3a51029d46b6a161f5384b5a96b6a3056a2f7fe")
    pa={r['t1']:r for r in csv.DictReader(io.StringIO(rows.decode('ascii')))}
    c=Counter()
    for t,_,x,y,k in csv.reader(io.StringIO(children.decode('ascii'))):
        if t=='t1':continue
        r=pa[t]
        if not int(r["c"]) and k=="l":
            a=(1 if r["dx"]==r["dy"] else 2)*(1 if int(r["dx"])>0 else -1)
            m=2
        elif int(r["c"]) and k in ('L','R'):
            a=-1
            m=1 if k=='L' else 3
        else:
            continue
        c[k]+=1
        yield (int(r['x1']),int(r['y1']),int(x),int(y),a,m)
    parents.require(c=={'l':44792,'L':1130,'R':24897})

def offset(p,a,m,n):
    r=list(p)
    for j in range(2):
        if m>>j&1:
            dx=2*n*(1 if a>0 else -1)
            r[2*j]+=dx
            r[2*j+1]+=dx if abs(a)==1 else -dx
    return tuple(r)

def inputs(d):
    raw=(root/'parents.txt').read_bytes().replace(b'\r\n',b'\n')
    parents.require(hashlib.sha256(raw).hexdigest()=="b381232d1c36168d962a2f73a5411b6989b4b83b15be78c67b610a30d3fd0cc8")
    q=[tuple(map(int,x.split())) for x in raw.splitlines()]
    yield from q
    for t in rays(d):
        yield (*t,0,0)
    for r in q:
        p=r[:4]
        a,m,b,j=r[4:]
        for k in range(256):
            yield (*offset(p,a,m,k),b,j,0,0)
            # When the second parameter is small the first one starts at 256.
            yield (*offset(offset(p,b,j,k),a,m,256),a,m,0,0)

def main():
    if len(sys.argv) not in (2,3):
        raise SystemExit('usage: python -B plan.py output.txt [pair-audit-directory]')
    data=bytearray()
    n=0
    for p in inputs(Path(sys.argv[2]) if len(sys.argv)>2 else parents.BASE):
        data+=(" ".join(map(str,p))+"\n").encode("ascii")
        n+=1
    parents.require(n==506+70819+506*512)
    print(f"{n} rows sha256 {hashlib.sha256(data).hexdigest()}")
    Path(sys.argv[1]).write_bytes(data)

if __name__=='__main__':main()
