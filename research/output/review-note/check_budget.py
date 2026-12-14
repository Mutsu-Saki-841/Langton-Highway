"""Run with Python 3.10+ from langton-three, with data/ and tools/ available.
Checks the additional budget arithmetic, conditional on the published census.
Does not repeat the global exclusions. Optional CSV supplies further samples.
"""
from pathlib import Path
import csv, sys

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT/'tools'))
import placement
import longlaw

def rows(name):
    with (ROOT/'data'/name).open(encoding='ascii') as f:
        return list(csv.DictReader(f))

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

rs = range(6,11)
P = {int(a['length']):int(a['N']) for a in rows('maxima.csv') if a['group']=='4x4'}
gains = {int(a['r']):(int(a['reverse116']),int(a['wave2752'])) for a in rows('spectrum.csv')}
short, wide = [], []
for a in rows('exceptional-branches.csv'):
    m,x,y = (int(a[key]) for key in ('mask','bx','by'))
    if int(a['k'])==1:
        fields=short
    else:
        fields=wide
        if x==-180:  # residue 7 has an isolated earlier placement
            x,y=-160,-131
    ans=placement.query(m,x,y,lengths=rs)
    if (x,y)!=(-160,-131):
        check(ans['E']==int(a['E']) and ans['N10']==int(a['D']),a)
    fields.append((m,x,y,ans))
check((len(short),len(wide))==(17,10),'representatives')
print('r, V, G, best intercept, runner-up, wide max, P, sufficient B')
for r in rs:
    v,g=gains[r]
    def scores(group):
        return sorted([(a['N'+str(r)]-v*a['N5'],m,x,y,a['N5']) for m,x,y,a in group],reverse=True)
    s=scores(short)
    u=scores(wide)[0][0]
    c=s[0][0]
    check(s[0][1:]==(0x453A,-145,-116,285) and c>max(u,s[1][0]),'winner')
    check(g<63*v,'slope')
    bound=max(285,(P[r]-c)//v+1)
    print(r,v,g,c,s[1][0],u,P[r],bound)
    check((c,bound)==[(-586,5044),(-1671,4318),(-2208,4652),(-3841,4148),(-5463,3814)][r-6],r)
    for B in [bound,5044,10000]:
        n=B-285
        a=placement.query(0x453A,-145-2*n,-116-2*n,lengths=rs)
        check(a['N5']==B and a['N'+str(r)]==v*B+c,'budget')
for j in range(10):
    arcs = longlaw.replay(j,int(j==7)).arcs
    seen=set()
    starts=[]
    for i in sorted(arcs):
        if i in seen:
            continue
        a=i
        seq=[]
        while a not in seen:
            seen.add(a)
            seq.append(a)
            a=arcs[a][0]
        def span(t):
            h=0
            offsets=[]
            for z in seq[t:]+seq[:t]:
                offsets.append(h)
                h+=arcs[z][1]
            return max(offsets)-min(offsets)
        check(a==i and span(0)==1,'span D')
        starts.append(i+1)
        if j==0 and i==0:
            check(seq[1]==1 and span(1)==2,'rotated D')
    check(len(starts)==5,'number of cycles')
    print('j',j,'least labels (1-based)',starts)
if len(sys.argv)>1:
    with open(sys.argv[1],encoding='utf-8-sig') as f:
        tests=list(csv.DictReader(f))
    for t in tests:
        a=placement.query(int(t['mask'],16),int(t['x']),int(t['y']),lengths=rs)
        check(all(a[k]==int(t[k]) for k in ('E','N5','N6','N10')),t)
    print('CSV rows matched:',len(tests))
print('PASS')
