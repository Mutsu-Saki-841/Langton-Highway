"""Verify all sharp transfer quadrants and the error constants for the union."""
from __future__ import annotations
from menu import *
from collections import defaultdict
from itertools import accumulate
from costs import saving
CUT=((2702,8179),(8087,1504),(8315,75),(8630,11))
POINTS=((0x387f,-11,0),(0x0ca3,20,-5),(0xc473,-75,-55),(0x6f7c,-80,-63))
def choose(pts,mask):
    z,=[w for w in pts if w.m==mask]
    return z

def small():
    gset=[v for v in positive() if v.m in {0x453a,0x6e3e} or v.raw[0]==3992]
    assert len(gset)==3
    answer=[]
    for j,(B0,R0) in enumerate(CUT):
        # For r=5 only the last two corners must be checked here.
        minimum=[]
        for r in range(6 if j<2 else 5,20):
            use=[(f,max(abs(x),abs(y)),y0) for f,_,y0,m,x,y in ceiling_group(True)[r]
                 if (m,x,y) in POINTS]
            assert len(use)==4
            gaps=[]
            for f,k,score,m,x,y in ceiling_group(False)[r]:
                B=max(f,B0);R=max(R0,abs(x),abs(y))
                v=max([a for h,i,a in use if h<=B and i<=R]+
                      [g.score(r,n) for g in gset if (n:=g.end(B,R))>=0])
                gaps.append(v-score)
            minimum.append(min(gaps))
        assert min(minimum)>0
        print('short',B0,R0,'gap',min(minimum),'by length',minimum)
        answer.append(minimum)
    return answer

def ordinary():
    # Independent of the positive rays. Each row already gives an upper
    # envelope at all larger B,R, including both parities of R.
    extra=ceiling_group(False)[20]
    sq=ceiling_group(True)[20]
    special=[c for c in sq if (c.m,c.x,c.y) in POINTS]
    assert len(special)==4
    def get(m,x,y):
        z,=[c for c in sq if (c.m,c.x,c.y)==(m,x,y)]
        return z
    y5=get(0xd3a8,-146,-118);y6=get(0x597f,-140,-123)
    assert (y5.f,y5.rho,y5.base,y5.mobile,y5.terms[0])==(2702,146,103122,(3509,4550,4550,5205,6478),103)
    assert (y6.f,y6.rho,y6.base,y6.mobile,y6.terms[0])==(3823,140,149078,(1888,3079,3793,4950,4952,6416),104)
    for c,lo in ((y5,89194),(y6,130164)):
        assert c.base+sum(min(0,w-52*(c.rho+1)) for w in c.mobile)==lo
    upper=[max(max(c.base,c.score(None,0)-52*p*c.rho) for c in extra if c.p==p) for p in range(6)]
    assert upper==[292744,209974,164066,206407,160866,92213]
    # Cost, all lengths, and the combined sharp errors.
    first=[min(c.f for c in extra if c.p==p) for p in range(1,6)]
    assert first==[199,225,343,713,2295]
    z2=getattr(next(c for c in extra if c.p==2 and c.f==225),'rho')
    assert z2<=147 and all(c.p<=5 and (not c.p or c.rho>=137) for c in extra)
    assert max(c.score(None,0) for c in extra if c.p)>0
    assert max(c.score(None,0) for c in extra if c.p)==223043
    # Corner (2702,8179).
    X=choose(positive(),0x453a)
    assert X.end(4302,8179)==4302-X.raw[0]
    margin=10**9;sep=10**9
    for c in extra:
        b=min(max(2702,c.f),4302)
        margin=min(margin,X.score(20,X.end(b,8179))-c.score(None,0))
        sep=min(sep,(5-c.p)*(116*b-14489-103122)-4*(c.base-103122))
        if c.p==5:
            z=104*((c.rho-y5.rho)//2)
            m=max(accumulate([a-b-z for a,b in zip(c.mobile,y5.mobile)],initial=0))
            assert y5.base>c.base+m
    assert margin>0 and sep>0
    assert 104*2702-23164>100000 and 52*8179>100000
    assert 3509+104*((8179-146)//2)>100000
    assert all(89194+5*100000>v+p*100000 for p,v in enumerate(upper[:5]))
    # The other three corners.
    V,=[g for g in positive() if g.raw[0]==3992]
    q=V.end(8087,1504);assert q==65
    assert V.score(20,q)==291532 and V.score(21,q)==296015
    assert max(c.score(20,0) for c in extra)==267937
    # A concave score dominates another if it wins at every knot of
    # the latter, including r=20 and the limiting onsets.
    singles=[c for c in extra if not c.p]
    def gap(m,R=None):
        a=choose(special,m)
        val=10**9
        for c in singles:
            if R is not None and c.rho>R:continue
            val=min(val,a.score(20,0)-c.base) if c.base<a.score(20,0) else min(
                    val,a.score(None,0)-c.base,
                    *(a.score(r,0)-c.score(r,0) for r in [20,*[k+1 for k in c.terms[::2]]]))
        return val
    gaps=[gap(0xc473,79),gap(0x6f7c),gap(0x387f,19),gap(0x0ca3)]
    assert min(gaps)>0
    assert min(c.score(20,0) for c in special)>223043
    assert min(c.score(104,0) for c in special if c.m!=0x387f)>=291053
    assert max(v+p*25415 for p,v in enumerate(upper) if p)>0
    assert max(v+p*25415 for p,v in enumerate(upper) if p)<291053
    assert all(130164+6*25415>v+p*25415 for p,v in enumerate(upper) if p)
    assert 25415>52*140
    # Additional short requirements for including r=5.
    x=choose(positive(),0x6e3e)
    assert x.raw[0]==976 and x.end(8255,14699)==8255-976
    assert x.end(8256,14701)==8256-976
    assert max(z[0] for z in ceiling_group(False)[5])==8255
    for b,R in ((8265,1974),(8269,1948),(8276,1524)):
        assert any(g.raw[0]+g.inc[0]*g.end(b,R)==b for g in positive() if g.k==10)
    print('long constants',upper,'first costs',first,'margin',margin,'separation x4',sep,'static lower margins',gaps)
    return dict(affine_caps=upper,first_costs=first,short_length_gap=margin,four_times_gap=sep,static_margin_bounds=gaps)

def edges():
    for b,R,r,a,z in ((2701,8179,51654,350481,350483),(8086,8178,6,32237,32238),
                   (8314,1503,6,32714,32880),(8629,74,19,261546,261574),
                   (10**10,10,6,25631,25902),(8264,14698,5,8254,8255),
                   (8268,1973,5,8253,8255),(8275,1947,5,8253,8255),
                   (8314,1523,5,8213,8255),(8264,14700,5,8255,8255)):
        g,h=(query(b,r,R,square=f) for f in (True,False))
        assert (g['value'],h['value'])==(a,z)
        if a==z:assert h['mask']=='0x06D9' or query(8255,5,89,exact=True)['mask']=='0x06D9'
        print('obstruction',b,R,r,a,z)
    for q in (True,False):
        assert query(2701,51654,None,square=q)['value']==(350481 if q else 350483)
        assert query(5731,2_000_000,40000,exact=True,square=q)['value']==(1223167 if q else 2209974)
        assert query(5731,None,None,exact=True,square=q)['value']==(1223167 if q else 'unbounded')
        assert query(8255,6,14698,exact=True,square=q)['feasible']!=q
    assert not exact_rows('square',8255)
    assert query(8255,6,14699,exact=True,square=True)['mask']=='0x6E3E'
    assert not any(v[1][5]>0 for v in exact_rows('square',5731) if v[0]=='C')
    for r in range(6,13):
        z=choose(positive(),0x6e3e)
        v=z.score(r,5732-z.raw[0])
        assert v>max(a[2] for a in ceiling_group(False)[r])
        if r==12:assert v>292744
    assert min(g.inc[r-5] for g in positive() for r in range(6,13))>0

def main(write):
    if not __debug__:raise RuntimeError('assertions required')
    m=small()
    a=ordinary()
    if '--skip-edges' not in sys.argv:edges()
    if write:assert '--skip-edges' not in sys.argv
    saving('corners.json',json.dumps(dict(short=m,**a),indent=2)+'\n',write)
    print('PASS')
if __name__=='__main__':main('--write' in sys.argv)
