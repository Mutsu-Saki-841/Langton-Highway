"""Produce exact short-window counts on every retained affine chart.
Input format of the linked files is documented in SHARP.md. The optional
short-only supplement is internal to this comparison, not the inverse census.
"""
import argparse,math,time,gzip,subprocess
from concurrent.futures import ThreadPoolExecutor
from collections import Counter,namedtuple
from pathlib import Path
import sections
from sections import ROOT,f,need,dual,write,flags,families
Row=namedtuple('Row','leaf base active entry de grad live fixed value prices')
def parse(line):
    tag,*q=line.split()
    need(tag==b'Q')
    u=iter(map(int,q))
    def take(n):return tuple(next(u) for _ in range(n))
    index=next(u);b=take(3);a=take(3);e=next(u);v=take(3);g=take(3)
    h=tuple((next(u),take(3)) for _ in range(next(u)))
    fixed=take(3);values=take(19)
    prices=tuple(take(16) if n else (0,)*16 for n in g)
    need(0<=index and min(b)>=1 and set(a)<={0,1} and min(g)>=0 and min(fixed)>=0)
    need(all(h0>25 and min(c)>=0 and any(c) for h0,c in h))
    need(all(0<=prices[j][0] and all(x<=y for x,y in zip(prices[j],prices[j][1:]))
             and (a[j] or v[j]==0) for j in range(3)))
    need(next(u,None) is None and all(x<=y for x,y in zip(values,values[1:])) and 0<=values[0]<=values[-1]<=e)
    need(all(g[j]+sum(c[j] for l,c in h)==v[j] and prices[j][-1]<=g[j] for j in range(3)))
    return Row(index,b,a,e,v,g,h,fixed,values,prices)
def labels(a,k,i,j):
    if j!='short':return sections.leaves(a,k,i,j)
    name=a.brief/k/f'{i:04}.txt'
    if a.partial and not name.exists():return None
    need(a.bin is None)
    dual.job(a,k,i)
    return [s[2:]+'\n' for s in name.read_text(encoding='ascii').splitlines() if s.startswith('S ')]
def run(a,k,i,j):
    tag=f'{k}-{i:04}-{j}'
    dest=a.ratings/(tag+'.txt.gz')
    v=labels(a,k,i,j)
    if v is None:return None
    if not v:
        need(not dest.exists())
        return Counter(empty=1)
    data,head=sections.auth(v)
    fresh=not dest.exists()
    if fresh:
        need(a.exe,'missing',tag)
        t=time.monotonic()
        u=subprocess.run([a.exe.resolve()],input=data,stdout=subprocess.PIPE,creationflags=flags)
        need(u.returncode==0,tag)
        raw=head+u.stdout.replace(b'\r\n',b'\n')
    else:raw=gzip.decompress(dest.read_bytes())
    need(raw.startswith(head))
    lines=raw.splitlines();stats=list(map(int,lines[-1].split()[1:]))
    need(len(stats)==11 and stats[0]==len(v) and stats[2]==stats[4]==len(lines)-2,tag)
    if j=='short':
        groups=[[] for _ in v]
        for rawrow in lines[1:-1]:
            obj=parse(rawrow)
            need(obj.leaf<len(v),obj.leaf,tag)
            groups[obj.leaf].append((obj.base,obj.active))
        for group,item in zip(groups,v,strict=True):
            sections.check_grid(group,int(item.split()[1]))
    else:
        e=a.directory/dest.name
        if not a.partial or e.exists():
            chk=gzip.decompress(e.read_bytes()).splitlines()
            need(chk[0]==lines[0] and chk[-1].split()[:5]==lines[-1].split()[:5])
            pt=(s for s in chk if s.startswith(b'P '))
            for t1,t2 in zip(pt,lines[1:-1],strict=True):
                need(t1[2:]==b' '.join(t2.split(b' ',12)[1:12]),tag,t1,t2[:80])
    if fresh:
        write(dest,raw)
        print(tag,round(time.monotonic()-t,1),'s','inputs',len(v),'charts',stats[2],flush=True)
    return Counter(jobs=1,leaves=len(v),charts=stats[2],work=stats[1],represented=stats[3])
def arguments(p):
    sections.arguments(p)
    p.add_argument('--brief',type=Path,default=ROOT/'short')
    p.add_argument('--ratings',type=Path,default=ROOT/'ratings')
def main():
    p=argparse.ArgumentParser(description=__doc__);arguments(p)
    p.add_argument('families',nargs='*')
    p.add_argument('--jobs',type=int,default=1);p.add_argument('--exe',type=Path)
    p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int)
    a=p.parse_args();a.bank=a.archive
    total=Counter()
    for k in a.families or families:
        entries=[(k,i,z) for i in range(a.start,a.stop or families[k])
                  if not a.partial or (a.source/k/f'{i:04d}.txt').exists()
                  for z in ('short','main','deferred')]
        with ThreadPoolExecutor(a.jobs) as workers:
            for item in workers.map(lambda arg:run(a,*arg),entries):
                if item is not None:total.update(item)
        print('through',k,dict(total),flush=True)
    if a.partial or a.start or a.stop or a.families:print('PARTIAL.')
    else:need(total['jobs']==len(list(a.ratings.glob('*.txt.gz'))))
if __name__=='__main__':main()
