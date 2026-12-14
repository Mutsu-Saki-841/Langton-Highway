from pathlib import Path
p=Path(__file__).parent
import sys
sys.path.insert(0,'advance/area')
from construct import W,play
states=(p/'sharp-graph.txt').read_text().split()
def solve(file):
 for line in (p/file).read_text().splitlines():
    fields=line.split();k,r,a,b=map(int,fields[:4]);kind=fields[4];ids=list(map(int,fields[6:]));ok=None
    if not ids:continue
    if kind=='C':
        w=''.join(states[i][0]for i in ids);i=0
        try:play(w*25);ok=True
        except ValueError:ok=False
    else:
        w=''.join(states[i][0]for i in ids[:-1]);i=ids[-1]
        try:
            s=w+(W*14)[i:]
            play(s);ok=True
        except ValueError:ok=False
    yield k,r,a,b,kind,ok,(w,i)
if __name__=='__main__':
 for z in [*solve('s21'),*solve('s21b')]:
    k,r,a,b,kind,ok,(w,i)=z
    if r<=106 or r==179:
        print(r,a,b,kind,'YES'if ok else 'FAIL',len(w),i, w[:20])

