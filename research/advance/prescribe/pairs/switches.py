"""How often does the minimum mass change as the window width varies?

For n >= 1,872,000 this reports exact width counts and the changes of
min(3,mu_r(n)). The uncapped number may be 2 larger at a residual target.
The public interface also checks whether the residual ambiguity is present.
"""
import gzip,sys,json,argparse
from pathlib import Path
from functools import lru_cache
HERE=Path(__file__).resolve().parent
SOURCE=HERE/'switches.txt.gz'
FIRST=1872000
PERIOD=6240

@lru_cache(maxsize=1)
def table():
    with gzip.open(SOURCE,'rb')as f:return tuple(tuple(map(int,s.split()))for s in f)

def column(n):
    if type(n)!=int or n<FIRST:raise ValueError(f'formula requires n>={FIRST}')
    q,i=divmod(n-FIRST,PERIOD)
    j,entry,a,b,t,z,d,dt,dz,dd=table()[i]
    if j!=i:raise ValueError('damaged table')
    return dict(n=n,entry_minimum=entry,changes_at_one=a,changes_at_two=b+q*dt,
        switches_capped_at_three=t+q*dt,widths_above_two=z+q*dz,
        widths_disagreeing_with_entry=d+q*dd)

def report(n):
    ans=column(n)
    sys.path.insert(0,str(HERE.parent))
    from total import uniform
    u=uniform(n)
    x=ans['switches_capped_at_three']
    y=x+2*int(bool(u['unresolved_windows']))
    ans.update(switches_lower=x,switches_upper=y,uncertain_at=u['unresolved_windows'])
    return ans

if __name__=='__main__':
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target',type=int)
    a=parser.parse_args()
    if a.target<FIRST:parser.error(f'target must be at least {FIRST}')
    print(json.dumps(report(a.target),separators=(',',':')))

