"""Read already verified partitions and price complete and incomplete turns.

Uses exactly the same decoded leaf inputs as the independent replayer. With
--exe, replays each leaf that can increase the bound from the primary pass.
"""
import sys,subprocess,hashlib,argparse
from pathlib import Path
from cost import fast,widths,fine,extra,count_span


def main():
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('arity',choices=['four','five'])
    q.add_argument('--bin',type=Path,help='five-site plan directory')
    q.add_argument('--exe',type=Path,help='compiled cycles.cpp')
    q.add_argument('--partial',action='store_true')
    a=q.parse_args()
    five=a.arity=='five'
    base=Path(__file__).resolve().parent/a.arity
    sys.path.insert(0,str(base))
    import verify as v
    import origin
    from work import need
    c=v.c
    if five:
        need(a.bin,'coordinate files required')
        tabs=[origin.load_plans(a.bin,d,t,28) for d,t in enumerate(v.PLANS)]
    else:
        tabs,_=v.binary(v.table())
        for tab,(size,digest) in zip(tabs,v.PLANS,strict=True):
            need(v.sha(tab)==digest and len(tab)==size*20)
    best=0
    jobs=[]
    for k,n in v.PARTS.items():
        seen=0
        top=(0,0,0,0)
        d=2 if k=='spaces' else int(k in ('inner','planes'))
        for j in range(n):
            path=base/k/f'{j:04d}.txt'
            if a.partial and not path.exists():continue
            _,_,H,e,roots,_,_=c.audit_shard(k,j,path)
            seen+=1
            top=max(top,(fast(e,H,dict(near=0,outer=1,inner=1,planes=2,spaces=3)[k]),j,e,H))
            if not roots:continue
            enriched=[]
            for row,(s,gap) in zip(origin.check(path,k,d,tabs[d],28 if five else 20,roots),roots,strict=True):
                sub=row[10:] if five else row[7:9]
                enriched.append((s+sub,gap))
            inp=''.join(c.line(t,len(gap),*s,*c.flat(gap)) for t,(s,gap) in enumerate(enriched)).encode()
            proof=base/'deferred'/f'{k}-{j:04d}.txt'
            if a.partial and not proof.exists():continue
            body=c.proof(None,proof,inp)
            data=[]
            v.leaves(enriched,body,None,data.extend)
            for index,cmd in enumerate(data):
                e,nvar,order,*rest=map(int,cmd.split())
                params=rest[10 if five else 8:]
                pairs=list(zip(params[4::5],(4*r for r in params[3::5]),strict=True))
                need(len(pairs)==nvar)
                jobs.append((widths(e,pairs),k,j,index,cmd))
        print(k,'primary shards',seen,'max bound, index, e, H',top,flush=True)
        best=max(best,top[0])
    if five:
        # The head with <=4 contacts can use the four-site certificate.
        # Four-site maximum 7825 before its standard tail, see four/records.txt.
        best=max(best,7825)
    print('deferred',len(jobs),'max width bound',max((z[0] for z in jobs),default=0))
    show=max((z[0] for z in jobs),default=0)
    if a.exe:
        check=[r for r in jobs if r[0]>best]
        digest=hashlib.sha256();spent=0;which=[]
        for j in range(0,len(check),256):
            parts=check[j:j+256]
            inp=''.join(z[-1] for z in parts).encode('ascii')
            b=subprocess.check_output([str(a.exe.resolve())],input=inp,creationflags=c.flags)
            data=b.replace(b'\r\n',b'\n')
            digest.update(inp);digest.update(data)
            *lines,status=data.splitlines()
            tag,n,_,_,_,steps=status.split()
            need(tag==b'certified' and int(n)==len(parts))
            spent+=int(steps)
            for i,(p,line) in enumerate(zip(parts,lines,strict=True)):
                x,e,m,*w=map(int,line.split())
                need(x==i and e==int(p[-1].split()[0]) and len(w)==3*m)
                z=list(zip(w[0::3],w[1::3],w[2::3],strict=True))
                b=min(fine(e,z),p[0])
                which.append((b,*p[1:4],e,m))
        print('replayed',len(check),'steps',spent,'digest',digest.hexdigest())
        print('replay maximum (bound, family, shard, leaf, e, cycles)',max(which,default=None))
        show=max([0]+[r[0] for r in jobs if r[0]<=best]+[r[0] for r in which])
    best=max(best,show)
    if a.partial:print('PARTIAL, no conclusion')
    h=160 if five else 39
    print('history, short suffix, standard tail',count_span(h),count_span(197),53)
    print('pre-tail',best,'sum',best+extra(h))


if __name__=='__main__':
    main()
