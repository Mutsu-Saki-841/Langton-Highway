"""Exact images on the 297 parent progressions. Rebuild with --exe.
Use the complete forms/, bank/, and triples/all directories for exclusions.
A partial run only certifies individual positive witnesses.
"""
import argparse,hashlib,gzip,sys,subprocess,os,types
from pathlib import Path
from collections import defaultdict,Counter
import profiles as f
from profiles import need,flags
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[2]/'Langton-Highway'/'research'/'advance'
GAPS='552e57bf1013e2af58f6f91e6e9f489eaca307ad1e988798696bf145fe6c1e3c'
def gaps(advance):
    return advance/'prescribe'/'triple'/'gaps.txt'
def targets(advance):
    data=gaps(advance).read_bytes().replace(b'\r\n',b'\n')
    need(hashlib.sha256(data).hexdigest()==GAPS,'different parent data')
    rows=[tuple(map(int,v.split())) for v in data.splitlines()]
    import math
    need(len(rows)==297 and all((a-b)%math.gcd(p,q)
                               for i,(x,a,p) in enumerate(rows) for y,b,q in rows[:i]),'overlap')
    return rows
def paths(a):
    return sorted(a.folder.glob('*.txt.gz'))
def input_string(a,stream=None):
    digest=hashlib.sha256()
    count=0
    for path in paths(a):
        z=gzip.decompress(path.read_bytes()).splitlines()
        need(z[0].startswith(b'input ') and z[-1].startswith(b'total '),path)
        data=b'F '+path.name.split('.')[0].encode()+b'\n'+b'\n'.join(z[1:-1])+b'\n'
        if stream:stream.write(data)
        digest.update(data)
        count+=len(z)-2
    return count,digest.hexdigest()
def compute(a):
    if a.exe:
        with subprocess.Popen([a.exe.resolve(),gaps(a.advance)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                              creationflags=flags) as p:
            n,key=input_string(a,p.stdin)
            p.stdin.close()
            body=p.stdout.read().replace(b'\r\n',b'\n')
            need(p.wait()==0,'intersection program failed')
        raw=('input '+key+'\n').encode()+body
        write(a.output/'hits.txt.gz',raw)
    else:
        n,key=input_string(a)
        raw=gzip.decompress((a.output/'hits.txt.gz').read_bytes())
    inp,*data,footer=raw.decode('ascii').splitlines()
    need(inp=='input '+key,'input mismatch')
    t,total,cells,pairs,two,clipped,kept,dropped=footer.split()
    need(t=='summary' and n==int(total) and int(kept)==len(data),'unexpected summary')
    print('forms',n,'sha256',key,'orthants',cells,'intersections',pairs,'multivariate',two,
          'clipped',clipped,'hits',kept,'dominated',dropped,flush=True)
    return data
def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.partial')
    tmp.write_bytes(gzip.compress(data,compresslevel=9,mtime=0))
    tmp.replace(path)
def witness(a,data,T):
    work=defaultdict(list)
    seen=set()
    for no,v in enumerate(data):
        k,h,l,name,j,*u=v.split()
        k,h,l,j=map(int,(k,h,l,j))
        need(len(u)==6 and 0<=k<len(T) and min(h,l,j)>=0,v)
        key=k,l,h%l if l else h
        need(key not in seen,'duplicate',key)
        seen.add(key)
        work[name].append((no,k,h,l,j,tuple(map(int,u[:3])),tuple(map(int,u[3:]))))
    results=[None]*len(data)
    a.archive=a.bank;a.bin=None
    for name,block in sorted(work.items()):
        family,part,kind=name.split('-')
        z=f.leaves(a,family,int(part),kind)
        lines=gzip.decompress((a.folder/(name+'.txt.gz')).read_bytes()).decode('ascii').splitlines()
        need(lines[0]=='input '+hashlib.sha256(''.join(z).encode('ascii')).hexdigest(),name)
        cache={}
        for no,k,h,l,j,x,y in block:
            if j not in cache:cache[j]=f.parse(lines[1+j])
            u=cache[j];label=f.location(z[u.leaf])
            r,base,period=T[k]
            need(min(x+y)>=0 and bool(l)==any(y),no)
            b,d,caps=f.at(u,r)
            need(b+f.dot(d,x)+sum(min(d0,f.dot(w,x)) for d0,w in caps)==base+h*period,no)
            need(f.dot(d,y)==l*period and
                 all(f.dot(w,y)==0 or f.dot(w,x)>=d0 for d0,w in caps),no,'varying clip')
            entry=u.entry+f.dot(u.de,x);de=f.dot(u.de,y)
            sites=f.sample(label,u,x)
            other=f.sample(label,u,tuple(t+s for t,s in zip(x,y)))
            delta=tuple(v-w for v,w in zip(other,sites))
            need(len(set(zip(sites[::2],sites[1::2])))==3 and
                 entry>=base+h*period and de>=l*period and bool(l)==any(delta),no)
            results[no]=(k,h,l,*sites,*delta,entry,de)
    return results
def run(a):
    T=targets(a.advance)
    data=compute(a)
    results=witness(a,data,T)
    title='partial' if a.partial else 'full'
    raw=(title+' '+GAPS+'\n'+''.join(' '.join(map(str,z))+'\n' for z in results)).encode()
    dest=a.output/'sites.txt.gz'
    if a.exe:write(dest,raw)
    else:need(raw==gzip.decompress(dest.read_bytes()),'witness output mismatch')
    print('checked all base sites, slopes, saturations and entry times',
          hashlib.sha256(raw).hexdigest())
    first={k for k,h,*_ in results if h==0}
    missing=sorted((x,r,i) for i,(r,x,s) in enumerate(T) if i not in first)
    print('parents met',len({x[0] for x in results}), 'first terms',len(first),
          'every index by one row',sum(i==0 and d==1 for k,i,d,*_ in results),
          'isolated',sum(x[2]==0 for x in results))
    print('first unrepresented parent starts',missing[:5])
    print('periods',Counter(x[2] for x in results).most_common(15))
    if a.partial:print('PARTIAL. Only the positive witnesses are certified.')
    return results
def options(p):
    p.add_argument('--source',type=Path,default=ROOT.parent/'all')
    p.add_argument('--bank',type=Path,default=ROOT/'bank')
    p.add_argument('--folder',type=Path,default=ROOT/'forms')
    p.add_argument('--advance',type=Path,default=REPO)
    p.add_argument('--partial',action='store_true')
    p.add_argument('--output',type=Path)
def main():
    p=argparse.ArgumentParser(description=__doc__);options(p)
    p.add_argument('--exe',type=Path)
    a=p.parse_args()
    if a.partial:need(a.output and a.output.resolve()!=ROOT,'use separate partial output')
    if not a.output:a.output=ROOT
    if not a.partial:
        # Reconcile the full shard inventory with exactly the supplied forms.
        a.exe,program=None,a.exe
        a.archive=a.bank;a.bin=a.family=a.part=None
        count=0
        for v in f.config(a):
            result=f.resolve(a,*v)
            need(result is not None,v)
            count+=int(result[0]['leaves']>0)
        need(count==len(paths(a)),'missing or extra form files')
        a.exe=program
    run(a)
if __name__=='__main__':main()
