"""Realize ordered long intervals under a clean k-test at prescribed entry.
All computations here are in the binary observation convention of ports.py.
"""
import argparse
from collections import Counter
from pathlib import Path
from ports import W,V,LINKS,joint,factors,need,residue_table,trace,replay

MIN=12000
GAP=40


def layout(k,lengths,entry=None):
    tab=residue_table(k)
    need(lengths,'at least one interval is required')
    chunks=[]
    for t in lengths:
        need(t>=MIN and t%104 in tab,('length or residue',t,k))
        b,a=tab[t%104]
        q=(t-a-b)//104
        need(q>=GAP and q*104+a+b==t)
        chunks.append(joint('V',b)+W*q+joint('W',a))
    body=(W*GAP).join(chunks)
    shift=0
    while body[-1-shift]==W[(-1-shift)%104]:
        shift+=1
        need(shift<300)
    e0=len(body)-shift
    first=GAP*104 if entry is None else entry-e0
    need(first>=GAP*104,('earliest entry with this layout',e0+GAP*104))
    lead=first%104
    before=W[104-lead:]+W*(first//104)
    return before+body,e0+first


def cartesian(pos):
    f,d=pos
    need((f+d)%2==0)
    return (f+d)//2,(f-d)//2


def certify(word,E,k):
    start=(0,0,0)
    end,ink,board=replay(word+W*8,start)
    # Word ends at a phase-zero boundary. Directly check the 9th
    # period and translated footprint against every nonnegative copy.
    last,m,after=replay(W,end,board.copy())
    need(not m)
    df,dd=last[0]-end[0],last[1]-end[1]
    need(end[2]==last[2] and abs(df)+abs(dd)==4 and df*dd==0)
    visits={p[:2] for p,b in trace(W,end)}
    support={p for p,b in board.items()if b}|{(f-df,d-dd) for (f,d),b in after.items()if b}
    # For efficiency index the forward rays by their fixed coordinate
    # and residue, and compare only the part that can still be touched.
    minima={}
    for f,d in visits:
        key=(d,f%4)if df else(f,d%4)
        dot=f*df+d*dd
        minima[key]=min(dot,minima.get(key,dot))
    for f,d in support:
        key=(d,f%4)if df else(f,d%4)
        if key in minima and f*df+d*dd>=minima[key]:
            need(board.get((f,d),0)==after.get((f+df,d+dd),0))
    s=word+W*2
    need(E>=1 and E<=len(word))
    phase=(E-len(word))%104
    need(s[E-1]!=W[(phase-1)%104])
    need(all(s[j]==W[(j-len(word))%104]for j in range(E,len(s))))
    need(len(factors(W,20))==104)
    need(all(s[i:i+k]in factors(W,k)for i in range(E)))
    return {cartesian(p)for p in ink}


def measured(word,E):
    # Consecutive length-21 matches force a single standard phase.
    t=word+W
    ranges=[]
    first=None
    for j in range(E):
        if t[j:j+21]in factors(W,21):
            if first is None:first=j
        elif first is not None:
            ranges.append((first,j+20))
            first=None
    need(first is None)
    return [(i,z-i)for i,z in ranges if z-i>=MIN]


def run(k,lengths,entry=None,output=None):
    t,e=layout(k,lengths,entry)
    initial=certify(t,e,k)
    long=measured(t,e)
    need([n for i,n in long if i>0]==lengths)
    if entry is not None:need(e==entry)
    if output:output.write_text(''.join(f'{x} {y}\n'for x,y in sorted(initial)),encoding='ascii',newline='\n')
    return e,len(initial),long


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('k',type=int)
    p.add_argument('lengths',type=int,nargs='+')
    p.add_argument('--entry',type=int)
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    e,m,intervals=run(a.k,a.lengths,a.entry,a.save)
    print('E',e,'mass',m,'long matches (start,length)',intervals)
    print('PASS')
