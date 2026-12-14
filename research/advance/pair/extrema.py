"""Unrestricted positions: sharp maximum at a given mass and its inverse.

Python 3.10+, standard library. No simulation is required for a query.
"""
import argparse
from functools import cache
import json
from pathlib import Path
import sys

DIR=Path(__file__).resolve().parent
P=json.loads((DIR/'profiles.json').read_text(encoding='ascii'))

def check(r):
    if not isinstance(r,int) or r<1:
        raise ValueError('length must be a positive integer')

def baseline(data,total,r):
    if r<=4:return 0
    if r<20:return data['short'][r-5]
    return total-sum(n*max(0,l-r+1) for l,n in data['hist'])

def profile(key,r,n=0):
    """Real count, including both end effects. n=0 at the base."""
    check(r)
    d=P[key]
    if n<0 or (n and not d['grow']):
        raise ValueError('invalid free parameter')
    wave=key=='three'
    step=1040 if wave else 104
    count=baseline(d,d['E'],r)
    if r>=20:
        count+=sum(step*n-max(0,l+step*n-r+1) for l in d['grow'])
    if wave:count+=n*baseline(d['rate'],d['period'],r)
    return count

def realize(key,r,n=0):
    d=P[key]
    wave=key=='three'
    displacement=20*n if wave else 2*n
    sites=[(x-displacement,y-displacement) if wave or d['mask']>>i&1 else (x,y)
           for i,(x,y) in enumerate(d['seed'])]
    entry=d['E']+n*(6912 if wave else 104*len(d['grow']))
    return dict(family=key,parameter=n,sites=sites,entry=entry,
                phase=d['phase'],defects=profile(key,r,n),prefix_length=entry+r-1)

def sharp(m,r):
    """Maximum at mass <= m. None represents unboundedness."""
    check(r)
    if m<0:raise ValueError('mass cannot be negative')
    if r<=4:return 0
    if m==0:return profile('blank',r)
    if m==1:return profile('one',r) if r<=18624 else 69010+2*r
    if m==2:
        if r<=5739:return profile('two',r)
        return 250574+3*r if r<=94046 else 62481+5*r
    return None

def optimizers(m,r):
    """All maximizers at r>=5 for m=0,1,2. The suffix of a ray is inclusive."""
    check(r)
    if m not in (0,1,2) or r<=4:
        raise ValueError('optimizers requires 0<=m<=2 and r>=5')
    if m==0:keys=['blank']
    elif m==1:keys=['one']*(r<=18624)+['one_late']*(r>=18624)
    else:keys=['two' if r<=5739 else 'two_mixed' if r<=94046 else 'two_late']
    winners=[]
    for key in keys:
        ls=P[key]['grow']
        n=max(0,(r-1-min(ls)+103)//104) if ls else 0
        sample=realize(key,r,n)
        assert sample['defects']==sharp(m,r)
        if n:assert profile(key,r,n-1)<sample['defects']
        winners.append(dict(all_larger_parameters=bool(ls),**sample))
    return winners

def minimum(r,target):
    """Minimize initial mass for N_r >= target, including arbitrary prefixes."""
    check(r)
    if target<0:raise ValueError('target cannot be negative')
    if target==0:return 0
    if r<=4:return None
    return sum(sharp(m,r)<target for m in range(3))

def synthesize(r,target):
    m=minimum(r,target)
    if m is None:return dict(minimum=None,possible=False)
    if m==0:witness=realize('blank',r)
    elif m<3:witness=optimizers(m,r)[0]
    else:
        # N5 alone guarantees a finite search interval, even for enormous r.
        low,high=-1,max(0,(target-2748+62)//63)
        while low+1<high:
            mid=(low+high)//2
            if profile('three',r,mid)>=target:high=mid
            else:low=mid
        witness=realize('three',r,high)
        assert not high or profile('three',r,high-1)<target
    assert witness['defects']>=target and len(witness['sites'])==m
    return dict(minimum=m,possible=True,**witness)

def main():
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('r',type=int)
    cli.add_argument('target',type=int,nargs='?')
    opt=cli.parse_args()
    r=opt.r
    if r<1 or (opt.target is not None and opt.target<0):cli.error('need r>=1 and target>=0')
    out={'length':r,'H0_H1_H2':[sharp(m,r) for m in range(3)],'H3':'unbounded' if r>=5 else 0}
    if opt.target is not None:
        out['target']=opt.target
        out.update(synthesize(r,opt.target))
    elif r>=5:
        out['maximizers']={str(m):optimizers(m,r) for m in range(3)}
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
