"""Extract the exact entry time of every retained residue chart.
The same run also exports the large-target forms and every nonstandard
cyclic word (rotation chosen by the program). Requires the BOTH build.
"""
from concurrent.futures import ThreadPoolExecutor
import sys,os,gzip,hashlib,subprocess,math,time,argparse
from pathlib import Path
from collections import Counter,namedtuple,defaultdict
import dual
from itertools import product
from dual import ROOT,flags,need,families
import profiles as f
from project import write

Chart=namedtuple('Chart','leaf base active entry de')
def parse(s):
    t,*data=s.split()
    need(t=='P' and len(data)==11,s[:90])
    z=tuple(map(int,data))
    return Chart(z[0],z[1:4],z[4:7],z[7],z[8:])
def leaves(a,k,i,part):
    path=a.source/k/f'{i:04d}.txt'
    if a.partial and not path.exists():return None
    if part!='extra':return f.leaves(a,k,i,part)
    q=a.extra/k/f'{i:04d}.txt.gz'
    if a.partial and not q.exists():return None
    dual.job(a,k,i)
    return [s[2:]+'\n' for s in gzip.decompress(q.read_bytes()).decode('ascii').splitlines() if s.startswith('R ')]
def putfile(path,raw):
    if path.exists():
        need(gzip.decompress(path.read_bytes())==raw,path,'second execution mismatch')
    else:write(path,raw)
def auth(v):
    bits=''.join(v).encode('ascii')
    return bits,('input '+hashlib.sha256(bits).hexdigest()+'\n').encode('ascii')
def check_grid(group,dim):
    """The last triple sets the cutoffs. Each grid tuple must occur once.
    A separate orbit replay is needed to justify the cutoffs themselves.
    """
    need(group and 0<=dim<=3,'empty grid or illegal dimension')
    cap=group[-1][0]
    need(math.prod(cap)==len(group) and all(h==1 for h in cap[dim:]),'grid bounds',cap)
    for x,(base,active) in zip(product(*(range(1,h+1) for h in cap)),group,strict=True):
        need(x==base and all(bool(active[j])==(j<dim and x[j]==cap[j])
                             for j in range(3)),'non-Cartesian grid',x,base,active,cap)

def check_body(data,v,limits):
    group=[];dim=-1
    words=0;events=0;nst=0;items=0;hi=0;last=-1;sets=Counter()
    for row in data.splitlines():
        if row.startswith('W '):
            _,j,s=row.split();need(int(j)==words and len(s)>0 and all(x in '01' for x in s))
            words+=1
        elif row.startswith('G '):
            j,d,u=map(int,row[1:].split())
            need(j==last+1 and 0<=d<int(v[j].split()[1]) and 0<=u<words,j,d,u)
            events+=1
        else:
            b=parse(row)
            need(min(b.base)>0 and set(b.active)<={0,1} and 0<=b.leaf<len(v)
                 and all(g>=0 and (h or g==0) for h,g in zip(b.active,b.de)),b)
            need(b.leaf==last or b.leaf==last+1,b)
            d=int(v[b.leaf].split()[1])
            need(not any(b.active[d:]) and not any(x!=1 for x in b.base[d:]) and b.entry>=0,b)
            if b.leaf!=last:
                if group:check_grid(group,dim)
                group=[];dim=d
            group.append((b.base,b.active))
            items+=1;hi=max(hi,b.entry)
            if any(b.de):nst+=1
            last=b.leaf;sets[last]+=1
    check_grid(group,dim)
    need(items==limits[2] and len(v)==len(sets) and hi==limits[8],items,len(v),len(sets))
    return Counter(jobs=1,leaves=len(v),words=words,events=events,charts=items,variable=nst,
                   work=limits[1],represented=limits[3],max_t=hi)
def task(a,k,i,part):
    label=f'{k}-{i:04d}-{part}'
    runfile=a.directory/(label+'.txt.gz')
    v=leaves(a,k,i,part)
    if v is None:return None
    if not v:
        need(not runfile.exists(),runfile,'empty input')
        return Counter(empty=1)
    data,tag=auth(v)
    project=a.folder/(label+'.txt.gz')
    fresh=not runfile.exists()
    if fresh:
        need(a.exe,'missing charts',label)
        started=time.monotonic()
        x=subprocess.run([a.exe.resolve()],input=data,stdout=subprocess.PIPE,creationflags=flags)
        need(x.returncode==0,label,x.returncode)
        *rows,total=x.stdout.replace(b'\r\n',b'\n').splitlines(keepends=True)
        profiles=b''.join(l for l in rows if l.startswith(b'A '))
        other=b''.join(l for l in rows if not l.startswith(b'A '))
        raw=tag+other+total
        if part=='extra':need(not profiles,label,'discarded chart could be relevant')
        else:putfile(project,tag+profiles+total)
    else:raw=gzip.decompress(runfile.read_bytes())
    need(raw.startswith(tag),runfile,'input')
    body,footer=raw[len(tag):].decode('ascii').rstrip('\n').rsplit('\n',1)
    need(footer.startswith('total '))
    limits=list(map(int,footer.split()[1:]))
    need(limits[0]==len(v) and len(limits)==11,label,'footer')
    if part!='extra':
        forms=gzip.decompress(project.read_bytes())
        need(forms.startswith(tag) and forms.splitlines()[-1].decode()==footer,label,'target files')
    else:need(limits[4]==0 and limits[5]==0)
    statistics=check_body(body,v,limits)
    if fresh:
        putfile(runfile,raw)
        print(label,round(time.monotonic()-started,1),'s',len(v),'certificates',statistics['charts'],'charts',flush=True)
    return statistics
def arguments(p):
    dual.arguments(p)
    p.add_argument('--directory',type=Path,default=ROOT/'entries')
    p.add_argument('--folder',type=Path,default=ROOT.parent/'spectrum'/'forms')
    p.set_defaults(bin=None)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    arguments(p)
    p.add_argument('families',nargs='*')
    p.add_argument('--part',choices=['main','extra','deferred'])
    p.add_argument('--jobs',type=int,default=1);p.add_argument('--exe',type=Path)
    p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int)
    a=p.parse_args();a.bank=a.archive
    total=Counter()
    for k in a.families or families:
        count=Counter();n=families[k]
        args=[(k,i,j) for i in range(a.start,a.stop or n)
              if not a.partial or (a.source/k/f'{i:04d}.txt').exists()
              for j in ['extra','main','deferred'] if not a.part or a.part==j]
        with ThreadPoolExecutor(a.jobs) as pool:
            for result in pool.map(lambda work:task(a,*work),args):
                if result is None:continue
                for col,v in result.items():
                    for out in [total,count]:
                        if col=='max_t':out[col]=max(v,out[col])
                        else:out[col]+=v
        print(k,count['jobs']+count['empty'],'of',len(args),dict(count),flush=True)
    print('total',dict(total),flush=True)
    if a.partial or a.part or a.families or a.start or a.stop:print('PARTIAL.')
    else:need(total['jobs']==len(list(a.directory.glob('*.txt.gz'))))
if __name__=='__main__':main()
