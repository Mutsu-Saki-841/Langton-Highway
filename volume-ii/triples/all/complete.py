"""Exhaust the sub-orthants left by work.py.  Always check the partition.
Use --produce EXE to construct missing small proof files and --check EXE
for an independent geometric replay of every region, from time zero. The
three-cell CLI requires a verifier built with -DCLEAN_ENDPOINT.
Without --partial every shard of all five families must be present.
"""
from collections import Counter
from pathlib import Path
import sys, math, argparse, subprocess, os, hashlib, types
from fractions import Fraction
import work, shapes, origin
from work import need
families={'near':1024,'outer':768,'inner':768,'planes':1024,'spaces':46}
flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
def line(*x):
    return ' '.join(map(str,x))+'\n'
def flat(x):return [u for v in x for u in v]
def grow(seed,gaps,steps):
    out=list(seed)
    for (a,m,h),n in zip(gaps,steps,strict=True):
        dx=(2 if a>0 else -2)*n*h
        for i in range(3):
            if m>>i&1:
                out[2*i]+=dx
                out[2*i+1]+=dx if abs(a)==1 else -dx
    return tuple(out)
def deferred(label,v):
    # Only sweep writes the *unshifted* sites. The degree on U is
    # the first unproved value, whether or not that sample entered W.
    if label=='near':
        return tuple(v[2:8]),()
    if label in ('outer','inner'):
        axis,mask=v[3:5];steps=((axis,mask,1),)
        return grow(v[5:11],steps,[v[2]]),steps
    return tuple(v[4:10]),tuple((a,b,1) for a,b in zip(v[10::2],v[11::2],strict=True))
def audit_shard(label,i,path):
    parts=families[label]
    if label=='near':
        d,parse,extra=0,work.points,[]
    else:
        d,parse,extra=shapes.mode(label)
    args=types.SimpleNamespace(kind=label,n=work.plans[d][0],parts=parts)
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    lines=raw.decode('ascii').splitlines()
    stats,ex,h=parse(lines,args,i)
    stats.update(shards=1)
    roots=[];maxvol=0;maxlen=ex[0]
    for j,s in enumerate(lines):
        if s.startswith('U '):
            roots.append(deferred(label,list(map(int,s.split()[1:]))))
        elif s.startswith('exposure '):
            maxvol=int(s.split()[1])
            if label in ('outer','inner'):maxlen=max(maxlen,int(s.split()[4]))
        elif s.startswith('F '):
            stats.update(special=1)
    need(len(roots)==stats['unresolved'],label,i)
    inp=''.join(line(k,len(g),*s,*flat(g)) for k,(s,g) in enumerate(roots)).encode('ascii')
    return stats,h,maxvol,maxlen,roots,inp,hashlib.sha256(raw).hexdigest()
def proof(exe,path,inp):
    header='input '+hashlib.sha256(inp).hexdigest()
    if exe and not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        x=subprocess.run([exe.resolve()],input=inp,stdout=subprocess.PIPE,check=True,creationflags=flags)
        data=x.stdout.decode('ascii').replace('\r\n','\n')
        need(data.splitlines()[-1].startswith('total '),'unfinished',path)
        tmp=path.with_suffix('.partial')
        tmp.write_text(header+'\n'+data,encoding='ascii',newline='\n')
        tmp.replace(path)
    raw=path.read_text(encoding='ascii')
    top,body=raw.split('\n',1)
    need(top==header,'wrong residual input',path)
    return body
def validate(roots,body,checker,where,failed,require_endpoint=False):
    counts=Counter();maxlen=0;mv=Fraction(0);totalsteps=0;checks=[]
    values=iter(body.splitlines())
    def run(k,seed,gaps):
        nonlocal maxlen,mv,totalsteps
        s=next(values);tag,*ints=s.split()
        i,*v=map(int,ints);d=len(gaps)
        need(i==k and len(seed)==6 and len(set(zip(seed[::2],seed[1::2])))==3,where,k,s)
        counts[tag]+=1
        if tag=='X':
            need(v[0]==d and v[2:]==[*seed,*flat(gaps)],where,k,s)
            failed.append((where,s))
            return
        if tag=='L':
            f,e=v
            need(0<=f<d and e>0,where,k,s)
            # Axis f is exchanged with the final one on the closed face.
            g=list(gaps);g[f]=g[-1];g.pop()
            run(k,seed,tuple(g))
            run(k,grow(seed,gaps,[int(j==f) for j in range(d)]),gaps)
            totalsteps+=e
            return
        e=v[0];need(e>=312 and tag in ('B','P'),where,k,s)
        totalsteps+=e;maxlen=max(maxlen,e)
        if tag=='P':
            need(d==0 and len(v)==1,where,k,s)
            checks.append(line(e,0,-1,*seed))
            return
        _,q,order,*edges=v
        need(len(edges)==3*d and d==q and d>0 and -1<=order<d,where,k,s)
        mult=[];new=[];spec=[];slope=Fraction(0);visits=0
        for j,(a,m,r) in enumerate(gaps):
            b,w,l=edges[3*j:3*j+3]
            need(1<=w<=1024 and l>=0,where,k,s)
            spec.extend([a,m,b,w,l]);slope+=Fraction(l,w);visits+=l
            h=math.lcm(w,r)
            mult.append(h//r);new.append((a,m,h))
            counts['period_'+str(w)]+=1
            if l%(104*w):counts['non104']+=1
        need(visits<=e,where,k,s)
        mv=max(mv,slope)
        checks.append(line(e,d,order,*seed,*spec))
        # The box certificate covers the all-zero residue vector. Children
        # have the old spacing times w/gcd(w,old spacing) in each variable.
        for n in range(1,math.prod(mult)):
            delta=[]
            for u in mult:
                n,b=divmod(n,u);delta.append(b)
            run(k,grow(seed,gaps,delta),tuple(new))
    for i,(s,g) in enumerate(roots):run(i,s,g)
    tag,n,m,t=next(values).split()
    need(tag=='total' and next(values,None) is None and int(n)==len(roots),where)
    need(counts['X'] or (int(m)==sum(counts[k] for k in ('B','P','L')) and int(t)==totalsteps),where,m,t,counts,totalsteps)
    counts['sim']+=int(m);counts['work']+=int(t)
    if callable(checker):
        checker(checks)
    elif checker and checks:
        x=subprocess.run([checker.resolve()],input=''.join(checks).encode('ascii'),stdout=subprocess.PIPE,creationflags=flags)
        need(x.returncode==0 and x.stdout.split()[:2]==[b'certified',str(len(checks)).encode()],where,'independent replay',x.stdout[:280])
        if require_endpoint:
            fields=x.stdout.split()
            need(len(fields)==8 and fields[2]==b'latest' and fields[4]==b'steps'
                 and fields[6:]==[b'clean_endpoint',str(len(checks)).encode()],
                 where,'need verifier built with -DCLEAN_ENDPOINT',x.stdout[:280])
            counts['endpoint']+=len(checks)
        counts['replayed']+=len(checks)
    return counts,maxlen,mv
# Numerical claims in the three-cell article. The first three families
# use a stronger common deadline in the fourth-contact argument. These
# checks are in addition to checking the completeness of every tree.
LIMITS = {
    'near': (513870, 0),
    'outer': (501784, 624),
    'inner': (762164, 1460),
    'planes': (565050, 1460),
    'spaces': (971194, Fraction(11320,9)),
}

def article_bounds(f, base, cost):
    m, r = LIMITS[f]
    need(0 < base <= m and 0 <= cost <= r, 'article bound exceeded',f,base,cost)
    need(base <= 971194 and cost <= 2*730, 'global three-cell bound',f)
    if f in ('near','outer','inner'):
        need(base+103+26*(2098+9) <= 971194, 'fourth-contact deadline',f)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('--folder',type=Path)
    p.add_argument('--produce',type=Path)
    p.add_argument('--check',type=Path)
    p.add_argument('--partial',action='store_true')
    p.add_argument('--only',choices=list(families))
    p.add_argument('--save-rejects',type=Path)
    p.add_argument('--plans',type=Path,help='also check every deferred root against its indexed parent')
    a=p.parse_args()
    if a.only:need(a.partial,'single family selection requires --partial')
    if not a.folder:a.folder=a.source/'deferred'
    failed=[];totals={};globalmax=0;globalvol=Fraction(0)
    for f,n in families.items():
        if a.only and f!=a.only:continue
        d={'near':0,'outer':0,'inner':1,'planes':1,'spaces':2}[f]
        tab=origin.load_plans(a.plans,d,work.plans[d]) if a.plans else None
        stats=Counter();res=Counter()
        t=0;vol=Fraction(0);digest=0
        group=hashlib.sha256()
        for i in range(n):
            path=a.source/f/f'{i:04d}.txt'
            if a.partial and not path.exists():continue
            ctr,h,slope,e,roots,inp,sha=audit_shard(f,i,path)
            stats.update(ctr);digest+=h;vol=max(vol,slope);t=max(t,e)
            group.update(line(path.name,sha).encode())
            if roots:
                if tab is not None:need(sum(1 for _ in origin.check(path,f,d,tab,20,roots))==len(roots))
                name=f'{f}-{i:04d}.txt'
                body=proof(a.produce,a.folder/name,inp)
                group.update(body.encode('ascii'))
                c,hi,v=validate(roots,body,a.check,name,failed,require_endpoint=True)
                res.update(c);vol=max(vol,v);t=max(t,hi)
                if a.produce and c['X']:print('open',name,c['X'],flush=True)
        if not a.partial:need(stats['shards']==n and stats['rows']==work.plans[{'near':0,'inner':1,'outer':0,'planes':1,'spaces':2}[f]][0])
        if not a.partial:
            article_bounds(f,t,vol)
            if a.check:need(res['endpoint']==res['replayed']==res['B']+res['P'],f,'endpoint counts')
        totals[f]=stats
        print('\n',f,stats['shards'],'of',n,'digest',digest%(1<<64),group.hexdigest(),flush=True)
        print('main',' '.join(k+'='+str(v) for k,v in sorted(stats.items()) if v))
        print('deferred',' '.join(k+'='+str(v) for k,v in sorted(res.items()) if v))
        print('maximum base',t,'maximum sum of visits per unit',vol,flush=True)
        globalmax=max(globalmax,t);globalvol=max(globalvol,vol)
    if not a.partial:
        need(totals['near']['finite']==totals['outer']['near'],'fixed')
        need(totals['inner']['roots']==totals['planes']['near'],'one free gap')
        need(totals['inner']['near']==totals['planes']['near']+totals['planes']['slab'],'one total')
        need(totals['spaces']['outer']+totals['spaces']['slab']==13750,'two free gaps')
    print('guarded leaves',len(failed))
    for r in failed[:6]:print(*r)
    if a.save_rejects:
        a.save_rejects.write_text(''.join(line(i,r[0],r[1]) for i,r in enumerate(failed)),encoding='ascii')
    need(not failed,'unsupported leaves')
    print('global',globalmax,globalvol)
    if a.plans:print('Deferred roots checked against parent plans.')
    if a.partial:print('PARTIAL results only.')
    elif not a.check:print('Partitions checked. No independent geometric replay requested.')
    else:print('All partitions and all deferred regions verified (phase 0, height >= 5).')
if __name__=='__main__':main()

