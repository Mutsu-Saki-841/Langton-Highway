"""Long primitive factors attainable from three black sites and slopes of
maximum defect counts for all fixed window lengths at once.
"""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from fractions import Fraction as F
import argparse,gzip,hashlib,math,itertools
import sections
from sections import f,need,ROOT
from maximal import solve
from example import path
from project import write
W=path([],9977+104)[0][9977:]
@lru_cache(None)
def legal(r):
    v=W*((103+r+103)//104)
    return {v[i:i+r] for i in range(104)}
@lru_cache(None)
def primitive(w):
    p=(w+w).find(w,1)
    need(p>0 and len(w)%p==0)
    u=w[:p]
    need(u not in legal(p) or p!=104)
    need(u==min(u[i:]+u[:i] for i in range(p)),'not in canonical rotation')
    return u
@lru_cache(None)
def match(w):
    n=len(w)
    v=w*((n+20+n-1)//n)
    short=tuple(sum(v[i:i+r] not in legal(r) for i in range(n)) for r in range(1,21))
    bad=[i for i in range(n) if v[i:i+21] not in legal(21)]
    need(bad,'standard cycle')
    bad.append(bad[0]+n)
    gaps=sorted(b-a-1 for a,b in zip(bad,bad[1:]) if b-a>1)
    need(short[:4]==(0,)*4)
    return short,tuple(gaps)
@lru_cache(None)
def cost(u,r):
    short,gaps=match(u)
    if r<21:return short[r-1]
    return len(u)-sum(max(0,x+21-r) for x in gaps)
@lru_cache(None)
def displacement(u):
    x=y=a=0;b=1
    for bit in u:
        a,b=(-b,a) if bit==49 else (b,-a)
        x+=a;y+=b
    need((a,b)==(0,1) and abs(x)==abs(y)>0,'drift',len(u),x,y,a,b)
    return abs(x)
def ordered(t):
    return sorted(t,key=lambda u:(len(u),u))
def inventory(a):
    shapes=Counter();first={}
    for path_ in sorted(a.directory.glob('*.txt.gz')):
        rows=gzip.decompress(path_.read_bytes()).splitlines()
        label=path_.name.split('.')[0]
        k,part,source=label.split('-')
        if source=='extra':
            need(not any(x.startswith((b'W ',b'G ')) for x in rows),path_)
            continue
        seeds=sections.leaves(a,k,int(part),source)
        need(rows[0]+b'\n'==sections.auth(seeds)[1],path_)
        words=[];events=defaultdict(lambda:defaultdict(list))
        for s in rows[1:-1]:
            if s.startswith(b'W '):
                _,num,w=s.split()
                need(int(num)==len(words))
                u=primitive(w);words.append((u,len(w)//len(u)))
            elif s.startswith(b'G '):
                i,j,z=map(int,s[1:].split())
                need(0<=i<len(seeds) and 0<=j<int(seeds[i].split()[1]) and 0<=z<len(words),i,j,z)
                events[i][j].append(words[z])
        required=set()
        for i,L in events.items():
            m=f.location(seeds[i]);group=[]
            for j,b in L.items():
                axis,mask,q=m.axes[j]
                need(all(t*displacement(u)==2*q for u,t in b),'scale',label,i,j,q)
                group.append((mask,q,tuple(sorted(b))))
                required.add((i,j))
            sig=tuple(sorted(group))
            shapes[sig]+=1
            if sig not in first:first[sig]=(label,i,seeds[i].rstrip())
        # Different representations of the same cycle must give exactly
        # the stored increments for long windows, including multiplicity.
        for t in gzip.decompress((a.folder/path_.name).read_bytes()).decode().splitlines()[1:-1]:
            r=f.parse(t)
            for j,on in enumerate(r.active):
                req=events.get(r.leaf,{}).get(j,[]) if on else []
                need(sum(m*len(u) for u,m in req)==r.grad[j])
                if req:
                    required.discard((r.leaf,j))
                    runs=sorted(x for u,m in req for x in match(u)[1]*m if x>25)
                    need(runs==sorted(r.wheel[j]),label,r.leaf)
        need(not required,'missing active growth profile',required)
    return shapes,first
def rate(sig,r):
    return solve(tuple((sum(n*cost(u,r) for u,n in v),m,q) for m,q,v in sig))
def main():
    p=argparse.ArgumentParser(description=__doc__);sections.arguments(p)
    p.add_argument('--write',type=Path)
    a=p.parse_args();a.bank=a.archive;a.exe=None
    if a.partial:
        print('PARTIAL. Inclusion only.')
        need(a.write is None or a.write.resolve()!=ROOT.resolve())
    else:
        full=0
        for k,n in sections.families.items():
            for i in range(n):
                for part in ('main','extra','deferred'):
                    full+=sections.task(a,k,i,part)['jobs']
        need(full==len(list(a.directory.glob('*.txt.gz'))))
    need(len(legal(20))==104)
    shapes,first=inventory(a)
    roots=ordered({u for sig in shapes for m,q,v in sig for u,d in v})
    counts=Counter(len(u) for u in roots)
    names={u:str(len(u))+(chr(97+sum(1 for v in roots if len(v)==len(u) and v<u))
           if counts[len(u)]>1 else '') for u in roots}
    def typ(sig):
        return tuple((m,q,tuple((names[u],z) for u,z in v)) for m,q,v in sig)
    def display(sig):
        return ';'.join(str(m)+'/'+str(q)+'/'+'+'.join(str(z)+'*'+w for w,z in sorted(v)) for m,q,v in typ(sig))
    def primitive_mix(sig):
        return tuple(sorted(tuple(sorted(names[u] for u,n in v)) for _,_,v in sig))
    print('non-W roots',len(roots),'periods',*[names[u] for u in roots])
    print('shapes',len(shapes),'active axes',dict(Counter({d:sum(n for s,n in shapes.items() if len(s)==d)
                                  for d in range(1,4)})))
    print('distinct combinations',len(set(map(primitive_mix,shapes))))
    cap=max([21]+[21+x for u in roots for x in match(u)[1]])
    print('stable from',cap)
    sets=sorted(shapes,key=typ)
    winners=Counter()
    roll=[]
    for r in range(5,cap+2):
        best=max(rate(sig,r) for sig in sets)
        arg=tuple(sig for sig in sets if rate(sig,r)==best)
        winners.update(arg);roll.append((r,best,arg))
        need(best>0)
    groups=itertools.groupby(roll,key=lambda row:(row[1],row[2]))
    for (b,arg),grp in groups:
        lo,*rest=[r for r,_,_ in grp]
        hi=(rest or [lo])[-1]
        print(lo,'to',hi if hi<=cap else 'inf',b,', '.join(display(s) for s in arg))
    for sig in sorted(winners,key=typ):
        print('sample',display(sig),*first[sig])
    if a.write:
        content=b''.join(names[u].encode()+b' '+u+b'\n' for u in roots)
        write(a.write/'periods.txt.gz',content)
        def lines(filename,rows):
            data=''.join(' '.join(map(str,t))+'\n' for t in rows)
            (a.write/filename).write_text(data,encoding='ascii',newline='\n')
        lines('passages.txt',[(names[u],displacement(u),u.count(b'1'),cost(u,5),cost(u,9),
              cost(u,21),cost(u,66),21+max(match(u)[1] or (0,)),hashlib.sha256(u).hexdigest()) for u in roots])
        lines('bundles.txt',[(display(s),shapes[s],*first[s]) for s in sets])
        lines('slopes.txt',[(r,b,*[display(s) for s in arg]) for r,b,arg in roll[:-1]])
    if not a.partial:print('Full inventory checked.')
if __name__=='__main__':main()
