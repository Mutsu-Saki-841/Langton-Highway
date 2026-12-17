"""Replay the direct part of one or more three-cell families.
By default read existing receipts. Supply --exe to fill missing shards,
or --smoke N to re-evaluate the first N parents of one shard without saving.
All subprocesses run sequentially. See README.md for compilation.
"""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
from contextlib import redirect_stdout
from argparse import ArgumentParser,Namespace
import os,sys,io,subprocess,struct,time
HERE=Path(__file__).resolve().parent
ALL=HERE.parent/'all'
sys.path.insert(0,str(ALL))
import contact_check as cc
from receipt_checks import counters, controls, smoke_body
from contact_check import require as guard
FAMILIES=cc.FAMILIES
FLAGS=(subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS) if os.name=='nt' else 0
DEFAULTS=['near','lines','lines','surface','surface']
def fingerprint(f):
    h=sha256()
    for q in [ALL/'contact_check.cpp',HERE/'recheck.cpp',HERE/DEFAULTS[f]/'core.hpp']:
        b=q.read_bytes().replace(b'\r\n',b'\n')
        h.update(len(b).to_bytes(8,'little'));h.update(b)
    return h.hexdigest()
def loadtable(plans,d):
    b=(plans/f'd{d}.bin').read_bytes()
    guard(len(b)==20*cc.PARENTS[d] and sha256(b).hexdigest()==cc.PLAN_SHA256[d],'plan',d)
    return b
def packet(f,j,src,inputs,smoke,table):
    d=cc.DIMS[f]
    last=min(cc.PARENTS[d],j+smoke*cc.PARTS[f]) if smoke else cc.PARENTS[d]
    out=[f'REPLAY1 {f} {j} {last}']
    stats=0
    for i in range(j,last,cc.PARTS[f]):
        pend=inputs[d].get(i,[])
        parent=struct.unpack_from('<10h',table,20*i)
        out.append(' '.join(map(str,(d,i,len(pend),*parent))))
        out.extend(' '.join(map(str,p)) for p in pend)
        stats+=len(pend)
    if not smoke:guard(stats==src['unresolved'],'U count',f,j)
    out.append('-1\n')
    return '\n'.join(out).encode('ascii')
def receipt(f,j,args,model,src,blob):
    line,rest=blob.split(b'\n',1)
    terms=line.decode('ascii').split()
    guard(terms[:3]==['DIRECT',str(f),str(j)] and len(terms)%2==1,'target')
    row={k:int(v)for k,v in zip(terms[3::2],terms[4::2],strict=True)}
    guard(len(row)*2+3==len(terms),'duplicate field')
    source = (args.source/FAMILIES[f]/f'{j:04d}.txt').read_text(encoding='ascii').splitlines() if f else ()
    counters(f, j, src, row, source)
    controls(f, j, src, rest)
    if f<3:
        guard(row['base']<=762164 and row['base']+103+26*(2098+9)<971194,
              'fourth-contact threshold',row)
        guard(row['minheight' if f==0 else 'min_height']>=-2098,'height',row)
    guard(row['deferred']==src['unresolved'],'deferred total')
    n=src['cases'] if f==0 else src['roots'] if f<3 else src['outer']+src['slab']+(src['near'] if f==4 else 0)
    guard(row['roots']==n and row['steps']>0,'roots',row)
    if f>=3:
        guard(row['sims']==src['sims'] and row['reuse']==src['reuse'],'high-dimensional replay totals',f,j)
        guard(row['dim0']==row['points'] and sum(row['dim'+str(d)]for d in (1,2,3))==row['strips'],'closed counts')
        # Hash and work use the primary traversal convention, so a discrepancy
        # is a diagnostic for reinspection, not a substitute for geometry.
        row['different_work']=int(row['steps']!=src['work'])
        row['different_hash']=int(row['hash']!=src['hash'])
        row['different_base']=int(row['base']!=src['worst'])
    opts=Namespace(all_parents=True,sample=True,deferred=args.source/'deferred')
    with redirect_stdout(io.StringIO()):
        cc.verify_output(rest,opts,{(f,j):src},src['rows'],[src['unresolved']])
    return row
def one(f,j,args,model,table):
    inputs=[defaultdict(list)for _ in cc.PARENTS]
    src=cc.read_shard(args.source,f,j,inputs)
    target=args.folder/FAMILIES[f]/f'{j:04d}.txt'
    hh=sha256((args.source/FAMILIES[f]/target.name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    head=f'proof {model}\ninput {cc.PLAN_SHA256[cc.DIMS[f]]} {hh}\n'.encode('ascii')
    if target.exists() and not args.smoke:
        data=target.read_bytes().replace(b'\r\n',b'\n')
        guard(data.startswith(head),'stale receipt',target)
        return receipt(f,j,args,model,src,data[len(head):]),data
    if not args.exe:
        guard(args.partial,'missing proof',target)
        return None,None
    message=packet(f,j,src,inputs,args.smoke,table)
    tic=time.monotonic()
    proc=subprocess.run([str(args.exe.resolve())],input=message,stdout=subprocess.PIPE,creationflags=FLAGS)
    proc.check_returncode()
    t=time.monotonic()-tic
    body=proc.stdout.replace(b'\r\n',b'\n')
    if args.smoke:
        d=cc.DIMS[f]
        rows=range(j,min(cc.PARENTS[d],j+args.smoke*cc.PARTS[f]),cc.PARTS[f])
        serials={u[1] for i in rows for u in inputs[d].get(i,[])}
        smoke_body(f,j,body,len(rows),serials)
        print('SAMPLE ONLY',FAMILIES[f],j,round(t,3),'seconds',flush=True)
        print(body.decode('ascii').splitlines()[0])
        print(body.decode('ascii').splitlines()[-1])
        return None,None
    row=receipt(f,j,args,model,src,body)
    print(FAMILIES[f],j,round(t,3),'s',row['roots'],'roots',row['steps'],'steps',row['base'],'base',row['rate'],'rate',flush=True)
    data=head+body
    target.parent.mkdir(exist_ok=True,parents=True)
    tmp=target.with_suffix('.work')
    tmp.write_bytes(data);tmp.replace(target)
    return row,data
def scan(f,args):
    d=cc.DIMS[f]
    table=loadtable(args.plans,d) if args.exe else None
    resolution=cc.PARTS[f]
    last=args.stop if args.stop is not None else resolution
    guard(0<=args.start<last<=resolution and args.stride>0,'bad range')
    model=fingerprint(f)
    digest=sha256()
    totals=Counter()
    for j in range(args.start,last,args.stride):
        row,data=one(f,j,args,model,table)
        if args.smoke:return Counter()
        if row is None:continue
        digest.update(f'{j:04d} {sha256(data).hexdigest()}\n'.encode('ascii'))
        totals['parts']+=1
        for k,v in row.items():
            if k in ['base','rate','longest']:totals[k]=max(v,totals[k])
            elif k in ['minheight','min_height']:totals[k]=min(v,totals.get(k,v))
            elif k!='hash':totals[k]+=v
    print(FAMILIES[f],totals['parts'],'of',resolution,digest.hexdigest())
    print(' '.join(k+'='+str(v)for k,v in sorted(totals.items())))
    if totals['parts']==resolution:
        guard(totals['deferred']==cc.RELEASE_U[f], 'release U totals',f)
    else:print('Partial run.')
    return totals
def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('family',choices=(*FAMILIES,'all'))
    p.add_argument('--source',type=Path,default=ALL)
    p.add_argument('--plans',type=Path,default=Path('bin/all'))
    p.add_argument('--folder',type=Path,default=HERE/'direct')
    p.add_argument('--exe',type=Path)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int)
    p.add_argument('--stride',type=int,default=1)
    p.add_argument('--smoke',type=int,default=0)
    p.add_argument('--partial',action='store_true')
    a=p.parse_args()
    if a.family=='all':
        guard(not a.exe and not a.smoke and not a.start and a.stop is None and a.stride==1,'all is read-only')
        if not a.partial:
            for name,n in zip(FAMILIES,cc.PARTS,strict=True):
                got={p.name for p in (a.folder/name).glob('*.txt') if p.is_file()}
                guard(got=={f'{i:04d}.txt' for i in range(n)},'receipt filename inventory',name)
        results=[scan(f,a)for f in range(5)]
        if a.partial:return
        guard([r['parts']for r in results]==list(cc.PARTS),'partial archive')
        for k in ('parts','roots','points','strips','deferred','steps'):
            print(k,sum(r[k]for r in results))
        guard(sum(r['roots']for r in results)==2424241268,'total')
        print('All direct receipts present and all handoffs bound to the residual input headers.')
        print('Receipt aggregation does not repeat the simulations.')
    else:
        guard(not a.smoke or (a.smoke>0 and a.exe),'smoke test')
        scan(FAMILIES.index(a.family),a)
if __name__=='__main__':main()
