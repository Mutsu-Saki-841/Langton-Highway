"""Check excursion-cycle data and derive defect increments for any fixed length.

Without --exe this reads the two small CSVs supplied with the paper.
With --exe it first constructs both from the full raw C++ ray files.
"""
from collections import Counter
from csv import DictReader, writer
import hashlib
import argparse
from pathlib import Path
import subprocess
from witness import W as BITS, require

ROOT=Path(__file__).resolve().parents[1]
W=''.join(map(str,BITS))
GROUPS=('4x4','1x12','12x1','2x6','6x2','3x5','5x3')
# SHA-256 of the reference phases in the two sources, ASCII 0/1, no newline.
PRIOR={116:'5d30ae8fbbd6493d7e9d5e45f80696a455a910305b5760ccd0f56f191096b6e0',
       2752:'167c586f1ac289ba6b64699d58ee15790013730ec7fc269f3d237a298a3b0318'}

def read_words(folder):
    words={}
    with (folder/'cyclic-words.csv').open() as f:
        for r in DictReader(f):
            m,n,w=int(r['length']),int(r['cycles']),r['least_rotation']
            require(m in PRIOR and m not in words and n=={116:17,2752:10}[m],
                    'unexpected cycle count')
            require(set(w)=={'0','1'} and len(w)==m and (w+w).find(w,1)==m,'primitive')
            require(w==min(w[j:]+w[:j] for j in range(m)), 'canonical rotation')
            # Match earlier research without redistributing its source files.
            cuts=[j for j in range(m) if
                  hashlib.sha256((w[j:]+w[:j]).encode('ascii')).hexdigest()==PRIOR[m]]
            require(len(cuts)==1,'no matching reference phase')
            print(f'{m}: source word starts at index {cuts[0]} of our least rotation.')
            words[m]=w
    require(set(words)==set(PRIOR),'missing cyclic word')
    return words[116],words[2752]

def check_profiles(folder):
    totals=Counter(); group_counts=Counter()
    with (folder/'cycles.csv').open() as f:
        for r in DictReader(f):
            g=r['group']
            k,a,z,L,p,b,u,v,n=map(int,list(r.values())[1:])
            require(g in GROUPS and k in (1,10) and n>0 and min(p,b,u,v)>=0,'row bounds')
            require(L==(p+b)*104*k+116*u+2752*v and L>=a and z==47*u+1324*v,'inconsistent row')
            require(u+v<=1 and (k==10)==bool(v),'wrong exceptional cycle')
            if u or v:
                require(g=='4x4' and ((p,b,u,v)==(1,0,1,0) or
                        (p,b,u,v)==(2,2,0,1)),'positive profile')
            group_counts[g]+=n
            totals.update({'branches':n,'W':(p+b)*n,'V':u*n,'G':v*n})
    require([group_counts[g] for g in GROUPS]==[1832969,85808,85808,91424,91424,2542,2542],
            'coverage by group')
    require(totals=={'branches':2192517,'W':2376726,'V':17,'G':10},'cycle totals')
    print('Cycle totals',dict(totals))

def profile(w):
    # The maximum common prefix with W-infinity at each w phase.
    # Stop at the first missing length. From that point every longer
    # extension of the same factor is missing too.
    n=len(w)
    finite=(w+w)*2
    base=W*((len(finite)+103)//104+1)
    lengths=[]
    for j in range(n):
        best=0
        for t in range(104):
            if base[t+best]!=finite[j+best]:
                continue
            k=0
            while base[t+k]==finite[j+k]:
                k+=1
            best=max(best,k)
        lengths.append(best)
    return lengths

def spectrum(folder,output=None):
    check_profiles(folder)
    v,g=read_words(folder)
    require(len({(W+W)[i:i+4] for i in range(104)})==16,'four-bit factors')
    forbidden={f'{j:05b}' for j in range(32)}-{(W+W)[i:i+5] for i in range(104)}
    require(forbidden=={'00000','01010','01110','10001','11111'},'five-bit factors')
    for a,count in [(v,1),(g,63)]:
        missing=Counter((a+a)[i:i+5] for i in range(len(a)) if (a+a)[i:i+5] in forbidden)
        require(missing=={'01010':count},'nonstandard five-bit factors')
    av,ag=profile(v),profile(g)
    top=1+max(av+ag)
    rows=[(r,sum(x<r for x in av),sum(x<r for x in ag)) for r in range(1,top+1)]
    require(rows[9]==(10,47,1324) and rows[-1]==(top,116,2752),'ten-bit / full saturation')
    for r,dv,dg in rows:
        require((r<=4 and dv==dg==0) or (r>=5 and dg>10*dv>0),'slope dominance')
    if output:
        with output.open('w',encoding='ascii',newline='') as f:
            data=writer(f,lineterminator='\n')
            data.writerow(['r','reverse116','wave2752'])
            data.writerows(rows)
    print('Increments (r, reverse, wave)',rows[4:10])
    print(f'All cyclic factors are absent at lengths {max(av)+1} (reverse), {max(ag)+1} (wave) and above.')
    print('PASS. The long wave gives the largest asymptotic slope at every fixed length >=5.')

def compute(binary,threads,raw,out):
    out.mkdir(exist_ok=True,parents=True)
    files=[]
    for g in GROUPS:
        folder=raw/'full' if g=='4x4' else raw/'slim'/(g+'-rays')
        group=sorted(folder.glob('rays-*.csv'))
        require(len(group)>0,f'missing input {folder}')
        files.extend(f'{g}:{f}' for f in group)
    subprocess.run([binary,str(threads),out,*files],check=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--exe',type=Path)
    ap.add_argument('--threads',type=int,default=4)
    ap.add_argument('--raw',type=Path,default=Path('run'))
    ap.add_argument('--out',type=Path,help='folder with cycles.csv and cyclic-words.csv')
    ap.add_argument('--save',action='store_true',help='write spectrum.csv')
    o=ap.parse_args()
    if o.exe and not o.out:
        ap.error('choose --out for the new results')
    dest=(o.out or ROOT/'data').resolve()
    if o.exe:
        compute(o.exe.resolve(),o.threads,o.raw.resolve(),dest)
    spectrum(dest,dest/'spectrum.csv' if o.save else None)
