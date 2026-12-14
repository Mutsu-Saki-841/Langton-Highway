"""Test a unified wave bank, optionally with independent Cartesian replays."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import subprocess

from wave_api import W, WAVE, DIR, decode, encode, rates, require, run_raw, verify, wave_word


def literal(p):
    """Different board, tail proof and matching method from wavecheck.cpp."""
    seeds={complex(x,y) for x,y in p.sites()}
    ink=seeds.copy()
    z,d=0j,1j
    pts=[]
    heads=[]
    reads=[]
    def go(stop):
        nonlocal z,d
        while len(pts)<stop:
            pts.append(z)
            heads.append(d)
            if z in ink:
                ink.remove(z)
                d*=1j
                reads.append('1')
            else:
                ink.add(z)
                d*=-1j
                reads.append('0')
            z+=d
    go(p.E+624)
    require(seeds<=set(pts),'unvisited site')
    a=p.E+(-p.phase)%104
    delta=pts[a+104]-pts[a]
    require(abs(delta.real)==abs(delta.imag)==2 and heads[a]==heads[a+104],'tail heading')
    def f(w):
        return int((w*delta.conjugate()).real/2)
    H=max(map(f,seeds.union(pts[:a])))
    footprint=[f(w)-f(pts[a]) for w in pts[a:a+104]]
    require((min(footprint),max(footprint))==(0,10),'standard phase-zero footprint')
    # The first copy with index >=2 above all earlier ink and seeds
    # encounters only its two predecessors and virgin white sites.
    k=max(2,1+(H-f(pts[a]))//4)
    go(a+104*(k+1))
    w=''.join(reads)
    require(w[p.E:]==(W*((len(w)-p.E)//104+2))[p.phase:p.phase+len(w)-p.E],
            'permanent suffix')
    require(w[p.E-1]!=W[p.phase-1],'preceding bit')

    normal=complex(*DIR[p.root[7]])
    cut=p.root[8]
    def h(w):
        return int((w*normal.conjugate()).real)
    def side(lo,hi,sign):
        if sign==1:
            require(max(map(h,pts[lo:hi]))<cut,'low slab')
        else:
            require(min(map(h,pts[lo:hi]))>=cut+24,'high slab')
    sign=1
    last=0
    for s,t,P in p.spans:
        side(last,s+P,sign)
        side(t-P,t,-sign)
        base=W if P==624 else wave_word()
        shift=(base*2).find(w[s:s+len(base)])
        require(0<=shift<len(base) and
                w[s:t]==(base*((t-s)//len(base)+2))[shift:shift+t-s],'cyclic block')
        require(all(pts[i+P]-pts[i]==12*sign*normal and heads[i+P]==heads[i]
                    for i in range(s,t-P)),'full span drift')
        sign=-sign
        last=t
    side(last,p.E+624,sign)

    # Direct lookup for each length, without an automaton.
    for r in range(5,46):
        words={(W+W)[j:j+r] for j in range(104)}
        actual=sum(w[i:i+r] not in words for i in range(p.E))
        require(p.prices[r-5]==actual and p.N(r)==actual,('word lookup',p.id,r))
    start={(W+W)[i:i+20]:i for i in range(104)}
    lengths=[]
    controls={(s,t) for s,t,P in p.spans if P==624}
    for i in range(p.E):
        j=start.get(w[i:i+20])
        if j is None or (i and w[i-1]==W[j-1]):
            continue
        length=20
        while w[i+length]==W[(j+length)%104]:
            length+=1
        span=(i,i+length)
        if span in controls:
            controls.remove(span)
        elif length>=45:
            lengths.append(length)
    require(not controls and tuple(sorted(lengths))==p.lengths,'maximal W matches')
    return k,sign*h(delta)>0


def expand_check(executable,profiles,q,jobs):
    after=verify(executable,(p.expand(q) for p in profiles),jobs)
    for p,a in zip(profiles,after,strict=True):
        require((p.entry(q),p.phase,p.radius(q),p.A+12*q,p.B-12*q,p.C,p.lengths)==
                (a.E,a.phase,a.R,a.A,a.B,a.C,a.lengths),('expanded data',p.id))
        require(a.prices==tuple(p.N(r,q) for r in range(5,46)),('expanded costs',p.id))
        # Equality of the new lengths proves all r>=45, including breakpoints.
        require(p.expand(q+10**50)==a.expand(10**50),('composition',p.id))
    print('Expanded replay, q',q,'rows',len(after),'total E',sum(p.E for p in after))
    return after


def negative(executable,p):
    def edit(j,x):
        q=list(p.root)
        q[j]=x
        return encode([q])
    tests={
        'later valid period': edit(6,p.E+104),
        'nonstandard entry': edit(6,p.E-1),
        'invalid angle': edit(7,4),
        'cut through origin':edit(8,0),
        'duplicate site':encode([p.root[:2]+p.root[:2]+p.root[4:]]),
        'missing crossing':edit(9,p.root[9]-1),
        'no wave':edit(12+3*p.root[12::3].index(1780),624),
        'unsupported period':edit(12,104),
        'overlap or negative start':edit(10,-1),
        'trailing index':encode([p.root+(123,)]),
        'joined tokens':b'1-2 '+encode([p.root[2:]]),
    }
    if 624 in p.root[12::3]:
        i=p.root[12::3].index(624)
        tests['nonmaximal W']=edit(10+3*i,p.root[10+3*i]+1)
    # Put a well-formed row first. No partial output is accepted on failure.
    for title,data in tests.items():
        t=subprocess.run([str(executable.resolve()),'-',str(WAVE),'2'],input=encode([p.root])+data,
                         stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        require(t.returncode!=0 and not t.stdout and b'row 1:' in t.stderr,('negative test',title))
    print('Bad inputs rejected without partial output',len(tests))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('executable',type=Path)
    ap.add_argument('input',type=Path)
    ap.add_argument('--jobs',type=int,default=1)
    ap.add_argument('--expand',type=int,help='physically verify every qth expansion at this q')
    ap.add_argument('--literal',type=int,nargs='+',default=[],help='zero-based rows for Python replay')
    ap.add_argument('--negative',action='store_true')
    a=ap.parse_args()
    data=encode(a.input)
    raw=run_raw(a.executable,data,a.jobs)
    v=decode(data,raw)
    print('Roots',len(v),'total E',sum(p.E for p in v))
    print('Input SHA256 with LF',sha256(b'\n'.join(data.splitlines())+b'\n').hexdigest())
    print('Output SHA256 with LF',sha256(b'\n'.join(raw.splitlines())+b'\n').hexdigest())
    print('Multiplicities of (m,one-based wave position)',
          sorted(Counter((p.root[9],p.root[12::3].index(1780)+1) for p in v).items()))
    print('Wave N5..N45',*rates()[5:],flush=True)
    if a.negative:
        negative(a.executable,v[0])
    after=expand_check(a.executable,v,a.expand,a.jobs) if a.expand is not None else None
    for i in a.literal:
        require(0<=i<len(v),'index outside input')
        p=v[i]
        k,back=literal(p)
        if after:
            k2,b2=literal(after[i])
            require(b2==back,'crossing status changed')
        print('Cartesian row',i,'phase',p.phase,'returning',int(back),
              'clean period indices',k,(k2 if after else '-'),flush=True)
    print('PASS')


if __name__=='__main__':
    main()
