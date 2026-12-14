"""Prepare and verify the independent full-from-zero budget audit."""
from __future__ import annotations
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
import argparse
import csv
import gzip
import json
import io
from onsets import Onsets, emit, csvtext


HERE=Path(__file__).resolve().parent


def require(test,label):
    if not test:raise ValueError(label)


def prepare(data,wdir):
    wdir.mkdir(parents=True,exist_ok=True)
    require(not any(wdir.glob("n??.csv")),"use a fresh review directory")
    with gzip.open(data/"representatives.csv.gz","rb") as src,(wdir/"finalists.csv").open("wb") as dest:
        require(src.readline().strip()==b"mask,x,y,E,N5,N6,N7,N8,N9,N10,k,delay,d5,d6,d7,d8,d9,d10",
                "representatives schema")
        for row in src:dest.write(row)
    rays=sha256();counts=sha256()
    n=0
    with gzip.open('data/branches.csv.gz','rb') as f,gzip.open(data/"ray-counts.csv.gz","rb") as s, \
         (wdir/"roots.csv").open('wb') as dest:
        require(f.readline().strip()==b"group,mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k","ray schema")
        header=s.readline()
        require(header.strip()==b'N5,N6,N7,N8,N9','sidecar schema')
        counts.update(header)
        for line,vals in zip((row[4:] for row in f if row.startswith(b'4x4,')),s,strict=True):
            rays.update(line);counts.update(vals)
            dest.write(line.rstrip()+b','+vals)
            n+=1
    require(n==1832969,'ray count')
    audit=json.loads((data/"reduction.json").read_text(encoding="ascii"))
    require(audit['input_square_branches_sha256_no_header']==rays.hexdigest(),"branch order")
    require(audit['sidecar_uncompressed_sha256_with_header']==counts.hexdigest(),"sidecar data")
    print("PASS. Prepared full replay inputs in",wdir)


def expected_units(data):
    expected=[[0]*6 for j in range(16)]
    with gzip.open('data/shapes.csv.gz','rt',encoding='ascii',newline='') as f:
        for r in csv.DictReader(f):
            if r['group']!='4x4':continue
            z=expected[int(r['mask'],16)//4096]
            z[0]+=1
            z[1]+=int(r['direct'])+int(r['extra'])
            z[2]+=int(r['branches'])-int(r['a220'])-int(r['a6912'])
            z[3]+=int(r['a220'])+int(r['a6912'])
            z[4]+=int(r['steps'])
    with gzip.open(data/'representatives.csv.gz','rt',encoding='ascii',newline='') as f:
        for row in csv.DictReader(f):
            expected[int(row['mask'])//4096][5]+=1
    return expected


def collate(data,wdir,write,partial=False):
    expected=expected_units(data)
    bins=defaultdict(lambda:[0]*3)
    leads=Onsets()
    alternates={}
    table=io.StringIO(newline='')
    w=csv.writer(table,lineterminator='\n')
    w.writerow(['unit','masks','singletons','ordinary','positive','steps','tight_witnesses'])
    footer_totals=[0]*6
    for j in range(16):
        name=f"n{j:02}"
        if partial and not (wdir/(name+'.csv')).exists():continue
        counts=[0,0,0]
        seen=set()
        groups={}
        seen_onset=set()
        support=set()
        altseen=set()
        footer=None
        with (wdir/(name+".csv")).open(encoding='ascii',newline='') as f:
            for key,*parts in csv.reader(f):
                require(footer is None,'records after footer')
                row=list(map(int,parts))
                if key=='T':
                    footer=row
                elif key in ('A','E'):
                    b,e,m,x,y=row
                    require(m//4096==j and m&15 and m&0x1111 and 0<=e<600000,'onset fields')
                    require((m,x,y) not in seen_onset,'duplicate onset identity')
                    seen_onset.add((m,x,y))
                    require(groups.setdefault((key,b),e)==e,'untied onset co-winners')
                    leads.offer(key,b,e,m,x,y)
                elif key=='Y':
                    b,r,v,n,m,x,y=row
                    require(m//4096==j and m&15 and m&0x1111 and 0<=b<285 and
                            6<=r<=10 and 0<n and v>=0 and (m,x,y)!=(0x453A,425-2*b,454-2*b),
                            'bad alternate cap')
                    require((b,r) not in altseen,'duplicate alternate cap')
                    altseen.add((b,r))
                    old,count,at=alternates.get((b,r),(-1,0,None))
                    if v>old:
                        alternates[b,r]=(v,n,(m,x,y))
                    elif v==old:
                        alternates[b,r]=(v,count+n,min(at,(m,x,y)))
                else:
                    require(key=='H' and len(row)==4 and row[0] not in seen,'histogram')
                    seen.add(row[0])
                    if row[1]:support.add(('E',row[0]))
                    if row[2]+row[3]:support.add(('A',row[0]))
                    for i,v in enumerate(row[1:]):
                        require(v>=0,'negative count')
                        bins[row[0]][i]+=v;counts[i]+=v
        require(len(footer)==6 and footer[1:4]==counts and support==set(groups),name)
        require(footer==expected[j],name+' archived per-mask aggregate')
        require(footer[0]==(3392 if j%2==0 else 3840),name+' masks')
        w.writerow([name,*footer])
        for k,x in enumerate(footer):footer_totals[k]+=x
    if partial:
        print('PASS. Completed units checked against archived mask and witness totals.')
        print(table.getvalue().strip())
        return
    audit=json.loads((data/'reduction.json').read_text(encoding='ascii'))
    expected_hits=sum(audit['retained_'+k] for k in ('singles','ordinary','positive'))
    expected_steps=sum(v[3] for v in audit['units'].values())
    require(footer_totals==[57856,210203700,1832942,27,expected_steps,expected_hits],'review totals')
    with gzip.open(data/'counts.csv.gz','rt',encoding='ascii',newline='') as f:
        rows=csv.reader(f)
        require(next(rows)==['N5','singletons','ordinary','positive'],'count schema')
        for budget,*vals in rows:
            require(bins.pop(int(budget))==list(map(int,vals)),'cell frequencies '+budget)
    require(not bins,'missing budget frequencies')
    w.writerow(['total',*footer_totals])
    target=data/'review-units.csv'
    value=table.getvalue().encode('ascii')
    if write:
        target.write_bytes(value)
    else:
        require(target.read_bytes()==value,'reviewed table')
    leads.audit(data,write)
    require(len(alternates)==285*5,'incomplete alternate bounds')
    rows=[('N5','r','maximum','multiplicity','mask','x','y')]
    for (b,r),(v,count,p) in sorted(alternates.items()):
        rows.append((b,r,v,count,*p))
    emit(data,'alternates.csv',csvtext(rows),write)
    print("PASS. All raw ties, sidecar values, ray coverage, and budget frequencies matched.")
    print(table.getvalue().strip().splitlines()[-1])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    p.add_argument('--scratch',type=Path,default=Path("tmp/advance-budget/review"))
    p.add_argument('--prepare',action='store_true')
    p.add_argument('--partial',action='store_true',help='inspect existing units without finalizing')
    p.add_argument('--write',action='store_true',help='write the final report instead of comparing it')
    args=p.parse_args()
    if sum((args.write,args.prepare,args.partial))>1:
        p.error('choose only one of --write, --prepare, --partial')
    if args.prepare:
        prepare(args.data,args.scratch)
    else:
        collate(args.data,args.scratch,args.write,args.partial)
