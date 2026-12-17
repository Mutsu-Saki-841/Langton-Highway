"""Audit the original shards, materialize the inverse catalogue and
also log every additional leaf needed in the small-radius problem.
Optional --combined permits a single instrumented run for missing primary
shards. Such shards are marked, and do NOT count as two independent runs.
"""
import argparse,gzip,hashlib,sys,time,os,subprocess
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'spectrum'))
import archive as ar
from archive import need,flags,plans,families
def atomic(path,raw):
    if path.exists():
        need(path.read_bytes().replace(b'\r\n',b'\n')==raw,'different old catalogue',path)
        return
    path.parent.mkdir(exist_ok=True,parents=True)
    temp=path.with_suffix('.part')
    temp.write_bytes(raw)
    temp.replace(path)
def job(a,k,i):
    from project import write
    name=f'{i:04d}.txt'
    save=a.extra/k/(name+'.gz')
    src=a.source/k/name
    bank=a.archive/k/name
    started=time.monotonic()
    cert=getattr(a,'brief',None)
    assay=(cert/k/name if cert else None)
    combined=not src.exists()
    if combined:
        need(getattr(a,'combined',False) and assay and not save.exists()
             and not bank.exists() and not assay.exists(),'no primary shard or unexpected old output',src)
    else:
        stat,_,_,length,_,_,sha=ar.audit_shard(k,i,src)
    # A restart can have the two supplemental tables but no main inventory.
    # Recompute it with our own flags, including the short/extra streams.
    required=combined or not (k=='near' and length<381637 and not stat['unresolved'])
    fresh=combined or not save.exists() or (assay and not assay.exists()) or (required and not bank.exists())
    if fresh:
        need(a.bin,'missing archive',save)
        d={'near':0,'outer':0,'inner':1,'planes':1,'spaces':2}[k]
        exe={'inner':'lines','outer':'lines','planes':'towersAll','spaces':'towers','near':'spots'}[k]
        cmd=[(a.bin/(exe+a.suffix)).resolve(),(a.plans/f'd{d}.bin').resolve(),str(i),str(plans[d][0]),str(families[k])]
        if k!='near':cmd.append(str(d))
        rr=subprocess.run(cmd,stdout=subprocess.PIPE,creationflags=flags)
        need(rr.returncode==0,'subprocess',src,rr.returncode)
        obs=rr.stdout.decode('ascii').splitlines()
        main=[s for s in obs if not s.startswith(('K ','R ','S ','bank ','extra ','short '))]
        if combined:
            tmp=src.with_suffix('.integrated')
            src.parent.mkdir(exist_ok=True,parents=True)
            tmp.write_bytes(('\n'.join(main)+'\n').encode('ascii'))
            stat,_,_,length,_,_,sha=ar.audit_shard(k,i,tmp)
            need(not src.exists(),'concurrent writer',src)
            marker=a.source/'combined'/k/name
            atomic(marker,('single pass '+sha+' '+exe+'\n').encode('ascii'))
            tmp.replace(src)
        else:
            need(ar.normal(main)==ar.normal(src.read_text(encoding='ascii').splitlines()),'replay',src)
        skip=k=='near' and length<381637 and not stat['unresolved']
        head=['source '+sha]
        sample=head+[s for s in obs if s.startswith(('S ','short '))]
        body=head+[s for s in obs if s.startswith(('K ','bank '))]
        aux=head+[s for s in obs if s.startswith(('R ','extra '))]
        counts=ar.parse(body,k,stat,sha,src)
        if not skip:
            atomic(bank,('\n'.join(body)+'\n').encode('ascii'))
        else:
            need(len(body)==2 and not counts['kept'] and not counts['big'] and counts['point_cap']==length)
        extra=('\n'.join(aux)+'\n').encode('ascii')
    else:
        extra=gzip.decompress(save.read_bytes())
        aux=extra.decode('ascii').splitlines()
        counts=ar.run(a,k,i)
    need(aux[0]=='source '+sha,src)
    tag,p,q,r,t,s,b=aux[-1].split()
    p,q,r,t,s,b=map(int,(p,q,r,t,s,b))
    need(tag=='extra' and len(aux)==2+r and p==counts['points']-counts['big']
         and q==counts['boxes']-counts['kept'] and 0<=b<=r<=p+q,src,p,q,r)
    for row in aux[1:-1]:
        header,e,d,o,*vals=row.split()
        need(header=='R' and 0<=int(e)<=t and 0<=int(d)<=3 and len(vals)==6+5*int(d))
    if assay:
        if not fresh:sample=assay.read_text(encoding='ascii').splitlines()
        need(sample[0]=='source '+sha and len(sample)>=2,assay)
        note,*vals=sample[-1].split()
        n,ins,ret,work,*hi=map(int,vals)
        need(note=='short' and n==p+q and ins<=n and ret+2==len(sample) and ret<=ins,assay)
        need(all(0<=v<cap for v,cap in zip(hi,(23102,98346,194077,313990),strict=True)),hi)
        need(all(s.startswith("S ") for s in sample[1:-1]))
        if fresh:atomic(assay,('\n'.join(sample)+'\n').encode('ascii'))
        if ret and fresh:print('review',k,i,ret,flush=True)
    if fresh:
        if save.exists():need(gzip.decompress(save.read_bytes())==extra,'old extra mismatch')
        else:write(save,extra)
        print(k,i,round(time.monotonic()-started,2),'s','small',r,'main',counts['big']+counts['kept'],flush=True)
    return Counter(shards=1,pts=p,box=q,saved=r,large=b,raw=counts['big']+counts['kept'],
                   max_time=t,max_rate=s)
def arguments(parser):
    parser.add_argument('--source',type=Path,default=ROOT.parent/'all')
    parser.add_argument('--archive',type=Path,default=ROOT.parent/'spectrum'/'bank')
    parser.add_argument('--extra',type=Path,default=ROOT/'extra')
    parser.add_argument('--partial',action='store_true')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    arguments(p)
    p.add_argument('families',nargs='*',default=[])
    p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int)
    p.add_argument('--brief',type=Path,help='optional short-window census for --bin built with SMALLR')
    p.add_argument('--combined',action='store_true',help='generate missing primary shards with the instrumented run')
    p.add_argument('--bin',type=Path);p.add_argument('--plans',type=Path,default=Path('bin/all'))
    p.add_argument('--suffix',default='.exe' if os.name=='nt' else '')
    p.add_argument('--jobs',type=int,default=1);a=p.parse_args()
    if a.combined:
        need(a.brief and a.bin and not a.partial and 1<=a.jobs<=2,
             'combined needs --bin --brief, no --partial, at most 2 workers')
    if a.bin:
        for d in range(3):
            need(hashlib.sha256((a.plans/f'd{d}.bin').read_bytes()).hexdigest()==plans[d][1])
    for k in a.families or families:
        n=families[k]
        selected=[i for i in range(a.start,a.stop or n) if not a.partial or (a.source/k/f'{i:04d}.txt').exists()]
        total=Counter()
        with ThreadPoolExecutor(a.jobs) as pool:
            for u in pool.map(lambda i:job(a,k,i),selected):
                for j,v in u.items():
                    if j.startswith('max_'):total[j]=max(total[j],v)
                    else:total[j]+=v
        print(k,len(selected),'of',n,dict(total),flush=True)
if __name__=='__main__':main()
