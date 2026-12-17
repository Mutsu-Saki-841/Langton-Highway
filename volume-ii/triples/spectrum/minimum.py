"""Minimum number of initially black cells for exactly n bad r-windows.
Uses the first-stage program for inputs outside its old parent progressions.
The witness table must come from a checked full run. A partial table can
improve upper bounds but cannot rule out an initial triple.
"""
import sys,argparse,json,gzip,math,hashlib
from pathlib import Path
from collections import defaultdict
from project import ROOT,GAPS,targets,need
REPO=ROOT.parents[2]/'research'/'advance'

# Bind the release's complete *decompressed* coordinate table. The
# mathematical exclusion relies on the separate full-coverage proof.
FULL_SITES='66125e35078120a763464539995d33c336c70fb26a2566590b9e249248996e07'

class Table:
    def __init__(self,advance=REPO,folder=ROOT):
        self.targets=targets(advance)
        self.cases=defaultdict(list)
        raw=gzip.decompress((folder/'sites.txt.gz').read_bytes())
        data=raw.splitlines()
        need(data,'empty inverse table')
        stage,digest=data[0].decode('ascii').split()
        need(digest==GAPS and stage in ('partial','full'),'wrong parent set')
        self.complete=stage=='full'
        if self.complete:
            need(len(data)==217581 and hashlib.sha256(raw).hexdigest()==FULL_SITES,
                 'not the verified complete inverse table; recheck project.py and the full release')
        del raw
        for j,s in enumerate(data[1:]):
            k,h,l,*rest=map(int,s.split())
            need(0<=k<len(self.targets) and len(rest)==14 and min(h,l)>=0,j)
            u=tuple(rest[:6]);v=tuple(rest[6:12]);e,w=rest[12:]
            r,a,p=self.targets[k]
            need(e>=a+p*h and w>=l*p,j)
            self.cases[k].append((h,l,j,u,v,e,w))
    def parent(self,n):
        for k,(r,a,p) in enumerate(self.targets):
            if n>=a and not (n-a)%p:return k,r,(n-a)//p
        return None
    def search(self,k,t):
        best=None
        for h,l,j,u,v,e,w in self.cases[k]:
            if l:
                b,i=divmod(t-h,l)
                if i or b<0:continue
            elif t==h:b=0
            else:continue
            cand=e+w*b,j,b,u,v
            if best is None or cand<best:best=cand
        if best is None:return None
        e,j,b,u,v=best
        points=[x+b*y for x,y in zip(u,v,strict=True)]
        sites=list(zip(points[::2],points[1::2]))
        r,a,p=self.targets[k]
        need(len(set(sites))==3 and e>=a+t*p)
        return dict(r=r,n=a+t*p,sites=sites,mass=3,entry=e,method='third-contact',
                    minimum_proved=True,lower_bound=3,upper_bound=3,parent=k,row=j,parameter=b)
def legacy(advance):
    sys.path.insert(0,str(advance.resolve()/'prescribe'))
    import total
    need(total.ROOT.resolve()==(advance/'prescribe').resolve(),'wrong first-stage program')
    return total
class Inverse:
    def __init__(self,advance=REPO,folder=ROOT):
        self.table=Table(advance,folder)
        self.old=legacy(advance)
    def construct(self,r,n):
        if type(r)!=int or type(n)!=int or min(r-5,n)<0:raise ValueError('expected r>=5, n>=0')
        p=self.table.parent(n)
        if not p or r!=p[1]:
            hit=self.old.construct(r,n)
            need(hit['minimum_proved'],'old result not covered')
            return hit
        k,_,t=p
        hit=self.table.search(k,t)
        if hit is not None:return hit
        result=self.old.construct(r,n)
        if self.table.complete:
            need(not result['minimum_proved'] and result['mass']==4,'missing old triple',r,n)
            result.update(minimum_proved=True,lower_bound=4,upper_bound=4,parent=k,
                          exclusion='complete third-contact table')
        return result
    def uniform(self,n):
        p=self.table.parent(n)
        if not p:return self.old.uniform(n)
        k,r,t=p
        answer=self.old.uniform(n)
        need(answer['lower']==3)
        if self.table.search(k,t) is not None:
            answer.update(upper=3,unresolved_windows=[])
        elif self.table.complete:
            need(answer['upper']==4 and answer['unresolved_windows']==[r])
            answer.update(lower=4,unresolved_windows=[],requires_four=r)
        return answer
def main():
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('r',type=int);p.add_argument('n',type=int)
    p.add_argument('--advance',type=Path,default=REPO)
    p.add_argument('--table',type=Path,default=ROOT)
    p.add_argument('--uniform',action='store_true')
    p.add_argument('--replay',action='store_true',help='use O(entry time) memory')
    a=p.parse_args()
    if a.r<5 or a.n<0:p.error('expected r>=5, n>=0')
    v=Inverse(a.advance,a.table)
    out=v.construct(a.r,a.n)
    print(json.dumps(out,ensure_ascii=False))
    if a.uniform:print(json.dumps(v.uniform(a.n),ensure_ascii=False))
    if a.replay:
        if 'phase' not in out:
            out['phase']=v.old.phase_of(tuple(out['sites']),out['entry'])
        print(json.dumps(v.old.simulate(out),ensure_ascii=False))
if __name__=='__main__':main()
