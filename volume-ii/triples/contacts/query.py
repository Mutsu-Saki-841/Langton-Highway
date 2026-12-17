"""Query the exact number of unordered k-sets with every seed visited.

Reads the step-two fourth differences. No orbit or tail extrapolation.
"""
from pathlib import Path
import math,sys,argparse
from fractions import Fraction
D=Path(__file__).resolve().parent

def load(folder=D):
    rows=[line.split() for line in (folder/'numerator.txt').read_text('ascii').splitlines()[1:]]
    return [tuple(map(int,z)) for z in rows]
def direct(R,rows):
    if type(R)!=int or R<0:raise ValueError(R)
    a=[1,0,0,0];u,e=divmod(R,2)
    for m,k,j,q in rows:
        if k==e and j<=u:a[m]+=q*math.comb(u-j+3,3)
    return a
if __name__=='__main__':
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('radius',type=int,nargs='+')
    p.add_argument('--folder',type=Path,default=D)
    a=p.parse_args()
    rows=load(a.folder)
    for R in a.radius:
        if R<0:p.error('radius must be nonnegative')
        arr=direct(R,rows)
        N=(2*R+1)**2
        print('R',R,'board',N)
        for m in [1,2,3]:
            n=math.comb(N,m)
            print('all',m,'read',arr[m],'of',n,'probability',
                  Fraction(arr[m],n) if n else 'no such sets')
