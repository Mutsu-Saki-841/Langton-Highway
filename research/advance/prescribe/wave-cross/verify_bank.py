"""Recheck the published three-site wave bank. No assertion depends on Python -O."""
import argparse
from collections import Counter
from hashlib import sha256
import gzip
from pathlib import Path
import subprocess
import tempfile

from audit import literal, negative
from catalog import (HOLES,LOW,MATCHES,N,ORIGINAL_HOLES,ROOTS,ascii_lines,
                     integers,numerical,physical)
from wave_api import WAVE,decode,encode,verify,wave_word
from wave_query import (arithmetic,bank,conditions,expand,locate,require,
                        threshold,witness)

SOURCE_SHA256='480d4d1228f0fa177a12ec4fa18b852dd91fc3b76023a560a6ae0f0bdbc14ca1'
OUTPUT_SHA256='33ec33a9bb07ee8ef7071aee551e6e33c695cce3be798ad0ef25ef0e02f41d5a'


def canonical(data):
    return b'\n'.join(data.splitlines())+b'\n'


def replay(program,args,data=None):
    cmd=[str(program.resolve()),*map(str,args)]
    p=subprocess.run(cmd,input=data,stdout=subprocess.PIPE,check=True)
    return canonical(p.stdout)


def parse(data):
    caps={}
    gaps=[]
    for line in data.splitlines():
        label,*parts=line.split()
        r,n,*miss=map(int,parts)
        if label==b'T':
            require(r not in caps and tuple(sorted(set(miss)))==tuple(miss),'threshold record')
            caps[r]=(n,*miss)
        else:
            require(label==b'G' and not miss,'unknown threshold record')
            gaps.append((r,n))
    return caps,gaps


def uncontract():
    return ascii_lines(p.row for p in bank(True))


def replay_all(a):
    origin=canonical(encode(a.source)) if a.source else uncontract()
    require(sha256(origin).hexdigest()==SOURCE_SHA256,'wrong uncontracted archive')
    wave_word()
    args=['-',WAVE,a.jobs]
    print('Physical check on original profiles',flush=True)
    scores=replay(a.wavecheck,args,origin)
    require(sha256(scores).hexdigest()==OUTPUT_SHA256,'original profile hash')
    print('Canonical contraction',flush=True)
    shorter=replay(a.wavecheck,args+['--contract'],origin)
    print('Fresh physical check on all contracted seeds',flush=True)
    short_scores=replay(a.wavecheck,args,shorter)
    physical(origin,shorter,scores,short_scores,a.write)
    require(uncontract()==origin,'recovered original rows')
    selected=decode(shorter.splitlines()[0]+b'\n',short_scores.splitlines()[0]+b'\n')[0]
    negative(a.wavecheck,selected)
    # Covers an actual reverse tail and a wave followed by another W.
    sample=(0,251,37039+32,37039+144,37039+3092,37039+3093)
    profiles=verify(a.wavecheck,(bank()[i].row for i in sample),a.jobs)
    moved=verify(a.wavecheck,(bank(True)[i].row for i in sample),a.jobs)
    for i,p,w in zip(sample,profiles,moved,strict=True):
        k,back=literal(p)
        k2,b2=literal(w)
        require(back==b2,'changed tail orientation')
        print('Cartesian replay',i,'returning',int(back),'clean periods',k,k2,flush=True)
    if a.threshold:
        def sweep(src,prof):
            root.write_bytes(src)
            output.write_bytes(prof)
            forward=replay(a.threshold,[root,output])
            other=replay(a.threshold,[root,output,'--transpose'])
            require(forward==other,'axis discrepancy')
            print('Both sweeps agree, SHA256',sha256(forward).hexdigest(),flush=True)
            return parse(forward)
        with tempfile.TemporaryDirectory(dir=a.work) as d:
            root=Path(d)/'roots'
            output=Path(d)/'scores'
            numerical(sweep(origin,scores),sweep(shorter,short_scores),a.write)


def inspect():
    require(sha256(uncontract()).hexdigest()==SOURCE_SHA256,'uncontracted source')
    require(ascii_lines(p.row for p in bank())==gzip.decompress(ROOTS.read_bytes()),'root reparse')
    hist=Counter()
    for a,b,m in zip(bank(),bank(True),integers(gzip.decompress(MATCHES.read_bytes())),strict=True):
        q=m[2]
        require(4<=q<=23 and b.row[6]==a.row[6]+q*a.step,'time shift')
        require(b.X==tuple(x+624*q for x in a.X),'length shift')
        require(b.fixed==a.fixed and b.phase==a.phase,'static data')
        require(expand(a.row,0)==a.row,'seed roundtrip')
        hist[q]+=1
    require(sum(hist.values())==N,'root count')
    print('Root count',N,'contractions',min(hist),max(hist))
    for orig,f,top,base in ((False,HOLES,152753,79490),(True,ORIGINAL_HOLES,177474,119166)):
        print('Archived checks for',('original' if orig else 'contracted'),'roots',flush=True)
        gaps=list(integers(gzip.decompress(f.read_bytes())))
        require(gaps==sorted(set(gaps)),'gap order')
        worst={}
        for r,n in gaps:
            t,missing=conditions(r,orig)
            require(LOW<=n<t and n%1780 not in missing,'gap format')
            worst[r]=n
        residues=Counter()
        for r in range(201,32255):
            t,missing=conditions(r,orig)
            require((t<=LOW and r not in worst) or worst.get(r)==t-1,'last gap')
            if r<=1412:
                residues[len(missing)]+=1
            else:
                require(not missing,'unexpected omitted class')
        require(residues=={0:921,1:278,2:13},'missing-class distribution')
        require(max(threshold(r,orig) for r in range(1413,32255))==top and
                threshold(10**100,orig)==base,'published bounds')
        print('Present-class gaps at or above 119166',len(gaps),
              'short residue histogram',dict(sorted(residues.items())))
        # Direct arithmetic check at extremes, knots and a very large length.
        for r in (201,215,491,669,1411,1412,1413,1719,12536,12537,
                  24372,27885,27886,29771,32253,32254,99278,10**80):
            t,miss=conditions(r,orig)
            require(arithmetic(r,orig)==(t,miss),('arithmetic threshold',orig,r))
            require(locate(r,t-1,orig) is None,('last exceptional price',orig,r))
            n=t
            while n%1780 in miss:
                n+=1
            require(witness(r,n,orig) is not None,('first covered price',orig,r))
            for d in miss:
                require(locate(r,d+1780*10**100,orig) is None,'missing class')
        for r,n in ((1413,10**100),(12537,290426),(10**80,10**20),
                    (10**80,10**100),(10**100,10**80),(10**100,119166)):
            require(witness(r,n,orig) is not None,('large witness',r,n))
        print('Independent progression inversion and boundary queries agree',flush=True)
    print('PASS')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--wavecheck',type=Path,help='compiled wavecheck.cpp')
    p.add_argument('--threshold',type=Path,help='compiled threshold.cpp (run both axes)')
    p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--source',type=Path,help='optional canonical uncontracted source')
    p.add_argument('--write',action='store_true',help='regenerate all five compressed tables')
    p.add_argument('--work',type=Path,help='directory for temporary uncompressed rows')
    a=p.parse_args()
    if a.write and not (a.source and a.wavecheck and a.threshold):
        p.error('--write requires --source, --wavecheck and --threshold')
    if (a.threshold or a.source) and not a.wavecheck:
        p.error('--threshold and --source require --wavecheck')
    if a.wavecheck:
        replay_all(a)
    inspect()


if __name__=='__main__':
    main()
