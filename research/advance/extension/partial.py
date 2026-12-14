"""Quick running comparison; use the full results for certification."""
import csv,sys
from pathlib import Path
from collections import Counter
base=Path(__file__).resolve().parent
p=Path(sys.argv[1]) if len(sys.argv)>1 else base.parent.parent/'tmp/advance-extend'
c={(int(row['r']),int(row['B'])):int(row['M_exact']) for row in csv.DictReader((base.parent/'budget/data/exact-comparison.csv').open())}
s=[7,16,24,36,47]; a=[586,1671,2208,3841,5463]; t=[285,280,299,280,280]; b=[285,282,300,284,281]
best={}
for w in sorted(p.glob('*.csv')):
 d=[list(map(int,v[2:].split(b','))) for v in w.open('rb') if v.startswith(b'X,')]
 print(w.name,*(max(v[6+i]+a[i]-s[i]*(v[5] if v[5]>=t[i] else b[i]) for v in d) for i in range(5)))
 for v in d:
    for i in range(5):
        z=i+6,v[5]
        best[z]=max(best.get(z,(-1,)),(v[i+6],w.name,*v[:3]))
for i in range(5):
 loss=[(f,v) for (r,f),v in best.items() if r==i+6 and f<t[i] and v[0]>c[r,f]]
 tie=[f for (r,f),v in best.items() if r==i+6 and f<t[i] and v[0]==c[r,f]]
 print(i+6,len(loss),'strict changes',len(tie),'ties', sorted(loss)[-2:])
