"""Prepare and check all unpruned high-cost observations for arbitrary window lengths."""
from menu import *
from invert import records
from audit import gzip_bytes
from collections import Counter
def prepare(tmp):
    d=records()
    with (tmp/'high.txt').open('w',encoding='ascii',newline='\n') as stream:
        for b,t in sorted(d.fixed.items()):
            for z in sorted(t):
                print(z.mask,z.x,z.y,z.e,z.b,z.delay,*z.scores,file=stream)
def bundle(tmp):
    d=records()
    with (tmp/'high.csv').open('r') as h:
        raw=[tuple(map(int,v)) for v in csv.reader(h)]
    src={z.kxy:z for group in d.fixed.values() for z in group}
    assert len(raw)==len(src)==8121
    for row in raw:
        c=Curve.parse(row)
        k=src.pop((c.m,c.x,c.y))
        assert c.score(None,0)==k.e and c.f==k.b and 104*c.p==k.delay
        assert not c.p or c.rho<200 and len(c.mobile)==c.p and min(c.mobile)>104
    assert not src
    gzip_bytes(DATA/'inverse_curves.csv.gz',raw)
    print('PASS 8121 profiles, no discarded ties')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    {'prepare':prepare,'bundle':bundle}[sys.argv[1]](Path(sys.argv[2]))
