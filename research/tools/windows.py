"""Merge the extra length 5 through 10 checks in the final census build.

Usage: python tools/windows.py RAW OUTPUT
Requires the fresh spectrum-enabled census.cpp. The result uses one row
per mask. Each triple contains the largest N_r in the finite replay set
and a witness anchor. The two inputs are checked against shapes.csv.gz.
"""
from pathlib import Path
import gzip
import csv
import argparse
from report import compressed, GROUPS, check, ROOT, csvfile

def fields(src):
    items={}
    for p in sorted(src.rglob('factors-*.csv')):
        check((p.parent/'summary.txt').is_file(),f'partial group {p.parent}')
        with p.open(encoding='ascii') as f:
            reader=csv.reader(f)
            check(next(reader)==['mask']+[z+str(r) for r in range(5,11)
                  for z in ('n','x','y')],f'header {p}')
            for row in reader:
                m,*v=map(int,row)
                check(len(v)==18 and m not in items,'factor row')
                obs=tuple(tuple(v[i:i+3]) for i in range(0,18,3))
                check(all(0<=a[0]<=b[0] for a,b in zip(obs,obs[1:])),'monotonicity')
                items[m]=obs
    return items

def merge(raw,out,shapes):
    out.mkdir(parents=True,exist_ok=True)
    expected={g:{} for g in GROUPS}
    with gzip.open(shapes,'rt',encoding='ascii') as f:
        for row in csv.DictReader(f):
            expected[row['group']][int(row['mask'],16)]=tuple(int(row[k]) for k in
                    ('max_base_E','max_base_D','Dx','Dy'))
    top={}
    with compressed(out/'windows.csv.gz') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['group','mask']+[z+str(r) for r in range(5,11) for z in ('n','x','y')])
        for g in GROUPS:
            near,far=((raw/'direct',raw/'full') if g=='4x4' else
                      (raw/'slim'/(g+'-direct'),raw/'slim'/(g+'-rays')))
            d,q=fields(near),fields(far)
            check(d.keys()==q.keys()==expected[g].keys(),g+' incomplete')
            maxima={}
            for m in sorted(d):
                rec=[max(x,y) for x,y in zip(d[m],q[m])]
                e,*last=expected[g][m]
                check(tuple(last)==rec[-1] and last[0]<=e,'N10 mismatch at '+str((g,m)))
                for r,(z,x,y) in enumerate(rec,5):
                    # Lexicographically least mask for ties between distinct shapes.
                    if r not in maxima or maxima[r][0]<z:maxima[r]=(z,m,x,y)
                w.writerow([g,f'0x{m:04X}',*(u for triple in rec for u in triple)])
            print(g,maxima)
            top[g]=maxima
    csvfile(out/'maxima.csv','group,length,N,mask,bx,by',
            [(g,r,n,f'0x{m:04X}',x,y) for g in GROUPS for r,(n,m,x,y) in top[g].items()])
    return top

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('raw',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--shapes',type=Path,default=ROOT/'data'/'shapes.csv.gz')
    a=p.parse_args()
    merge(a.raw,a.out,a.shapes)
