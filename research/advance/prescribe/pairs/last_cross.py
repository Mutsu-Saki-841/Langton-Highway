"""Run the independent last-width check on a stream from record.py."""
import argparse,subprocess,sys
from tempfile import TemporaryDirectory
from pathlib import Path
from last import threshold,eventual,BOUND,floor_for,tradeoffs
from pair_query import BLANK,require,best,witness
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent.parent/'prices'))
sys.path.insert(0,str(HERE.parent.parent/'spectrum'))
from query import best as entry
from three import check
from exact import records
S=13222

def build(raw,program):
    with TemporaryDirectory()as root:
        data=Path(root)/'short.txt'
        other=Path(root)/'cross.txt'
        high=[]
        with data.open('w',encoding='ascii')as f:
            for r in range(5,610):
                if r<=10:
                    a=records(r)
                    cost=[1 if n in a[1]else 2 if n in a[2]else 3 for n in range(211,S)]
                    high.extend((r,n)for n in a[1]if n>=S)
                    print((199,885,1718,2850,3794,4542)[r-5],*cost,file=f)
                else:
                    print(BLANK[min(r-11,len(BLANK)-1)],file=f)
            print(len(high),file=f)
            for r,n in high:print(r,n,file=f)
        subprocess.run([str(program.resolve()),str(raw.resolve()),str(data),str(other)],check=True)
        a=[tuple(map(int,s.split()))for s in other.read_text().splitlines()]
        q=[(n,*threshold(n)) for n in range(211,BOUND)if n<S or threshold(n)[0]==1]
        if q!=a:
            print(len(q),len(a),[(x,y)for x,y in zip(q,a)if x!=y][:15])
            raise RuntimeError('last cost disagreement')
        print('agreed independently on every stored row from 211 on')

def checks():
    for n in [*range(BOUND,BOUND+208),*(10**30+j for j in range(208))]:
        m,r=threshold(n)
        check(m==entry(n)['minimum'])
        if m==1:
            check(witness(r,n)['mass']==1 and witness(r-1,n)['mass']!=1)
        else:
            check(witness(r,n)['mass']==2 and witness(r-1,n)['mass']==1)
    print('416 extended pairs of thresholds agree')
    a=5
    for d,q,p,n,r in tradeoffs():
        if q!=a:
            check(floor_for(d)==(q,p) and threshold(n)[1]==q)
            print('new width floor',d,q,'target',n,'witness at',q-1)
            a=q
    print('PASS')

if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--raw',type=Path)
    arg.add_argument('--program',type=Path)
    a=arg.parse_args()
    if a.raw:build(a.raw,a.program)
    checks()
