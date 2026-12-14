"""Interface for the independent C++ wave verifier. Python 3.10+, stdlib only.

p = verify(executable, path_or_rows, jobs=3)[0]
p.N(80, 10**50), p.entry(10**50), p.radius(10**50), p.sites(10**50)
p.expand(7) gives a new input row for a physical check of the seventh member.
"""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple
import gzip
import subprocess

HERE=Path(__file__).resolve().parent
WAVE=HERE.parent.parent/'prices'/'triples'/'wave.txt'
WAVE_SHA256='7529e50dbba3889d85830290b7897e04927265ab1a1fa9e16c8dcbad43eb9cb6'
W=('1011000011011000011000011010000101111000010010000111'
   '1010000100001111010000101100111100110000110010110110')
DIR=((-1,-1),(-1,1),(1,1),(1,-1))


def require(test,why):
    if not test:
        raise ValueError(why)


def wave_word(path=WAVE):
    v=Path(path).read_bytes().strip()
    require(sha256(v).hexdigest()==WAVE_SHA256,'unexpected wave file')
    return v.decode('ascii')


@lru_cache(maxsize=1)
def rates():
    v=wave_word()
    result=[0]*5
    for r in range(5,46):
        good={(W+W)[i:i+r] for i in range(104)}
        result.append(sum((v+v)[i:i+r] not in good for i in range(1780)))
    require(result[5:7]==[32,163] and result[-2:]==[1779,1780],'wave cost')
    return tuple(result)


def parameter(q):
    require(type(q) is int and q>=0,'q must be a nonnegative integer')


class Piece(NamedTuple):
    lo: int
    hi: int | None  # inclusive, None for infinity
    offset: int
    stride: int


class Profile(NamedTuple):
    root: tuple[int,...]
    id: int
    E: int
    phase: int
    R: int
    A: int
    B: int
    C: int
    prices: tuple[int,...]       # N_5(0),...,N_45(0)
    lengths: tuple[int,...]      # other maximal standard matches >=45

    @property
    def spans(self):
        return tuple(zip(self.root[10::3],self.root[11::3],self.root[12::3],strict=True))

    @property
    def step(self):
        return 1780+624*(self.root[9]-1)

    def entry(self,q=0):
        parameter(q)
        return self.E+q*self.step

    def radius(self,q=0):
        parameter(q)
        return max(self.A+12*q,self.B-12*q,self.C)

    def sites(self,q=0):
        parameter(q)
        a,b=DIR[self.root[7]]
        c=self.root[8]
        return tuple((x+12*a*q,y+12*b*q) if a*x+b*y>=c+24 else (x,y)
                     for x,y in zip(self.root[:6:2],self.root[1:6:2],strict=True))

    def N(self,r,q=0):
        parameter(q)
        require(type(r) is int and r>=1,'r must be a positive integer')
        if r<=4:
            return 0
        if r<45:
            return self.prices[r-5]+q*rates()[r]
        fixed=sum(max(0,l+1-r) for l in self.lengths)
        moving=sum(max(0,t-s+624*q+1-r) for s,t,p in self.spans if p==624)
        return self.entry(q)-fixed-moving

    def pieces(self,r):
        """Return (lo,hi,offset,stride) with N_r(q)=offset+stride*q."""
        require(type(r) is int and r>=5,'pieces require r >= 5')
        if r<=45:
            return (Piece(0,None,self.prices[r-5],rates()[r]),)
        cutoff={}
        offset=self.N(r)
        stride=1780
        for s,t,P in self.spans:
            residual=r-1-(t-s)
            if P!=624 or residual<=0:
                continue
            stride+=624
            cutoff.setdefault((residual+623)//624,[]).append(residual)
        start=0
        out=[]
        for q,amounts in sorted(cutoff.items()):
            out.append(Piece(start,q-1,offset,stride))
            offset+=sum(amounts)
            stride-=624*len(amounts)
            start=q
        out.append(Piece(start,None,offset,stride))
        return tuple(out)

    def locate(self,r,n):
        """Unique q for this root and price, or None if absent."""
        require(type(n) is int and n>=0,'n must be a nonnegative integer')
        for lo,hi,a,b in self.pieces(r):
            q,t=divmod(n-a,b)
            if not t and q>=lo and (hi is None or q<=hi):
                return q
        return None

    def expand(self,q):
        """Canonical seed and spans after q insertions, for another C++ call."""
        v=[z for pair in self.sites(q) for z in pair]
        v.extend((self.entry(q),*self.root[7:10]))
        delay=0
        for s,t,p in self.spans:
            v.extend((s+delay,t+delay+p*q,p))
            delay+=p*q
        return tuple(v)


def encode(rows):
    """Accept a path (including .gz), ASCII bytes, or an iterable of integer rows."""
    if isinstance(rows,(str,Path)):
        path=Path(rows)
        data=path.read_bytes()
        return gzip.decompress(data) if path.suffix=='.gz' else data
    if isinstance(rows,bytes):
        return rows
    text=[]
    for row in rows:
        v=tuple(row)
        require(all(type(j) is int for j in v),'need only integers in every row')
        text.append(' '.join(map(str,v))+'\n')
    return ''.join(text).encode('ascii')


def run_raw(executable,rows,jobs=1):
    """Return the C++ stdout, raising on an invalid row or failed certificate."""
    require(type(jobs) is int and 1<=jobs<=64,'jobs out of range')
    wave_word()
    result=subprocess.run([str(Path(executable).resolve()),'-',str(WAVE),str(jobs)],
                          input=encode(rows),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if result.returncode:
        raise ValueError(result.stderr.decode('utf-8',errors='replace').strip()
                         or f'wavecheck exited {result.returncode}')
    return result.stdout


def decode(rows,raw):
    """Check output format and identities. Use verify() to authenticate a trace."""
    out=[]
    for i,(root,line) in enumerate(zip(encode(rows).splitlines(),raw.splitlines(),strict=True)):
        v=tuple(map(int,root.split()))
        w=tuple(map(int,line.split()))
        require(len(v)>=13 and len(v)==10+3*v[9],('input shape',i))
        require(len(w)>=49 and w[0]==i and w[1]==v[6] and len(w)==49+w[48],('output shape',i))
        p=Profile(v,*w[:7],w[7:48],w[49:])
        require(0<=p.phase<104 and p.R==p.radius()==max(map(abs,v[:6])),('header',i))
        require(p.expand(0)==v and p.step==sum(v[12::3]),('span identity',i))
        require(all(0<=a<=b<=p.E for a,b in zip(p.prices,p.prices[1:])),('price range',i))
        require(tuple(sorted(p.lengths))==p.lengths and all(l>=45 for l in p.lengths),
                ('lengths',i))
        require(p.N(45)==p.prices[40] and p.N(45,1)==p.prices[40]+1780,('price at 45',i))
        for q in (1,10**50):
            require(p.radius(q)==max(abs(z) for xy in p.sites(q) for z in xy),('radius',i))
        out.append(p)
    require(out,'empty run')
    return out


def verify(executable,rows,jobs=1):
    data=encode(rows)
    return decode(data,run_raw(executable,data,jobs))


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('executable',type=Path)
    p.add_argument('rows',type=Path)
    p.add_argument('--jobs',type=int,default=1)
    a=p.parse_args()
    rows=verify(a.executable,a.rows,a.jobs)
    print('Profiles',len(rows),'total E',sum(r.E for r in rows))
    print('Wave N5..N45',*rates()[5:])
    print('PASS')
