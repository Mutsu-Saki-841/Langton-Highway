"""Regression using direct replay, an independent tail test and a startwise scan."""
from collections import Counter
from gaps import W,solve,reduce_seed,trace,lift,threshold

def replay(seed,e,p):
    """Certify the proposed entry directly. No folding or tail residue lists."""
    z,h=0j,1j
    tape={complex(x,y) for x,y in seed}
    out=bytearray()
    def read(n):
        nonlocal z,h
        for _ in range(n):
            b=z in tape
            out.append(48+b)
            h*=1j if b else -1j
            tape.symmetric_difference_update((z,))
            z+=h
    read(e)
    rot=(W+W)[p:p+104].encode()
    assert not e or out[-1]!=rot[-1]
    start,face=z,h
    copy=tape.copy()
    read(104)
    d=z-start
    assert abs(d.real)==abs(d.imag)==2 and h==face
    sign=1 if d.real>0 else -1
    # Within one period abscissa can differ from its start by at most 104.
    # After this cut, no future period meets the old board or any period
    # further than 104 periods back. The last 104 visits of whole periods
    # are then identical up to translation, proving the continuation.
    reach=max([0]+[sign*(u-start).real for u in copy])
    periods=max(106,54+int(reach)//2)
    read(104*(periods-1))
    assert out[e:]==rot*periods
    return bytes(out)

def tally(w,e,F):
    """Check every r, scanning *starts* instead of listing maximal matches."""
    P=(W+W).encode()
    for r in range(1,20):
        lang={P[i:i+r] for i in range(104)}
        assert sum(w[i:i+r] not in lang for i in range(e))==F.count(r)
    H={P[i:i+20]:i for i in range(104)}
    assert len(H)==104
    # Longest match at every start before entry. No such match can cover
    # 20 letters past entry, by minimality and the 20-letter synchronizer.
    hist=Counter()
    phase,span=H[w[e:e+20]],10**20
    for i in range(e-1,-1,-1):
        j=H.get(w[i:i+20],-2)
        if j<0:
            span=0
        elif (j+1)%104==phase:
            span+=1
        else:
            span=20
        phase=j
        assert span<=e-i+19
        hist[span]+=1
    diff=Counter()
    for i,(a,b) in enumerate(F.matches):
        diff[20]+=1
        diff[b-a+F.shifts[i]+1]-=1
    good=0
    for r in range(20,e+21):
        good+=diff[r]
        assert good==hist[r]
    assert F.count(20)==hist[0] and F.count(e+20)==e
    for r in (21,25,99,104,666,5001,10**80):
        assert F.count(r)==sum(n for i,n in hist.items() if i<r)

def ones(k,b,seed):
    F=solve(seed,k,b,600000)
    assert F is not None
    e=F.entry
    tally(replay(seed,e,F.phase),e,F)
    return F

def mask(n):
    return [(-140-2*n+i%4,-123-2*n+i//4)
            for i in range(16) if 0x597f>>i&1]

def test():
    assert (threshold(1,21,8),threshold(100,14,1),
            threshold(11,13,0),threshold(11,9,0))==(46,46,15,150)
    assert solve([],21,8633) is None and solve([],9,3793) is None
    assert solve([],104,9976) is None
    assert solve([(10**20,0)],21,0) is None
    # Minimal sites of a blank-highway phase and a single extra black site.
    z,h=0j,1j
    seen=set()
    tiny=[]
    for c in W*8:
        if z not in seen and c=='1':
            tiny.append((int(z.real),int(z.imag)))
        seen.add(z)
        h*=1j if c=='1' else -1j
        z+=h
    assert ones(13,0,tiny).entry==0
    assert ones(9,0,tiny+[(10**5,0)]).entry==0
    try:
        solve([(10**20,0)],21,10000,limit=0)
    except TimeoutError:
        pass
    else:
        raise AssertionError("limit=0 ignored")
    data=[[],[(0,0)],[(-145,-117)],[(-600,-572),(-260,-350),(-100,600),(516,-700)],
          [(-300,-272),(-604,-576),(600,100),(-500,400)],
          [(200,200),(-100,-50),(400,300),(800,0),(999,80)],
          mask(0),mask(400)]
    for i,seed in enumerate(data):
        k=(9,12,13,14,19,21,22,104)[i]
        F=ones(k,600000,seed)
        if i==3:
            base,gs=reduce_seed(seed,256)
            G=lift(base,gs,*trace(base,limit=600000))
            assert G and len(gs)==5 and sum(bool(c['finite_crossings']) for c in G.cuts)==2
            assert len(G.shifts)==1
            assert G.entry==F.entry and G.phase==F.phase
            tally(replay(seed,G.entry,G.phase),G.entry,G)
        print(i,'mass',len(seed),'entry',F.entry,'N5',F.count(5),
              'cuts',len(F.cuts),'passes',[c['finite_crossings'] for c in F.cuts])
        if F.count(k):
            assert solve(seed,k,F.count(k)-1,600000) is None
            assert solve(seed,k,F.count(k),600000).entry==F.entry
    assert F.entry==423756 and F.count(5)==3823
    assert len(F.shifts)==6 and set(F.shifts.values())=={41600}
    n=10**100
    F=solve(mask(n),21,135660)
    assert F and F.entry==174156+624*n
    assert F.count(5)==3823 and F.count(21)==135660
    assert F.count(10**120)==F.entry
    assert solve(mask(n),21,135659) is None
    assert solve(mask(n),10**120,F.entry-1) is None
    print('exponent 10^100 test, independent pass count 6')
    print('PASS')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    test()
