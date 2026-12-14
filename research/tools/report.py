"""Reconstruct the paper's tables. Only Python 3.10+ standard library needed.

Run from the project root after the C++ census. All checks are unconditional.
The independently implemented counts/verify.py verifies the incidence counts.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import argparse
import csv
import gzip
import heapq
import io
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'counts'))
import verify as incidence

GROUPS = ('4x4','1x12','12x1','2x6','6x2','3x5','5x3')
SLOPES = (104,208,220,312,416,520,624,6912)
SQUARE = (1740216,84866,17,7435,410,14,1,10)
HEADER = 'mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k'


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def csvfile(path, header, rows):
    with path.open('w', encoding='ascii', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header.split(','))
        writer.writerows(rows)


def compressed(path):
    return io.TextIOWrapper(gzip.GzipFile(filename=str(path), mode='wb',
                             compresslevel=5, mtime=0), encoding='ascii', newline='')


def mask_table(where, ray_mode):
    table = {}
    for path in sorted(where.rglob('stats-*.csv')):
        check((path.parent/'summary.txt').exists(), f'unfinished chunk {path}')
        with path.open() as f:
            for raw in csv.DictReader(f):
                r = {k:int(v) for k,v in raw.items() if k != 'slopes'}
                r['slopes'] = Counter({int(k):int(v) for k,v in
                                       (p.split(':') for p in raw['slopes'].split())})
                m = r['mask']
                check(m not in table and not r['missing'] and m == r['mE'] == r['mD'], (path, m))
                check(r['rays'] == r['slopes'].total() and bool(r['rays']) == ray_mode, m)
                check(r['extra'] == (r['direct'] if ray_mode else 0), m)
                table[m] = r
    return table


def iter_rays(path):
    with path.open(encoding='ascii') as f:
        check(next(f).strip()==HEADER, f'bad CSV header {path}')
        for line in f:
            yield tuple(map(int,line.strip().split(',')))


def ray_catalogue(folder, table, group, output, outliers):
    """Merge by mask. Each compiled worker emits masks in increasing order."""
    paths = sorted(folder.glob('rays-*.csv'))
    check(paths,'no detailed ray files, supply --save')
    stats = defaultdict(Counter)
    maxima = {}
    for row in heapq.merge(*(iter_rays(p) for p in paths),key=lambda r:r[0]):
        m,x,y,e,s,d,dx,dy,c,de,dd,n,l,k = row
        check(m in table and 0 <= s-e < 104 and abs(dx)==abs(dy)==2, row)
        check(x<0 and y<0 and c>0 and de in SLOPES and n>0 and l>=de, row)
        check((k,de,dd) in ((1,220,47),(10,6912,1324)) or
              (k==1 and de%104==0 and dd==0),row)
        check((k==10)==(group=='4x4' and m==0x4238 and x-y==-29 and x%2==0),row)
        stats[m][de]+=1
        if dd: outliers.append([group,*row])
        output.writerow([group,*row])
        r=max(-x,-y)
        for metric,base,growth in [('E',e,de),('D',d,dd)]:
            key=group,metric,k,growth
            score=2*k*base-r*growth
            if key not in maxima or maxima[key][0]<score:
                maxima[key]=(score,m,x,y,r,base)
    check({m:r['slopes'] for m,r in table.items()}==dict(stats),'ray profile mismatch')
    return maxima


def shape_info(group,m):
    w,h=map(int,group.split('x'))
    s=[(j%w,j//w) for j in range(w*h) if m>>j&1]
    a,b=(1+max(col) for col in zip(*s))
    return a,b,len(s),incidence.components(s,1)


def stats_max(r,name,key):
    return (r['max'+name],key,r['mask'],r['x'+name],r['y'+name])


def combine(raw,dest):
    dest.mkdir(exist_ok=True, parents=True)
    summary={}; outliers=[]; shapes=[]; bounds={}; radius={}
    totals=defaultdict(Counter); domain_max=defaultdict(dict)
    with compressed(dest/'branches.csv.gz') as file:
        output=csv.writer(file,lineterminator='\n')
        output.writerow(('group,'+HEADER).split(','))
        for group in GROUPS:
            print(f'Checking {group}',flush=True)
            near,far=((raw/'direct',raw/'full') if group=='4x4' else
                      (raw/'slim'/(group+'-direct'),raw/'slim'/(group+'-rays')))
            base,remote=mask_table(near,False),mask_table(far,True)
            box,required=incidence.domain(group)
            anchors,lanes=incidence.incidences(box)
            seven=incidence.growing_sevens(*map(int,group.split('x'))) if group in incidence.SEVEN else None
            predicted=incidence.counts(box,required,anchors,lanes,seven)
            check(base.keys()==remote.keys()==predicted.keys(), f'incomplete masks {group}')
            bounds.update(ray_catalogue(far,remote,group,output,outliers))
            if group=='4x4':
                for path in list(near.rglob('radii.csv'))+[far/'radii.csv']:
                    with path.open() as f:
                        for r in csv.DictReader(f):
                            k,c,t,e,m,x,y=[int(r.get(i,0)) for i in ('k','delay','radius','E','mask','bx','by')]
                            check(max(abs(x),abs(y))==t,'radius mismatch')
                            key=k,c,t
                            radius[key]=max((e,-m,-x,-y),radius.get(key,(-1,0,0,0)))
            hist=Counter()
            for m in sorted(base):
                b,f=base[m],remote[m]
                ordinary=f['rays']-(9 if group=='4x4' and m==0x4238 else 0)
                check((b['direct'],ordinary)==predicted[m],(group,m,'counts'))
                w,h,n,components=shape_info(group,m)
                counts=f['slopes']
                hist.update(counts)
                unstable=bool(counts[220] or counts[6912])
                tags=[group,'all']
                if max(w,h)<=3: tags.append('3x3')
                if w*h<12: tags.append('area<12')
                if w*h<=12: tags.append('area<=12')
                if components==1 and n<=6: tags.append('connected<=6')
                if components==1 and n<=7: tags.append('connected<=7')
                if components==1 and n==3: tags.append('triomino')
                if group=='4x4' and n<=4: tags.append('small_mass')
                row=[group,f'0x{m:04X}',w,h,n,components,b['direct'],f['extra'],ordinary,f['rays'],
                     b['steps']+f['steps'],*[counts[i] for i in SLOPES]]
                for name in ('E','D'):
                    largest=max(stats_max(s,name,group) for s in (b,f))
                    row.extend([largest[0],*largest[3:]])
                    for tag in tags:
                        dm=domain_max[tag]
                        dm[name]=max(dm.get(name,(-1,)),largest)
                shapes.append(row)
                for tag in tags:
                    totals[tag].update(shapes=1,direct=b['direct'],extra=f['extra'],rays=ordinary,
                        branches=f['rays'],steps=b['steps']+f['steps'],unbounded=int(unstable))
            summary[group]={'delays':{str(i):hist[i] for i in SLOPES}}
            if group=='4x4': check(tuple(hist[i] for i in SLOPES)==SQUARE,'delay histogram')
    for name,t in totals.items():
        t['replays']=t['direct']+t['extra']+t['branches']
        summary.setdefault(name,{}).update(t)
        summary[name].update({'max_base_'+s:domain_max[name][s] for s in ('E','D')})
    check(totals['all']['shapes']==67766 and totals['all']['rays']==2192508,'domain counts')
    check(totals['all']['direct']==249776830,'direct incidence count')
    check(totals['3x3']['unbounded']==0 and domain_max['3x3']['D'][0]==124042,'3x3 control')
    check(totals['triomino']['unbounded']==0 and domain_max['triomino']['D'][0]==50522,'triomino control')
    check(totals['area<12']['unbounded']==totals['connected<=6']['unbounded']==0,'thresholds')
    check(totals['connected<=7']['shapes']==1067 and totals['connected<=7']['unbounded']==1,'polyominoes')
    check(totals['all']['unbounded']==18 and totals['area<=12']['unbounded']==2,'exception classes')
    check(totals['small_mass']['unbounded']==0,'4x4 small mass')
    check(len(outliers)==27 and len({r[1] for r in outliers})==18,'outliers')
    check(all(row[0]=='4x4' for row in outliers),'extra domain has an exception')
    with compressed(dest/'shapes.csv.gz') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(('group,mask,width,height,cells,components,direct,extra,rays,branches,steps,'+
             ','.join('a'+str(k) for k in SLOPES)+',max_base_E,Ex,Ey,max_base_D,Dx,Dy').split(','))
        w.writerows(shapes)
    csvfile(dest/'exceptional-branches.csv','group,'+HEADER,outliers)
    csvfile(dest/'intercepts.csv','group,metric,k,growth,scaled_intercept,mask,bx,by,radius,base',
            [(*k,*v) for k,v in sorted(bounds.items())])
    csvfile(dest/'radius.csv','k,delay,radius,E,mask,bx,by',
            [(*k,v[0],-v[1],-v[2],-v[3]) for k,v in sorted(radius.items())])
    check_extremes(summary,radius,bounds)
    (dest/'results.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n',encoding='ascii')
    return summary


def check_extremes(summary,radius,bounds):
    s=summary['4x4']
    def wave(r):return 180588+6912*((r-164)//20)
    def onset(r):
        return max([9977]+[v[0]+(c*((r-t)//(2*k)) if k else 0)
                           for (k,c,t),v in radius.items() if r>=t])
    # Per residue modulo 20 all candidates advance at most 6912 units.
    check(max(k[2] for k in radius)<864,'radius guard')
    check(all(onset(r)==wave(r) for r in range(864,884)), 'asymptotic onset')
    check(onset(863)==415670 and wave(863)<onset(863),'onset threshold')
    check(s['max_base_E'][0]<wave(864),'finite guard')
    for (g,t,k,c),v in bounds.items():
        if g=='4x4' and t=='E' and k==1:
            check(2*wave(864)>v[0]+883*c,'envelope intercept')
    # The 18th ray is counted once with weight 1, not ten times.
    speeds={Fraction(a,10 if a==6912 else 1):count//(10 if a==6912 else 1)
            for a,count in zip(SLOPES,SQUARE)}
    q=s['shapes']
    check(sum(speeds.values())==s['rays'],'density normalization')
    s['random']={'hit_coefficient':str(Fraction(s['rays'],8*q)),
                 'mean_limit':str(9977+sum(a*n for a,n in speeds.items())/(32*q)),
                 'variance_coefficient':str(sum(a*a*n for a,n in speeds.items())/(96*q))}
    b=s['max_base_D'][0]
    r=164+20*((b-81873+1323)//1324)
    check(r>max(k[2] for k in radius)+1,'defect threshold must cover the finite domain')
    check(2*81873>bounds['4x4','D',1,47][0]+47*183,'short ray envelope')
    s['D_threshold']=r
    s['E_threshold']=864
    s['E_863']=onset(863)
    s['E_864']=onset(864)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('raw',type=Path)
    p.add_argument('dest',type=Path)
    args=p.parse_args()
    print(json.dumps(combine(args.raw,args.dest),indent=2))
