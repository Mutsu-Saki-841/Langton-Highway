from pathlib import Path
import sys
sys.path.insert(0,'advance/sharp')
from optimal import graph,W,GOOD
from collections import Counter
import time,array
t=time.monotonic()
edges,_,s=graph(include_history=True)
print(len(s),sum(map(len,edges)),time.monotonic()-t)
def match(x):
 a,b=13,181
 while b-a>1:
    k=(a+b)//2
    if x[:k]in GOOD[k]:a=k
    else:b=k
 return a
d=list(map(match,s))
print(Counter(d).most_common(14))
target=Path(__file__).parent/'sharp-graph.bin'
data=array.array('i',[len(s)])
for path,m in zip(edges,d):data.extend([m,len(path),*path])
target.write_bytes(data.tobytes())
target.with_suffix('.txt').write_text('\n'.join(s))

