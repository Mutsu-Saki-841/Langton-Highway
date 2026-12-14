"""Fast exact high-cost decoder. Only Python 3.10+ and data/decoder.csv.gz.

Examples from the langton-three root:
    python -B advance/budget/decode.py 8011 --n18 255374
    python -B advance/budget/decode.py 3795 --n6 15252 --onset 139812
The cost must be at least 3795. An empty inverse image exits with code 1.
Malformed or out-of-domain input exits with code 2.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import csv
from dataclasses import dataclass
import gzip
from pathlib import Path
import sys

if hasattr(sys,'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)
HERE=Path(__file__).resolve().parent
DEFAULT=HERE/'data'/'decoder.csv.gz'
HEADER=('mask','x','y','E','N5','k','delay','d5',
        *(f'N{r}' for r in range(6,20)),*(f'd{r}' for r in range(6,20)))


def need(ok,description):
    if not ok:raise ValueError(description)


@dataclass(frozen=True,order=True)
class Base:
    mask:int
    x:int
    y:int
    e:int
    b:int
    k:int
    delay:int
    step:int
    scores:tuple
    gains:tuple

    def row(self):
        return (self.mask,self.x,self.y,self.e,self.b,self.k,self.delay,self.step,
                *self.scores,*self.gains)

    @property
    def kxy(self):
        return self.mask,self.x,self.y

    @property
    def ordinary(self):
        return self.k!=0 and self.step==0

    def placed(self,n):
        return (self.mask,self.x-2*self.k*n,self.y-2*self.k*n,self.e+self.delay*n)

    def score(self,r,n):
        return self.scores[r-6]+n*self.gains[r-6]


class Decoder:
    def __init__(self,source=DEFAULT):
        self.fixed=defaultdict(list)
        self.growing=[]
        seen=set()
        with gzip.open(source,'rt',encoding='ascii',newline='') as f:
            it=csv.reader(f)
            need(tuple(next(it))==HEADER,'decoder table header')
            for row in it:
                w=tuple(map(int,row))
                need(len(w)==len(HEADER),'decoder width')
                z=Base(*w[:8],w[8:22],w[22:])
                need(z.kxy not in seen and 0<z.mask<65536 and z.mask&15 and z.mask&0x1111,
                     'duplicate or invalid mask and anchor')
                seen.add(z.kxy)
                if z.step:
                    need((z.k,z.step,z.delay) in ((1,1,220),(10,63,6912)),'growth row')
                    self.growing.append(z)
                else:
                    need(z.b>=3795 and not any(z.gains) and
                         ((not z.k and not z.delay) or
                          (z.k==1 and 0<z.delay<=624 and z.delay%104==0)),'constant row')
                    self.fixed[z.b].append(z)
        need(len(self.growing)==27 and len(seen)==6581,'decoder row count')

    def eligible(self,b):
        for z in self.fixed.get(b,()):yield z,0
        for z in self.growing:
            n,q=divmod(b-z.b,z.step)
            if n>=0 and q==0:yield z,n

    def candidates(self,b,n18=None,n6=None,onset=None):
        need(b>=3795,'cost below 3795')
        need(n18 is not None or onset is not None,'supply N18 or the onset')
        need(n6 is None or onset is not None,'N6 requires the onset')
        out=[]
        for z,t in self.eligible(b):
            if n18 is not None and z.score(18,t)!=n18:continue
            if n6 is not None and z.score(6,t)!=n6:continue
            ray=z.ordinary
            if onset is not None:
                if ray:
                    t,q=divmod(onset-z.e,z.delay)
                    if t<0 or q:continue
                    ray=False
                elif z.e+z.delay*t!=onset:continue
            out.append((*z.placed(t),ray))
        return sorted(out)

    def solve(self,b,n18=None,n6=None,onset=None):
        xs=self.candidates(b,n18,n6,onset)
        if any(q[-1] for q in xs):
            need(xs[0][-1] and sum(q[-1] for q in xs)==1,'unclassified ray')
            m,x,y=xs[0][:3]
            need(all((m,x+2*i,y+2*i)==q[:3] for i,q in enumerate(xs)),
                 'nonconsecutive ray prefix')
            return [('RAY',*xs[-1][:3])]
        return [('POINT',*q[:4]) for q in xs]


def describe(result):
    if not result:return 'NO PREIMAGE'
    lines=[]
    for row in result:
        tag,m,x,y,*rest=row
        if tag=='RAY':
            lines.append(f'RAY mask=0x{m:04X} x0={x} y0={y} dx=-2 dy=-2 n>=0')
        else:
            lines.append(f'POINT mask=0x{m:04X} x={x} y={y} E={rest[0]}')
    return '\n'.join(lines)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('b',type=int,metavar='N5')
    p.add_argument('--n18',type=int,metavar='N18')
    p.add_argument('--n6',type=int,metavar='N6')
    p.add_argument('--onset',type=int,metavar='E')
    p.add_argument('--table',type=Path,default=DEFAULT)
    a=p.parse_args()
    if a.b<3795:p.error('supported N5 starts at 3795')
    if a.n18 is None and a.onset is None:p.error('supply --n18 or --onset')
    if a.n6 is not None and a.onset is None:p.error('--n6 requires --onset')
    answer=Decoder(a.table).solve(a.b,a.n18,a.n6,a.onset)
    print(describe(answer))
    return 0 if answer else 1


if __name__=='__main__':sys.exit(main())
