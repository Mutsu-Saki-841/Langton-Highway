"""Generate the 27 growing bases of the all-radius evaluator.

The isolated first point on residue 7 is already in the finite table. For
this residue the row below starts at the *actual* certified root, q=1.
The all-index formulas are justified in ../strips/STRIPS.md.
"""
import sys,csv
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(0,str(HERE.parent/'strips'))
import check_strips as cs
from placement import active

def inactive():
    # Every normalized patch has a bottom-row cell and a left-column cell.
    # Test the necessary pair, allowing them to coincide.
    tests=0
    for x in range(-7,8):
        for y in range(-7,8):
            for i in range(4):
                for j in range(4):
                    assert active({(x+i,y),(x,y+j)})
                    tests+=1
    assert not active({(-8,-7)})
    print('Smallest inactive radius 8, pair tests',tests)

def make(target):
    inactive()
    cs.reference()
    co={5:{1:1,10:63}}
    with (HERE.parent/'strips'/'budget-coefficients.csv').open(encoding='ascii') as f:
        for z in csv.DictReader(f):
            co[int(z['r'])]={1:int(z['dV']),10:int(z['dG'])}
    data=[]
    with (ROOT/'audit'/'window-growth.csv').open(encoding='ascii')as f:
        rows=csv.reader(f);next(rows)
        for row in rows:
            m,x,y,k,c,e,delay,*rest=map(int,row)
            counts,spans=cs.measure(cs.run(m,x,y,e).word)
            assert [counts[r] for r in range(5,11)]==rest[:6]
            assert [co[r][k] for r in range(5,11)]==rest[6:]
            assert x<0 and y<0 and delay=={1:220,10:6912}[k]
            long=sorted(b-a for a,b in spans)
            static=[]
            if k==1:assert len(long)==1 and long[0]>=104
            else:
                j=(-x-146)//2
                assert x==-146-2*j and y==-117-2*j and (j in range(10) and j!=7 or j==17)
                if j==2:
                    assert long[0]==241
                    static.append(long.pop(0))
                assert long==[b+104*j for b in cs.LONG_L]
            rec=(m,x,y,k,e,delay,len(long),*long,len(static),*static,*(counts[r] for r in range(5,105)))
            data.append(rec)
    assert Counter(v[3] for v in data)=={1:17,10:10}
    target.mkdir(parents=True,exist_ok=True)
    with (target/'positive.csv').open('w',encoding='ascii',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        for k in (1,10):w.writerow([k,*[co[r][k] for r in range(5,105)]])
        w.writerows(sorted(data))
    print('PASS. 27 certified bases, N_5..N_104, long matches and increments.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    make(HERE/'data')
