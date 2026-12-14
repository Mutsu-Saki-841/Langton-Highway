"""Independent two-wave certificate API. Python 3.10+, standard library only."""
from functools import lru_cache
import gzip
from hashlib import sha256
from pathlib import Path
import subprocess
from typing import NamedTuple

HERE=Path(__file__).resolve().parent
UP=HERE.parent.parent/'prices'/'triples'/'wave.txt'
W=('1011000011011000011000011010000101111000010010000111'
   '1010000100001111010000101100111100110000110010110110')
DIR=((-1,-1),(-1,1),(1,1),(1,-1))


def need(test,why):
    if not test:
        raise ValueError(why)


@lru_cache(maxsize=1)
def words():
    u=UP.read_bytes().strip()
    need(sha256(u).hexdigest()=='7529e50dbba3889d85830290b7897e04927265ab1a1fa9e16c8dcbad43eb9cb6',
         'first wave word')
    ink={-326-303j,-317-307j,-293-334j}
    p,d=0j,1j
    bits=bytearray()
    for t in range(158111+2324):
        black=p in ink
        if t>=158111:
            bits.append(48+black)
        if black:
            ink.remove(p)
            d*=1j
        else:
            ink.add(p)
            d*=-1j
        p+=d
    need(sha256(bits).hexdigest()=='6018f115cb6cdfdeb733befda3a45fc2cdfa181e300a00b7c16bcc50e1c7d83a',
         'second wave word')
    return u.decode('ascii'),bits.decode('ascii')


@lru_cache(maxsize=1)
def rates():
    u,v=words()
    out=[0]*5
    for r in range(5,67):
        good={(W+W)[i:i+r] for i in range(104)}
        def cost(z):
            seq=z+z
            return sum(seq[i:i+r] not in good for i in range(len(z)))
        out.append(3*cost(u)+cost(v))
    need(out[46]==7626 and out[65:]==[7663,7664],'wave increments')
    return tuple(out)


def shift(row,q,new_cut=None):
    """Translate all high seeds and move crossing labels by q full periods."""
    E,angle,cut,m=row[6:10]
    a,b=DIR[angle]
    out=[]
    for x,y in zip(row[:6:2],row[1:6:2],strict=True):
        if a*x+b*y>=cut+72:
            x+=36*a*q
            y+=36*b*q
        out.extend((x,y))
    out.extend((E+q*sum(row[12::3]),angle,cut if new_cut is None else new_cut,m))
    lag=0
    for i in range(10,len(row),3):
        s,t,L=row[i:i+3]
        out.append(s+lag)
        lag+=L*q
        out.extend((t+lag,L))
    return tuple(out)


class Certificate(NamedTuple):
    row: tuple[int,...]
    phase: int
    radius: int
    A: int
    B: int
    C: int
    g: int
    cut: int
    prices: tuple[int,...]
    lengths: tuple[int,...]

    def expand(self,q):
        need(type(q) is int and q>=-self.g,'q outside certified contraction')
        return shift(self.row,q,self.cut if q<0 else None)

    def contract(self):
        return shift(self.row,-self.g,self.cut)

    def entry(self,q=0):
        need(type(q) is int and q>=-self.g,'q outside certified contraction')
        return self.row[6]+q*sum(self.row[12::3])

    def R(self,q=0):
        need(type(q) is int and q>=-self.g,'q outside certified contraction')
        return max(self.C,self.A+36*q,self.B-36*q)

    def N(self,r,q=0):
        need(type(r) is int and r>0,'r must be a positive integer')
        need(type(q) is int and q>=-self.g,'q outside certified contraction')
        if r<5:
            return 0
        if r<66:
            return self.prices[r-5]+rates()[r]*q
        outside=sum(max(0,l+1-r) for l in self.lengths)
        crossing=sum(max(0,t-s+1+1872*q-r) for s,t,p in
                     zip(self.row[10::3],self.row[11::3],self.row[12::3],strict=True) if p==1872)
        return self.entry(q)-outside-crossing


def score(i,row,data):
    need(len(row)==10+3*row[9] and len(data)==72+data[71],('row length',i))
    need(i==data[0] and row[6]==data[1] and 0<=data[2]<104,('record',i))
    p=Certificate(row,*data[2:9],data[9:71],data[72:])
    need(p.g>=0 and p.radius==p.R()==max(map(abs,row[:6])),('radius',i))
    need(p.N(66)==p.prices[61] and p.N(66,-p.g)==p.prices[61]-7664*p.g,
         ('price formula',i))
    need(tuple(sorted(p.lengths))==p.lengths and all(t>=66 for t in p.lengths),
         ('unmarked lengths',i))
    return p


class Reduction(NamedTuple):
    """Use a certified lower endpoint with no claim that the old cut is still strict."""
    base: Certificate
    maximum: int

    def _priced(self):
        return self.base._replace(g=self.maximum)

    def N(self,r,q=0):
        return self._priced().N(r,q)

    def R(self,q=0):
        return self._priced().R(q)

    def entry(self,q=0):
        return self._priced().entry(q)

    def sites(self,q=0):
        need(type(q) is int and q>=-self.maximum,'outside contraction range')
        row=shift(self.base.row,q)
        return tuple(zip(row[:6:2],row[1:6:2],strict=True))


def reduced(i,p,record,method='direct'):
    """Decode a row from lanes. Its physical proof is the C++ replay, not this parser."""
    idx,s,u,l,cap,d=record
    need(idx==i and s==p.g and 0<=s<=u<=l<=cap and (d==-1 or l<=d<=cap),
         ('shift row',i))
    need(cap==min((b-a)//k-1 for a,b,k in zip(
        p.row[10::3],p.row[11::3],p.row[12::3],strict=True)),('capacity',i))
    g={'strict':s,'uniform':u,'lane':l,'direct':d}[method]
    need(g>=0,'direct replays were not run')
    return Reduction(p,g)


def encode(rows):
    if isinstance(rows,(str,Path)):
        path=Path(rows)
        raw=path.read_bytes()
        return gzip.decompress(raw) if path.suffix=='.gz' else raw
    if isinstance(rows,bytes):
        return rows
    return ''.join(' '.join(map(str,row))+'\n' for row in rows).encode('ascii')


def verify(executable,rows,jobs=1):
    words()
    raw=encode(rows)
    p=subprocess.run([str(Path(executable).resolve()),'-',str(UP),str(jobs)],input=raw,
                     stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    need(p.returncode==0,p.stderr.decode(errors='replace'))
    return [score(i,tuple(map(int,x.split())),tuple(map(int,y.split())))
            for i,(x,y) in enumerate(zip(raw.splitlines(),p.stdout.splitlines(),strict=True))]
