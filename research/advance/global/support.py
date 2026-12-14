"""Sharp affine bounds for all square translations.

    python -B advance/global/support.py
    python -B advance/global/support.py --length 104
    python -B advance/global/support.py --alpha 127 --beta 13/2

Exact rational arguments in the last command. The affine theorem holds
for real coefficients. This certificate reads only the compact tables.
"""
from __future__ import annotations
from fractions import Fraction
import argparse, itertools, json
from query import COEF, A, X, point, Table

Z=(0x1955,-7,-7,0)
C=(0xceeb,-5,0,0)
F=(0xf523,-5,-2,0)
D=(0xb2bd,3,-4,0)
L=(0xbeb9,3,-4,0)
SPECIAL=[(33,F),(74,D),(173,L),(221,L),(258,L),(289,D),(325,D),
         (356,D),(381,D),(406,D),(433,D),(452,D)]
LINES=[(3,-21103,333,(0xb14e,-140,-122,-1)),
       (4,-36649,522,(0xad17,-142,-123,-1)),
       (5,-106005,1419,(0xd9ce,-146,-117,-1)),
       (6,-294390,3823,(0x597f,-140,-123,-1))]
O1=[(0,r,v) for r,v in [(1,0),(16,388),(17,413),(18,437),(21,503),
     (22,524),(23,541),(24,556),(25,569),(28,602),(29,609)]]
O3=[(3,r,v) for r,v in [(23,933),(24,956),(25,978),(26,999),(28,1035),
     (29,1047),(31,1069),(32,1079),(34,1097),(41,1153)]]
def vertices(start):
    if start==1:return O1+O3
    if start==5:return [(0,5,0),(0,13,297),(0,14,331),(0,15,360)]+O1[1:]+[(3,22,906)]+O3
    raise ValueError('start must be 1 or 5')

def rate(r):
    if r<1:raise ValueError('positive length required')
    if r<5:return 0
    if r==5:return 1
    return COEF[r][0] if r<104 else 116

def closed(t,r):
    """Best constant at the least slope for a given length."""
    if r<6:return 0,0,Z
    if r<18:
        v,k=SPECIAL[r-6]
        return v,6 if r==6 else 3,k
    y=982 if r>=100 else t.query(3,r)['value']-3*rate(r)
    return max([(y,3,C)]+[(p*r+a,f,k) for p,a,f,k in LINES],key=lambda v:v[0])

def affine(alpha,beta,start=1):
    """Best real affine envelope. Exact fractions for the CLI."""
    if alpha<116 or beta<6:return {'bounded':False}
    v,f,r,w=max((w-alpha*f-beta*r,f,r,w) for f,r,w in vertices(start))
    m,x,y,_=C if f else Z
    return {'bounded':True,'constant':str(v),'at':{'mask':f'0x{m:04X}',
             'x':x,'y':y,'N5':f,'r':r,'Nr':w}}

def strict_winner(z,others):
    """Can a plane strictly exceed the given list somewhere inside the
    slope quadrant? Eliminate alpha, then intersect open intervals in beta.
    All constraints have form a*alpha+b*beta>c."""
    f,r,w=z
    rows=[(g-f,s-r,v-w) for g,s,v in others]+[(1,0,116),(0,1,6)]
    tests=[(b,c) for a,b,c in rows if a==0]
    for a,b,c in rows:
        if a>0:
            for d,e,k in rows:
                if d<0:tests.append((a*e-d*b,a*k-d*c))
    if any(b==0 and c>=0 for b,c in tests):return False
    lo=max(Fraction(c,b) for b,c in tests if b>0)
    hi=min((Fraction(c,b) for b,c in tests if b<0),default=None)
    return hi is None or lo<hi

def residual(t,r):
    if r<20:yield from t.short[r]
    else:
        for c in t.items:yield c.f,c.eval(r),c.key

def prove(t):
    if not __debug__:raise RuntimeError('assertions must be enabled')
    # For r<=104 the X_b intercept is negative, all growing rays are
    # dominated by X_b, and every residual record can be attained.
    for r in range(6,105):
        d=rate(r)
        assert COEF[r][1]<0
        v,f,k=closed(t,r)
        raw=list(residual(t,r))
        assert max(y-d*b for b,y,_ in raw)==v
        assert (f,v+d*f,k) in raw,(r,f,v,k)
        if r<=99:
            # For alpha>=116 the competitors with f>=4 stay dominated:
            # there exists a winner of cost at most three at alpha=116.
            assert max(y-116*b for b,y,_ in raw)==max(t.query(b,r)['value']-116*b for b in range(4))
    # At all r>=100 the affine asymptotes are upper bounds. The static
    # optimum is saturated by length 100. The four rays saturate their
    # fixed parts before their lines can beat the static optimum.
    intercept=[max(c.a-116*c.f for c in t.items if c.p==p) for p in range(7)]
    assert intercept==[982,-12580,-14672,-21103,-36649,-106005,-294390]
    bykey={c.key:c for c in t.items}
    assert bykey[C].f==3 and bykey[C].eval(100)==bykey[C].a==1330
    for p,a,f,k in LINES:
        z=bykey[k]
        assert (z.f,z.p,z.a-116*z.f)==(f,p,a)
        assert max(z.knots[::2],default=0)<=104 and 104*p+a<982
    # For p=1,2 compare at the REAL intersection of the p=0 and p=3
    # asymptotes. The X contribution for r>=104 is <= r-14489.
    cut=Fraction(982+21103,3)
    assert all(p*cut+a<982 for p,a in [(1,-12580),(2,-14672),(1,-14489)])
    assert all(3*r-21103<982 for r in (18,99))
    peaks=[(closed(t,r)[0]-6*r,r) for r in range(1,105)]
    assert max(peaks)[0]==559 and [r for v,r in peaks if v==559]==list(range(41,47))
    # For r>=100, Gamma_r-6r <= 382, so any input with f>=3 loses
    # strictly to (f,r)=(3,41) at every larger pair of slopes.
    assert all(a+(p-6)*100<=382 for p,a in enumerate(intercept))
    assert all(max(c.knots[::2],default=0)<=99 and not c.p for c in t.items if c.f<=3)
    # Smaller costs are saturated by r=100, so none above 100 need testing.
    gaps=[max(t.query(0,r)['value'],t.query(3,r)['value']-348)
          -max(y-116*f for f,y,k in residual(t,r) if f>=4) for r in range(6,105)]
    assert min(gaps)==156
    for start in (1,5):
        for f,margin in [(1,74),(2,34)]:
            assert min(max(t.query(0,s)['value']-6*s for s in range(start,r+1))
                       -(t.query(f,r)['value']-116*f-6*r) for r in range(start,101))==margin
        obs=[(f,r,t.query(f,r)['value']) for f in range(4) for r in range(start,101)]
        test=vertices(start)
        assert set(test)<=set(obs)
        for z in obs:
            if z not in test:assert not strict_winner(z,test),z
            else:
                assert strict_winner(z,[y for y in test if y!=z])
                f,r,w=z
                v=t.query(f,r)
                m,x,y,_=C if f else Z
                assert (v['N5'],int(v['mask'],16),v['x'],v['y'])==(f,m,x,y)
        print('All real slopes, first length',start,'irredundant tests',len(test))
    assert affine(116,6)['constant']=='559'
    print('PASS min slope = d_r(V), all offsets, and N_r <= 116 N5 + 6r + 559')
    print('Equality lengths 41..46 on 0xCEEB at (-5,0)')

if __name__=='__main__':
    # Trusted offline CLI. Do not change the conversion policy on import.
    import sys
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--length',type=int)
    p.add_argument('--alpha',type=Fraction)
    p.add_argument('--beta',type=Fraction)
    p.add_argument('--from-five',action='store_true')
    a=p.parse_args()
    if a.alpha is not None or a.beta is not None:
        if a.alpha is None or a.beta is None or a.length is not None:p.error('supply both slopes instead of the length')
        print(json.dumps(affine(a.alpha,a.beta,5 if a.from_five else 1),indent=2))
    elif a.length is not None:
        r=a.length;d=rate(r)
        g,f,key=closed(Table(),r);m,x,y=point(key,r)
        print(json.dumps({'r':r,'least_slope':d,'least_offset':g,
              'at':{'mask':f'0x{m:04X}','x':x,'y':y,'N5':f,'Nr':g+d*f}},indent=2))
    else:prove(Table())
