"""Re-evaluate the three-contact shards with the cyclic-permutation filter.
The parent directories are read only. Use a fresh output directory to redo
the independent inventory. Skips point shards where the first pass already
bounds *all* times strictly below 381637 and no cases are unresolved.
"""
import argparse,sys,subprocess,re,hashlib,os,time,types
from collections import Counter
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'all'))
from complete import audit_shard,families,flags
from work import need,plans
columns='points big boxes kept mixed fast cycles pure point_cap standard_cap twice_rate_cap'.split()
def normal(raw):
    # With a different number of simultaneous lanes, a different witness
    # can realize the same maximum, and the order of U,F may differ.
    data=[]
    for v in raw:
        if v.startswith('exposure '):
            z=v.split()
            data.append(' '.join(z[:2]+z[4:]))
        else:data.append(re.sub(r' at=[-0-9,]+ hash=',' hash=',v))
    return sorted(data)
def parse(lines,kind,ctr,signature,src):
    need(lines[0]=='source '+signature,src,'source changed')
    token,*x=lines[-1].split()
    need(token=='bank' and len(x)==len(columns),src,'bank')
    stats=Counter(dict(zip(columns,map(int,x))))
    need(min(stats.values())>=0 and stats['pure']<=stats['cycles'],src)
    if kind in ('planes','spaces'):
        need(stats['points']==ctr['closed_dim_0'] and
             stats['boxes']==sum(ctr['closed_dim_'+str(i)] for i in (1,2,3)),src,'tree')
    else:
        need(stats['boxes']==ctr['closed'] and stats['points']+stats['boxes']+ctr['unresolved']==ctr['cases']+ctr['finite'],src,'partition')
    need(max(stats['point_cap'],stats['standard_cap'])<381637 and stats['twice_rate_cap']<1720,src,'bound')
    need(stats['big']<=stats['points'] and max(stats['mixed'],stats['fast'])<=stats['kept']<=stats['boxes'],src,'outputs')
    n=0
    for l in lines[1:-1]:
        tag,*v=l.split()
        need(tag=='K',src)
        e,d,o,*v=map(int,v)
        need(0<=e<=6000000 and 0<=d<=3 and -1<=o<d and len(v)==6+5*d,src,'format')
        if not d:
            n+=1;need(e>=381637,src)
        for j in range(d):
            a,m,b,q,w=v[6+j*5:11+j*5]
            need(0<abs(a)<=2 and 0<m<8 and q==1 and 0<=w<=e,src,'gap')
    need(n==stats['big'] and len(lines)==2+n+stats['kept'],src,'count')
    return stats
def run(a,kind,i,verbose=False):
    src=a.source/kind/f'{i:04d}.txt'
    path=a.archive/kind/f'{i:04d}.txt'
    ctr,_,_,length,_,_,sha=audit_shard(kind,i,src)
    if kind=='near' and length<381637 and not ctr['unresolved']:
        return Counter(skipped=1,points=ctr['finite'],point_cap=length)
    if not path.exists() and a.bin:
        start=time.monotonic()
        d=2 if kind=='spaces' else (1 if kind=='inner' or kind=='planes' else 0)
        exe={'inner':'lines','outer':'lines','planes':'towersAll','spaces':'towers','near':'spots'}[kind]
        args=[(a.bin/(exe+a.suffix)).resolve(),(a.inputs/f'd{d}.bin').resolve(),str(i),str(plans[d][0]),str(families[kind])]
        if kind!='near':args.append(str(d))
        x=subprocess.run(args,stdout=subprocess.PIPE,creationflags=flags)
        need(x.returncode==0,src,'cycle census failed',x.returncode)
        data=x.stdout.decode('ascii').splitlines()
        lines=['source '+sha]+[t for t in data if t.startswith(('K ','bank '))]
        orig=[t for t in data if not t.startswith(('K ','bank '))]
        expected=src.read_text(encoding='ascii').splitlines()
        need(normal(orig)==normal(expected),src,'first-pass discrepancy',orig[-1],expected[-1])
        r=parse(lines,kind,ctr,sha,src)
        path.parent.mkdir(exist_ok=True,parents=True)
        temp=path.with_suffix('.partial')
        temp.write_text('\n'.join(lines)+'\n',encoding='ascii',newline='\n');temp.replace(path)
        if verbose:print(kind,i,round(time.monotonic()-start,2),'s',len(lines)-2,'records',r['mixed'],'mixed',flush=True)
        return r
    return parse(path.read_text(encoding='ascii').splitlines(),kind,ctr,sha,src)
def main():
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('source',type=Path);q.add_argument('archive',type=Path)
    q.add_argument('families',nargs='*')
    q.add_argument('--bin',type=Path)
    q.add_argument('--inputs',type=Path)
    q.add_argument('--suffix',default='.exe' if os.name=='nt' else '')
    q.add_argument('--jobs',type=int,default=1)
    q.add_argument('--start',type=int,default=0);q.add_argument('--stop',type=int)
    q.add_argument('--partial',action='store_true')
    a=q.parse_args()
    if a.bin:
        if not a.inputs:a.inputs=a.bin/'all'
        for d in range(3):need(hashlib.sha256((a.inputs/f'd{d}.bin').read_bytes()).hexdigest()==plans[d][1])
    for k in a.families or list(families):
        n=families[k];total=Counter()
        files=[i for i in range(a.start,a.stop or n) if not a.partial or (a.source/k/f'{i:04d}.txt').exists()]
        with ThreadPoolExecutor(a.jobs) as ex:
            for c in ex.map(lambda j:run(a,k,j,True),files):
                for key,v in c.items():
                    if key.endswith('_cap'):total[key]=max(v,total[key])
                    else:total[key]+=v
        print(k,len(files),'of',n,' '.join(z+'='+str(total[z]) for z in columns+['skipped']),flush=True)
if __name__=='__main__':main()
