"""Recheck the two fixed sites, partition and all deferred five-contact leaves."""
from pathlib import Path
import sys,struct,subprocess,hashlib,math
from collections import Counter
from fractions import Fraction
from run import PLANS,PARTS,ext
from prepare import HERE,signature,need
import complete as c
import origin
c.families=PARTS
def leaves(roots,body,checker,emit=None):
    lines=iter(body.splitlines())
    cnt=Counter();top=0
    data=[];width=Fraction()
    def rec(k,s,d):
        nonlocal top,width
        code,key,*args=next(lines).split()
        if code=='X':raise ValueError(('open',k,s,d,code,args))
        need(int(key)==k and code in {'P','B','L'},k,code,args)
        need(len(s)==10 and len(set(zip(s[::2],s[1::2])))==5)
        cnt[code]+=1
        if code=='L':
            j,t=map(int,args)
            need(0<=j<len(d) and t>=312)
            cnt['work']+=t
            a=list(d);a[j]=a[-1];a.pop()
            rec(k,s,tuple(a));rec(k,c.grow(s,d,[int(i==j) for i in range(len(d))]),d)
            return
        t=int(args[0])
        need(312<=t<=2600000)
        top=max(top,t);cnt['work']+=t
        if code=='P':
            need(not d and len(args)==1)
            data.append(c.line(t,0,-1,*s))
            return
        n,w,*block=map(int,args[1:])
        need(n==len(d)>0 and -1<=w<n and len(block)==3*n and sum(block[2::3])<=t)
        next_d=[];radices=[];spec=[];slope=Fraction()
        for i,(a,m,h) in enumerate(d):
            lo,p,v=block[3*i:3*i+3]
            need(1<=p<=320 and v>=0 and h>=1)
            b=math.lcm(p,h)
            next_d.append((a,m,b));radices.append(b//h)
            spec.extend([a,m,lo,p,v])
            slope+=Fraction(v,p);cnt['stride_'+str(p)]+=1
        width=max(width,slope)
        data.append(c.line(t,n,w,*s,*spec))
        for j in range(1,math.prod(radices)):
            delta=[]
            for b in radices:
                j,r=divmod(j,b);delta.append(r)
            rec(k,c.grow(s,d,delta),tuple(next_d))
    for k,(s,d) in enumerate(roots):rec(k,s,d)
    tag,n,m,u=next(lines).split()
    need(tag=='total' and int(n)==len(roots) and int(m)==cnt['L']+cnt['P']+cnt['B']
         and int(u)==cnt['work'] and not list(lines) and len(data)==cnt['P']+cnt['B'])
    if emit is not None:emit(data)
    if checker:
        q=subprocess.check_output([str(checker.resolve())],input=''.join(data).encode('ascii'),creationflags=c.flags)
        need(q.split()[:2]==[b'certified',str(len(data)).encode('ascii')])
        cnt.update(replayed=len(data),replay_steps=int(q.split()[-1]))
    return cnt,top,width
def main():
    p=c.argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bin',type=Path,help='generate missing subpartitions and replay exceptional leaves')
    p.add_argument('--input',type=Path,default=HERE)
    p.add_argument('--partial',action='store_true')
    p.add_argument('--plans',type=Path)
    a=p.parse_args()
    base=a.plans or a.bin
    need(base is not None)
    plans=[(base/f'd{d}.bin').read_bytes() for d in range(3)]
    for tab,expected in zip(plans,PLANS,strict=True):need(signature(tab)==expected)
    main={};peak=0;steep=0
    for k,n in PARTS.items():
        d=2 if k=='spaces' else int(k in ('inner','planes'))
        tab=plans[d]
        tot=Counter();deferred=Counter();h=hashlib.sha256()
        checker=a.bin/ext('witness') if a.bin else None
        for i in range(n):
            name=f'{i:04d}.txt';path=a.input/k/name
            if a.partial and not path.exists():continue
            stat,_,slope,length,roots,_,digest=c.audit_shard(k,i,path)
            h.update(c.line(name,digest).encode())
            tot.update(stat)
            peak=max(peak,length);steep=max(steep,slope)
            if not roots:continue
            enriched=[]
            for row,(s,gap) in zip(origin.check(path,k,d,tab,28,roots),roots,strict=True):
                enriched.append((s+row[10:],gap))
            inp=''.join(c.line(t,len(gap),*s,*c.flat(gap)) for t,(s,gap) in enumerate(enriched)).encode()
            r=a.bin/ext('residual') if a.bin else None
            body=c.proof(r,a.input/'deferred'/(k+'-'+name),inp)
            h.update(body.encode())
            stat,hi,w=leaves(enriched,body,checker)
            deferred.update(stat)
            peak=max(peak,hi);steep=max(steep,w)
        print(k,tot['shards'],n,h.hexdigest(),flush=True)
        for part,counts in [('main',tot),('deferred',deferred)]:
            print(part,*[f'{w}={counts[w]}' for w in sorted(counts) if counts[w]],flush=True)
        if not a.partial:need(tot['shards']==n and tot['rows']==PLANS[d][0])
        main[k]=tot
    if not a.partial:
        need(main['near']['finite']==main['outer']['near'])
        need(main['inner']['near']==main['planes']['near']+main['planes']['slab'])
        need(main['inner']['roots']==main['planes']['near'])
    print('max base',peak,'max slope sum',steep)
    print('PARTIAL' if a.partial else 'All fifth-contact partitions verified.',
          'With independent replay of deferred certificates.' if a.bin else 'No geometric replay requested.')
if __name__=='__main__':main()
