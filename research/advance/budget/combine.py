"""Audit and reduce the 17 replay units for five-defect budgets.

Run from langton-three with Python >=3.10. Uses standard library only.
The exact-budget reductions keep all tied global maxima, separately for
singletons and zero-growth rays. All positive branches are retained.
"""
from __future__ import annotations
from collections import Counter
import csv
import gzip
import hashlib
from itertools import groupby
import json
import argparse
from pathlib import Path


def check(test, message):
    if not test:
        raise ValueError(message)


def gzwrite(file):
    return gzip.GzipFile(filename="",mode="wb",fileobj=file,mtime=0,compresslevel=6)


def square_rows(name):
    with gzip.open(Path("data") / f"{name}.csv.gz","rt",encoding="ascii",newline="") as f:
        for row in csv.DictReader(f):
            if row['group']=='4x4':
                yield row


def square_rays():
    with gzip.open("data/branches.csv.gz","rb") as f:
        check(f.readline().strip()==b"group,mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k","branches header")
        for line in f:
            if line.startswith(b'4x4,'):
                yield tuple(map(int,line[4:].split(b',')))


def archived_masks():
    answers={}
    for s,w in zip(square_rows('shapes'),square_rows('windows'),strict=True):
        m=int(s['mask'],16)
        check(s['mask']==w['mask'] and m not in answers,'mask index')
        expected=tuple(int(s[k]) for k in ('direct','extra','branches','steps'))
        peaks=[tuple(int(s[k]) for k in ('max_base_E','Ex','Ey'))]
        peaks += [tuple(int(w[f'{k}{r}']) for k in ('n','x','y')) for r in range(5,11)]
        check(peaks[-1]==tuple(int(s[k]) for k in ('max_base_D','Dx','Dy')),'archived N10')
        answers[m]=(expected,peaks)
    check(len(answers)==57856,'mask completeness')
    return answers


class Winners:
    """row = mask,x,y,E,N5..N10,k,delay,d5..d10. Exact N5 is index 4."""
    def __init__(self):
        self.scores={}
        self.ties={}

    def add(self,row):
        n=row[4]
        vals=self.scores.get(n)
        if vals is None:
            self.scores[n]=list(row[5:10])
            self.ties[n]=[[row] for j in range(5)]
            return
        for j,v in enumerate(vals):
            z=row[j+5]
            if z<v:
                continue
            if z>v:
                vals[j]=z
                self.ties[n][j]=[row]
            else:
                self.ties[n][j].append(row)

    def rows(self):
        for b in sorted(self.ties):
            yield from sorted({w for tied in self.ties[b] for w in tied})


def prep_growth():
    growth={}
    with open('audit/window-growth.csv',encoding='ascii',newline='') as f:
        reader=csv.reader(f)
        next(reader)
        for fields in reader:
            m,x,y,k,c,e,delay,*tail=map(int,fields)
            check((m,x,y) not in growth and len(tail)==12,'growth')
            growth[m,x,y]=(m,x,y,e,*tail[:6],k,delay,*tail[6:])
    check(len(growth)==27,'growth rows')
    return growth


def audit_rays(reader,certs,sidecar):
    singles,flat=Winners(),Winners()
    counts=[Counter() for _ in range(3)]
    growth=prep_growth()
    catalog=list(growth.values())
    remaining={}
    stats={}
    current=None
    check_counter=Counter()
    gain_counter=Counter()
    floors={}
    digest=hashlib.sha256()
    branch_digest=hashlib.sha256()
    expected_header=b"N5,N6,N7,N8,N9\n"
    if sidecar:
        sidecar.write(expected_header)
    digest.update(expected_header)
    def finish():
        if current is None:
            return
        check(tuple(remaining.values()).count(None)==0,'missing rays')
        for row in remaining.values():
            if sidecar:sidecar.write(row)
            digest.update(row)
        remaining.clear()
    # canonical order within each mask is the unchanged archived CSV order.
    footer=None
    frows=0
    for line in reader:
        check(footer is None,'trailing unit records')
        kind=line[0]
        vals=tuple(map(int,line[2:].split(b',')))
        if kind==ord('M'):
            finish()
            m,*a=vals
            check(m not in stats and len(a)==24,'ray mask record')
            stats[m]=a
            current,old=next(certs)
            check(current==m,'mask ordering')
            for record in old:
                key=record[1:3]
                check(key not in remaining,'duplicate ray')
                remaining[key]=None
                branch_digest.update((','.join(map(str,record))+'\n').encode('ascii'))
            # The group for one mask is materialized by the caller.
            by_anchor={r[1:3]:r for r in old}
            check(len(remaining)==len(by_anchor)==a[1],'ray counts')
        elif kind==ord('R'):
            m,x,y,E,n5,n6,n7,n8,n9,n10,k,A,*inc=vals
            key=x,y
            cert=by_anchor[key]
            check(m==current and remaining[key] is None and (E,n10,k,A,inc[5])==
                  (cert[3],cert[5],cert[-1],cert[9],cert[10]),'root mismatch')
            check(0<=n5<=n6<=n7<=n8<=n9<=n10<=E,'window nesting')
            remaining[key]=f'{n5},{n6},{n7},{n8},{n9}\n'.encode('ascii')
            gain_counter[A]+=1
            check_counter[m]+=1
            if inc[5]==0:
                check(len(vals)==18 and all(z==0 for z in inc) and k==1 and
                      A in (104,208,312,416,520,624),'ordinary ray')
                counts[1][n5]+=1
                flat.add(vals)
                p=A//104
                if p not in floors or n5<floors[p]['N5']:
                    floors[p]=dict(N5=n5,rays_at_minimum=0,first=[m,x,y,E])
                if n5==floors[p]['N5']:
                    floors[p]['rays_at_minimum']+=1
                    floors[p]['first']=min(floors[p]['first'],[m,x,y,E])
            else:
                check(growth.pop((m,x,y))==vals,'published positive branch')
                counts[2][n5]+=1
        elif kind==ord('F'):
            check(len(vals)==10,'singleton shape')
            singles.add(vals+(0,)*8)
            frows+=1
        elif kind==ord('H'):
            n,f=vals
            check(f>0 and n not in counts[0],'singleton histogram')
            counts[0][n]=f
        else:
            check(kind==ord('T'),'unknown record')
            footer=vals
    finish()
    check(next(certs,None) is None,'trailing masks')
    check(not growth,'missing published growth')
    check(sum(counts[0].values())==2939 and sum(counts[1].values())==1832942,'ray split')
    check(set(counts[0])==set(singles.scores),'prefix support')
    check(all(check_counter[m]==a[1] for m,a in stats.items()),'ray counts')
    check(footer[:3]==(57856,2939,1832969) and footer[-1]==frows,'ray footer')
    expected=json.load(open("data/results.json",encoding="utf8"))['4x4']['delays']
    check({str(a):n for a,n in gain_counter.items()}==expected,'slopes')
    print('checked',sum(gain_counter.values()),'rays. Kept',sum(1 for _ in flat.rows()),'co-winners.',flush=True)
    return (stats,footer,counts,singles,flat,catalog,digest.hexdigest(),branch_digest.hexdigest(),floors)


def reduce_budget(raw,out,sidecar_path=None):
    out.mkdir(exist_ok=True,parents=True)
    with open("audit/window-units.csv",newline="",encoding="ascii") as f:
        units={row['unit']:row for row in csv.DictReader(f)}
    def footer_check(label,summary):
        row=units[label]
        check(tuple(int(row[k]) for k in ('masks','cases','S_plus_104_sum','replayed_steps'))==
              (summary[0],summary[1]+summary[2],*summary[3:5]),'archived unit '+label)
    active=archived_masks()
    certs=((m,list(group)) for m,group in groupby(square_rays(),key=lambda a:a[0]))
    with (raw/'r4x4.csv').open('rb') as f:
        if sidecar_path is not None:
            with sidecar_path.open('wb') as fh, gzwrite(fh) as sidecar:
                ray=audit_rays(f,certs,sidecar)
        else:
            ray=audit_rays(f,certs,None)
    stats,rayfooter,counts,singles,flat,catalog,raw_sha,idx_sha,floors=ray
    footer_check('r4x4',rayfooter)
    totals={'r4x4':rayfooter}
    for chunk in range(16):
        label=f'n{chunk:02}'
        hist=Counter()
        masks=set()
        present=set()
        n=0
        steps=0
        t=0
        footer=None
        with (raw/(label+'.csv')).open('rb') as f:
            for line in f:
                check(footer is None,'trailing near records')
                kind=line[0]
                vals=tuple(map(int,line[2:].split(b',')))
                if kind==ord('M'):
                    m,*a=vals
                    check(m//4096==chunk and m not in masks and len(a)==24 and a[1]==0,'mask record')
                    masks.add(m)
                    z=stats.pop(m)
                    n+=a[0]
                    steps+=a[2]
                    expected,peaks=active.pop(m)
                    check((a[0],z[0],z[1],a[2]+z[2])==expected,f'shape counts {m}')
                    # Local tie rule: lexicographically first anchor. Archived
                    # near/ray merge: lexicographic maximum of the two triples.
                    joint=[max(tuple(a[t:t+3]),tuple(z[t:t+3])) for t in range(3,24,3)]
                    check(joint==peaks,f'per-mask extrema {m}')
                elif kind==ord('F'):
                    check(len(vals)==10 and vals[0] in masks,'incorrect finite witness')
                    check(vals[4]<=vals[5]<=vals[6]<=vals[7]<=vals[8]<=vals[9]<=vals[3],'nested counts')
                    singles.add(vals+(0,)*8)
                    present.add(vals[4])
                    t+=1
                elif kind==ord('H'):
                    b,c=vals
                    check(c>0 and b not in hist,'repeated budget')
                    hist[b]=c
                else:
                    check(kind==ord('T'),'unknown record')
                    footer=vals
        check(set(hist)==present and hist.total()==n,'singleton support')
        check(footer[:4]==(len(masks),n,0,steps) and footer[-1]==t,'near footer')
        footer_check(label,footer)
        totals[label]=footer
        counts[0].update(hist)
        print('checked',label,len(masks),'masks',n,'singleton positions.',flush=True)
    check(not active and not stats,'missing masks')
    check([c.total() for c in counts]==[210203700,1832942,27],'sample totals')
    finalists=[*singles.rows(),*flat.rows(),*sorted(catalog)]
    with (out/'representatives.csv.gz').open('wb') as f,gzwrite(f) as writer:
        writer.write(b'mask,x,y,E,N5,N6,N7,N8,N9,N10,k,delay,d5,d6,d7,d8,d9,d10\n')
        for row in finalists:
            writer.write((','.join(map(str,row))+'\n').encode('ascii'))
    with (out/'counts.csv.gz').open('wb') as f,gzwrite(f) as writer:
        writer.write(b'N5,singletons,ordinary,positive\n')
        for b in sorted(set().union(*counts)):
            writer.write((','.join(str(z) for z in [b,*(g[b] for g in counts)])+'\n').encode('ascii'))
    audit={
        "input_square_branches_sha256_no_header":idx_sha,
        "sidecar_uncompressed_sha256_with_header":raw_sha,
        "retained_singles":sum(1 for _ in singles.rows()),
        "retained_ordinary":sum(1 for _ in flat.rows()),
        "retained_positive":len(catalog),
        "ordinary_by_p_minimum_N5":floors,
        "ordinary_first_fields":["mask","x","y","E"],
        "unit_fields":["masks","points","branch_bases","aligned_updates","replayed_updates","retained_points"],
        "units":totals}
    (out/'reduction.json').write_text(json.dumps(audit,indent=2,sort_keys=True)+'\n',encoding='ascii',newline='\n')
    print('PASS. 57,856 masks. All archived onset/short-window maxima and witnesses agree.')


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=Path("tmp/advance-budget"))
    p.add_argument('--out',type=Path,default=Path("advance/budget/data"))
    p.add_argument('--sidecar',type=Path,help='optional gzip CSV aligned with archived square branch rows')
    p.add_argument('--rays-only',action='store_true',help='verify ray unit only; do not produce budget outputs')
    args=p.parse_args()
    if args.rays_only:
        certs=((m,list(group)) for m,group in groupby(square_rays(),key=lambda a:a[0]))
        with (args.raw/'r4x4.csv').open('rb') as f:
            if args.sidecar is None:
                audit_rays(f,certs,None)
            else:
                with args.sidecar.open('wb') as fh,gzwrite(fh) as g:
                    audit_rays(f,certs,g)
    else:
        reduce_budget(args.raw,args.out,args.sidecar)
