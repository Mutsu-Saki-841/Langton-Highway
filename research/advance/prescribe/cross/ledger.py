"""Input layout, independent physical replay and the finite target matrix."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import gzip
from hashlib import sha256
import mmap
from pathlib import Path
import struct
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
COPIES = (0,1,7)
ROW = struct.Struct('<200I')
LOW = 211
UP = 201
GOAL = 5882633
RATES = (1,7,16,24,36,47,58,68,79,87,93,96,99,102,104,106,109,111,113,115,116)


def require(ok, reason='failed certificate'):
    if not ok:
        raise ArithmeticError(reason)


def ceiling(r):
    require(5<=r<=UP)
    for k,n in ((5,250),(6,1450),(7,3000),(8,4700),(9,6500),(10,8300),
                (15,18000),(25,22000),(45,29000),(200,32000),(201,50000)):
        if r<=k:
            return n


@dataclass(frozen=True)
class Strip:
    E: int
    s: int
    t: int
    u: int
    v: int
    c: int
    flag: int
    sites: tuple[tuple[int,int],...]

    @property
    def length(self):
        return self.t-self.s

    def seed(self,k):
        return tuple((x-2*k,y-2*k) if i<3 or self.flag else (x,y)
                     for i,(x,y) in enumerate(self.sites))

    def export(self,k):
        out=[4]+[a for p in self.seed(k) for a in p]+[self.s,self.t+104*k,int(not k)]
        return (' '.join(map(str,out))+'\n').encode('ascii')


def strips():
    result=[]
    for line in (SRC/'ribbons.txt').read_bytes().splitlines():
        raw=tuple(map(int,line.split()))
        require(len(raw)==15 and raw[6] in (0,1),'strip fields')
        a=Strip(*raw[:7],tuple(zip(raw[7::2],raw[8::2])))
        require(0<=a.s<a.t<=a.u<a.v<=a.E and a.c>0 and len(set(a.sites))==4)
        result.append(a)
    require(len(result)==len(set(result))==530)
    return result


def points():
    return gzip.decompress((SRC/'points.txt.gz').read_bytes()).splitlines()


def generate(folder,proof=None):
    rows=points()
    require(len(rows)==160055)
    sites=[]
    for line in rows:
        a,b,c,m,*xy=map(int,line.split())
        require(a>=0 and 0<=b<104 and c>=0 and 1<=m<=3 and len(xy)==2*m,'finite fields')
        require(len(set(zip(xy[::2],xy[1::2])))==m,'duplicate coordinate')
        sites.append((' '.join(map(str,(m,*xy)))+'\n').encode('ascii'))
    require(len(set(sites))==len(rows),'duplicate ordered finite seed')
    data=b''.join(sites)
    if proof:
        require(Path(proof).read_bytes()==data,'unpacked site file differs from --proof')
    print('Finite inputs:',len(rows),'SHA256',sha256(data).hexdigest(),flush=True)
    with (folder/'inputs.txt').open('wb') as f:
        f.write(data)
        for a in strips():
            for k in COPIES:
                f.write(a.export(k))


def simulate(folder,exe,jobs):
    require(1<=jobs<=8)
    subprocess.run([str(Path(exe).absolute()),str(jobs),str(folder/'inputs.txt'),
                    str(folder/'values.bin'),str(folder/'words.txt')],check=True)


def matrix(buf):
    data=points()
    size=len(data)
    require(len(buf)==ROW.size*(size+530*len(COPIES)),'binary ledger size')
    masses=bytearray(size)
    positions=[]
    e_sum=0
    for i,line in enumerate(data):
        row=tuple(map(int,line.split()))
        E,phase,M,other=struct.unpack_from('<4I',buf,i*ROW.size)
        require(row[:3]==(E,phase,M) and M==other,('entry, phase or maximum',i,row,E,phase,M))
        masses[i]=row[3]
        positions.append((E,max(map(abs,row[4:]))))
        e_sum+=E
    require(max(110*R-E for E,R in positions)==694)
    print('Finite entry times:',e_sum,'seed masses',dict(sorted(Counter(masses).items())))
    used=bytearray(size)
    hits=Counter()
    absolute_E=absolute_R=scaled_E=scaled_R=10**9
    tail_ink=tail_length=0
    h=sha256()
    # Each published address itself must certify its target. There is no
    # search over substitutes if a particular address fails.
    with zipfile.ZipFile(SRC/'pointers.zip') as f:
        require(f.namelist()==[str(r) for r in range(5,UP+1)],'address set')
        for r in range(5,UP+1):
            raw=f.read(str(r))
            h.update(raw)
            rate=RATES[min(20,r-5)]
            require(len(raw)==4*(ceiling(r)-LOW),('column size',r))
            for n,(i,) in enumerate(struct.iter_unpack('<I',raw),LOW):
                require(i<size,('address out of range',r,n,i))
                if r==UP:
                    E,_,M=struct.unpack_from('<3I',buf,i*ROW.size)
                    require(E==n and M<r,('unbounded column',r,n,i,E,M))
                    tail_length=max(tail_length,M)
                    tail_ink=max(tail_ink,110*positions[i][1]-n)
                else:
                    v,=struct.unpack_from('<I',buf,i*ROW.size+4*(r-1))
                    require(v==n,('exact target',r,n,i,v))
                used[i]=1
                hits[masses[i]]+=1
                E,R=positions[i]
                absolute_E=min(absolute_E,220*n-E)
                absolute_R=min(absolute_R,2*n-R)
                scaled_E=min(scaled_E,220*n-rate*E)
                scaled_R=min(scaled_R,2*n-rate*R)
    require(sum(hits.values())==GOAL and all(used))
    require((absolute_E,absolute_R)==(37531,405))
    require((scaled_E,scaled_R)==(-24178,-556))
    require((tail_length,tail_ink)==(199,555))
    print('Address SHA256 (concatenated, increasing r)',h.hexdigest())
    print('All',sum(hits.values()),'addresses match. Mass counts',dict(sorted(hits.items())))
    print('Finite minimum slacks 220n-E, 2n-R, 220n-dE, 2n-dR:',
          absolute_E,absolute_R,scaled_E,scaled_R)
    print('Column 201 maximal finite match and maximal 110R-E:',tail_length,tail_ink)
    return size


def read_values(folder):
    with (folder/'values.bin').open('rb') as file:
        with mmap.mmap(file.fileno(),0,access=mmap.ACCESS_READ) as buf:
            start=matrix(buf)
            return [[ROW.unpack_from(buf,(start+i*len(COPIES)+j)*ROW.size)
                     for j in range(len(COPIES))] for i in range(530)]
