"""Read the full atlas projection. No matching or minimality algorithm is shared
with the original coverage checker. r=610 is the first common terminal column.
"""
from __future__ import annotations

import gzip
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ORIG=HERE.parent
OTHER=ORIG.parent/'prices'
FILE=HERE/'atlas.txt.gz'
TOP=7501
LAST=TOP+21
ALL=(1<<(TOP+1))-1
BYTES=(TOP//64+1)*8
END=610
ONE=106


def check(ok,why='failed'):
    if not ok:
        raise ArithmeticError(why)


def members(x):
    while x:
        p=x&-x
        yield p.bit_length()-1
        x^=p


def decode(prefix,write=False):
    """Compare the partition log only *after* its independent generation."""
    plan=Path(str(prefix)+'.plan').read_bytes().splitlines()
    expected=[s for s in (ORIG.parent/'pair'/'census.txt').read_bytes().splitlines()
              if s.startswith((b'P ',b'Q '))]
    check(len(plan)==2*2058 and plan==expected,'partition log')
    data=Path(str(prefix)+'.bits').read_bytes()
    check(len(data)==3*(LAST+1)*BYTES)
    table=[[int.from_bytes(data[i:i+BYTES],'little')
            for i in range(m*(LAST+1)*BYTES,(m+1)*(LAST+1)*BYTES,BYTES)] for m in range(3)]
    check(all(0<=x<=ALL for group in table for x in group))
    check(all(all(x==0 for x in group[:5]) for group in table))
    check([max(i for i,s in enumerate(d) if s!=d[-1])+1 for d in table]==[16,106,610])
    check([d[5].bit_length()-1 for d in table]==[199,2850,7501])
    # Transpose from mass/length/target bit planes to short human-readable
    # decimal rows. One digit is the three-bit mask of essential masses.
    bt=[[x.to_bytes(BYTES,'little') for x in d[5:END+1]] for d in table]
    pairs=list(zip(*bt))
    text=bytearray()
    for n in range(TOP+1):
        pos,i=divmod(n,8)
        bit=1<<i
        text.extend(48+int(bool(x[pos]&bit))+2*int(bool(y[pos]&bit))+4*int(bool(z[pos]&bit))
                    for x,y,z in pairs)
        text.append(10)
    raw=bytes(text)
    if write:
        FILE.write_bytes(gzip.compress(raw,mtime=0))
    check(gzip.decompress(FILE.read_bytes())==raw,'projection archive')
    print('Physical partition and projected table match. Raw bits SHA256',sha256(data).hexdigest())
    return [d[:END+1] for d in table]


def read():
    data=gzip.decompress(FILE.read_bytes()).splitlines()
    check(len(data)==TOP+1 and all(len(t)==END-4 and all(48<=b<=55 for b in t) for t in data))
    cols=list(zip(*data))
    return [[0]*5+[sum(1<<n for n,x in enumerate(col) if x&(1<<m)) for col in cols] for m in range(3)]


def certify(table):
    d=gzip.decompress(FILE.read_bytes())
    print('Full table text SHA256',sha256(d).hexdigest())
    check([c[:121] for c in d.splitlines()]==gzip.decompress((OTHER/'possible.txt.gz').read_bytes()).splitlines(),
          '5..125 mask comparison')
    one=[a|b for a,b in zip(*table[:2])]
    two=[x|y for x,y in zip(one,table[2])]
    check(max(r for r in range(5,END) if one[r]!=one[END])+1==ONE)
    check(list(members(two[END]^two[END-1]))==[954])
    print('Stable full columns by essential mass:',[16,106,610],
          'last two-cell change at 610:',list(members(two[END]^two[END-1])))
    checks=[]
    for line in (OTHER/'distant.txt').read_bytes().splitlines():
        v,s=line.split()
        n=int(v)
        y=bytes(48+((two[min(r,END)]>>n)&1) for r in range(126,1528))
        check(s==y,('distant',n))
        last=max(r for r,z in enumerate(two) if ((z^two[END])>>n)&1)+1
        checks.append((n,y.count(b'1'),last))
    check(checks==[(786,22,442),(954,42,610),(1506,1385,152)])
    print('Distant (price, successes 126..1527, stable onset):',checks)
    return one,two
