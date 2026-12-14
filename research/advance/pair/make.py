"""Rebuild the compact all-window profiles. Compare with both C++ searches."""
from collections import Counter
from pathlib import Path
from itertools import pairwise
import json,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'normal'))
sys.path.insert(0,str(here.parent/'wave'))
from gaps import trace, lift, Gap
import wave as wave3

items=[
 ('blank',[],0,0,9977,0,9977),
 ('one',[(7,7)],0,0,106258,0,106258),
 ('one_late',[(-77,-58)],1,36,75309,2,69010),
 ('two',[(-36,-11),(-2,-58)],0,0,267793,0,267793),
 ('two_mixed',[(7,19),(-107,-88)],2,126,262459,3,250574),
 ('two_late',[(-77,-55),(-56,-69)],3,38,74145,5,62481),
]
def counts(f):
    return Counter(b-a for a,b in f.matches)

def packed(short,ls):
    return {'short':short[5:20], 'hist':sorted(ls.items())}

def main():
    assert __debug__
    found=set()
    data={}
    for name,seed,mask,c,e,power,intercept in items:
        gaps=[]
        if mask:
            heights=[-x-y for x,y in seed]
            lo=max([0]+[v for j,v in enumerate(heights) if not mask>>j&1])
            hi=min(v for j,v in enumerate(heights) if mask>>j&1)
            gaps=[Gap(1,-1,lo,hi,1)]
        base=trace(seed,limit=500000)
        f=lift(seed,gaps,*base)
        assert f.e==e and len(f.shifts)==power
        assert not mask or f.cuts[0]['cut']==c
        hot=sorted(f.matches[j][1]-f.matches[j][0] for j in f.shifts)
        assert e-sum(l+1 for l in hot)==intercept
        others=counts(f)-Counter(hot)
        data[name]=dict(seed=seed,E=e,phase=f.phase,mask=mask,c=c,grow=hot,
                        **packed(f.short,others))
        alias=[*seed,*([(0,0)]*(2-len(seed)))]
        if seed:
            found.add((len(seed),*alias[0],*alias[1],-int(mask!=0),mask,c,0,0,0,e,power,intercept))
        print(name,e,hot,'max fixed',max(others),'N5..19',f.short[5:20])
        if not mask:
            continue
        for n in (1,3,57):
            direct=[(x-2*n,y-2*n) if mask>>j&1 else (x,y) for j,(x,y) in enumerate(seed)]
            t=lift(direct,[],*trace(direct,limit=500000))
            assert (t.e,t.phase,t.short)==(e+104*power*n,f.phase,f.short)
            assert counts(t)==others+Counter(l+104*n for l in hot)
    audited={tuple(map(int,s.split()[1:])) for s in open(here/'independent.txt') if s.startswith('T ')}
    assert audited==found
    fixed,wave,_=wave3.certificate()
    data['three']=dict(seed=wave3.SEED,E=wave3.E,phase=0,grow=wave3.LENS,
        period=wave3.U,rate=packed(*wave),**packed(fixed[0],fixed[1]-Counter(wave3.LENS)))
    out=(json.dumps(data,separators=(',',':'))+'\n').encode()
    if '--write' in sys.argv:
        (here/'profiles.json').write_bytes(out)
    assert (here/'profiles.json').read_bytes()==out
    print('PASS all witnesses, infinite tails, histograms and cut increments')

if __name__=='__main__':
    main()
